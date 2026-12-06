#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import os
import shlex
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks"
RESULT_FIELDS = [
    "run_id",
    "tool",
    "task_id",
    "run_index",
    "started_at",
    "wall_clock_sec",
    "cost",
    "cost_source",
    "setup_steps",
    "interventions",
    "quality_score",
    "checks_passed",
    "checks_failed",
    "exit_code",
    "output_path",
    "notes",
]


def die(msg: str, code: int = 2) -> None:
    print(f"run_benchmark: {msg}", file=sys.stderr)
    raise SystemExit(code)


def list_tasks() -> list[Path]:
    return sorted(p for p in TASKS_DIR.iterdir() if p.is_dir() and (p / "task.json").is_file())


def parse_agent_cmd(value: str) -> list[str]:
    parts = shlex.split(value)
    if not parts:
        die("AGENT_CMD is empty")
    return parts


def run_one(agent_cmd: list[str], task_dir: Path, output_path: Path, timeout: int) -> tuple[int, float, str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [*agent_cmd, str(task_dir), str(output_path)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        elapsed = time.perf_counter() - started
        note = ""
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "").strip()
            note = err.splitlines()[-1][:240] if err else "agent exited non-zero"
        return proc.returncode, elapsed, note
    except subprocess.TimeoutExpired:
        return 124, time.perf_counter() - started, f"timed out after {timeout}s"
    except FileNotFoundError:
        return 127, time.perf_counter() - started, f"command not found: {agent_cmd[0]}"


def write_results(out_dir: Path, rows: list[dict[str, object]]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "latest.csv"
    json_path = out_dir / "latest.json"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    json_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(csv_path)
    print(json_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Time AGENT_CMD on each benchmark fixture and write empty-cost result rows."
    )
    parser.add_argument("--tool", default=os.environ.get("BENCHMARK_TOOL", ""), help="Label for the tool column")
    parser.add_argument("--runs", type=int, default=1, help="How many times to run each fixture (default 1)")
    parser.add_argument("--tasks", default="", help="Comma-separated task ids (default: all)")
    parser.add_argument("--out", default="", help="Directory for latest.csv and latest.json")
    parser.add_argument("--timeout", type=int, default=300, help="Seconds allowed per run (default 300)")
    args = parser.parse_args()

    if args.runs < 1:
        die("--runs must be >= 1")

    raw_cmd = os.environ.get("AGENT_CMD", "").strip()
    if not raw_cmd:
        die("set AGENT_CMD to a command that takes <fixture-dir> <output-path>")
    agent_cmd = parse_agent_cmd(raw_cmd)

    wanted = {item.strip() for item in args.tasks.split(",") if item.strip()}
    tasks = list_tasks()
    if wanted:
        tasks = [path for path in tasks if path.name in wanted]
        missing = wanted - {path.name for path in tasks}
        if missing:
            die("unknown task id(s): " + ", ".join(sorted(missing)))
    if not tasks:
        die("no tasks found")

    out_dir = Path(args.out) if args.out else ROOT / "results" / "runs"
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir

    rows: list[dict[str, object]] = []
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    for task_dir in tasks:
        task_id = task_dir.name
        for run_index in range(1, args.runs + 1):
            run_id = f"{stamp}-{task_id}-{run_index}"
            output_path = out_dir / "outputs" / f"{run_id}.md"
            started_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            exit_code, elapsed, note = run_one(agent_cmd, task_dir, output_path, args.timeout)
            rel_output = output_path
            try:
                rel_output = output_path.relative_to(ROOT)
            except ValueError:
                pass
            rows.append(
                {
                    "run_id": run_id,
                    "tool": args.tool,
                    "task_id": task_id,
                    "run_index": run_index,
                    "started_at": started_at,
                    "wall_clock_sec": f"{elapsed:.3f}",
                    "cost": "",
                    "cost_source": "",
                    "setup_steps": "",
                    "interventions": "",
                    "quality_score": "",
                    "checks_passed": "",
                    "checks_failed": "",
                    "exit_code": exit_code,
                    "output_path": str(rel_output),
                    "notes": note,
                }
            )
            print(f"{task_id} run {run_index}: {elapsed:.3f}s exit {exit_code}")

    write_results(out_dir, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
