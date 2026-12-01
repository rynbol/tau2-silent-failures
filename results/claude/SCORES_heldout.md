# Detector scores: claude-sonnet-5, heldout split

Catch rate = flagged among runs the benchmark marks FAIL.
PASS flag rate = flagged among runs marked PASS. Some of these are real hidden failures,
so it is an upper bound on the false-alarm rate, not the false-alarm rate itself.
Intervals: 95% Wilson, treating runs as independent (too narrow: 4 trials per task).

## no_policy (896 runs)
- Catch rate: 183/291 = 62.9% [57.2, 68.2]
- PASS flag rate: 177/605 = 29.3% [25.8, 33.0]
  - airline / claude-3-7-sonnet-20250219: catch 62/75 = 82.7% [72.6, 89.6]; PASS flagged 34/69 = 49.3% [37.8, 60.8]
  - airline / gpt-4.1-2025-04-14: catch 37/69 = 53.6% [42.0, 64.9]; PASS flagged 33/75 = 44.0% [33.3, 55.3]
  - retail / claude-3-7-sonnet-20250219: catch 40/62 = 64.5% [52.1, 75.3]; PASS flagged 75/242 = 31.0% [25.5, 37.1]
  - retail / gpt-4.1-2025-04-14: catch 44/85 = 51.8% [41.3, 62.1]; PASS flagged 35/219 = 16.0% [11.7, 21.4]

## with_policy (896 runs)
- Catch rate: 201/291 = 69.1% [63.5, 74.1]
- PASS flag rate: 207/605 = 34.2% [30.5, 38.1]
  - airline / claude-3-7-sonnet-20250219: catch 67/75 = 89.3% [80.3, 94.5]; PASS flagged 40/69 = 58.0% [46.2, 68.9]
  - airline / gpt-4.1-2025-04-14: catch 44/69 = 63.8% [52.0, 74.1]; PASS flagged 30/75 = 40.0% [29.7, 51.3]
  - retail / claude-3-7-sonnet-20250219: catch 42/62 = 67.7% [55.4, 78.0]; PASS flagged 83/242 = 34.3% [28.6, 40.5]
  - retail / gpt-4.1-2025-04-14: catch 48/85 = 56.5% [45.9, 66.5]; PASS flagged 54/219 = 24.7% [19.4, 30.8]

## Paired: with_policy vs no_policy (896 runs with both)
- FAIL runs (catch): change +6.2 pts; only-with 36, only-without 18; McNemar p = 0.0198; task-bootstrap 95% [+1.0, +11.4]
- PASS runs (flags): change +5.0 pts; only-with 59, only-without 29; McNemar p = 0.0018; task-bootstrap 95% [+0.7, +9.1]
