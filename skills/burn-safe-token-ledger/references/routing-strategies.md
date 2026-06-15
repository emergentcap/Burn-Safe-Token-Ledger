# Routing Strategies — keep heavy work off the metered credit

The credit is small ($20–$200/mo). The cheapest token is the one you never send to a frontier
model on the metered pool. A **smart router** decides, per request, the lowest tier that can do
the job — and enforces a spend cap.

Each option below includes what it is, when it fits, and the trade‑off. Offer the user the ones
that match their setup; offer to implement the chosen ones.

## 1. Local‑first uplift router (recommended for heavy automation)

**What:** An OpenAI‑compatible proxy that tries a **local model first** (Ollama), escalates to a
**cheap cloud model** (e.g. DeepSeek) for harder tasks, and only **uplifts to Claude** for work
that genuinely needs it — with a **daily spend cap** that downgrades to local when hit.
**When:** You run frequent unattended jobs (heartbeats, batch summaries, agent swarms).
**Trade‑off:** Local quality is lower; needs a classifier and a machine that can host models.
**Why it dodges June 15:** Claude calls go through a **third‑party API key**, so they're already
pay‑as‑you‑go and never touch the subscription credit. A reference implementation ships in
`examples/uplift-router.reference.py`.

Routing signals that work well:
- Explicit overrides in the prompt (`[local]`, `[cheap]`, `[uplift]`, `[overdrive]`).
- Pattern match on task type (security/architecture/customer‑facing → Claude; boilerplate → local).
- Length / complexity thresholds.
- A persisted **daily budget**; when exceeded, hard‑downgrade to the free local tier.

## 2. Dedicated API key for production‑critical jobs

**What:** Move the one or two workloads that *must not stop* onto a direct Anthropic API key.
**When:** A job is load‑bearing and a 2am hard‑stop is unacceptable.
**Trade‑off:** Variable bill, but **no per‑user ceiling** and full cost attribution.
**Why:** The credit is sized for experimentation; production should be on pay‑as‑you‑go anyway.

## 3. Keep daily driving interactive

**What:** Do hands‑on coding inside the interactive Claude Code session, not `claude -p`.
**When:** Always, when you're at the keyboard.
**Trade‑off:** None — it's free under unchanged subscription limits. Stop wrapping Claude in
shell one‑offs you run while sitting there; those now bill against the credit.

## 4. Gate GitHub Actions

**What:** Make Claude Code Actions fire on **labels or manual dispatch**, not every push.
**When:** You have review/CI bots triggered by pushes.
**Trade‑off:** Slightly less automatic; large savings on the metered pool.

## 5. Right‑size the model per tier

**What:** Default programmatic jobs to the cheapest model that passes your eval
(Haiku < Sonnet < Opus < Fable). Reserve Opus/Fable for work that needs it.
**When:** Mixed‑difficulty automation.
**Trade‑off:** Requires a small eval set to avoid quietly degrading quality.

## 6. Batch API for non‑latency‑sensitive jobs

**What:** Submit non‑urgent programmatic work through the Batches API at **50% off**.
**When:** Nightly reports, bulk classification, embeddings backfills.
**Trade‑off:** Up to 24h turnaround; not for interactive needs.

## Decision shortcut

```
Is a human at the keyboard?            → interactive Claude Code (free).
Must this job never stop?              → dedicated API key.
Is it heavy + unattended + tolerant?   → local-first router (cap-limited) or Batch API.
Does it truly need a frontier model?   → uplift to Claude; otherwise local/cheap-cloud.
```
