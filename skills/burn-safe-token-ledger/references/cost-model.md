# Cost Model — prices, math, and how to estimate

**Single source of truth for prices.** `scripts/` import these same numbers from
`scripts/prices.py`. When prices change, update `prices.py` and this file together, then run
`evals/`.

## Per‑token API prices (USD per 1M tokens), current as of June 2026

| Model | Input | Output | Cache write (5m ≈1.25×) | Cache read (≈0.1×) |
|---|---:|---:|---:|---:|
| Claude Fable 5 (`claude-fable-5`) | $10.00 | $50.00 | $12.50 | $1.00 |
| Claude Opus 4.8 (`claude-opus-4-8`) | $5.00 | $25.00 | $6.25 | $0.50 |
| Claude Opus 4.7 / 4.6 | $5.00 | $25.00 | $6.25 | $0.50 |
| Claude Sonnet 4.6 (`claude-sonnet-4-6`) | $3.00 | $15.00 | $3.75 | $0.30 |
| Claude Haiku 4.5 (`claude-haiku-4-5`) | $1.00 | $5.00 | $1.25 | $0.10 |

Cache‑read is ~**0.1×** the input price; a 5‑minute cache **write** is ~**1.25×**, a 1‑hour
write ~**2×**. Break‑even on a 5‑minute cache is ~2 reads.

## Dollars per credit (what the monthly credit actually buys)

At **Sonnet 4.6** rates ($3 in / $15 out), $1 of credit ≈ **0.33M input** or **0.067M output**
tokens. Therefore:

| Plan credit | ≈ input tokens | ≈ output tokens |
|---|---:|---:|
| $20 (Pro) | 6.67M | 1.33M |
| $100 (Max 5×) | 33.3M | 6.67M |
| $200 (Max 20×) | 66.7M | 13.3M |

At **Opus** rates ($5/$25) divide input by ~1.67 and output by ~1.67. At **Haiku** ($1/$5)
multiply by ~3.

## Cost of one turn

```
cost = input/1e6 * P_in
     + output/1e6 * P_out
     + cache_creation/1e6 * P_cache_write
     + cache_read/1e6 * P_cache_read
```

## Estimating monthly impact (always give a range)

A programmatic agentic run with a fat context is typically **100k–200k tokens**. Worked example
on Sonnet (150k input + 30k output):

- **Uncached:** 150k·$3 + 30k·$15 (per 1M) = **$0.90/run** → ~**222 runs** before $200 is gone.
- **70% cache hit:** 105k read·$0.30 + 45k input·$3 + 30k out·$15 = **~$0.62/run** → ~**322 runs**.

Project monthly from measured data, not assumptions:

```
projected_month = (programmatic_cost_in_window / window_days) * 30
headroom        = plan_credit - projected_month        # negative → overage
```

Report three numbers anchored to the user's **measured cache hit rate**:

| Scenario | Assumption |
|---|---|
| Low | current cache hit rate + 20pp, light volume |
| Expected | current cache hit rate, current volume |
| High | current cache hit rate − 20pp, volume +25% |

## Honesty rules

- If you don't have the user's real usage data, **say so** and present the parametric estimate
  with assumptions stated — never a single confident number from nothing.
- Price the programmatic slice at the **model that workload actually used**, not a blanket rate.
- Interactive burn is **not** part of the credit math — exclude it from the impact estimate.
