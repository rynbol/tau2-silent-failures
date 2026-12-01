"""Fixed design/held-out split, by task, shared by every detector.

All runs of one task (both models, all 4 trials) land on the same side, so a
prompt tuned on the design side never sees a held-out task. About 30% of the
tasks in each domain go to design. Deterministic: sha256 of "domain|task_id".
"""

import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def side(domain, task_id):
    h = int(hashlib.sha256(f"{domain}|{task_id}".encode()).hexdigest(), 16)
    return "design" if h % 10 < 3 else "heldout"


def main():
    split = {}
    for line in open(os.path.join(ROOT, "data", "traces.jsonl")):
        t = json.loads(line)
        split[t["run_id"]] = side(t["domain"], t["task_id"])
    with open(os.path.join(ROOT, "data", "split.json"), "w") as f:
        json.dump(split, f, indent=0, sort_keys=True)
    labels = {json.loads(l)["run_id"]: json.loads(l)["passed"] for l in open(os.path.join(ROOT, "data", "labels.jsonl"))}
    for s in ("design", "heldout"):
        ids = [r for r, v in split.items() if v == s]
        print(f"{s}: {len(ids)} runs, {sum(not labels[r] for r in ids)} failed")


if __name__ == "__main__":
    main()
