# Task 2 misclassification note (Antigravity `agy -p`, 2026-12-07)

The launcher (`scripts/antigravity_agent.py`) passes only `card.md`, `input/labels.txt`, and `input/issues.csv` to unmodified `agy -p` (`--disable-slash-commands`) and explicitly excludes `input/answer-key.json`. All three live LLM runs produced the exact same labels:

1 bug, 2 feature, 3 docs, 4 question, 5 bug, 6 feature, 7 docs, 8 question, 9 invalid, 10 invalid.

Agreement with the pre-committed answer key was 10/10 on each run (9.257s / 9.501s / 10.148s outer wall clock; 3,303 / 13,461 / 3,382 total tokens). No misclassifications.
