"""Smoke tests for the exporters, the style search and the icon kit. Run: python3 -m unittest discover -s tests"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import export_tokens  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class Exporters(unittest.TestCase):
    def test_every_style_exports_to_every_format(self):
        systems = export_tokens.load_systems()
        self.assertEqual(len(systems), 35)
        for s in systems:
            data = export_tokens.gather(s)
            for fmt, writer in export_tokens.WRITERS.items():
                with self.subTest(style=s["id"], fmt=fmt):
                    out = writer(data)
                    self.assertGreater(len(out), 200)
                    self.assertNotIn("None", out)
                    if fmt == "dtcg":
                        tokens = json.loads(out)
                        self.assertEqual(tokens["color"]["accent"]["$type"], "color")

    def test_flutter_colours_are_argb(self):
        out = export_tokens.to_flutter(export_tokens.gather(export_tokens.load_systems()[0]))
        self.assertRegex(out, r"Color\(0x[0-9A-F]{8}\)")

    def test_translucent_line_keeps_alpha(self):
        self.assertEqual(export_tokens.argb_hex("rgba(255,255,255,0.10)"), "0x1AFFFFFF")
        self.assertEqual(export_tokens.css_hex("rgba(255,255,255,0.10)"), "#FFFFFF1A")


class StyleSearch(unittest.TestCase):
    def test_english_and_arabic_queries(self):
        self.assertIn("fintech", run(SCRIPTS / "query_styles.py", "bank").stdout)
        self.assertEqual(run(SCRIPTS / "query_styles.py", "بنك").returncode, 0)

    def test_random_draw_is_repeatable(self):
        a = run(SCRIPTS / "query_styles.py", "--random", "4", "--seed", "11", "--json").stdout
        b = run(SCRIPTS / "query_styles.py", "--random", "4", "--seed", "11", "--json").stdout
        self.assertEqual(a, b)
        self.assertEqual(len({x["id"] for x in json.loads(a)}), 4)


class IconKit(unittest.TestCase):
    def test_svg_kit_without_optional_png_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = run(SCRIPTS / "app_icon_kit.py", "--svg", ROOT / "icons" / "lucide" / "star.svg",
                      "--bg", "#1F5D3A", "--out", tmp, "--name", "Test")
            self.assertEqual(res.returncode, 0, res.stderr)
            for name in ("favicon.svg", "icon-maskable.svg", "site.webmanifest", "head-tags.html"):
                self.assertTrue((Path(tmp) / name).exists(), name)
            manifest = json.loads((Path(tmp) / "site.webmanifest").read_text(encoding="utf-8"))
            self.assertTrue(any(i.get("purpose") == "maskable" for i in manifest["icons"]))


class Hook(unittest.TestCase):
    def test_hook_reports_findings_with_exit_2(self):
        payload = json.dumps({"tool_input": {"file_path": str(ROOT / "tests" / "fixtures" / "bad-landing.html")}})
        res = subprocess.run([sys.executable, str(ROOT / "hooks" / "validate_on_edit.py")], input=payload,
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(res.returncode, 2)
        self.assertIn("DC-022", res.stderr)

    def test_hook_ignores_other_files(self):
        payload = json.dumps({"tool_input": {"file_path": str(ROOT / "README.md")}})
        res = subprocess.run([sys.executable, str(ROOT / "hooks" / "validate_on_edit.py")], input=payload,
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
