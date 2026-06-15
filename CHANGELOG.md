# Changelog

All notable changes to Burn-Safe Token Ledger.

## [0.1.0] — 2026-06-15

Initial release, timed to Anthropic's June 15, 2026 Agent SDK credit change.

### Added
- Skill `burn-safe-token-ledger` with progressive-disclosure `SKILL.md` and six-step workflow.
- `scripts/ingest_usage.py` — normalize Claude Code transcripts + headless logs into one schema,
  tagging each turn interactive vs programmatic, by system.
- `scripts/classify_burn.py` — interactive vs programmatic spend by system, with caching savings
  broken out per bucket.
- `scripts/estimate_credit_impact.py` — monthly programmatic projection vs plan credit (low/expected/high).
- `scripts/analyze_caching.py` — cache hit rate, dollars saved, and dollars recoverable, ranked by system.
- `scripts/prices.py` — single source of truth for token prices.
- References: billing policy (June 15 2026), cost model, caching playbook, routing strategies, workflow upgrades.
- `examples/`: `personal-config.example.json`, `sample-usage.jsonl`, `uplift-router.reference.py`.
- `assets/credit-panel.html` — dashboard panel for interactive vs programmatic + caching.
- `commands/burn-audit.md` — loop-friendly `/burn-audit` command with drift detection.
- `evals/` — golden cases pinning prices, the class split, the caching breakout, and policy figures.
- Plugin + marketplace manifests for one-line install.

### Credits
- Token-burn dashboard concept: **Nate B. Jones** (June 2026).
- Caching-impact breakout adaptation and the interactive/programmatic split: this project.

## [Unreleased]
- (track price/policy refreshes here per MAINTENANCE.md)
