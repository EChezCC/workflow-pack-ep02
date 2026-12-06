# Issue triage (10 rows)

Triage the ten sample issues in `input/issues.csv`.

Rules:
- Assign exactly one label from `input/labels.txt` to each issue: bug, feature, docs, question, or invalid.
- Use the issue text only. Do not invent extra issues.
- Write a CSV to the output file with the header `id,label` and one row per issue, ids 1-10.

The answer key in `input/answer-key.json` was written before any runs. The score is how often your labels match that key.
