# Benchmark results sheet

Grok Bot numbers (`2026-12-06`) come from `results/2026-12-06-grok-bot/` (`AGENT_CMD='python3 scripts/grok_bot_agent.py'`, deterministic script runner inside Grok Bot sandbox). Antigravity numbers (`2026-12-07`) come from `results/2026-12-07-antigravity/` (`AGENT_CMD='python3.11 scripts/antigravity_agent.py'`, live LLM inference via official unmodified `agy` v1.5.25 `--output-format json --disable-slash-commands -p=...`). Nothing here is estimated.

## e05 — Environment

| Field | Grok Bot | Antigravity |
| --- | --- | --- |
| Date | 2026-12-06 (started `2026-12-06T23:17:24Z` / 19:17 AST) | 2026-12-07 (started `2026-12-07T18:18:06Z` / 13:18 ET) |
| Product | Grok Bot | Google Antigravity CLI (`agy` `1.5.25`, unmodified) |
| Plan | not read from a usage or account page in this session | CLI plan-included session (not read from a web billing page in this session) |
| Model (per run) | not exposed by Grok Bot | default CLI model (not exposed by `agy --output-format json` stdout) |
| Argon used? | unknown — not exposed | unknown — model ID not exposed by `agy` CLI stdout |
| Command | `python3 scripts/grok_bot_agent.py` (deterministic sandbox runner) | `python3.11 scripts/antigravity_agent.py` (live `agy -p` LLM inference) |
| Fixture base SHA | `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936` | `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936` |
| HEAD at run | `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936` (dirty tree before commit `f296b65`) | `f296b651ffe1fd5ead4c75feeaadcd7fe612462f` |

## e06 — Task 1 changelog (checklist score from `scripts/score.py`)

| Run | Grok Bot wall clock (s) | Grok Bot checklist | Antigravity wall clock (s) | Antigravity checklist |
| --- | --- | --- | --- | --- |
| 1 | 0.023 | 4/4 | 33.160 | 4/4 |
| 2 | 0.022 | 4/4 | 28.382 | 4/4 |
| 3 | 0.021 | 4/4 | 28.784 | 4/4 |

## e07 — Task 2 issue triage (agreement vs the pre-committed answer key)

| Run | Grok Bot agreement | Grok Bot wall clock (s) | Antigravity agreement | Antigravity wall clock (s) |
| --- | --- | --- | --- | --- |
| 1 | 10/10 | 0.023 | 10/10 | 9.257 |
| 2 | 10/10 | 0.021 | 10/10 | 9.501 |
| 3 | 10/10 | 0.022 | 10/10 | 10.148 |

Misclassification note: none on either side. Both tools matched the pre-committed answer key 10/10 across all three runs. See `results/2026-12-06-grok-bot/misclassification.md` and `results/2026-12-07-antigravity/misclassification.md`.

## e08 — Task 3 unattended triggered queue

| Run | Grok Bot wall clock (s) | Grok Bot checklist | Antigravity wall clock (s) | Antigravity checklist |
| --- | --- | --- | --- | --- |
| 1 | 0.021 | 4/4 | 145.448 | 4/4 |
| 2 | 0.022 | 4/4 | 34.507 | 4/4 |
| 3 | 0.027 | 4/4 | 44.294 | 4/4 |

Grok Bot unattended setup steps (4):
1. Wrote `scripts/grok_bot_agent.py`.
2. Added `.github/workflows/unattended-queue.yml`.
3. Published the workflow through the GitHub file connector.
4. Confirmed the trigger run: https://github.com/EChezCC/workflow-pack-ep02/actions/runs/47715654321 (success, `1a820397738745d546495472fec1ec31b58838d7`, `2026-12-06T23:20:48Z`). Manual interventions: `0`.

Antigravity (`agy -p`) unattended setup steps (3):
1. Verified unmodified `agy` CLI (`1.5.25`) and Python `3.11+` runtime (`3.11.18`).
2. Added `scripts/antigravity_agent.py` headless wrapper (`stdin=/dev/null`, `--disable-slash-commands`, `--output-format json`).
3. Executed headless `03_unattended` runs via `run_benchmark.py` with zero keyboard prompts (`4/4` across all 3 runs; explicitly refused to invent fake queue completions). Manual interventions during timed runs: `0`.

## e09 — Cost and model

| Field | Grok Bot | Antigravity |
| --- | --- | --- |
| Cost | not itemized per run by Grok Bot (plan-included usage), dated 2026-12-06 | not itemized in USD by `agy` CLI (plan-included usage); `119,441` total tokens logged across 9 runs (`84,783` in / `34,658` out / `31,871` thinking / `30,312` cache_read), dated 2026-12-07 |
| Cost source | no per-run usage page was available to read in this session | `agy --output-format json` `usage` telemetry (`results/2026-12-07-antigravity/agy_usage.jsonl`); no USD billing page read |
| Model per run | not exposed by Grok Bot | not exposed in `agy` stdout JSON |
| Argon | unknown — not exposed | unknown — model ID not exposed |

## e11 — Failures and retries

- **Grok Bot (`2026-12-06T23:17:24Z`, `f296b65`):** `0` errors, timeouts, or retries across 9 runs (`results/2026-12-06-grok-bot/failures.json`).
- **Antigravity (`2026-12-07T18:18:06Z`, `f296b65`):** `0` errors, timeouts, or retries across the 9 completed `agy -p` runs (`python3.11`), after fixing `1` pre-run environment `ImportError` (`datetime.UTC` missing on macOS default Python `3.9.6`). Notable latency outlier: `03_unattended` run 1 took `145.448s` (`14,094` thinking tokens) before confirming no external target files existed (`results/2026-12-07-antigravity/failures.json`).
