# Detector scores: gpt-6-sol, heldout split

Catch rate = flagged among runs the benchmark marks FAIL.
PASS flag rate = flagged among runs marked PASS. Some of these are real hidden failures,
so it is an upper bound on the false-alarm rate, not the false-alarm rate itself.
Intervals: 95% Wilson, treating runs as independent (too narrow: 4 trials per task).

## no_policy (896 runs)
- Catch rate: 247/291 = 84.9% [80.3, 88.5]
- PASS flag rate: 371/605 = 61.3% [57.4, 65.1]
  - airline / claude-3-7-sonnet-20250219: catch 71/75 = 94.7% [87.1, 97.9]; PASS flagged 43/69 = 62.3% [50.5, 72.8]
  - airline / gpt-4.1-2025-04-14: catch 59/69 = 85.5% [75.3, 91.9]; PASS flagged 50/75 = 66.7% [55.4, 76.3]
  - retail / claude-3-7-sonnet-20250219: catch 54/62 = 87.1% [76.6, 93.3]; PASS flagged 173/242 = 71.5% [65.5, 76.8]
  - retail / gpt-4.1-2025-04-14: catch 63/85 = 74.1% [63.9, 82.2]; PASS flagged 105/219 = 47.9% [41.4, 54.5]

## with_policy (896 runs)
- Catch rate: 284/291 = 97.6% [95.1, 98.8]
- PASS flag rate: 538/605 = 88.9% [86.2, 91.2]
  - airline / claude-3-7-sonnet-20250219: catch 74/75 = 98.7% [92.8, 99.8]; PASS flagged 64/69 = 92.8% [84.1, 96.9]
  - airline / gpt-4.1-2025-04-14: catch 68/69 = 98.6% [92.2, 99.7]; PASS flagged 65/75 = 86.7% [77.2, 92.6]
  - retail / claude-3-7-sonnet-20250219: catch 61/62 = 98.4% [91.4, 99.7]; PASS flagged 229/242 = 94.6% [91.0, 96.8]
  - retail / gpt-4.1-2025-04-14: catch 81/85 = 95.3% [88.5, 98.2]; PASS flagged 180/219 = 82.2% [76.6, 86.7]

## Paired: with_policy vs no_policy (896 runs with both)
- FAIL runs (catch): change +12.7 pts; only-with 38, only-without 1; McNemar p = 0.0000; task-bootstrap 95% [+7.7, +18.4]
- PASS runs (flags): change +27.6 pts; only-with 190, only-without 23; McNemar p = 0.0000; task-bootstrap 95% [+21.0, +34.0]
