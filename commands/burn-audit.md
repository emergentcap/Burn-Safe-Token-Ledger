---
description: Re-ingest Claude usage, classify interactive vs programmatic burn by system, break out caching impact, and project the Agent SDK credit. Loop-friendly.
---

# /burn-audit

Run a full Burn-Safe Token Ledger audit and report drift. Designed to be safe to re-run on an
interval (e.g. `/loop 1d /burn-audit`).

Steps:

1. Locate `personal-config.json` (project root or `~/.config/burn-safe-token-ledger/`). If it
   doesn't exist, tell the user to copy `examples/personal-config.example.json` and stop.
2. Run the pipeline from the skill directory:
   ```bash
   python3 scripts/ingest_usage.py --config personal-config.json --out usage.normalized.jsonl
   python3 scripts/classify_burn.py usage.normalized.jsonl
   python3 scripts/estimate_credit_impact.py usage.normalized.jsonl --plan <PLAN_FROM_CONFIG>
   python3 scripts/analyze_caching.py usage.normalized.jsonl
   ```
3. Report concisely:
   - Interactive vs programmatic split (and that interactive is unchanged by June 15).
   - Top 3 programmatic systems by cost, with cache hit rate.
   - Projected monthly programmatic cost (low/expected/high) vs the plan credit, with headroom or overage.
   - Top caching-recovery targets (highest recoverable $).
4. **Drift check:** compare against the previous run if a prior `usage.normalized.jsonl` snapshot
   exists. Flag any NEW programmatic system, any system whose projected cost crossed 25% of the
   credit, or any cache hit rate that dropped >15pp.
5. End with the single highest-value action and **offer to implement it** — do not apply changes
   automatically.

Keep the report under ~20 lines unless the user asks to drill in. This is a monitor, not a lecture.
