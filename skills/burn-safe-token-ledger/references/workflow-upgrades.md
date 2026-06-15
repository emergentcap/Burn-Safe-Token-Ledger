# Workflow Upgrades — durable patterns that lower burn

These are structural changes that reduce token spend regardless of the billing model. Each has a
description and a trade‑off; offer to implement the ones that fit.

## Second‑brain / compiled context packets

**What:** Instead of re‑retrieving raw sources every run, maintain compiled "packets" per work
object (repo, customer, policy, project) — a small, stable, pre‑digested context bundle.
**Why it helps:** Stable packets become a cacheable prefix (0.1× reads) and cut
"retrieval calls before first useful action," the biggest source of wasted context.
**Trade‑off:** Packets must be refreshed when the underlying source changes; stale packets
mislead. Pair with a freshness timestamp and an authority label.

## Open‑brain / shared knowledge layer

**What:** Promote frequently re‑read, non‑sensitive context into a shared, versioned knowledge
layer that many agents read from the same stable prefix.
**Why it helps:** Maximizes cross‑run, cross‑agent cache reuse; eliminates per‑agent
rediscovery.
**Trade‑off:** Governance — what's allowed in the shared layer, who can write, freshness.

## Local caching layer

**What:** Cache deterministic intermediate results (retrieval, parses, tool outputs) on disk so
repeated jobs skip recomputation and re‑send less context.
**Why it helps:** Fewer tokens assembled per task; complements prompt caching.
**Trade‑off:** Cache invalidation; keep TTLs short for volatile data.

## Context‑burn metrics (measure before you optimize)

Track, per task: retrieval calls before first useful action, duplicate source opens, raw context
tokens per successful task, stable‑prefix size, cache hit rate, same‑source rereads across runs.
Optimize the worst offenders, not everything. Targets are set from *your* baseline, not universal
rules.

## Effort right‑sizing

**What:** Run programmatic jobs at the lowest `effort` that passes eval; reserve high effort for
hard tasks. Lower effort → fewer, more consolidated tool calls and less preamble.
**Trade‑off:** Too low on a hard task under‑thinks; sweep effort on an eval set.

## Compaction & context editing on long agents

**What:** Let long‑running agents compact or prune stale tool results instead of carrying the
full transcript forward.
**Why it helps:** Caps the growing input cost of long sessions.
**Trade‑off:** Compaction summaries lose detail; preserve the compaction blocks correctly.

## A small eval set is the enabler

Every "use a cheaper model / lower effort / local tier" move is safe only with a 5–10 case eval
built from your own recent tasks. Build it once; it pays for every routing decision after.
