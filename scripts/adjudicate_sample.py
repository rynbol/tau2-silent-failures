"""Pick a fixed random sample of PASS runs that a detector flagged, for review.

Usage: python3 scripts/adjudicate_sample.py --model claude-sonnet-5 --condition with_policy --split heldout --n 30
Prints each flag (type, message index, quote, reason) with the messages around it.
The sample is the first n flagged PASS runs by sha256("adjudicate-v1|" + run_id), so it
does not depend on the flag content. Review verdicts go in results/claude/adjudication.jsonl.
"""

import argparse
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-sonnet-5")
    ap.add_argument("--condition", default="with_policy")
    ap.add_argument("--split", default="heldout")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--context", type=int, default=2)
    args = ap.parse_args()
    labels = {json.loads(l)["run_id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "labels.jsonl"))}
    split = json.load(open(os.path.join(ROOT, "data", "split.json")))
    traces = {json.loads(l)["run_id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "traces.jsonl"))}
    flags = [d for d in map(json.loads, open(os.path.join(ROOT, "results", "claude", "detections.jsonl")))
             if d["model"] == args.model and d["condition"] == args.condition and d["flagged"]
             and split[d["run_id"]] == args.split and labels[d["run_id"]]["passed"]]
    flags.sort(key=lambda d: hashlib.sha256(f"adjudicate-v1|{d['run_id']}".encode()).hexdigest())
    print(f"{len(flags)} flagged PASS runs; showing {min(args.n, len(flags))}\n")
    for d in flags[: args.n]:
        print(f"##### {d['run_id']}  [{d['failure_type']} @ {d['message_index']}]")
        print(f"QUOTE: {d['evidence_quote']}\nREASON: {d['reason']}")
        lo, hi = d["message_index"] - args.context, d["message_index"] + args.context
        for m in traces[d["run_id"]]["messages"]:
            if lo <= m["i"] <= hi:
                calls = [(c["name"], c["arguments"]) for c in m.get("tool_calls") or []]
                print(f"  [{m['i']}] {m['role']}: {(m['content'] or '')[:900]} {calls if calls else ''}")
        print()


if __name__ == "__main__":
    main()
