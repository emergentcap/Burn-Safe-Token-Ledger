#!/usr/bin/env python3
"""
prices.py — single source of truth for Claude API token prices (USD per 1M tokens).

Keep this in sync with references/cost-model.md. When Anthropic changes prices,
edit ONLY this file and cost-model.md, then run the evals/.

Cache read  ~= 0.1x input.  Cache write (5m) ~= 1.25x input.
"""

# USD per 1,000,000 tokens
PRICES = {
    "fable-5":   {"input": 10.00, "output": 50.00, "cache_write": 12.50, "cache_read": 1.00},
    "opus":      {"input":  5.00, "output": 25.00, "cache_write":  6.25, "cache_read": 0.50},
    "sonnet":    {"input":  3.00, "output": 15.00, "cache_write":  3.75, "cache_read": 0.30},
    "haiku":     {"input":  1.00, "output":  5.00, "cache_write":  1.25, "cache_read": 0.10},
}

# Default when a model string can't be resolved. Sonnet is the safe middle estimate
# and matches the most common Claude Code default.
DEFAULT_FAMILY = "sonnet"


def resolve_family(model: str | None) -> str:
    """Map any model string (incl. OpenRouter-style 'anthropic/claude-sonnet-4.6') to a price key."""
    if not model:
        return DEFAULT_FAMILY
    m = model.lower()
    if "fable" in m or "mythos" in m:
        return "fable-5"
    if "opus" in m:
        return "opus"
    if "haiku" in m:
        return "haiku"
    if "sonnet" in m:
        return "sonnet"
    return DEFAULT_FAMILY


def turn_cost(model: str | None, inp: int, out: int, cache_creation: int, cache_read: int) -> float:
    """Cost in USD of a single API turn."""
    p = PRICES[resolve_family(model)]
    return (
        inp            * p["input"]       / 1_000_000
        + out          * p["output"]      / 1_000_000
        + cache_creation * p["cache_write"] / 1_000_000
        + cache_read   * p["cache_read"]  / 1_000_000
    )


def cost_if_uncached(model: str | None, inp: int, out: int, cache_creation: int, cache_read: int) -> float:
    """What this turn would have cost if cache reads were billed as fresh input (the no-cache world)."""
    p = PRICES[resolve_family(model)]
    return (
        (inp + cache_read) * p["input"] / 1_000_000
        + out              * p["output"] / 1_000_000
        + cache_creation   * p["input"]  / 1_000_000   # writes would just be normal input too
    )
