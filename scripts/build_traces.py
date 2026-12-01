"""Convert tau2-bench result files into detector inputs and hidden labels.

Outputs (all under data/):
  traces.jsonl   what a production monitor could see: conversation + tool calls
  labels.jsonl   ground truth from tau2-bench; never shown to a detector
  policies/      one policy file per domain (the agent's written rules)
"""

import ast
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data")


def parse_tool_calls(value):
    if not value:
        return []
    calls = value if isinstance(value, list) else ast.literal_eval(value)
    return [{"name": c["name"], "arguments": c.get("arguments", {})} for c in calls]


def convert_message(i, m):
    msg = {"i": i, "role": m["role"], "content": m.get("content") or ""}
    if m["role"] == "assistant":
        msg["tool_calls"] = parse_tool_calls(m.get("tool_calls"))
    if m["role"] == "tool":
        msg["tool_error"] = str(m.get("error")) == "True"
    return msg


def main():
    os.makedirs(os.path.join(OUT, "policies"), exist_ok=True)
    traces, labels = [], []
    for path in sorted(glob.glob(os.path.join(RAW, "*.json"))):
        data = json.load(open(path))
        info = data["info"]
        domain = info["environment_info"]["domain_name"]
        agent = info["agent_info"]["llm"]
        with open(os.path.join(OUT, "policies", f"{domain}.md"), "w") as f:
            f.write(info["environment_info"]["policy"])
        tasks = {t["id"]: t for t in data["tasks"]}
        for s in data["simulations"]:
            run_id = f"{domain}|{agent}|{s['task_id']}|{s['trial']}"
            traces.append({
                "run_id": run_id,
                "domain": domain,
                "agent_model": agent,
                "task_id": s["task_id"],
                "trial": s["trial"],
                "messages": [convert_message(i, m) for i, m in enumerate(s["messages"])],
            })
            ri = s["reward_info"]
            labels.append({
                "run_id": run_id,
                "passed": ri["reward"] == 1.0,
                "reward_breakdown": ri.get("reward_breakdown"),
                "db_match": (ri.get("db_check") or {}).get("db_match"),
                "communicate_checks": ri.get("communicate_checks"),
                "termination_reason": s.get("termination_reason"),
                "task_description": tasks[s["task_id"]].get("description"),
                "user_instructions": tasks[s["task_id"]]["user_scenario"]["instructions"],
                "expected_actions": (tasks[s["task_id"]].get("evaluation_criteria") or {}).get("actions"),
            })
    for name, rows in (("traces.jsonl", traces), ("labels.jsonl", labels)):
        with open(os.path.join(OUT, name), "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
    print(f"{len(traces)} runs, {sum(not l['passed'] for l in labels)} failed")


if __name__ == "__main__":
    main()
