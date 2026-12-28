"""font_links CLI and coverage, render_check without a browser, and the SKILL.md quick start
(neutral test notes 3.7 and 3.8)."""

import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import font_links  # noqa: E402

FONT_LINKS = [sys.executable, str(ROOT / "scripts" / "font_links.py")]


def run(cmd, **kw):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **kw.pop("env", {}))
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120, **kw)


class FontLinks(unittest.TestCase):
    def test_every_recommended_family_is_loaded(self):
        metrics = json.loads((ROOT / "data" / "arabic-font-metrics.json").read_text(encoding="utf-8"))
        recommended = {f["family"] for f in metrics["fonts"]}
        for pair in metrics["pairs"]:
            recommended |= {pair["arabic"], pair["latin"]}
        table = (ROOT / "references" / "07-arabic-rtl.md").read_text(encoding="utf-8")
        families = table.split("### Open-licensed Arabic families", 1)[1].split("\n\n", 1)[0]
        for row in families.splitlines()[3:]:
            cells = [c.strip() for c in row.strip("|").split("|")]
            for cell in (cells[0], cells[2]):
                recommended |= {n.strip() for n in re.sub(r"\(.*?\)", "", cell).split("/") if n.strip()}
        recommended |= {"Cairo", "Alexandria", "El Messiri", "Reem Kufi", "Vazirmatn", "Rubik", "Noto Serif",
                        "EB Garamond", "Jost", "Noto Sans", "Amiri Quran", "Noto Kufi Arabic"}
        missing = sorted(recommended - set(font_links.FONT_WEIGHTS))
        self.assertEqual(missing, [])

    def test_weights_are_sorted_and_in_range(self):
        for name, weights in font_links.FONT_WEIGHTS.items():
            with self.subTest(family=name):
                self.assertEqual(list(weights), sorted(set(weights)))
                self.assertTrue(all(400 <= w <= 800 for w in weights), weights)
        self.assertEqual(font_links.FONT_WEIGHTS["El Messiri"], (400, 500, 600, 700))
        self.assertEqual(font_links.FONT_WEIGHTS["Reem Kufi"], (400, 500, 600, 700))

    def test_help_prints_usage(self):
        res = run([*FONT_LINKS, "--help"])
        self.assertEqual(res.returncode, 0)
        self.assertIn("usage:", res.stdout)

    def test_families_in_link_tags_out(self):
        res = run([*FONT_LINKS, "Cairo", "el messiri", "IBM Plex Sans Arabic"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('<link rel="preconnect" href="https://fonts.googleapis.com">', res.stdout)
        for part in ("family=Cairo:wght@400;500;600;700;800", "family=El+Messiri:wght@400;500;600;700",
                     "family=IBM+Plex+Sans+Arabic:"):
            self.assertIn(part, res.stdout)
        self.assertIn("display=swap", res.stdout)

    def test_css_stack_and_href(self):
        res = run([*FONT_LINKS, "--href", "'Vazirmatn', system-ui, sans-serif"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout.strip(),
                         "https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap")

    def test_unknown_family_is_reported(self):
        res = run([*FONT_LINKS, "Jost", "Ciaro"])
        self.assertEqual(res.returncode, 1)
        self.assertIn("family=Jost", res.stdout)
        self.assertIn("'Ciaro' is not a known Google Font", res.stderr)
        res = run([*FONT_LINKS, "Segoe UI"])
        self.assertEqual(res.returncode, 2)
        self.assertEqual(res.stdout, "")

    def test_list(self):
        res = run([*FONT_LINKS, "--list"])
        self.assertEqual(res.returncode, 0)
        self.assertEqual(len(res.stdout.splitlines()), len(font_links.FONT_WEIGHTS))


class RenderCheckWithoutBrowser(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.page = Path(self.tmp.name) / "page.html"
        self.page.write_text("<!doctype html><html><body><p>x</p></body></html>", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_browser_prints_one_line_and_exits_4(self):
        fake = Path(self.tmp.name) / "fake"
        (fake / "playwright").mkdir(parents=True)
        (fake / "playwright" / "__init__.py").write_text("", encoding="utf-8")
        (fake / "playwright" / "sync_api.py").write_text(textwrap.dedent('''
            class Error(Exception):
                pass

            class _Chromium:
                def launch(self, **kw):
                    raise Error("BrowserType.launch: Executable doesn't exist at /nowhere/chrome")

            class _Session:
                chromium = _Chromium()
                def __enter__(self):
                    return self
                def __exit__(self, *exc):
                    return False

            def sync_playwright():
                return _Session()
        '''), encoding="utf-8")
        res = run([sys.executable, str(ROOT / "scripts" / "render_check.py"), str(self.page)],
                  env={"PYTHONPATH": str(fake)})
        self.assertEqual(res.returncode, 4, res.stderr)
        self.assertNotIn("Traceback", res.stderr)
        lines = res.stderr.strip().splitlines()
        self.assertEqual(len(lines), 1, res.stderr)
        self.assertIn("no browser is available", lines[0])
        self.assertIn("playwright install chromium", lines[0])

    def test_real_playwright_with_an_empty_browser_folder(self):
        try:
            import playwright  # noqa: F401
        except ImportError:
            self.skipTest("Playwright is not installed")
        res = run([sys.executable, str(ROOT / "scripts" / "render_check.py"), str(self.page), "--widths", "375",
                   "--themes", "light"], env={"PLAYWRIGHT_BROWSERS_PATH": str(Path(self.tmp.name) / "none")})
        self.assertEqual(res.returncode, 4, res.stderr[-500:])
        self.assertNotIn("Traceback", res.stderr)


class QuickStart(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "SKILL.md").read_text(encoding="utf-8")

    def test_quick_start_names_real_scripts_in_order(self):
        block = re.search(r"## Quick Start[^\n]*\n(.+?)\n\n", self.text, re.S)
        self.assertIsNotNone(block)
        scripts = re.findall(r"scripts/[\w]+\.py", block.group(1))
        self.assertEqual(scripts[0], "scripts/sector_brief.py")
        self.assertEqual(scripts[-2:], ["scripts/validate_ui.py", "scripts/signature_check.py"])
        for script in scripts:
            self.assertTrue((ROOT / script).exists(), script)

    def test_agent_with_nobody_to_ask_writes_assumptions(self):
        self.assertRegex(self.text, r"nobody to ask, state assumptions in `PRODUCT\.md` and go on")


if __name__ == "__main__":
    unittest.main()
