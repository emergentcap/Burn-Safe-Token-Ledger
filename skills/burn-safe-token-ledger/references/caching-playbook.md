# Caching Playbook — the primary dollar lever on the metered pool

After June 15, prompt caching is no longer just a latency trick — on the programmatic pool it is
a **direct discount on real money**. Cache reads cost ~**0.1×** the input price. A workload at a
70% cache hit rate costs roughly a third of the same workload uncached.

> **Counting and breaking out caching impact is the heart of this tool.** Nate B. Jones'
> token-burn dashboard made burn *visible*; this skill's adaptation makes the **caching
> contribution** visible — per system, per class — so you can see exactly where caching already
> pays and where it still could. Run `scripts/analyze_caching.py`.

## The one invariant

Prompt caching is a **prefix match**. Any byte change anywhere in the prefix invalidates
everything after it. Render order is `tools` → `system` → `messages`. Stable content must
physically precede volatile content.

## What the analyzer reports

`analyze_caching.py` reads normalized usage and reports, per `class` and per `system`:

- **Cache hit rate** = `cache_read / (cache_read + input)`.
- **Dollars already saved** = what the cache reads would have cost as fresh input, minus what
  they cost at read rates.
- **Dollars still recoverable** = an estimate of fresh input that *looks* cacheable (large,
  repeated prefixes) but isn't being cached yet.

Use the recoverable number to prioritize: the systems with high fresh‑input volume and low hit
rate are where caching work pays the most.

## Where caching wins, in priority order

1. **Large stable system prompts / tool sets on repeated jobs.** Put a `cache_control`
   breakpoint on the last system block; it caches tools + system together. Biggest, easiest win
   for agentic loops and scheduled jobs.
2. **Multi‑turn agent loops.** Breakpoint on the last block of the most recent turn; each
   request reuses the whole prior prefix. Hits accrue as the conversation grows.
3. **Shared‑prefix / varying‑suffix fan‑out** (same preamble, different question). Breakpoint at
   the **end of the shared portion**, not the whole prompt — otherwise every request writes a
   distinct entry and nothing is read.
4. **Pre‑warming** before a burst of scheduled work: a `max_tokens: 0` request writes the cache
   so the first real job hits warm.

## Silent cache killers (audit for these)

| Pattern | Why it breaks caching |
|---|---|
| `datetime.now()` / timestamps in the system prompt | Prefix changes every request |
| UUIDs / request IDs early in content | Every request is unique |
| `json.dumps()` without `sort_keys=True`, iterating a `set` | Non‑deterministic serialization |
| Per‑user/session ID interpolated into the system prompt | No cross‑request sharing |
| Tools added/removed/reordered mid‑session | Tools render at position 0 → full invalidation |
| Switching models mid‑conversation | Caches are model‑scoped |

## Verify hits are real

Check `usage.cache_read_input_tokens`. If it's zero across repeated identical‑prefix requests, a
silent invalidator is at work — diff the rendered prompt bytes between two requests.

## Minimum cacheable prefix (else it silently won't cache)

| Model | Minimum |
|---|---:|
| Opus 4.8 / 4.7 / 4.6, Haiku 4.5 | 4096 tokens |
| Fable 5, Sonnet 4.6 | 2048 tokens |

## Economics reminder

5‑minute cache write ≈ 1.25× input; 1‑hour ≈ 2×. Break‑even is ~2 reads (5m) or ~3 reads (1h).
Don't cache prefixes that differ every request — you'd pay the write premium for zero reads.
