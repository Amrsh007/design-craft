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
COMMANDS = ["brief", "extract", "critique", "audit", "polish", "harden", "stress", "quieter", "bolder"]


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


if __name__ == "__main__":
    unittest.main()
