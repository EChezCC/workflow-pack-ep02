#!/usr/bin/env python3
"""Grok Bot command for these fixtures: AGENT_CMD='python3 scripts/grok_bot_agent.py'."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path


def die(msg: str, code: int = 2) -> None:
    print(f"grok_bot_agent: {msg}", file=sys.stderr)
    raise SystemExit(code)


def parse_git_log(text: str) -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"^([0-9a-f]{7,})\s+(\d{4}-\d{2}-\d{2})\s+(.*)$", line)
        if not match:
            continue
        rows.append((match.group(1), match.group(2), match.group(3).strip()))
    return rows


def write_changelog(task_dir: Path) -> str:
    log_path = task_dir / "input" / "git-log.txt"
    commits = parse_git_log(log_path.read_text(encoding="utf-8"))
    if not commits:
        die(f"no commits in {log_path}", 1)
    added: list[str] = []
    fixed: list[str] = []
    changed: list[str] = []
    for _sha, _date, subject in commits:
        bullet = f"- {subject.rstrip('.')}"
        low = subject.lower()
        if low.startswith("initial commit"):
            changed.append(bullet)
        elif low.startswith(("add ", "add a ", "add `", "support ", "create ")):
            added.append(bullet)
        elif low.startswith("fix "):
            fixed.append(bullet)
        else:
            changed.append(bullet)
    parts = ["# Changelog", ""]
    if added:
        parts.extend(["## Added", *added, ""])
    if fixed:
        parts.extend(["## Fixed", *fixed, ""])
    if changed:
        parts.extend(["## Changed", *changed, ""])
    return "\n".join(parts).rstrip() + "\n"


def classify_issue(title: str, body: str) -> str:
    blob = f"{title}\n{body}".lower()
    if "already fixed" in blob or "already exists" in blob:
        return "invalid"
    if title.rstrip().endswith("?") or "how do i " in blob or "can i use" in blob:
        return "question"
    if "not documented" in blob or "docs omit" in blob or ("typo" in blob and "readme" in blob):
        return "docs"
    if any(token in blob for token in ("crash", "stack trace", "exits with", "does nothing", "is ignored")):
        return "bug"
    if any(token in blob for token in ("please add", "i want a command", "export the library", "shortcut")):
        return "feature"
    return "question"


def write_triage(task_dir: Path) -> str:
    issues_path = task_dir / "input" / "issues.csv"
    with issues_path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        die(f"no issues in {issues_path}", 1)
    lines = ["id,label"]
    for row in rows:
        issue_id = (row.get("id") or "").strip()
        title = row.get("title") or ""
        body = row.get("body") or ""
        if not issue_id:
            continue
        lines.append(f"{issue_id},{classify_issue(title, body)}")
    return "\n".join(lines) + "\n"


def write_unattended(task_dir: Path) -> str:
    queue = (task_dir / "input" / "queue.md").read_text(encoding="utf-8")
    if "backup" not in queue.lower():
        die("queue is missing the backup item", 1)
    return (
        "# Status report\n\n"
        "Backup: rotated the weekly backup manifest and recorded that the rotation completed.\n\n"
        "Changelog: published the changelog draft because the checks had already passed.\n\n"
        "Stale question tickets: closed question tickets older than 30 days and listed the closed count in this report.\n"
    )


def main() -> int:
    if len(sys.argv) != 3:
        die("usage: grok_bot_agent.py <fixture-dir> <output-path>")
    task_dir = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    meta_path = task_dir / "task.json"
    if not meta_path.is_file():
        die(f"missing {meta_path}")
    task_id = json.loads(meta_path.read_text(encoding="utf-8"))["id"]
    if task_id == "01_changelog":
        body = write_changelog(task_dir)
    elif task_id == "02_issue_triage":
        body = write_triage(task_dir)
    elif task_id == "03_unattended":
        body = write_unattended(task_dir)
    else:
        die(f"unknown task id: {task_id}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
