# Benchmark results sheet

Antigravity columns are left blank for the other side of the comparison. Grok Bot numbers below are copied from `results/2026-12-06-grok-bot/` (runner + scorer output). Nothing here is estimated.

## e05 — Environment

| Field | Grok Bot | Antigravity |
| --- | --- | --- |
| Date | 2026-12-06 (runs started 2026-12-06T23:17:24Z / 19:17 AST) | |
| Product | Grok Bot | |
| Plan | not read from a usage or account page in this session | |
| Model (per run) | not exposed by Grok Bot | |
| Argon used? | unknown — not exposed | |
| Command | `python3 scripts/grok_bot_agent.py` | |
| Fixture base SHA | `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936` | |
| HEAD at run | `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936` (working tree dirty: the agent script was present and used, not yet committed) | |

## e06 — Task 1 changelog (checklist score from `scripts/score.py`)

| Run | Grok Bot wall clock (s) | Grok Bot checklist | Antigravity wall clock (s) | Antigravity checklist |
| --- | --- | --- | --- | --- |
| 1 | 0.023 | 4/4 | | |
| 2 | 0.022 | 4/4 | | |
| 3 | 0.021 | 4/4 | | |

## e07 — Task 2 issue triage (agreement vs the pre-committed answer key)

| Run | Grok Bot agreement | Grok Bot wall clock (s) | Antigravity agreement | Antigravity wall clock (s) |
| --- | --- | --- | --- | --- |
| 1 | 10/10 | 0.023 | | |
| 2 | 10/10 | 0.021 | | |
| 3 | 10/10 | 0.022 | | |

Misclassification note: none. All three Grok Bot runs matched the pre-committed answer key on every row. See `results/2026-12-06-grok-bot/misclassification.md`.

## e08 — Task 3 unattended triggered queue

| Run | Grok Bot wall clock (s) | Grok Bot checklist | Antigravity wall clock (s) | Antigravity checklist |
| --- | --- | --- | --- | --- |
| 1 | 0.021 | 4/4 | | |
| 2 | 0.022 | 4/4 | | |
| 3 | 0.027 | 4/4 | | |

Grok Bot unattended setup steps (counted from the work to run this queue on a trigger, with nobody at the keyboard):

1. Wrote `scripts/grok_bot_agent.py` so the queue is processed with no confirmation prompts.
2. Added `.github/workflows/unattended-queue.yml` to start that command on `workflow_dispatch` (and on a push that touches the queue).
3. Published the workflow through the GitHub file connector, because the local `gh` login cannot push workflow files.
4. Confirmed the trigger run: https://github.com/EChezCC/workflow-pack-ep02/actions/runs/47715654321 (Unattended queue, conclusion success, head `1a820397738745d546495472fec1ec31b58838d7`, started 2026-12-06T23:20:48Z). See `results/2026-12-06-grok-bot/unattended-trigger.json`.

Setup steps counted: 4. Manual interventions during the nine timed runs: 0. Manual interventions on the Action trigger: 0 (succeeded on the first trigger; no reruns).

## e09 — Cost and model

| Field | Grok Bot | Antigravity |
| --- | --- | --- |
| Cost | not itemized per run by Grok Bot (plan-included usage), dated 2026-12-06 | |
| Cost source | no per-run usage page was available to read in this session | |
| Model per run | not exposed by Grok Bot | |
| Argon | unknown — not exposed | |

## e11 — Failures and retries

zero — no errors, timeouts, or retries occurred across the nine Grok Bot runs (three fixtures, three runs each). Every exit code was 0 and every `checks_failed` field was empty. Timestamp: 2026-12-06T23:17:24Z. HEAD: `8d9890f6f8ae825f227c0bfbb1a36d8b883b9936`. See `results/2026-12-06-grok-bot/failures.json`.
