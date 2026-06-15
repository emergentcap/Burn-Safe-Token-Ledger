#!/usr/bin/env python3
"""
classify_burn.py — split normalized usage into interactive vs programmatic, by system,
with the caching impact broken out for each bucket.

The interactive/programmatic split is the axis Anthropic's June 15 2026 change introduced.
The caching breakout is this tool's adaptation of Nate B. Jones' token-burn dashboard:
burn isn't just totaled, it's attributed AND its cache savings are made visible per bucket.

Usage:
  python3 classify_burn.py usage.normalized.jsonl [--json]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prices import turn_cost, cost_if_uncached  # noqa: E402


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
    return {"turns": 0, "input": 0, "output": 0, "cache_creation": 0, "cache_read": 0,
            "cost": 0.0, "cost_uncached": 0.0}


def _add(acc, r):
    acc["turns"] += 1
    acc["input"] += r["input"]
    acc["output"] += r["output"]
    acc["cache_creation"] += r["cache_creation"]
    acc["cache_read"] += r["cache_read"]
    acc["cost"] += turn_cost(r["model"], r["input"], r["output"], r["cache_creation"], r["cache_read"])
    acc["cost_uncached"] += cost_if_uncached(r["model"], r["input"], r["output"], r["cache_creation"], r["cache_read"])


def _finish(acc):
    acc["cache_saved"] = max(0.0, acc["cost_uncached"] - acc["cost"])
    denom = acc["cache_read"] + acc["input"]
    acc["cache_hit_pct"] = (acc["cache_read"] / denom * 100) if denom else 0.0
    return acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("usage")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    by_class = {"interactive": _blank(), "programmatic": _blank()}
    by_system = {}
    for r in _load(args.usage):
        cls = r.get("class", "programmatic")
        if cls not in by_class:
            cls = "programmatic"
        _add(by_class[cls], r)
        key = (cls, r.get("system", "unknown"))
        by_system.setdefault(key, _blank())
        _add(by_system[key], r)

    for v in by_class.values():
        _finish(v)
    for v in by_system.values():
        _finish(v)

    if args.json:
        print(json.dumps({
            "by_class": by_class,
            "by_system": [{"class": k[0], "system": k[1], **v} for k, v in by_system.items()],
        }, indent=2))
        return

    def money(x): return f"${x:,.2f}"
    def toks(x):
        if x >= 1e6: return f"{x/1e6:.2f}M"
        if x >= 1e3: return f"{x/1e3:.1f}k"
        return str(int(x))

    print("\n=== BURN BY CLASS (June 15 axis) ===")
    print(f"{'class':14}{'turns':>8}{'cost':>12}{'cache hit':>11}{'saved by cache':>17}")
    for cls in ("interactive", "programmatic"):
        v = by_class[cls]
        print(f"{cls:14}{v['turns']:>8}{money(v['cost']):>12}{v['cache_hit_pct']:>10.1f}%{money(v['cache_saved']):>17}")

    print("\n=== PROGRAMMATIC BURN BY SYSTEM (this is what now hits the credit) ===")
    rows = sorted([(k, v) for k, v in by_system.items() if k[0] == "programmatic"],
                  key=lambda kv: kv[1]["cost"], reverse=True)
    if not rows:
        print("  (none — nothing classified programmatic)")
    print(f"{'system':28}{'turns':>7}{'cost':>11}{'in':>9}{'cacheRd':>9}{'hit':>7}{'saved':>10}")
    for (cls, sysname), v in rows:
        print(f"{sysname[:27]:28}{v['turns']:>7}{money(v['cost']):>11}{toks(v['input']):>9}"
              f"{toks(v['cache_read']):>9}{v['cache_hit_pct']:>6.0f}%{money(v['cache_saved']):>10}")

    prog = by_class["programmatic"]
    inter = by_class["interactive"]
    print("\n=== HEADLINE ===")
    print(f"  Interactive (unchanged by June 15):  {money(inter['cost'])}  over {inter['turns']} turns")
    print(f"  Programmatic (now metered credit):   {money(prog['cost'])}  over {prog['turns']} turns")
    print(f"  Caching already saved you:           {money(inter['cache_saved'] + prog['cache_saved'])}"
          f"  ({money(prog['cache_saved'])} on the programmatic pool)")


if __name__ == "__main__":
    main()
