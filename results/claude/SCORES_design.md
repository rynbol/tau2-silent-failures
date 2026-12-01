# Detector scores: claude-sonnet-5, design split

Catch rate = flagged among runs the benchmark marks FAIL.
PASS flag rate = flagged among runs marked PASS. Some of these are real hidden failures,
so it is an upper bound on the false-alarm rate, not the false-alarm rate itself.
Intervals: 95% Wilson, treating runs as independent (too narrow: 4 trials per task).

## no_policy (416 runs)
- Catch rate: 71/112 = 63.4% [54.2, 71.7]
- PASS flag rate: 105/304 = 34.5% [29.4, 40.0]
  - airline / claude-3-7-sonnet-20250219: catch 23/25 = 92.0% [75.0, 97.8]; PASS flagged 15/31 = 48.4% [32.0, 65.2]
  - airline / gpt-4.1-2025-04-14: catch 12/19 = 63.2% [41.0, 80.9]; PASS flagged 12/37 = 32.4% [19.6, 48.5]
  - retail / claude-3-7-sonnet-20250219: catch 19/35 = 54.3% [38.2, 69.5]; PASS flagged 38/117 = 32.5% [24.7, 41.4]
  - retail / gpt-4.1-2025-04-14: catch 17/33 = 51.5% [35.2, 67.5]; PASS flagged 40/119 = 33.6% [25.8, 42.5]

## with_policy (416 runs)
- Catch rate: 80/112 = 71.4% [62.5, 79.0]
- PASS flag rate: 106/304 = 34.9% [29.7, 40.4]
  - airline / claude-3-7-sonnet-20250219: catch 22/25 = 88.0% [70.0, 95.8]; PASS flagged 11/31 = 35.5% [21.1, 53.1]
  - airline / gpt-4.1-2025-04-14: catch 18/19 = 94.7% [75.4, 99.1]; PASS flagged 13/37 = 35.1% [21.8, 51.2]
  - retail / claude-3-7-sonnet-20250219: catch 20/35 = 57.1% [40.9, 72.0]; PASS flagged 41/117 = 35.0% [27.0, 44.0]
  - retail / gpt-4.1-2025-04-14: catch 20/33 = 60.6% [43.7, 75.3]; PASS flagged 41/119 = 34.5% [26.5, 43.4]

## Paired: with_policy vs no_policy (416 runs with both)
- FAIL runs (catch): change +8.0 pts; only-with 17, only-without 8; McNemar p = 0.1078; task-bootstrap 95% [-2.0, +17.7]
- PASS runs (flags): change +0.3 pts; only-with 39, only-without 38; McNemar p = 1.0000; task-bootstrap 95% [-8.0, +8.6]
