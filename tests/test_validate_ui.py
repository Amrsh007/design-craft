"""Unit tests for validate_ui.py rules. Run: python3 -m unittest discover -s tests"""

import json
import re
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


class ScoreAndApca(unittest.TestCase):
    def test_score_weights(self):
        issues = [{"level": "FAIL"}, {"level": "WARN"}, {"level": "WARN"}, {"level": "PASS"}, {"level": "IGNORED"}]
        self.assertEqual(validate_ui.quality_score(issues), 100 - 15 - 8)
        self.assertEqual(validate_ui.quality_score([{"level": "FAIL"}] * 9), 0)

    def test_apca_reference_values(self):
        self.assertAlmostEqual(validate_ui.apca_lc((0, 0, 0), (255, 255, 255)), 106.04, places=1)
        self.assertAlmostEqual(validate_ui.apca_lc((255, 255, 255), (0, 0, 0)), -107.88, places=1)
        self.assertAlmostEqual(validate_ui.apca_lc((136, 136, 136), (255, 255, 255)), 63.06, places=1)
        self.assertEqual(validate_ui.apca_lc((200, 200, 200), (200, 200, 200)), 0.0)

    def test_contrast_pass_names_weakest_apca_pair(self):
        css = ":root{--bg:#ffffff;--ink:#111111;--muted:#6b6b6b;--accent:#1f5d3a;--accent-ink:#ffffff}"
        detail = validate_ui.check_contrast(css)[0]["detail"]
        self.assertIn("lowest APCA Lc", detail)
        self.assertIn("--muted on --bg", detail)

    def test_quiet_text_token_is_checked_only_when_used_as_text(self):
        tokens = ":root{--bg:#f6f6f4;--surface:#fdfdfc;--ink:#18181a;--muted:#5c5d62;--faint:#a5a7ad}"
        self.assertEqual(validate_ui.check_contrast(tokens)[0]["level"], "PASS")
        failing = validate_ui.check_contrast(tokens + ".tag{color:var(--faint)}")[0]
        self.assertEqual(failing["level"], "FAIL")
        self.assertIn("--faint on --bg", failing["detail"])
        self.assertIn("quiet text", failing["detail"])
        fixed = tokens.replace("#a5a7ad", "#696b72") + ".tag{color:var(--faint)}"
        self.assertEqual(validate_ui.check_contrast(fixed)[0]["level"], "PASS")


class Showcase(unittest.TestCase):
    def test_showcase_pages_have_no_findings(self):
        pages = validate_ui.collect_ui_paths([str(ROOT / "showcase")])
        self.assertGreater(len(pages), 40)
        for page in pages:
            bad = [f"{it.get('id')} {it['detail']}" for it in validate_ui.audit_ui_file(page) if it["level"] in ("WARN", "FAIL")]
            self.assertEqual(bad, [], page.name)

    def test_showcase_secondary_text_reaches_apca_60(self):
        # Every page's weakest --ink/--muted pair, in every theme, stays at APCA Lc 60 or more.
        for page in validate_ui.collect_ui_paths([str(ROOT / "showcase")]):
            for item in validate_ui.audit_ui_file(page):
                found = re.search(r"lowest APCA Lc (\d+) for (\S+ on \S+(?: \[\w+\])?)", item.get("detail", ""))
                if found:
                    self.assertGreaterEqual(int(found.group(1)), validate_ui.APCA_MIN_LC, f"{page.name}: {found.group(2)}")


if __name__ == "__main__":
    unittest.main()
