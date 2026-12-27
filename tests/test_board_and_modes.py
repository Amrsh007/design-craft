"""generate_design_board.py (workflow step 4) and light + dark for every system (ROADMAP-v2 D5)."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import export_design_md  # noqa: E402
import validate_ui  # noqa: E402


class DesignBoard(unittest.TestCase):
    def build(self, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "board.html"
            run = subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_design_board.py"),
                                  "--title", "Souq Wallet", "--brief", "Arabic personal finance wallet",
                                  "--category", "apps", "--out", str(out), *extra], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            return out.read_text(encoding="utf-8"), validate_ui.audit_ui_file(out)

    def test_board_builds_and_passes_the_audit(self):
        page, issues = self.build()
        self.assertIn("Souq Wallet", page)
        fails = [i for i in issues if i["level"] == "FAIL"]
        self.assertEqual(fails, [], fails)

    def test_count_and_language(self):
        page, _ = self.build("--count", "2", "--lang", "ar")
        self.assertRegex(page, r'<html[^>]*lang="ar"')


class EveryModeOfEverySystem(unittest.TestCase):
    def test_light_and_dark_meet_contrast(self):
        for system in export_design_md.load_systems():
            other = "dark" if system["mode"] == "light" else "light"
            accent = system["tokens"]["--accent"]
            built = export_design_md.with_brand(system, accent, other)
            css = ":root{" + ";".join(f"{k}:{v}" for k, v in built["tokens"].items() if k.startswith("--")) + "}"
            with self.subTest(system=system["id"], mode=other):
                result = validate_ui.check_contrast(css)
                self.assertNotIn("FAIL", [r["level"] for r in result], result)


if __name__ == "__main__":
    unittest.main()
