# Results templates

`template.csv` and `template.json` are empty on purpose. Do not invent benchmark numbers.

`scripts/run_benchmark.py` writes `latest.csv` and `latest.json` into the `--out` directory (default `results/runs/`, which is gitignored). Wall-clock time is filled automatically. Leave these fields blank until you read them from a real run:

- `cost` and `cost_source` — copy from each tool's own usage page; do not estimate
- `setup_steps` and `interventions` — count them for the unattended fixture
- `quality_score` — filled by `scripts/score.py` from the pre-written acceptance checks

Recommended method: the same three fixtures, three runs each, same machine, same day, same inputs.

Official Grok Bot logs from 2026-12-06 are in `2026-12-06-grok-bot/` and summarized in `sheet.md`. Antigravity columns stay empty until that side is run.
