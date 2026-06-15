# Stop Guessing What June 15 Did to Your Claude Bill — Measure It

### A free, open-source skill that tells you exactly how much of your spend just became metered, where it's coming from, and how much caching can claw back

On June 15, 2026, Anthropic did something subtle and easy to misread. It wasn't a price hike.
It was a **routing change** — and whether it costs you nothing or costs you real money depends
entirely on *how* you call Claude, not *what* you ask it to do.

If you've seen the panicked threads calling it a "25× price increase," ignore the number. The
truth is more useful, and more actionable.

## What actually changed

Your Claude subscription now has two meters:

- **Interactive usage** — you, at the keyboard, driving a Claude Code session; Cowork; the web,
  desktop, and mobile apps — stays on your normal subscription limits. **Unchanged.**
- **Programmatic usage** — the Agent SDK, `claude -p`, Claude Code GitHub Actions, and
  third‑party tools built on the SDK — now draws from a **separate monthly Agent SDK credit**
  (Pro **$20**, Max 5× **$100**, Max 20× **$200**), billed at **full API rates**, with a **hard
  stop** when the credit runs out unless you opt into extra usage.

The credits are **per user**, they **don't roll over**, and the deciding signal is
**authentication, not task**:

- Signs in with your Claude subscription over OAuth, runs the real agent loop interactively →
  **interactive**, no change.
- Holds an `ANTHROPIC_API_KEY` or calls the Agent SDK / `claude -p` / Actions → **metered
  credit**.
- Uses a third‑party API key (say, an OpenRouter router) → already pay‑as‑you‑go, **untouched**.

The people who'll lose money on June 15 aren't the ones who got a price hike. They're the ones
who never noticed which door their automation walks through. A `claude -p` helper you fire while
sitting at your desk, a review bot that runs on every push, a 2am cron job — all of that used to
be quietly subsidized by the flat subscription. Now it's metered, and when the credit's gone,
it just… stops.

## The problem: you can't fix what you can't see

Here's the thing nobody's billing dashboard shows you: **how much of your burn is interactive vs.
programmatic, and which of your systems generate the programmatic part.** Without that split, the
June 15 change is an anxiety, not a number.

This is where I owe a credit. The idea of a **token-burn dashboard** — making agent token
consumption visible and attributed instead of an opaque monthly total — is **Nate B. Jones'**
(June 2026). It reframes the question from "why is my bill high" to "*which workflow* is burning
*which tokens*."

My adaptation was to add the dimension that turns out to matter most after June 15: **caching.**
Not just totaling burn, but **counting and breaking out how much money prompt caching is already
saving you — and how much is still recoverable** — per system, per class. Because on the metered
pool, a cache read costs about **one-tenth** of a fresh input token. Caching isn't a latency
trick anymore. It's a direct discount on real money.

## The tool: Burn-Safe Token Ledger

So I built it into a Claude Code skill anyone can run: **[Burn-Safe Token
Ledger](https://github.com/emergentcap/burn-safe-token-ledger)** (MIT, open source). Point it at
your own usage — your Claude Code session transcripts, plus any headless/agent logs — and it
gives you four things:

1. **The split.** Interactive vs. programmatic spend, attributed by system. You see *exactly*
   how much of your burn just became metered, and which automation is responsible.
2. **The projection.** It takes the programmatic slice, prices it at API rates for the model you
   actually used, projects it to a full month, and compares it to your plan's credit — as a
   **range** anchored to your real cache hit rate, not a single made-up number.
3. **The caching breakout.** Dollars caching already saved you, and **dollars still recoverable**
   if your stable prefixes were cached — ranked so you know which system to fix first.
4. **The fixes.** Concrete moves with descriptions: keep daily driving interactive (it's free),
   route heavy unattended work through a local-first router with a spend cap, gate your GitHub
   Actions, put production-critical jobs on a dedicated API key, and cache the prefixes that pay.
   Then it offers to implement them against your actual setup.

It runs on bundled sample data in one command, so you can see the shape of the output before
wiring up your own config. Your real paths and usage stay local and gitignored — nothing personal
gets published.

## What you'll probably find

For most individuals, the honest answer is: **your bill barely moves** — *if* you do three
things. Keep hands-on work in the interactive session. Push heavy unattended jobs onto a router
or an API key instead of `claude -p` on the subscription. And cache the stable prefixes your
agents reuse. The tool's job is to prove which of those you actually need, and how much each is
worth, from *your* numbers.

The worst outcome isn't a big bill. It's a silent one — a job that dies at 2am because the credit
ran out and nobody decided, in advance, whether to hard-stop or pay the overage. Measure first.
Decide deliberately. That's the whole point.

---

*Burn-Safe Token Ledger is open source (MIT) at
[github.com/emergentcap/burn-safe-token-ledger](https://github.com/emergentcap/burn-safe-token-ledger).
Token-burn dashboard concept credited to Nate B. Jones (June 2026). Not affiliated with Anthropic;
verify current pricing and policy against Anthropic's official documentation before making billing
decisions.*
