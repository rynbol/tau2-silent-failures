# Frozen detector prompt

Frozen: 2026-10-16T05:01:37Z, before any held-out run.

- prompts/detector.md sha256: 22e73d144db2bcea225832a02409101b295507279464cf1ade051a5f644bc0f9
- scripts/detect.py sha256: b4d3312ab00156a889f6958fc2013a13ede3f48d8dfb385a9c4b55e819c8f6b9
- Model: claude-sonnet-5. Conditions: no_policy, with_policy.
- Design-split results at freeze time: results/claude/SCORES_design.md
- Decision: prompt v1 kept unchanged. Design results were not used to edit it, to avoid tuning on outcomes.
