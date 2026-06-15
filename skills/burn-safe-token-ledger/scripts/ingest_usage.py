#!/usr/bin/env python3
"""
ingest_usage.py — read configured usage sources, classify each turn, emit normalized records.

Normalized record (one per API turn):
  {"ts","session","system","class","model","input","output","cache_creation","cache_read","tools"}

Config (personal-config.json), see examples/personal-config.example.json:
  {
    "plan": "max20x",
    "default_model": "claude-sonnet-4-6",
    "extra_usage_enabled": false,
    "sources": [
      {"name":"interactive-claude-code","glob":"~/.claude/projects/**/*.jsonl",
       "format":"claude_code_transcript","class":"interactive","system":"Claude Code (interactive)"},
      {"name":"headless-cron","glob":"~/agent-logs/**/*.jsonl",
       "format":"normalized","class":"programmatic","system":"cron jobs"}
    ]
  }

Formats:
  claude_code_transcript : Claude Code session JSONL (assistant turns carry message.usage)
  normalized             : already in the normalized schema above
  jsonl_usage            : generic JSONL with a "field_map" on the source

If a source cannot be proven interactive, set class to "programmatic" (fail safe toward the
metered pool). Stdlib only.
"""
import argparse
import glob
import json
import os
import sys


def _expand(path: str) -> str:
    return os.path.expanduser(os.path.expandvars(path))


def _iter_jsonl(path: str):
    try:
        with open(path, errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
    except (IOError, OSError):
        return


def _from_claude_code_transcript(path, src):
    """Parse Claude Code session transcript: assistant entries with message.usage."""
    for entry in _iter_jsonl(path):
        if entry.get("type") != "assistant":
            continue
        msg = entry.get("message", {})
        usage = msg.get("usage")
        if not usage:
            continue
        tools = [b.get("name") for b in msg.get("content", [])
                 if isinstance(b, dict) and b.get("type") == "tool_use"]
        yield {
            "ts": entry.get("timestamp", ""),
            "session": entry.get("sessionId", "") or os.path.basename(path),
            "system": src["system"],
            "class": src["class"],
            "model": msg.get("model", src.get("default_model", "")),
            "input": usage.get("input_tokens", 0),
            "output": usage.get("output_tokens", 0),
            "cache_creation": usage.get("cache_creation_input_tokens", 0),
            "cache_read": usage.get("cache_read_input_tokens", 0),
            "tools": tools,
        }


def _from_normalized(path, src):
    for r in _iter_jsonl(path):
        # Trust the record but let the source override class/system if present.
        yield {
            "ts": r.get("ts", ""),
            "session": r.get("session", os.path.basename(path)),
            "system": r.get("system", src["system"]),
            "class": r.get("class", src["class"]),
            "model": r.get("model", src.get("default_model", "")),
            "input": int(r.get("input", 0)),
            "output": int(r.get("output", 0)),
            "cache_creation": int(r.get("cache_creation", r.get("cc", 0))),
            "cache_read": int(r.get("cache_read", r.get("cr", 0))),
            "tools": r.get("tools", []),
        }


def _from_jsonl_usage(path, src):
    """Generic JSONL with a field_map: {"input":"prompt_tokens","output":"completion_tokens",...}"""
    fm = src.get("field_map", {})
    for r in _iter_jsonl(path):
        def g(key, default=0):
            return r.get(fm.get(key, key), default)
        yield {
            "ts": g("ts", ""),
            "session": g("session", os.path.basename(path)),
            "system": src["system"],
            "class": src["class"],
            "model": g("model", src.get("default_model", "")),
            "input": int(g("input", 0)),
            "output": int(g("output", 0)),
            "cache_creation": int(g("cache_creation", 0)),
            "cache_read": int(g("cache_read", 0)),
            "tools": g("tools", []),
        }


PARSERS = {
    "claude_code_transcript": _from_claude_code_transcript,
    "normalized": _from_normalized,
    "jsonl_usage": _from_jsonl_usage,
}


def main():
    ap = argparse.ArgumentParser(description="Ingest and normalize Claude usage sources.")
    ap.add_argument("--config", required=True, help="personal-config.json")
    ap.add_argument("--out", default="-", help="output JSONL path, or - for stdout")
    args = ap.parse_args()

    with open(_expand(args.config)) as f:
        cfg = json.load(f)

    default_model = cfg.get("default_model", "")
    out = sys.stdout if args.out == "-" else open(_expand(args.out), "w")
    n = 0
    for src in cfg.get("sources", []):
        src.setdefault("default_model", default_model)
        parser = PARSERS.get(src.get("format", "normalized"))
        if not parser:
            print(f"warn: unknown format {src.get('format')!r} for source {src.get('name')}", file=sys.stderr)
            continue
        for path in glob.glob(_expand(src["glob"]), recursive=True):
            for rec in parser(path, src):
                out.write(json.dumps(rec) + "\n")
                n += 1
    if out is not sys.stdout:
        out.close()
    print(f"ingested {n} turns from {len(cfg.get('sources', []))} sources", file=sys.stderr)


if __name__ == "__main__":
    main()
