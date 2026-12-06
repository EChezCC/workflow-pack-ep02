#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def die(msg: str, code: int = 2) -> None:
    print(f"score: {msg}", file=sys.stderr)
    raise SystemExit(code)


def load_rows(results_dir: Path) -> tuple[Path, list[dict[str, str]]]:
    csv_path = results_dir / "latest.csv"
    if not csv_path.is_file():
        die(f"missing {csv_path}")
    with csv_path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return csv_path, rows


def read_output(results_dir: Path, row: dict[str, str]) -> str:
    raw = row.get("output_path") or ""
    if not raw:
        return ""
    path = Path(raw)
    if not path.is_absolute():
        for base in (results_dir, ROOT):
            candidate = base / path
            if candidate.is_file():
                path = candidate
                break
        else:
            path = ROOT / path
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def parse_triage(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    lines = text.strip().splitlines()
    if not lines:
        return found
    start = 0
    if re.search(r"\bid\b", lines[0], re.IGNORECASE) and re.search(r"\blabel\b", lines[0], re.IGNORECASE):
        start = 1
    for line in lines[start:]:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2 and re.fullmatch(r"\d+", parts[0]):
            found[parts[0]] = parts[1].lower()
    if found:
        return found
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return found
    if isinstance(data, dict):
        for key, value in data.items():
            if re.fullmatch(r"\d+", str(key)):
                found[str(key)] = str(value).lower()
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "id" in item and "label" in item:
                found[str(item["id"])] = str(item["label"]).lower()
    return found


def score_text_checks(text: str, rules: dict) -> tuple[list[str], list[str], str]:
    passed: list[str] = []
    failed: list[str] = []
    lowered = text.lower()
    min_bytes = int(rules.get("min_bytes", 0))
    if len(text.encode("utf-8")) >= min_bytes:
        passed.append("min_bytes")
    else:
        failed.append("min_bytes")
    for needle in rules.get("must_match", []):
        name = f"match:{needle}"
        if needle.lower() in lowered:
            passed.append(name)
        else:
            failed.append(name)
    min_bullets = int(rules.get("min_bullets", 0))
    if min_bullets:
        bullets = sum(1 for line in text.splitlines() if re.match(r"\s*([-*]|\d+\.)\s+\S", line))
        if bullets >= min_bullets:
            passed.append("min_bullets")
        else:
            failed.append("min_bullets")
    keywords = [k.lower() for k in rules.get("keywords", [])]
    min_keywords = int(rules.get("min_keywords", 0))
    if keywords and min_keywords:
        hits = sum(1 for word in keywords if re.search(r"\b" + re.escape(word) + r"\b", lowered))
        if hits >= min_keywords:
            passed.append("keywords")
        else:
            failed.append("keywords")
    score = "" if not (passed or failed) else f"{len(passed)}/{len(passed) + len(failed)}"
    return passed, failed, score


def score_triage(text: str, task_dir: Path, rules: dict) -> tuple[list[str], list[str], str]:
    passed: list[str] = []
    failed: list[str] = []
    labels = {
        line.strip().lower()
        for line in (task_dir / rules["labels_file"]).read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    expected = json.loads((task_dir / rules["answer_key"]).read_text(encoding="utf-8"))
    expected = {str(k): str(v).lower() for k, v in expected.items()}
    found = parse_triage(text)
    if len(found) == int(rules.get("expected_count", len(expected))):
        passed.append("row_count")
    else:
        failed.append("row_count")
    allowed = all(label in labels for label in found.values()) and bool(found)
    if allowed:
        passed.append("valid_labels")
    else:
        failed.append("valid_labels")
    agree = sum(1 for key, value in expected.items() if found.get(key) == value)
    total = len(expected)
    score = f"{agree}/{total}"
    if agree == total:
        passed.append("answer_key")
    else:
        failed.append("answer_key")
    return passed, failed, score


def score_row(results_dir: Path, row: dict[str, str]) -> dict[str, str]:
    task_id = row.get("task_id", "")
    task_dir = ROOT / "tasks" / task_id
    rules_path = task_dir / "acceptance.json"
    updated = dict(row)
    if row.get("exit_code") not in ("", "0"):
        updated["quality_score"] = "0"
        updated["checks_passed"] = ""
        updated["checks_failed"] = "exit_code"
        return updated
    if not rules_path.is_file():
        updated["notes"] = (updated.get("notes") or "") + " missing acceptance.json"
        return updated
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    text = read_output(results_dir, row)
    if rules.get("kind") == "triage":
        passed, failed, score = score_triage(text, task_dir, rules)
    else:
        passed, failed, score = score_text_checks(text, rules)
    updated["quality_score"] = score
    updated["checks_passed"] = ",".join(passed)
    updated["checks_failed"] = ",".join(failed)
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Score benchmark outputs against the pre-written acceptance checks.")
    parser.add_argument("results_dir", help="Directory containing latest.csv and outputs/")
    parser.add_argument("--require-pass", action="store_true", help="Exit 1 if any run has failed checks")
    args = parser.parse_args()
    results_dir = Path(args.results_dir)
    if not results_dir.is_absolute():
        results_dir = ROOT / results_dir
    csv_path, rows = load_rows(results_dir)
    scored = [score_row(results_dir, row) for row in rows]
    fields = list(rows[0].keys()) if rows else []
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(scored)
    (results_dir / "latest.json").write_text(json.dumps(scored, indent=2) + "\n", encoding="utf-8")
    failed_runs = 0
    for row in scored:
        failed = row.get("checks_failed") or ""
        print(
            f"{row.get('task_id')} run {row.get('run_index')}: "
            f"score={row.get('quality_score') or '-'} "
            f"passed={row.get('checks_passed') or '-'} "
            f"failed={failed or '-'}"
        )
        if failed:
            failed_runs += 1
    if args.require_pass and failed_runs:
        die(f"{failed_runs} run(s) failed acceptance checks", 1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
