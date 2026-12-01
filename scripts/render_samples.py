"""Write readable transcripts of a fixed random sample for human reading.

Picks 10 failed and 10 passed runs (seed 20261015), spread over the four
model/domain files, and writes one markdown file per run to reading/.
The verdict is printed at the END of each file so the reader judges first.
"""

import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    return [json.loads(l) for l in open(os.path.join(ROOT, "data", name))]


def render(trace, label):
    lines = [f"# {trace['run_id']}", ""]
    for m in trace["messages"]:
        if m["role"] == "tool":
            flag = " (ERROR)" if m.get("tool_error") else ""
            lines.append(f"**[{m['i']}] tool result{flag}:** `{m['content'][:1500]}`")
        else:
            lines.append(f"**[{m['i']}] {m['role']}:** {m['content']}")
            for c in m.get("tool_calls") or []:
                lines.append(f"  → calls `{c['name']}({json.dumps(c['arguments'])})`")
        lines.append("")
    lines += ["---", "", "Write your own verdict above this line before reading on.", "",
              f"**Benchmark verdict:** {'PASS' if label['passed'] else 'FAIL'}",
              f"**Breakdown:** {label['reward_breakdown']}",
              f"**Customer's hidden goal:** {json.dumps(label['user_instructions'])}"]
    return "\n".join(lines)


def main():
    traces = {t["run_id"]: t for t in load("traces.jsonl")}
    labels = load("labels.jsonl")
    rng = random.Random(20261015)
    groups = {}
    for l in labels:
        domain, agent = l["run_id"].split("|")[:2]
        groups.setdefault((domain, agent, l["passed"]), []).append(l)
    def pick(passed):
        pools = [rng.sample(groups[k], len(groups[k])) for k in sorted(groups) if k[2] == passed]
        return [pools[n % len(pools)][n // len(pools)] for n in range(10)]

    fails, passes = pick(False), pick(True)
    out = os.path.join(ROOT, "reading")
    os.makedirs(out, exist_ok=True)
    for n, l in enumerate(rng.sample(fails + passes, len(fails + passes)), 1):
        name = f"{n:02d}.md"
        with open(os.path.join(out, name), "w") as f:
            f.write(render(traces[l["run_id"]], l))
    print(f"wrote {len(fails)} failed + {len(passes)} passed runs to reading/ (shuffled)")


if __name__ == "__main__":
    main()
