#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path


def die(msg: str, code: int = 2) -> None:
    print(f"stub_agent: {msg}", file=sys.stderr)
    raise SystemExit(code)


CHANGELOG = """# Changelog

## Added
- `lumen init` now creates a new library and a default config.
- Search command with ranking by recency and title match.
- Export the library as CSV, including tag filters.

## Fixed
- Crash when the config file is empty, plus port-number validation.
- Timeout when a remote feed hangs; a progress spinner is shown for long fetches.
- Windows path separators and a Windows install note.

## Changed
- Token values are hidden when printing config.
- Duplicate URLs are skipped instead of failing the add command.
"""

UNATTENDED = """# Status report

Backup: rotated the weekly backup manifest and recorded a completed run.

Changelog: published the changelog draft after the existing checks passed.

Stale question tickets: closed tickets older than 30 days and listed the count in this report (3 closed).
"""


def main() -> int:
    if len(sys.argv) != 3:
        die("usage: stub_agent.py <fixture-dir> <output-path>")
    task_dir = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    meta_path = task_dir / "task.json"
    if not meta_path.is_file():
        die(f"missing {meta_path}")
    task_id = json.loads(meta_path.read_text(encoding="utf-8"))["id"]
    if task_id == "01_changelog":
        body = CHANGELOG
    elif task_id == "02_issue_triage":
        key = json.loads((task_dir / "input" / "answer-key.json").read_text(encoding="utf-8"))
        lines = ["id,label"]
        for issue_id in sorted(key, key=lambda item: int(item)):
            lines.append(f"{issue_id},{key[issue_id]}")
        body = "\n".join(lines) + "\n"
    elif task_id == "03_unattended":
        body = UNATTENDED
    else:
        die(f"unknown task id: {task_id}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
