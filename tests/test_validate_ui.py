"""Unit tests for validate_ui.py rules. Run: python3 -m unittest discover -s tests"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_ui  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


def by_id(issues):
    return {it["id"]: it for it in issues if it.get("id")}


class NewRules(unittest.TestCase):
    def setUp(self):
        self.issues = by_id(validate_ui.audit_ui_file(FIX / "bad-landing.html"))

    def test_rules_fire(self):
        for rid in ("DC-018", "DC-019", "DC-020", "DC-021", "DC-022"):
            with self.subTest(rid=rid):
                self.assertEqual(self.issues[rid]["level"], "WARN", self.issues[rid]["detail"])

    def test_every_finding_has_a_known_id(self):
        known = {rid for rid, _, _ in validate_ui.RULES}
        for it in validate_ui.audit_ui_file(FIX / "bad-landing.html"):
            self.assertIn(it.get("id"), known, it)


class Ignores(unittest.TestCase):
    def test_ignore_with_reason_is_honoured_and_without_reason_is_not(self):
        issues = validate_ui.audit_ui_file(FIX / "ignored.html")
        ids = by_id(issues)
        self.assertEqual(ids["DC-019"]["level"], "IGNORED")
        self.assertEqual(ids["DC-018"]["level"], "WARN")
        self.assertTrue(any(it["check"] == "Ignore without reason" for it in issues))


class Formats(unittest.TestCase):
    def run_cli(self, fmt):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_ui.py"), "--ui",
                               str(FIX / "bad-landing.html"), "--format", fmt],
                              capture_output=True, text=True, encoding="utf-8")

    def test_json(self):
        data = json.loads(self.run_cli("json").stdout)
        self.assertEqual(len(data), 1)
        self.assertTrue(any(i["id"] == "DC-022" for i in data[0]["issues"]))

    def test_sarif(self):
        data = json.loads(self.run_cli("sarif").stdout)
        self.assertEqual(data["version"], "2.1.0")
        rule_ids = {r["id"] for r in data["runs"][0]["tool"]["driver"]["rules"]}
        for res in data["runs"][0]["results"]:
            self.assertIn(res["ruleId"], rule_ids)

    def test_github(self):
        out = self.run_cli("github").stdout
        self.assertIn("::warning file=", out)
        self.assertIn("title=DC-018 Transition all", out)


class Showcase(unittest.TestCase):
    def test_showcase_pages_have_no_findings(self):
        pages = validate_ui.collect_ui_paths([str(ROOT / "showcase")])
        self.assertGreater(len(pages), 40)
        for page in pages:
            bad = [f"{it.get('id')} {it['detail']}" for it in validate_ui.audit_ui_file(page) if it["level"] in ("WARN", "FAIL")]
            self.assertEqual(bad, [], page.name)


if __name__ == "__main__":
    unittest.main()
