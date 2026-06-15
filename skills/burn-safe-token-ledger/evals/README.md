# Evals — keep the skill accurate as prices/policy drift

These cases pin the math and the policy so edits don't silently break the tool. Run them after
any change to `scripts/prices.py`, the scripts, or the policy/cost references.

## How to run

```bash
cd skills/burn-safe-token-ledger
python3 scripts/classify_burn.py examples/sample-usage.jsonl --json   > /tmp/classify.json
python3 scripts/analyze_caching.py examples/sample-usage.jsonl --json > /tmp/caching.json
python3 scripts/estimate_credit_impact.py examples/sample-usage.jsonl --plan max20x
```

Then check each assertion in `cases.jsonl` against the output. An agent running this skill
should read `cases.jsonl`, execute the relevant command, and confirm each `assert`. Numbers use
the prices in `scripts/prices.py`; if you change prices on purpose, update the expected values
here in the same commit.

## What each case guards

- **price-sanity** — Sonnet/Opus per-token math is unchanged.
- **class-split** — interactive vs programmatic are separated and priced independently.
- **caching-breakout** — cache savings are attributed per bucket (the signature feature).
- **recoverable-ranking** — the uncached system surfaces as the top recovery target.
- **credit-projection** — the monthly projection scales by observed window and respects the plan ceiling.
- **policy-figures** — the credit amounts and the no-rollover rule match the policy reference.

## Regression discipline

A failing numeric assertion after an unintended edit = bug. A failing assertion after a
deliberate price/policy update = update the expected value here in the same change. Never edit a
script's math without re-running these.
