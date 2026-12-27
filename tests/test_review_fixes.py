"""Regression tests for the validator bugs found in the Dec 26, 2026 review (ROADMAP-v2 B1-B3, B5-B7)."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_ui  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


class ReviewBugs(unittest.TestCase):
    def setUp(self):
        self.issues = {i["id"]: i for i in validate_ui.audit_ui_file(FIX / "review-bugs.html") if i.get("id")}

    def test_b1_placeholder_stats_followed_by_words(self):
        self.assertEqual(self.issues["DC-005"]["level"], "WARN")
        for text in ("10K+ users", "99.9% uptime", "join 10K+ teams", "(99.9%)"):
            with self.subTest(text=text):
                self.assertTrue(validate_ui.AI_SLOP_STATS_RE.search(text))
        for text in ("199.9%", "v10K+1"):
            with self.subTest(text=text):
                self.assertFalse(validate_ui.AI_SLOP_STATS_RE.search(text))

    def test_b2_viewport_blocking_zoom_fails(self):
        self.assertEqual(self.issues["DC-028"]["level"], "FAIL")
        ok = '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=5">'
        self.assertIsNone(validate_ui.VIEWPORT_ZOOM_BLOCK_RE.search(ok))
        self.assertTrue(validate_ui.VIEWPORT_ZOOM_BLOCK_RE.search('<meta name="viewport" content="user-scalable=no">'))

    def test_b3_outline_removed_without_focus_visible_fails(self):
        self.assertEqual(self.issues["DC-002"]["level"], "FAIL")
        self.assertIsNone(validate_ui.OUTLINE_REMOVED_RE.search("a:focus-visible{outline:none}"))

    def test_b5_literal_colours_are_measured(self):
        detail = self.issues["DC-011"]["detail"]
        self.assertEqual(self.issues["DC-011"]["level"], "FAIL")
        self.assertIn("p on the page background", detail)
        self.assertIn("style=", detail)
        self.assertEqual(validate_ui.check_literal_contrast("p{color:#111}.x{color:#fff;background:#1a1a1a}", ""), [])
        # large text needs only 3:1
        self.assertEqual(validate_ui.check_literal_contrast("h1{color:#888;font-size:32px}", ""), [])

    def test_b6_button_height_estimated_from_padding(self):
        self.assertEqual(self.issues["DC-012"]["level"], "FAIL")
        self.assertIn(".btn", self.issues["DC-012"]["detail"])
        good = validate_ui.check_tap_targets(".btn{padding:12px 20px;line-height:1.5}", '<button class="btn">Go</button>')
        self.assertEqual(good[0]["level"], "PASS")
        decor = validate_ui.check_tap_targets(".chip{padding:2px 8px}", '<span class="chip">tag</span>')
        self.assertEqual(decor[0]["level"], "PASS")

    def test_b7_list_survives_a_closed_pipe(self):
        cmd = f'"{sys.executable}" "{ROOT / "scripts" / "heritage_palette.py"}" --list | head -1'
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        self.assertNotIn("BrokenPipe", out.stderr)


if __name__ == "__main__":
    unittest.main()
