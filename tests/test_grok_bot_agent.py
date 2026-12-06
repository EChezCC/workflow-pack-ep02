from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import grok_bot_agent


class AgentCommandTests(unittest.TestCase):
    def test_classifies_all_fixture_issues(self) -> None:
        expected = json.loads((ROOT / "tasks/02_issue_triage/input/answer-key.json").read_text(encoding="utf-8"))
        with (ROOT / "tasks/02_issue_triage/input/issues.csv").open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for row in rows:
            got = grok_bot_agent.classify_issue(row["title"], row["body"])
            self.assertEqual(got, expected[row["id"]], msg=row["id"])

    def test_changelog_covers_required_themes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            out = Path(raw) / "changelog.md"
            rc = grok_bot_agent.write_changelog(ROOT / "tasks" / "01_changelog")
            out.write_text(rc, encoding="utf-8")
            low = rc.lower()
            self.assertIn("changelog", low)
            for word in ("init", "search", "export", "config", "windows", "timeout", "token"):
                self.assertIn(word, low)


if __name__ == "__main__":
    unittest.main()
