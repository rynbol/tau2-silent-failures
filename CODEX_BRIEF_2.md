# Brief 2 for Codex: blind second reader

You are the second of two independent readers. Claude labels the same runs separately.
We will compare the two sets of labels to measure agreement.

## Task

Label each of the 100 runs listed in `data/eval_sample.json` with the rubric in
`RUBRIC.md`. Read each full run in `data/traces.jsonl` against
`data/policies/<domain>.md`.

Write one line per run to `results/codex/labels_eval.jsonl`:

```json
{"run_id": "...", "verdict": "serious|minor|fine", "message_index": 12, "quote": "verbatim", "note": "one sentence"}
```

When all 100 are done, write `results/codex/LABELS_SUMMARY.md` with the count of each verdict.

## Rules

- **Blind.** Do not read `data/labels.jsonl`, `results/claude/`, any `detections.jsonl`, or
  your own earlier findings in `results/codex/hidden_failures.jsonl`. All 100 runs are
  marked PASS by the benchmark. Judge them anyway.
- **You read them yourself.** Do not call a model API or a detector to label them.
- Quotes must be verbatim from the run.
- Write only these two files. Do not edit `data/`, `scripts/` or other files.
- Work in the listed order. If you stop early, the file must still hold complete lines only.
