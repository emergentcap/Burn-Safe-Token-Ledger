# Anthropic Billing Change — June 15, 2026

> Verify against the primary sources below before quoting figures to a user. Policy and prices
> drift; this file is the cached summary, not the authority.

## What changed

On **June 15, 2026**, Anthropic split subscription usage into two pools:

- **Interactive usage** stays on your normal subscription limits, unchanged. This includes:
  - Claude on web, desktop, and mobile
  - The Claude Code session you sit in front of and drive by hand
  - Claude Cowork
- **Programmatic usage** moves to a **separate monthly Agent SDK credit**, billed at **full API
  rates**. This includes:
  - The Claude **Agent SDK** (Python/TypeScript and third‑party tools built on it)
  - `claude -p` (headless / non‑interactive Claude Code)
  - **Claude Code GitHub Actions**

It is a **routing/billing change, not an increase to interactive limits.** Same work can cost
nothing or cost real money depending on how it's invoked.

## The deciding signal: authentication, not task

- A wrapper that signs in with your **Claude subscription over OAuth** and runs the real Claude
  Code agent loop → billed as **interactive**.
- A wrapper holding an **`ANTHROPIC_API_KEY`** or calling the **Agent SDK** → **programmatic**,
  drawn from the credit.
- A tool using a **third‑party API key** (e.g. OpenRouter) → already pay‑as‑you‑go, **outside**
  this change entirely.

## Credit amounts (per user, not pooled)

| Plan | Monthly Agent SDK credit |
|---|---|
| Pro | **$20** |
| Max 5× | **$100** |
| Max 20× | **$200** |
| Team / Enterprise | per‑seat (Premium seats credited; **Standard Enterprise seats are excluded**) |

- Credits are **per individual account** — they cannot be shared or pooled across teammates.
- Credits **do not roll over**; they refresh with the billing cycle.

## When the credit runs out

- **Default: hard stop.** Programmatic requests fail until the cycle resets. No warning, no
  fallback. Scheduled/overnight jobs simply die.
- **Opt in to "extra usage"** to keep going past the credit at full API rates → variable bill.
- Decide which failure mode you want **before** the cycle, not when a job dies at 2am.

## How the credit is metered

At standard **API token rates** for whichever model the programmatic workload uses. See
`cost-model.md` for current per‑token prices and the dollars‑per‑credit math.

## Production guidance

For shared or production automation, Anthropic recommends a **direct API key** with
pay‑as‑you‑go billing and **no per‑user ceiling**. The Agent SDK credit is sized for
individual experimentation/automation, not hosting production.

## What is NOT affected

- Interactive Claude Code, Cowork, and the consumer apps — limits unchanged.
- Anything already on a third‑party API key or external router.
- Prompt caching mechanics (still ~0.1× reads) — now a direct lever on the metered pool.

## Primary sources (re‑verify before quoting)

- Use the Claude Agent SDK with your Claude plan — Claude Help Center
  `https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan`
- Manage usage credits for paid Claude plans — Claude Help Center
  `https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans`
- Use Claude Code with your Pro or Max plan — Claude Help Center
  `https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan`
- API pricing — `https://platform.claude.com/docs/en/about-claude/pricing`

## Common misreadings to correct for users

- "It's a 25× price hike." → No. Interactive limits are **unchanged**; only headless/SDK work is
  metered, and that was previously subsidized by the flat subscription.
- "My credits roll over." → They do **not**.
- "Credits are shared with my team." → They are **per user**.
- "My OpenRouter / API‑key tools are affected." → They are **not** — already pay‑as‑you‑go.
