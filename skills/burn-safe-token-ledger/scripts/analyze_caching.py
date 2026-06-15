#!/usr/bin/env python3
"""
analyze_caching.py — break out the caching impact per class and per system.

This is the signature adaptation of Nate B. Jones' token-burn dashboard: it does not just
total burn, it isolates how much money caching ALREADY saved and how much is STILL recoverable
if stable prefixes were cached. After June 15 2026, that recoverable figure is real money off
the metered Agent SDK credit.

"Recoverable" model: for each bucket, if the cache hit rate were raised to --target (default
80%), the extra tokens that would move from fresh input (full price) to cache_read (~0.1x) are
priced at the saved delta. It's an upper-ish bound — treat it as "where the work pays", not a
guarantee.

Usage:
  python3 analyze_caching.py usage.normalized.jsonl [--target 0.8] [--json]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prices import PRICES, resolve_family, turn_cost, cost_if_uncached  # noqa: E402


def _load(path):
    with open(path, errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue


def _blank():
    return {"turns": 0, "input": 0, "cache_read": 0, "cache_creation": 0, "output": 0,
            "cost": 0.0, "cost_uncached": 0.0, "recoverable": 0.0, "_fam_in": {}, "_fam_cr": {}}


def _add(acc, r, target):
    fam = resolve_family(r["model"])
    acc["turns"] += 1
    acc["input"] += r["input"]
    acc["cache_read"] += r["cache_read"]
    acc["cache_creation"] += r["cache_creation"]
    acc["output"] += r["output"]
    acc["cost"] += turn_cost(r["model"], r["input"], r["output"], r["cache_creation"], r["cache_read"])
    acc["cost_uncached"] += cost_if_uncached(r["model"], r["input"], r["output"], r["cache_creation"], r["cache_read"])
    # recoverable: per turn, lift hit rate to target, value the moved tokens
    pool = r["input"] + r["cache_read"]
    if pool > 0:
        cur_hit = r["cache_read"] / pool
        if cur_hit < target:
            moved = pool * (target - cur_hit)
            p = PRICES[fam]
            acc["recoverable"] += moved * (p["input"] - p["cache_read"]) / 1_000_000


def _finish(acc):
    acc["cache_saved"] = max(0.0, acc["cost_uncached"] - acc["cost"])
    denom = acc["cache_read"] + acc["input"]
    acc["cache_hit_pct"] = (acc["cache_read"] / denom * 100) if denom else 0.0
    for k in ("_fam_in", "_fam_cr"):
        acc.pop(k, None)
    return acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("usage")
    ap.add_argument("--target", type=float, default=0.8, help="target cache hit rate for recoverable estimate")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    by_class = {}
    by_system = {}
    for r in _load(args.usage):
        cls = r.get("class", "programmatic")
        by_class.setdefault(cls, _blank())
        _add(by_class[cls], r, args.target)
        key = (cls, r.get("system", "unknown"))
        by_system.setdefault(key, _blank())
        _add(by_system[key], r, args.target)

    for v in by_class.values():
        _finish(v)
    for v in by_system.values():
        _finish(v)

    if args.json:
        print(json.dumps({
            "target_hit": args.target,
            "by_class": by_class,
            "by_system": [{"class": k[0], "system": k[1], **v} for k, v in by_system.items()],
        }, indent=2))
        return

    def money(x): return f"${x:,.2f}"
    print(f"\n=== CACHING IMPACT (target hit rate {args.target*100:.0f}%) ===")
    print(f"{'bucket':30}{'hit':>7}{'saved':>11}{'recoverable':>14}")
    for cls in sorted(by_class):
        v = by_class[cls]
        print(f"{('['+cls+']'):30}{v['cache_hit_pct']:>6.0f}%{money(v['cache_saved']):>11}{money(v['recoverable']):>14}")

    print("\n--- by system (sorted by recoverable $) ---")
    rows = sorted(by_system.items(), key=lambda kv: kv[1]["recoverable"], reverse=True)
    for (cls, sysname), v in rows:
        tag = f"{sysname[:20]} ({cls[:4]})"
        print(f"{tag:30}{v['cache_hit_pct']:>6.0f}%{money(v['cache_saved']):>11}{money(v['recoverable']):>14}")

    prog_recov = sum(v["recoverable"] for k, v in by_system.items() if k[0] == "programmatic")
    print("\n=== WHERE TO LEAN IN ===")
    print(f"  Estimated recoverable on the PROGRAMMATIC pool: {money(prog_recov)}/window.")
    print("  Prioritize the top systems above: add a cache_control breakpoint on their stable")
    print("  system/tool prefix. See references/caching-playbook.md for placement + silent killers.")


if __name__ == "__main__":
    main()
