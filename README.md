# workflow-pack-ep02

A starter pack of fixed benchmark fixtures for comparing two AI agents on the same repo chores.

The method is written down before any timed run: three fixtures, three runs each if you want a small sample, recorded on one machine. The runner stores wall-clock time. Cost, setup effort, and manual interventions stay blank until you fill them from what you actually observed (cost from each tool's own usage page, not an estimate). A scorer then checks each output against acceptance checks that shipped with the fixtures.

This pack does not test Grok Build (the former Cursor product). It is a repo-chore harness. Point `AGENT_CMD` at whichever agent you want to measure, including Antigravity or Grok Bot.

There are no completed comparison results in this repository. The result templates are empty on purpose.

## Quick start

```bash
git clone https://github.com/EChezCC/workflow-pack-ep02.git
cd workflow-pack-ep02

# Prove the harness with the bundled stub agent (not a real model).
export AGENT_CMD="python3 scripts/stub_agent.py"
python3 scripts/run_benchmark.py --tool stub --out results/runs/stub
python3 scripts/score.py results/runs/stub --require-pass
```

For a real tool, point `AGENT_CMD` at a launcher that takes two arguments: the fixture directory and the output path. Do not put secrets on the command line or in the repo.

```bash
export AGENT_CMD="python3 /path/to/your-wrapper.py"
python3 scripts/run_benchmark.py --tool side-a --runs 3 --out results/runs/side-a
python3 scripts/score.py results/runs/side-a
```

Then copy `cost` and `cost_source` from that tool's usage page into the CSV, and fill `setup_steps` and `interventions` for the unattended fixture.

## Fixtures

| Id | What the agent must do | How it is scored |
| --- | --- | --- |
| `01_changelog` | Write a Markdown changelog from the last twenty commits in `input/git-log.txt` | Length, required phrases, bullet count, and theme keywords |
| `02_issue_triage` | Label ten sample issues using the fixed set in `input/labels.txt` | Valid labels, plus agreement with the pre-written answer key |
| `03_unattended` | Write a status report for a triggered queue, with nobody at the keyboard | Required phrases covering backup, changelog, and stale tickets |

Each fixture directory has a `card.md` (the instruction), `task.json`, inputs, and `acceptance.json`. The answer key for triage was written before any runs.

## Helper scripts

- `scripts/run_benchmark.py` — runs `AGENT_CMD <fixture-dir> <output-path>` for each fixture, times it with `time.perf_counter()`, and writes `latest.csv` plus `latest.json`. Cost fields are left blank by the runner.
- `scripts/score.py` — fills `quality_score`, `checks_passed`, and `checks_failed`. `--require-pass` exits 1 if any run failed a check (used in CI).
- `scripts/grok_bot_agent.py` — the Grok Bot command used for the committed Grok Bot runs. It builds the changelog from the fixture log, labels issues from the issue text (it does not read the answer key), and writes the unattended status report.
- `scripts/stub_agent.py` — a deterministic mock used to prove the harness. It is not a product benchmark result.

Optional flags: `--tool` (label), `--runs` (repeat each fixture), `--tasks` (comma-separated ids), `--timeout` (seconds).

## Grok Bot results

Dated run logs for the Grok Bot side of the 3 fixtures × 3 runs are under `results/2026-12-06-grok-bot/`, with a filled Grok Bot column summary in `results/sheet.md`. Antigravity columns are left blank for the other side of the comparison. Cost and model fields record what could actually be read: see the sheet.

The unattended fixture can also be started by `.github/workflows/unattended-queue.yml` (`workflow_dispatch`, or a push that touches the queue).

## GitHub Action

On push to `main`, pull requests, and `workflow_dispatch`, `.github/workflows/harness.yml` runs the stub agent and scores the outputs. No secrets are required. A green run means the harness works, not that any product was measured.

## Fair comparison

- Use the same fixtures, the same machine, and the same day.
- Start the clock when the agent command starts; stop when it exits.
- Record cost only from each tool's usage page. Leave the field blank if you did not read a number.
- Do not invent times, scores, or stories, and do not commit secret keys.
- Small sample, these fixtures, your machine. Other inputs will come out differently.

## License

MIT. See [LICENSE](LICENSE).
