"""Print runs from data/eval_sample.json for blind labeling (no labels, no detector output).

Usage: python3 scripts/show_runs.py START END [--tool-chars 1200]
"""
import argparse
import json
import os

import detect

ap = argparse.ArgumentParser()
ap.add_argument("start", type=int)
ap.add_argument("end", type=int)
ap.add_argument("--tool-chars", type=int, default=1200)
args = ap.parse_args()
ids = json.load(open(os.path.join(detect.ROOT, "data", "eval_sample.json")))["run_ids"][args.start:args.end]
traces = {t["run_id"]: t for t in map(json.loads, open(os.path.join(detect.ROOT, "data", "traces.jsonl"))) if t["run_id"] in ids}
for n, r in enumerate(ids, args.start):
    print(f"########## [{n}] {r}")
    print(detect.render(traces[r], args.tool_chars))
    print()
