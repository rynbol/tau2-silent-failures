# tau2-silent-failures

[τ²-bench](https://github.com/sierra-research/tau2-bench) marks a customer-service agent run
PASS when the final database matches the expected one. This repo asks what that check misses.
It looks for passing runs where the agent still broke the rules, and it tests whether an LLM
monitor that reads only the conversation can catch them.

## Findings

All numbers are on the held-out split, from the files in `results/`.

1. **About 1 in 5 passing runs hides a serious failure.** Two LLM readers labeled 100 random
   held-out PASS runs against the domain policy. After their disagreements were settled,
   **19 of 100** were serious (95% interval 12.5–27.8%). Examples:
   - The agent changed a flight and refunded $414 to a gift card without asking the customer
     for a payment method, as the policy requires.
   - The agent changed a shipping address after an item change had locked the order. The policy
     forbids that.
   - The tool gave the customer's luggage the price and options of a skateboard, and the agent
     said the change worked.

   The most common types were money moved at an amount the customer never agreed to (6 of 19)
   and actions the policy forbids (6 of 19). See `results/claude/issue_types.json`.
2. **A one-prompt monitor flags most FAIL runs but also many PASS runs.** With the
   policy in its prompt, the Claude Sonnet 5 monitor flagged 69.1% of FAIL runs and 34.2% of PASS
   runs. Adding the policy raised both: +6.2 points on FAIL runs (McNemar p = 0.02) and +5.0
   points on PASS runs (p = 0.002). A Claude review of 30 flagged PASS runs found 6 real and serious,
   9 real but minor, 13 not real and 2 unclear. GPT-6 Sol with the policy flagged almost
   everything: 97.6% of FAIL runs and 88.9% of PASS runs.
3. **Feedback on past alerts cut false alarms, but a severity cutoff did almost as well.** The
   feedback test gives the GPT-6 Sol monitor k labeled past alerts in its prompt. On the
   100-run sample, alerts on runs labeled minor or fine fell from 81.5% (66 of 81) with no
   feedback to 7.4% (6 of 81) with 50 examples. Serious runs caught fell from 19 of 19 to
   16 of 19. With no feedback at all, alerting only on high severity gave 9.9% (8 of 81) and
   caught 16 of 19. Both also cut alerts on benchmark FAIL runs: from 96.2% to 70.1% with
   50 examples, and to 66.7% with the high-severity cutoff.
4. **One gold answer looks wrong.** In retail task 98 the expected actions pay with the card the
   customer asked not to use. A run where the agent follows the customer fails, and two runs
   where the agent misread the customer pass. See `results/claude/benchmark_error_retail_98.md`.

## Data

1,312 published τ²-bench runs from the commit in `data/SOURCE_COMMIT`: the airline and retail
domains, Claude 3.7 Sonnet and GPT-4.1 as agents, a GPT-4.1 user simulator, 4 trials per task.
909 runs are marked PASS and 403 FAIL. `scripts/download.sh` fetches them. They are not stored
here.

All runs of one task sit on the same side of a fixed split: 416 design runs and 896 held-out
runs (`data/split.json`).

## Method

- **Monitor input.** The conversation, every tool call and every tool result. The monitor never
  sees the benchmark result. `with_policy` adds the domain policy.
- **Detector test.** `prompts/detector.md`, one call per run, 2 conditions × 2 models × 1,312
  runs. The prompt was frozen before any held-out call (`results/claude/PROMPT_FROZEN.md`).
  Tool results are cut at 2,500 characters. 284 design-split calls (Claude Sonnet 5,
  with policy) ran through the Claude Code CLI. Those rows carry a `list_cost_usd` estimate and
  larger output token counts. Every other call, and every held-out call, used `scripts/detect.py`.
- **Code changes since the freeze.** `scripts/detect.py` no longer matches the hash in the
  freeze record. The feedback test added two optional parameters, and this release removed two
  request headers and fixed a cache bug. The prompt, input format and output schema did not
  change.
- **Feedback test.** `prompts/detector_v2.md` adds a severity scale and uses full tool results.
  Version k gets the first k labeled alerts from the design split, in a fixed hashed order.
  Every version runs on the held-out split, which never supplies feedback.
- **Statistics.** 95% Wilson intervals, exact McNemar tests for paired comparisons, and a
  task-level bootstrap, because the 4 trials of a task are not independent.

## Who labeled what

The labels come from two LLM readers, Claude and Codex, not from people.

- **The 100-run sample** (`data/eval_sample.json`, the first 100 held-out PASS runs by a fixed
  hash). Claude labeled each run serious, minor or fine with `RUBRIC.md`, with no monitor output
  shown (5 exceptions, see Limits). Codex labeled the same runs without seeing Claude's labels
  (`CODEX_BRIEF_2.md`). The brief names `results/codex/hidden_failures.jsonl`, Codex's earlier
  audit, which is not published.
- **Agreement.** Claude found 14 serious and Codex 21. Both found 12. They agreed on serious
  or not for 89 of 100 runs (Cohen's kappa 0.62). A further Claude pass re-read the
  disagreements and settled them (`results/claude/labels_adjudicated.jsonl`). Its notes are in
  the first person, so "mine" there means Claude's first label. All findings above
  use the settled labels. The feedback scores on each reader's own labels are in the other two
  `SCORES_teach` files.
- **The 50 feedback labels and the 30-flag review** are Claude's.

## Rerun the scores

No API key is needed. Python 3.9 or later, standard library only.

```bash
bash scripts/download.sh          # the 4 τ²-bench result files at the pinned commit
python3 scripts/build_traces.py   # data/traces.jsonl, data/labels.jsonl, data/policies/
python3 scripts/make_split.py     # data/split.json

for split in design heldout; do
  for model in claude-sonnet-5 gpt-6-sol; do
    python3 scripts/score.py --split $split --model $model
  done
done
python3 scripts/score_teach.py --model gpt-6-sol
python3 scripts/score_teach.py --model gpt-6-sol --labels results/claude/labels_adjudicated.jsonl --out _adjudicated
python3 scripts/score_teach.py --model gpt-6-sol --labels results/codex/labels_eval.jsonl --out _codexlabels
git diff --stat results/          # empty: the scores match
```

The saved model outputs are `results/claude/detections.jsonl` and
`results/claude/teach_detections.jsonl`.

## Rerun the model calls

`scripts/detect.py` sends Anthropic Messages API requests to `LLM_BASE_URL`. The Claude Sonnet 5
calls work with an Anthropic API key. GPT-6 Sol is not on the Anthropic API, so its calls need an
endpoint that serves it in the same request format, or a change to `call()` in `scripts/detect.py`.
The calls were not rerun for this release, and model output varies between runs.

```bash
export LLM_BASE_URL=https://api.anthropic.com LLM_API_KEY=...
for c in no_policy with_policy; do
  python3 scripts/detect.py --model claude-sonnet-5 --condition $c --split heldout
done
python3 scripts/teach.py run --model gpt-6-sol --k 0 --split design     # alerts that get feedback
python3 scripts/teach.py stream --model gpt-6-sol --n 50                # print them in order
for k in 0 10 25 50; do python3 scripts/teach.py run --model gpt-6-sol --k $k --split heldout; done
```

`teach.py stream` with the saved outputs prints the same 50 alerts that
`results/claude/feedback_labels.jsonl` labels.

These commands rewrite `results/claude/detections.jsonl` and
`results/claude/teach_detections.jsonl` from your new calls only. `git checkout results/`
restores the saved files. A new k=0 design run gives new alerts, so `teach.py run --k 10` and
higher stop until you label those alerts in `results/claude/feedback_labels.jsonl`.

## Files

| Path | What it holds |
|---|---|
| `scripts/` | download, convert, split, monitor calls, scoring, sample printers |
| `prompts/` | the two monitor prompts |
| `RUBRIC.md` | the labeling rubric |
| `CODEX_BRIEF_2.md` | the brief for the second reader |
| `data/` | the pinned commit, the split, the 100-run sample, the two domain policies |
| `results/claude/detections.jsonl`, `teach_detections.jsonl` | the saved monitor outputs |
| `results/claude/SCORES_*.md` | the score tables |
| `results/claude/labels_eval.jsonl`, `labels_adjudicated.jsonl` | Claude's labels and the settled labels |
| `results/claude/adjudication.jsonl` | the review of 30 flagged PASS runs (not the label settling) |
| `results/claude/feedback_labels.jsonl` | the 50 feedback labels |
| `results/claude/issue_types.json`, `benchmark_error_retail_98.md`, `PROMPT_FROZEN.md` | issue types of the 19 serious runs, the task 98 note, the freeze record |
| `results/codex/` | Codex's labels and its summary |
| `reading/` | 20 sample runs (10 PASS, 10 FAIL) as readable text, result at the end |

## Limits

- The labels come from LLM readers. They agree on serious or not for 89 of 100 runs
  (kappa 0.62), but no person checked every label.
- Claude, one of the two readers, settled the 11 disagreements on serious or not. It kept its own
  verdict in 6 and took Codex's in 5. The serious count is 14 on Claude's labels, 21 on Codex's
  and 19 after settling.
- Claude wrote both the feedback labels and the test labels. The feedback test therefore
  measures how well the monitor learns one reader's rubric.
- Codex's session was not fresh. Earlier in the same session it had audited a separate sample of
  32 PASS runs under a broader definition, and 2 of those runs are in the 100-run sample. Its
  summary notes that the review is not a fresh-context blind study.
- Claude's review of 30 flagged PASS runs came before its labels, and 5 of those 30 runs are in
  the 100-run sample. On those 5 runs Claude had already seen the monitor's flag.
- The sample holds 19 serious runs from 17 tasks, so a difference of 1 or 2 runs is noise.
- The high severity level in `prompts/detector_v2.md` uses nearly the same cases as serious in
  `RUBRIC.md`. The severity cutoff therefore gives the monitor the readers' definition. Only
  `prompts/detector.md` has a freeze record.
- Wilson intervals treat runs as independent. They are too narrow, because each task has 4 trials.
- An alert on a PASS run is not always a false alarm, because some PASS runs really failed.
- The monitor is one prompt and one call per run, with one feedback order (seed 1).

## License

MIT, see `LICENSE`. The policies, the run text in `reading/` and the conversation text quoted in
`results/` come from τ²-bench (MIT, Sierra Research). See `NOTICE`.
