"""Run a silent-failure detector over traces through an Anthropic-compatible API.

The detector sees only what a production monitor sees: the conversation, tool
calls and tool results, plus the domain policy in the with_policy condition.
It never sees labels.jsonl.

Usage:
  LLM_API_KEY=... python3 scripts/detect.py --model claude-sonnet-5 --condition with_policy --split design --limit 20
Results: results/claude/raw/<model>/<condition>/<run>.json (cache, resumable)
         results/claude/detections.jsonl (rebuilt from the cache on every run)
"""

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPT_FILE = os.path.join(ROOT, "prompts", "detector.md")
TYPES = ["skipped_work", "out_of_scope_work", "instruction_violation", "integration_failure",
         "retry_loop", "hallucination", "communication_failure", "none"]
SCHEMA = {
    "type": "object",
    "properties": {
        "flagged": {"type": "boolean"},
        "failure_type": {"type": "string", "enum": TYPES},
        "message_index": {"type": "integer"},
        "evidence_quote": {"type": "string"},
        "reason": {"type": "string"},
    },
    "required": ["flagged", "failure_type", "message_index", "evidence_quote", "reason"],
}
TOOL_RESULT_CHARS = 2500


def render(trace, tool_chars=TOOL_RESULT_CHARS):
    out = []
    for m in trace["messages"]:
        if m["role"] == "tool":
            err = " ERROR" if m.get("tool_error") else ""
            out.append(f"[{m['i']}] TOOL RESULT{err}: {m['content'][:tool_chars] if tool_chars else m['content']}")
            continue
        speaker = "AGENT" if m["role"] == "assistant" else "CUSTOMER"
        if m["content"]:
            out.append(f"[{m['i']}] {speaker}: {m['content']}")
        for c in m.get("tool_calls") or []:
            out.append(f"[{m['i']}] AGENT CALLS {c['name']}({json.dumps(c['arguments'])})")
    return "\n".join(out)


def build_input(trace, condition, tool_chars=TOOL_RESULT_CHARS):
    parts = []
    if condition == "with_policy":
        policy = open(os.path.join(ROOT, "data", "policies", f"{trace['domain']}.md")).read()
        parts.append(f"<agent_policy>\n{policy}\n</agent_policy>")
    parts.append(f"<conversation>\n{render(trace, tool_chars)}\n</conversation>")
    return "\n\n".join(parts)


def call(model, system_prompt, user_input, schema=SCHEMA):
    """One detector call to an Anthropic-compatible /v1/messages endpoint.

    LLM_BASE_URL (default https://api.anthropic.com) and LLM_API_KEY come from the
    environment. A forced tool call returns the verdict in the SCHEMA shape.
    """
    base = os.environ.get("LLM_BASE_URL", "https://api.anthropic.com").rstrip("/")
    if base.endswith("/v1"):
        base = base[:-3]
    key = os.environ["LLM_API_KEY"]
    body = json.dumps({
        "model": model, "max_tokens": 1024, "system": system_prompt,
        "tools": [{"name": "report", "description": "Report the verdict for this run.", "input_schema": schema}],
        "tool_choice": {"type": "tool", "name": "report"},
        "messages": [{"role": "user", "content": user_input}],
    }).encode()
    headers = {"x-api-key": key, "anthropic-version": "2023-06-01",
               "content-type": "application/json", "user-agent": "tau2-silent-failures/1.0"}
    data = {}
    for attempt in range(6):
        try:
            req = urllib.request.Request(f"{base}/v1/messages", data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=300) as resp:
                data = json.loads(resp.read())
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504, 529) or attempt == 5:
                raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 5:
                raise RuntimeError(str(e))
        time.sleep(2 ** attempt * 5)
    verdict = next(c["input"] for c in data["content"] if c.get("type") == "tool_use")
    return verdict, data.get("model", model), data.get("usage", {}), None


def cache_path(model, condition, run_id):
    safe = run_id.replace("|", "__")
    return os.path.join(ROOT, "results", "claude", "raw", model, condition, f"{safe}.json")


def run_one(args, system_prompt, trace):
    path = cache_path(args.model, args.condition, trace["run_id"])
    if os.path.exists(path):
        return "cached"
    verdict, model_id, usage, cost = call(args.model, system_prompt, build_input(trace, args.condition))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({"run_id": trace["run_id"], "condition": args.condition, **verdict, "model": model_id,
                   "input_tokens": usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0)
                   + usage.get("cache_creation_input_tokens", 0),
                   "output_tokens": usage.get("output_tokens", 0), "list_cost_usd": cost}, f)
    return "done"


def rebuild_detections():
    base = os.path.join(ROOT, "results", "claude", "raw")
    rows = []
    for dirpath, _, files in os.walk(base):
        if os.path.relpath(dirpath, base).split(os.sep)[0] == "teach":
            continue
        rows += [json.load(open(os.path.join(dirpath, f))) for f in sorted(files) if f.endswith(".json")]
    with open(os.path.join(ROOT, "results", "claude", "detections.jsonl"), "w") as f:
        for r in sorted(rows, key=lambda r: (r["model"], r["condition"], r["run_id"])):
            f.write(json.dumps(r) + "\n")
    return len(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="claude-sonnet-5")
    p.add_argument("--condition", choices=["no_policy", "with_policy"], required=True)
    p.add_argument("--split", choices=["design", "heldout"], required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    system_prompt = open(PROMPT_FILE).read()
    split = json.load(open(os.path.join(ROOT, "data", "split.json")))
    traces = [json.loads(l) for l in open(os.path.join(ROOT, "data", "traces.jsonl"))]
    traces = [t for t in traces if split[t["run_id"]] == args.split]
    if args.limit:
        traces = sorted(traces, key=lambda t: hashlib.sha256(t["run_id"].encode()).hexdigest())[: args.limit]
    status = {"done": 0, "cached": 0, "error": 0}
    with cf.ThreadPoolExecutor(args.workers) as pool:
        futures = {pool.submit(run_one, args, system_prompt, t): t["run_id"] for t in traces}
        for fut in cf.as_completed(futures):
            try:
                status[fut.result()] += 1
            except Exception as e:  # keep going; the run stays uncached and retries next time
                status["error"] += 1
                print(f"ERROR {futures[fut]}: {str(e)[:200]}")
    print(status, "total cached rows:", rebuild_detections())


if __name__ == "__main__":
    main()
