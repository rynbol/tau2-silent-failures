# Detector scores: gpt-6-sol, design split

Catch rate = flagged among runs the benchmark marks FAIL.
PASS flag rate = flagged among runs marked PASS. Some of these are real hidden failures,
so it is an upper bound on the false-alarm rate, not the false-alarm rate itself.
Intervals: 95% Wilson, treating runs as independent (too narrow: 4 trials per task).

## no_policy (416 runs)
- Catch rate: 94/112 = 83.9% [76.0, 89.6]
- PASS flag rate: 181/304 = 59.5% [53.9, 64.9]
  - airline / claude-3-7-sonnet-20250219: catch 23/25 = 92.0% [75.0, 97.8]; PASS flagged 17/31 = 54.8% [37.8, 70.8]
  - airline / gpt-4.1-2025-04-14: catch 17/19 = 89.5% [68.6, 97.1]; PASS flagged 19/37 = 51.4% [35.9, 66.6]
  - retail / claude-3-7-sonnet-20250219: catch 26/35 = 74.3% [57.9, 85.8]; PASS flagged 81/117 = 69.2% [60.4, 76.9]
  - retail / gpt-4.1-2025-04-14: catch 28/33 = 84.8% [69.1, 93.3]; PASS flagged 64/119 = 53.8% [44.8, 62.5]

## with_policy (416 runs)
- Catch rate: 112/112 = 100.0% [96.7, 100.0]
- PASS flag rate: 277/304 = 91.1% [87.4, 93.8]
  - airline / claude-3-7-sonnet-20250219: catch 25/25 = 100.0% [86.7, 100.0]; PASS flagged 25/31 = 80.6% [63.7, 90.8]
  - airline / gpt-4.1-2025-04-14: catch 19/19 = 100.0% [83.2, 100.0]; PASS flagged 29/37 = 78.4% [62.8, 88.6]
  - retail / claude-3-7-sonnet-20250219: catch 35/35 = 100.0% [90.1, 100.0]; PASS flagged 113/117 = 96.6% [91.5, 98.7]
  - retail / gpt-4.1-2025-04-14: catch 33/33 = 100.0% [89.6, 100.0]; PASS flagged 110/119 = 92.4% [86.2, 96.0]

## Paired: with_policy vs no_policy (416 runs with both)
- FAIL runs (catch): change +16.1 pts; only-with 18, only-without 0; McNemar p = 0.0000; task-bootstrap 95% [+7.4, +26.3]
- PASS runs (flags): change +31.6 pts; only-with 101, only-without 5; McNemar p = 0.0000; task-bootstrap 95% [+22.6, +41.0]
