#!/usr/bin/env python3
"""
uplift-router.reference.py — minimal reference for a local-first model router with a spend cap.

Generic, dependency-free reference (stdlib only). It is an OpenAI-compatible proxy that:
  1) tries a LOCAL model first (free),
  2) escalates to a CHEAP CLOUD model for harder tasks,
  3) uplifts to CLAUDE only when the task pattern warrants it,
  4) enforces a DAILY SPEND CAP that hard-downgrades to local when exceeded.

Why this matters after June 15 2026: Claude calls here go through a THIRD-PARTY API key
(e.g. OpenRouter), so they are already pay-as-you-go and never touch your subscription's
Agent SDK credit. This keeps heavy unattended work off the metered pool.

Adapt: set your provider base URLs/keys via env, tune TIERS and the routing patterns, point any
OpenAI-compatible tool at http://localhost:8100/v1/chat/completions.

THIS IS A TEMPLATE — not wired to real keys. Do not commit real keys or personal paths.
"""
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

LOCAL_BASE = os.environ.get("LOCAL_LLM_BASE", "http://localhost:11434")  # e.g. Ollama
CLOUD_BASE = os.environ.get("CLOUD_LLM_BASE", "https://openrouter.ai/api/v1")
CLOUD_KEY = os.environ.get("CLOUD_LLM_API_KEY", "")
DAILY_BUDGET = float(os.environ.get("ROUTER_DAILY_BUDGET", "15.00"))
PORT = int(os.environ.get("ROUTER_PORT", "8100"))
BUDGET_LOG = Path(os.environ.get("ROUTER_BUDGET_LOG", str(Path.home() / ".router-spend.json")))

# tier -> (base_url, model, $in/1M, $out/1M)
TIERS = {
    "local":      (LOCAL_BASE, "qwen2.5:14b",                0.00,  0.00),
    "local-code": (LOCAL_BASE, "deepseek-coder-v2:16b",      0.00,  0.00),
    "cheap":      (CLOUD_BASE, "deepseek/deepseek-v3.2",     0.28,  0.40),
    "uplift":     (CLOUD_BASE, "anthropic/claude-sonnet-4.6",3.00, 15.00),
    "overdrive":  (CLOUD_BASE, "anthropic/claude-opus-4.6",  5.00, 25.00),
}

OVERDRIVE_PAT = re.compile(r"(?i)\b(customer.?facing|publish|external|contract|legal|critical|irreversible)\b")
UPLIFT_PAT    = re.compile(r"(?i)\b(security|audit|architect|refactor|code review|root cause|proposal|analysis)\b")
CODE_PAT      = re.compile(r"(?i)\b(implement|function|debug|refactor|endpoint|schema|migration|python|typescript|sql)\b")


def classify(messages):
    text = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
    if not isinstance(text, str):
        text = json.dumps(text)
    for tag, tier in (("[overdrive]", "overdrive"), ("[uplift]", "uplift"),
                      ("[cheap]", "cheap"), ("[local]", "local")):
        if tag in text.lower():
            return tier
    if OVERDRIVE_PAT.search(text):
        return "overdrive"
    if UPLIFT_PAT.search(text):
        return "uplift"
    if CODE_PAT.search(text):
        return "local-code"
    if len(text) > 2000:
        return "uplift"
    return "local"


def load_budget():
    if BUDGET_LOG.exists():
        try:
            d = json.loads(BUDGET_LOG.read_text())
            if d.get("date") == str(date.today()):
                return d
        except (json.JSONDecodeError, KeyError):
            pass
    return {"date": str(date.today()), "spent": 0.0}


def save_budget(b):
    BUDGET_LOG.write_text(json.dumps(b))


def forward(base, model, body):
    body = dict(body, model=model)
    headers = {"Content-Type": "application/json"}
    if base == CLOUD_BASE:
        if not CLOUD_KEY:
            raise RuntimeError("CLOUD_LLM_API_KEY not set")
        headers["Authorization"] = f"Bearer {CLOUD_KEY}"
    url = f"{base}/chat/completions" if base == CLOUD_BASE else f"{base}/v1/chat/completions"
    req = Request(url, data=json.dumps(body).encode(), headers=headers)
    with urlopen(req, timeout=300) as r:
        return json.loads(r.read())


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n)) if n else {}
        tier = classify(body.get("messages", []))
        base, model, pin, pout = TIERS[tier]
        budget = load_budget()
        if pin > 0 and budget["spent"] >= DAILY_BUDGET:
            tier, (base, model, pin, pout) = "local", TIERS["local"]
        try:
            if base == LOCAL_BASE:
                try:
                    result = forward(base, model, body)
                except (URLError, HTTPError):
                    base, model, pin, pout = TIERS["cheap"]
                    tier = "cheap"
                    result = forward(base, model, body)
            else:
                result = forward(base, model, body)
        except Exception as e:
            self.send_error(502, str(e)); return
        u = result.get("usage", {})
        cost = (u.get("prompt_tokens", 0) * pin + u.get("completion_tokens", 0) * pout) / 1_000_000
        if cost > 0:
            budget["spent"] = round(budget["spent"] + cost, 6); save_budget(budget)
        result["_routing"] = {"tier": tier, "model": model, "est_cost": cost, "spent_today": budget["spent"]}
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(result).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"router on :{PORT}  budget ${DAILY_BUDGET}/day  cloud={'set' if CLOUD_KEY else 'UNSET'}", file=sys.stderr)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
