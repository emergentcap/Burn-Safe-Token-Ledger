#!/usr/bin/env python3
"""
estimate_credit_impact.py — project monthly programmatic cost vs the plan's Agent SDK credit.

Takes the PROGRAMMATIC slice only (interactive is unchanged by June 15 and excluded), prices it
at API rates, projects the observed window to a 30-day month, and compares to the plan credit.
Always reports a low/expected/high range anchored to the measured cache hit rate.

Usage:
  python3 estimate_credit_impact.py usage.normalized.jsonl --plan max20x
"""
import argparse
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prices import turn_cost  # noqa: E402

PLAN_CREDIT = {
    "pro": 20.0,
    "max5x": 100.0,
    "max20x": 200.0,
    # team/enterprise are per-seat Premium; pass --credit to override
}


def _load(path):
    with open(path, errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue


def _parse_ts(ts):
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def _scaled_cost(r, hit_delta_pp):
    """Re-price a turn after shifting its cache hit rate by hit_delta_pp percentage points.
    Moves tokens between fresh input (full price) and cache_read (0.1x) accordingly."""
    inp, cr = r["input"], r["cache_read"]
    pool = inp + cr
    if pool <= 0 or hit_delta_pp == 0:
        return turn_cost(r["model"], inp, r["output"], r["cache_creation"], cr)
    cur_hit = cr / pool
    new_hit = min(0.95, max(0.0, cur_hit + hit_delta_pp / 100.0))
    new_cr = int(pool * new_hit)
    new_inp = pool - new_cr
    return turn_cost(r["model"], new_inp, r["output"], r["cache_creation"], new_cr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("usage")
    ap.add_argument("--plan", default="max20x", choices=list(PLAN_CREDIT) + ["custom"])
    ap.add_argument("--credit", type=float, default=None, help="override credit ceiling (USD)")
    args = ap.parse_args()

    credit = args.credit if args.credit is not None else PLAN_CREDIT.get(args.plan, 200.0)

    prog = [r for r in _load(args.usage) if r.get("class", "programmatic") == "programmatic"]
    if not prog:
        print("No programmatic turns found. Nothing draws the credit yet.")
        print(f"Plan credit ceiling: ${credit:,.0f}/month — fully available.")
        return

    times = [t for t in (_parse_ts(r.get("ts")) for r in prog) if t]
    window_days = 1.0
    if len(times) >= 2:
        window_days = max((max(times) - min(times)).total_seconds() / 86400.0, 0.01)

    base = sum(turn_cost(r["model"], r["input"], r["output"], r["cache_creation"], r["cache_read"]) for r in prog)
    low = sum(_scaled_cost(r, +20) for r in prog)          # better caching
    high = sum(_scaled_cost(r, -20) for r in prog) * 1.25  # worse caching + 25% more volume

    def proj(x): return x / window_days * 30.0
    p_low, p_exp, p_high = proj(low), proj(base), proj(high)

    tot_in = sum(r["input"] + r["cache_read"] for r in prog)
    tot_cr = sum(r["cache_read"] for r in prog)
    hit = (tot_cr / tot_in * 100) if tot_in else 0.0

    def line(label, m):
        head = credit - m
        status = f"${head:,.2f} headroom" if head >= 0 else f"${-head:,.2f} OVERAGE"
        print(f"  {label:10} ${m:,.2f}/mo   ({status})")

    print(f"\n=== CREDIT IMPACT — plan credit ${credit:,.0f}/mo ===")
    print(f"  Observed window: {window_days:.1f} days, {len(prog)} programmatic turns, "
          f"measured cache hit {hit:.0f}%")
    print("  Projected monthly PROGRAMMATIC cost (range anchored to your cache hit rate):")
    line("Low",      p_low)
    line("Expected", p_exp)
    line("High",     p_high)

    print("\n=== READOUT ===")
    if p_exp <= credit:
        print(f"  Expected programmatic spend (${p_exp:,.2f}) fits inside the ${credit:,.0f} credit "
              f"— likely $0 extra, IF caching/routing hold.")
    else:
        print(f"  Expected programmatic spend (${p_exp:,.2f}) EXCEEDS the ${credit:,.0f} credit by "
              f"${p_exp-credit:,.2f}/mo.")
        print("  → enable extra usage (variable bill) OR move heavy jobs to a router/API key, "
              "OR raise cache hit rate. See references/routing-strategies.md.")
    print("  Reminder: this counts programmatic turns only; interactive usage is unchanged.")


if __name__ == "__main__":
    main()
