"""The packaged skill passes its own check, the hook installs with a real path, and scripts leave no
__pycache__ in the skill folder (neutral test notes 3.1, 3.8, 3.9)."""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import install_hooks  # noqa: E402
import package_skill  # noqa: E402


def clean_env() -> dict:
    env = dict(os.environ)
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    env.pop("PYTHONPYCACHEPREFIX", None)
    return env


class PackagePassesItsOwnCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = Path(cls.tmp.name) / "pkg.zip"
        package_skill.build(out)
        with zipfile.ZipFile(out) as z:
            z.extractall(cls.tmp.name)
        cls.skill = Path(cls.tmp.name) / "design-craft"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_skill_check_scores_100_on_the_unpacked_package(self):
        run = subprocess.run([sys.executable, "scripts/validate_ui.py", "--skill"], cwd=self.skill,
                             capture_output=True, text=True, env=clean_env())
        self.assertIn("score 100/100", run.stdout, run.stdout[-800:])
        self.assertNotIn("[FAIL]", run.stdout)

    def test_showcase_paths_in_packaged_docs_exist_in_the_package(self):
        docs = [p for p in self.skill.rglob("*") if p.suffix in {".md", ".mdc"}]
        self.assertTrue(docs)
        for doc in docs:
            for ref in re.findall(r"`((?:\.\./)?showcase/[^`\s,#]*)", doc.read_text(encoding="utf-8")):
                with self.subTest(doc=doc.name, ref=ref):
                    self.assertTrue((self.skill / ref.replace("../", "")).exists(), ref)

    def test_library_pages_link_to_the_live_site_not_missing_pages(self):
        for page in (self.skill / "showcase" / "library").glob("*.html"):
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertNotRegex(text, r"""["']\.\./""")
        self.assertIn(package_skill.LIVE_SITE, (self.skill / "showcase/library/index.html").read_text(encoding="utf-8"))

    def test_package_readme_points_at_files_in_the_package(self):
        text = (self.skill / "README.md").read_text(encoding="utf-8")
        self.assertIn(package_skill.LIVE_SITE, text)
        self.assertNotIn("docs/screenshots", text)


class HookInstaller(unittest.TestCase):
    def test_command_is_absolute_and_points_at_the_hook(self):
        cmd = install_hooks.command("/usr/bin/python3")
        script = cmd.split()[-1].strip("'\"")
        self.assertTrue(Path(script).is_absolute(), cmd)
        self.assertTrue(Path(script).exists(), cmd)
        self.assertNotIn("/absolute/path/to", cmd)

    def test_write_keeps_other_settings_and_does_not_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "settings.json"
            settings.write_text(json.dumps({"theme": "dark", "hooks": {"PostToolUse": [
                {"matcher": "Write", "hooks": [{"type": "command", "command": "other-tool"}]},
                {"matcher": "Write", "hooks": [{"type": "command",
                                                "command": "python3 /absolute/path/to/design-craft/hooks/validate_on_edit.py"}]},
            ]}}), encoding="utf-8")
            for _ in range(2):
                run = subprocess.run([sys.executable, str(ROOT / "scripts" / "install_hooks.py"), "--write", str(settings)],
                                     capture_output=True, text=True, env=clean_env())
                self.assertEqual(run.returncode, 0, run.stderr)
            data = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(data["theme"], "dark")
        commands = [h["command"] for item in data["hooks"]["PostToolUse"] for h in item["hooks"]]
        self.assertIn("other-tool", commands)
        ours = [c for c in commands if "validate_on_edit.py" in c]
        self.assertEqual(len(ours), 1, commands)
        self.assertIn(str(ROOT / "hooks" / "validate_on_edit.py"), ours[0])

    def test_installed_command_runs_the_hook_from_another_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.html"
            page.write_text("<html><body><button style='outline:none'>x</button></body></html>", encoding="utf-8")
            payload = json.dumps({"tool_input": {"file_path": "page.html"}, "cwd": tmp})
            settings = install_hooks.merge({})
            cmd = settings["hooks"]["PostToolUse"][0]["hooks"][0]["command"]
            run = subprocess.run(cmd, shell=True, cwd=tmp, input=payload, capture_output=True, text=True,
                                 env=clean_env())
        self.assertEqual(run.returncode, 2, run.stderr)
        self.assertIn("design-craft found", run.stderr)


class NoBytecodeInTheSkillFolder(unittest.TestCase):
    def test_entry_scripts_turn_off_bytecode_before_importing_siblings(self):
        scripts = ROOT / "scripts"
        siblings = {p.stem for p in scripts.glob("*.py")} | {"dbkit"}
        for path in sorted(scripts.glob("*.py")) + [ROOT / "hooks" / "validate_on_edit.py"]:
            source = path.read_text(encoding="utf-8")
            if "__main__" not in source:
                continue
            tree = ast.parse(source)
            first = None
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = {a.name.split(".")[0] for a in node.names}
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names = {node.module.split(".")[0]}
                else:
                    continue
                if names & siblings and (first is None or node.lineno < first):
                    first = node.lineno
            if first is None:
                continue
            flag = [n.lineno for n in tree.body if isinstance(n, ast.Assign)
                    and ast.unparse(n.targets[0]) == "sys.dont_write_bytecode"]
            with self.subTest(script=path.name):
                self.assertTrue(flag and flag[0] < first, "set sys.dont_write_bytecode before the first sibling import")

    def test_running_scripts_on_a_copy_writes_no_pycache(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "design-craft"
            for part in ("SKILL.md", "scripts", "data", "references", "hooks", "icons"):
                src = ROOT / part
                if src.is_dir():
                    shutil.copytree(src, copy / part, ignore=shutil.ignore_patterns("__pycache__", "build", "pages"))
                else:
                    copy.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, copy / part)
            page = copy / "probe.html"
            page.write_text("<!doctype html><html lang='en'><body><h1>x</h1></body></html>", encoding="utf-8")
            runs = [["scripts/sector_brief.py", "a banking app"],
                    ["scripts/export_design_md.py", "--style", "ember-paper", "--heritage", "ottoman-iznik"],
                    ["scripts/signature_check.py", str(page)],
                    ["scripts/heritage_palette.py", "damascus-umayyad", "--format", "css"]]
            for cmd in runs:
                run = subprocess.run([sys.executable, *cmd], cwd=copy, capture_output=True, text=True, env=clean_env())
                self.assertNotIn("Traceback", run.stderr, cmd)
            payload = json.dumps({"tool_input": {"file_path": str(page)}})
            subprocess.run([sys.executable, str(copy / "hooks" / "validate_on_edit.py")], input=payload,
                           capture_output=True, text=True, env=clean_env())
            caches = [str(p.relative_to(copy)) for p in copy.rglob("__pycache__")]
        self.assertEqual(caches, [])


if __name__ == "__main__":
    unittest.main()
