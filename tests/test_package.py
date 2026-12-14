"""Checks for the commands, plugin manifest, eval runner and pattern library. Run: python3 -m unittest discover -s tests"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = ["brief", "extract", "adapt", "clarify", "heuristic", "critique", "audit", "polish", "harden", "stress", "quieter", "bolder"]


class Commands(unittest.TestCase):
    def test_each_command_has_frontmatter_and_uses_arguments(self):
        for name in COMMANDS:
            with self.subTest(command=name):
                text = (ROOT / "commands" / f"{name}.md").read_text(encoding="utf-8")
                front = re.match(r"---\n(.*?)\n---\n", text, re.S)
                self.assertIsNotNone(front)
                self.assertRegex(front.group(1), r"(?m)^description: .{20,}")
                self.assertIn("$ARGUMENTS", text)

    def test_files_named_in_commands_exist(self):
        for path in (ROOT / "commands").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            for ref in re.findall(r"(?:references|templates|scripts)/[\w.-]+\.(?:md|py|json)", text):
                with self.subTest(command=path.name, ref=ref):
                    self.assertTrue((ROOT / ref).exists(), ref)

    def test_stress_data_has_both_languages(self):
        data = json.loads((ROOT / "templates" / "stress-data.json").read_text(encoding="utf-8"))
        for key in ("names", "unbroken", "buttons"):
            self.assertIn("ar", data[key])
            self.assertIn("en", data[key])


class Plugin(unittest.TestCase):
    def test_marketplace_points_at_this_repo(self):
        m = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        plugin = m["plugins"][0]
        self.assertEqual(plugin["name"], "design-craft")
        self.assertEqual(plugin["source"], "./")
        for skill in plugin["skills"]:
            self.assertTrue((ROOT / skill / "SKILL.md").exists())
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("PostToolUse", hooks["hooks"])


class Evals(unittest.TestCase):
    def test_runner_scores_paired_outputs(self):
        briefs = json.loads((ROOT / "evals" / "briefs.json").read_text(encoding="utf-8"))["briefs"]
        self.assertEqual(len(briefs), 8)
        self.assertEqual(sum(b["lang"] == "ar" for b in briefs), 3)
        with tempfile.TemporaryDirectory() as tmp:
            first = briefs[0]["id"]
            for side, src in (("with", ROOT / "showcase" / "library" / "states.html"),
                              ("without", ROOT / "tests" / "fixtures" / "bad-landing.html")):
                (Path(tmp) / side / first).mkdir(parents=True)
                shutil.copy(src, Path(tmp) / side / first / "index.html")
            report = Path(tmp) / "report.json"
            res = subprocess.run([sys.executable, str(ROOT / "evals" / "run_eval.py"), "--with", f"{tmp}/with",
                                  "--without", f"{tmp}/without", "--json", str(report)],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(res.returncode, 0, res.stderr)
            rows = json.loads(report.read_text(encoding="utf-8"))
            row = next(r for r in rows if r["id"] == first)
            self.assertGreater(row["with"]["score"], row["without"]["score"])


class Library(unittest.TestCase):
    def test_every_library_page_is_generated_and_linked(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import library_pages  # noqa: E402
        index = (ROOT / "showcase" / "library" / "index.html").read_text(encoding="utf-8")
        for href, *_ in library_pages.all_pages():
            with self.subTest(page=href):
                self.assertTrue((ROOT / "showcase" / "library" / href).exists())
                self.assertIn(f'href="{href}"', index)

    def test_tv_page_has_one_roving_focus_and_safe_margin(self):
        page = (ROOT / "showcase" / "library" / "tv.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('tabindex="-1"'), 8)
        self.assertIn("scale(1.05)", page)
        self.assertIn("prefers-reduced-motion", page)

    def test_overlays_use_the_browser_not_scripts(self):
        page = (ROOT / "showcase" / "library" / "overlays.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('command="show-modal">'), 2)
        self.assertEqual(page.count('<form method="dialog">'), 2)
        self.assertIn('popovertarget="rowMenu"', page)
        self.assertIn('<details name="faq"', page)
        self.assertIn("@starting-style", page)
        self.assertIn("autofocus", page)  # the safe choice in the confirm dialog gets focus first

    def test_viewers_and_drawers_are_native_dialogs(self):
        index = (ROOT / "showcase" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<dialog class="demo-modal" id="demoModal"', index)
        self.assertIn("showModal()", index)
        self.assertNotIn('role="dialog"', index)
        for demo in sorted((ROOT / "showcase" / "demos").glob("*.html")):
            with self.subTest(demo=demo.name):
                text = demo.read_text(encoding="utf-8")
                self.assertIn('<dialog class="spec-drawer" id="specDrawer"', text)
                self.assertNotIn('<aside class="spec-drawer"', text)


class PlatformReference(unittest.TestCase):
    def test_platform_numbers_match_the_prompts(self):
        ref = (ROOT / "references" / "10-platform-conventions.md").read_text(encoding="utf-8")
        for value in ("44×44 pt", "48×48 dp", "40×40 epx", "28×28 pt", "24×24 px", "66×66 pt", "960×540 dp"):
            self.assertIn(value, ref)
        for prompt in ("system-prompt-en.md", "system-prompt-ar.md"):
            text = (ROOT / "platforms" / prompt).read_text(encoding="utf-8")
            for value in ("`48dp`", "`40epx`", "`1.05×`"):
                self.assertIn(value, text, prompt)


class StyleDials(unittest.TestCase):
    def test_dials_are_wired_through(self):
        ref = (ROOT / "references" / "11-style-dials.md").read_text(encoding="utf-8")
        for dial in ("## Density", "## Motion", "## Character", "prefers-reduced-motion"):
            self.assertIn(dial, ref)
        self.assertIn("Style dials", (ROOT / "templates" / "product-md-template.md").read_text(encoding="utf-8"))
        self.assertIn("11-style-dials.md", (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        for cmd in ("quieter", "bolder"):
            self.assertIn("11-style-dials.md", (ROOT / "commands" / f"{cmd}.md").read_text(encoding="utf-8"))


class ModernCss(unittest.TestCase):
    def test_reference_is_wired_and_dated(self):
        ref = (ROOT / "references" / "12-modern-css.md").read_text(encoding="utf-8")
        for part in ("## Widely available", "## Newly available", "## Limited", "web-features", "@supports",
                     "prefers-reduced-motion", "position-area"):
            self.assertIn(part, ref)
        self.assertIn("12-modern-css.md", (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("12-modern-css.md", (ROOT / "platforms" / "cursor-rule.mdc").read_text(encoding="utf-8"))
        for prompt in ("system-prompt-en.md", "system-prompt-ar.md"):
            self.assertIn("popover", (ROOT / "platforms" / prompt).read_text(encoding="utf-8"), prompt)


if __name__ == "__main__":
    unittest.main()
