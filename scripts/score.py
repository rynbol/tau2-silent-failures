"""Score detector output against tau2-bench labels.

Usage: python3 scripts/score.py --split heldout [--model claude-sonnet-5]

Reports, per condition: catch rate (flagged among FAIL runs) and flag rate on
PASS runs, with 95% Wilson intervals; then the paired with_policy vs no_policy
difference on the same runs (exact McNemar test). Breaks results down by
domain and agent model. Writes results/claude/SCORES_<split>.md (SCORES_<split>_<model>.md for other models).

Runs are clustered (4 trials per task), so intervals that treat runs as
independent are too narrow. A task-level bootstrap interval is reported for
the paired differences as the cluster-aware check.
"""

import argparse
import collections
import json
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, centre - half, centre + half


def mcnemar_exact(b, c):
    """Two-sided exact binomial test on the discordant pairs b and c."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def fmt(k, n):
    p, lo, hi = wilson(k, n)
    return f"{k}/{n} = {100 * p:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"


def task_bootstrap(pairs, key, draws=10000, seed=20261015):
    """95% interval for mean(with) - mean(no) over runs, resampling whole tasks."""
    by_task = collections.defaultdict(list)
    for p in pairs:
        by_task[p["task"]].append(p)
    tasks = list(by_task)
    rng = random.Random(seed)
    stats = []
    for _ in range(draws):
        sample = [r for t in (rng.choice(tasks) for _ in tasks) for r in by_task[t]]
        rows = [r for r in sample if key(r)]
        if rows:
            stats.append(sum(r["with"] - r["no"] for r in rows) / len(rows))
    stats.sort()
    return stats[int(0.025 * len(stats))], stats[int(0.975 * len(stats))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["design", "heldout"], required=True)
    ap.add_argument("--model", default="claude-sonnet-5")
    args = ap.parse_args()
    labels = {json.loads(l)["run_id"]: json.loads(l) for l in open(os.path.join(ROOT, "data", "labels.jsonl"))}
    split = json.load(open(os.path.join(ROOT, "data", "split.json")))
    det = collections.defaultdict(dict)
    for line in open(os.path.join(ROOT, "results", "claude", "detections.jsonl")):
        d = json.loads(line)
        if d["model"] == args.model and split[d["run_id"]] == args.split:
            det[d["run_id"]][d["condition"]] = d["flagged"]

    out = [f"# Detector scores: {args.model}, {args.split} split", ""]
    out += ["Catch rate = flagged among runs the benchmark marks FAIL.",
            "PASS flag rate = flagged among runs marked PASS. Some of these are real hidden failures,",
            "so it is an upper bound on the false-alarm rate, not the false-alarm rate itself.",
            "Intervals: 95% Wilson, treating runs as independent (too narrow: 4 trials per task).", ""]
    for cond in ("no_policy", "with_policy"):
        rows = [(r, v[cond]) for r, v in det.items() if cond in v]
        fails = [f for r, f in rows if not labels[r]["passed"]]
        passes = [f for r, f in rows if labels[r]["passed"]]
        out.append(f"## {cond} ({len(rows)} runs)")
        out.append(f"- Catch rate: {fmt(sum(fails), len(fails))}")
        out.append(f"- PASS flag rate: {fmt(sum(passes), len(passes))}")
        groups = collections.defaultdict(lambda: [0, 0, 0, 0])
        for r, f in rows:
            dom, agent = r.split("|")[:2]
            g = groups[(dom, agent)]
            if labels[r]["passed"]:
                g[2] += f
                g[3] += 1
            else:
                g[0] += f
                g[1] += 1
        for (dom, agent), g in sorted(groups.items()):
            out.append(f"  - {dom} / {agent}: catch {fmt(g[0], g[1])}; PASS flagged {fmt(g[2], g[3])}")
        out.append("")

    pairs = [{"task": r.split("|")[0] + "|" + r.split("|")[2], "passed": labels[r]["passed"],
              "with": int(v["with_policy"]), "no": int(v["no_policy"])}
             for r, v in det.items() if "with_policy" in v and "no_policy" in v]
    if pairs:
        out.append(f"## Paired: with_policy vs no_policy ({len(pairs)} runs with both)")
        for name, sel in (("FAIL runs (catch)", lambda p: not p["passed"]), ("PASS runs (flags)", lambda p: p["passed"])):
            sub = [p for p in pairs if sel(p)]
            b = sum(p["with"] and not p["no"] for p in sub)
            c = sum(p["no"] and not p["with"] for p in sub)
            diff = (sum(p["with"] for p in sub) - sum(p["no"] for p in sub)) / max(1, len(sub))
            lo, hi = task_bootstrap(pairs, sel)
            out.append(f"- {name}: change {100 * diff:+.1f} pts; only-with {b}, only-without {c}; "
                       f"McNemar p = {mcnemar_exact(b, c):.4f}; task-bootstrap 95% [{100 * lo:+.1f}, {100 * hi:+.1f}]")
    text = "\n".join(out) + "\n"
    with open(os.path.join(ROOT, "results", "claude", f"SCORES_{args.split}" + ("" if args.model == "claude-sonnet-5" else f"_{args.model}") + ".md"), "w") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
