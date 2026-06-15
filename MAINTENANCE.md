# Maintenance — keeping the skill effective and accurate

This tool makes money claims, so it has to stay current. Two things drift: **prices** and
**policy**. Both have a single source of truth.

## When Anthropic changes prices

1. Edit `skills/burn-safe-token-ledger/scripts/prices.py` (the only place prices live in code).
2. Edit the price table in `skills/burn-safe-token-ledger/references/cost-model.md` to match.
3. Update the affected expected values in `skills/burn-safe-token-ledger/evals/cases.jsonl`.
4. Re-run the evals (below). Bump the version in `CHANGELOG.md`, `plugin.json`, `marketplace.json`.

## When Anthropic changes the credit policy

1. Edit `skills/burn-safe-token-ledger/references/billing-policy-2026-06-15.md` (rename if the
   effective date changes) and update the SKILL.md "one rule" box if the split changes.
2. Update credit amounts in `estimate_credit_impact.py` (`PLAN_CREDIT`) and the policy doc.
3. Re-verify against the **primary sources** listed in the policy reference — do not trust blogs.
4. Update the relevant `evals/` policy cases.

## Run the evals after any change

```bash
cd skills/burn-safe-token-ledger
python3 scripts/classify_burn.py examples/sample-usage.jsonl --json   >/tmp/c.json
python3 scripts/analyze_caching.py examples/sample-usage.jsonl --json >/tmp/a.json
python3 scripts/estimate_credit_impact.py examples/sample-usage.jsonl --plan max20x
```

Then confirm each assertion in `evals/cases.jsonl`. A failing numeric assertion after an
unintended edit is a bug; after a deliberate price/policy change, update the expected value in the
same commit.

## Quarterly review checklist

- [ ] Re-verify prices in `prices.py` against `platform.claude.com/docs/.../pricing`.
- [ ] Re-verify credit amounts and the hard-stop/overage behavior against the Help Center articles.
- [ ] Confirm model IDs in `prices.py` / `resolve_family` still resolve current models.
- [ ] Re-run evals; bump version; note the refresh date in `CHANGELOG.md`.

## Design invariants (don't regress these)

- Prices live **only** in `prices.py`. No hard-coded rates in the analysis scripts.
- Personal data (`personal-config.json`, `usage.normalized.jsonl`) is **always gitignored**.
- Estimates are always presented as a **range** with stated assumptions, never a lone number.
- "Unprovable interactive" defaults to **programmatic** (fail safe toward the metered pool).
- Scripts stay **stdlib-only** so the skill runs anywhere with Python 3.
