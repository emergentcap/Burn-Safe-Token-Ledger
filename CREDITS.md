# Credits

## Token-burn dashboard concept — Nate B. Jones (June 2026)

The core idea of a **token-burn dashboard** — making Claude/agent token consumption visible,
attributed, and trackable rather than an opaque monthly number — is **Nate B. Jones'** (June
2026). This project is built on that idea and credits it throughout.

## This project's adaptation — caching-impact breakout

The contribution layered on top of Nate's concept is **counting and breaking out the impact of
caching** in real workflows and usage:

- isolating how much money prompt caching has **already saved**, and
- estimating how much is **still recoverable** if stable prefixes were cached,
- attributed **per system and per class** (interactive vs programmatic),

so the dashboard doesn't just total burn — it shows where caching pays and where the next win is.
After Anthropic's June 15, 2026 change, that caching figure is a direct discount on the metered
Agent SDK credit, which is why it's the centerpiece here.

## Billing change

Policy summarized from Anthropic's official Help Center and pricing documentation (June 2026).
Always verify current figures against Anthropic's official sources before making decisions —
links are in `skills/burn-safe-token-ledger/references/billing-policy-2026-06-15.md`.

## Disclaimer

Not affiliated with or endorsed by Anthropic. "Claude" is a trademark of Anthropic. This is an
independent, community tool.
