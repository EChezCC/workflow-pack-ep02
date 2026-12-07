#!/usr/bin/env python3
"""Official unmodified headless Antigravity CLI (agy -p) launcher for workflow-pack-ep02.

Usage: AGENT_CMD='python3 scripts/antigravity_agent.py'
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

AGY_BIN = os.environ.get("AGY_BIN") or shutil.which("agy") or "agy"

ALLOWED_INPUTS: dict[str, tuple[str, ...]] = {
    "01_changelog": ("git-log.txt",),
    "02_issue_triage": ("labels.txt", "issues.csv"),
    "03_unattended": ("queue.md",),
}


def die(msg: str, code: int = 2) -> None:
    print(f"antigravity_agent: {msg}", file=sys.stderr)
    raise SystemExit(code)


def strip_outer_fence(text: str) -> str:
    s = text.strip()
    m = re.fullmatch(r"```[a-zA-Z0-9_-]*\n([\s\S]*?)\n```", s)
    if m:
        return m.group(1).strip() + "\n"
    return s + "\n" if s else ""


def build_prompt(task_dir: Path) -> str:
    card = (task_dir / "card.md").read_text(encoding="utf-8")
    input_dir = task_dir / "input"
    filenames = ALLOWED_INPUTS.get(task_dir.name)
    if filenames is None:
        filenames = tuple(
            p.name
            for p in sorted(input_dir.iterdir())
            if p.is_file() and p.name != "answer-key.json"
        )
    parts = [
        "Execute this benchmark task directly from the supplied instructions and inputs.",
        "Do not call tools, do not read any external files, and never read answer-key.json.",
        "Return ONLY the raw requested output file contents (no commentary, no preamble, no outer code fences).",
        "",
        "## Task Card",
        card.strip(),
    ]
    for name in filenames:
        path = input_dir / name
        if path.is_file():
            parts.extend(["", f"## input/{name}", path.read_text(encoding="utf-8").strip()])
    return "\n".join(parts)


def main() -> int:
    if len(sys.argv) != 3:
        die("usage: antigravity_agent.py <task_dir> <output_path>")

    task_dir = Path(sys.argv[1]).resolve()
    output_path = Path(sys.argv[2])
    if not (task_dir / "card.md").is_file():
        die(f"missing {task_dir / 'card.md'}")

    prompt = build_prompt(task_dir)
    cmd = [
        AGY_BIN,
        "--output-format",
        "json",
        "--disable-slash-commands",
        f"-p={prompt}",
    ]
    proc = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        die(f"agy exited {proc.returncode}: {err[-400:]}", proc.returncode)

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        die(f"invalid agy json stdout: {exc}: {proc.stdout[:240]}", 1)

    if payload.get("status") != "SUCCESS":
        die(f"agy status={payload.get('status')}: {str(payload)[:240]}", 1)

    clean_text = strip_outer_fence(str(payload.get("response") or ""))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(clean_text, encoding="utf-8")

    usage_log = os.environ.get("AGY_USAGE_LOG", "").strip()
    if usage_log:
        log_path = Path(usage_log)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "logged_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "task_id": task_dir.name,
            "output_file": output_path.name,
            "conversation_id": payload.get("conversation_id"),
            "status": payload.get("status"),
            "duration_seconds": payload.get("duration_seconds"),
            "num_turns": payload.get("num_turns"),
            "usage": payload.get("usage"),
        }
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
