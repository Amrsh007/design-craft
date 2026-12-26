"""Tests for the Android Compose check (scripts/compose_check.py, export_tokens.py --package).

Run: python3 -m unittest discover -s tests
The Gradle build itself runs in CI (android-compose job): it needs a JDK 17 and the Android SDK.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import compose_check  # noqa: E402
import export_tokens  # noqa: E402

APP = ROOT / "tests" / "android-compose"


class PackageOption(unittest.TestCase):
    def run_export(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "export_tokens.py"), *args],
                              capture_output=True, text=True)

    def test_package_line_written(self):
        r = self.run_export("--style", "ember-paper", "--format", "compose", "--package", "com.example.ui.theme")
        self.assertEqual(r.returncode, 0, r.stderr)
        code = [l for l in r.stdout.splitlines() if l and not l.startswith("//")]
        self.assertEqual(code[0], "package com.example.ui.theme")

    def test_no_package_by_default(self):
        r = self.run_export("--style", "ember-paper", "--format", "compose")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("\npackage ", r.stdout)

    def test_package_needs_compose(self):
        r = self.run_export("--style", "ember-paper", "--format", "swiftui", "--package", "com.example")
        self.assertEqual(r.returncode, 2)

    def test_bad_package_refused(self):
        for bad in ("Com.Example", "com..example", "1com.example", "com.example-app"):
            r = self.run_export("--style", "ember-paper", "--format", "compose", "--package", bad)
            self.assertEqual(r.returncode, 2, bad)


class ComposeCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = compose_check.themes()

    def test_every_style_and_heritage_mode(self):
        styles = len(export_tokens.load_systems())
        palettes = len(json.loads((ROOT / "data" / "heritage-palettes.json").read_text(encoding="utf-8"))["palettes"])
        self.assertEqual(len(self.items), styles + 2 * palettes)

    def test_packages_and_names_unique_and_valid(self):
        packages = [t["package"] for t in self.items]
        self.assertEqual(len(packages), len(set(packages)))
        for t in self.items:
            self.assertRegex(t["package"], export_tokens.KOTLIN_PACKAGE_RE)
            self.assertRegex(t["name"], r"^[A-Z][A-Za-z0-9]*$")
            self.assertIn(f"package {t['package']}\n", t["text"])
            self.assertIn(f"fun {t['name']}Theme(", t["text"])
            self.assertIn(f"object {t['name']}Tokens", t["text"])

    def test_heritage_modes_match_scheme(self):
        for t in self.items:
            scheme = "darkColorScheme(" if t["dark"] else "lightColorScheme("
            self.assertIn(scheme, t["text"], t["id"])

    def test_catalog_lists_every_theme(self):
        text = compose_check.catalog(self.items)
        for t in self.items:
            self.assertIn(f"{t['package']}.{t['name']}Theme(content)", text)
        self.assertEqual(text.count("ThemeEntry(\""), len(self.items))

    def test_write_into_a_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)
            (app / "settings.gradle.kts").write_text("", encoding="utf-8")
            n = compose_check.write(app)
            gen = app / "app" / "src" / "main" / "java" / "com" / "designcraft" / "check" / "generated"
            self.assertEqual(len(list(gen.glob("*/Theme.kt"))), n)
            self.assertTrue((gen / "ThemeCatalog.kt").exists())


class AndroidProject(unittest.TestCase):
    def test_project_files(self):
        for rel in ("settings.gradle.kts", "build.gradle.kts", "gradle.properties", "app/build.gradle.kts",
                    "app/src/main/AndroidManifest.xml", "app/src/main/java/com/designcraft/check/MainActivity.kt"):
            self.assertTrue((APP / rel).exists(), rel)

    def test_generated_sources_ignored(self):
        self.assertIn("app/src/main/java/com/designcraft/check/generated/",
                      (APP / ".gitignore").read_text(encoding="utf-8"))

    def test_warnings_fail_the_build(self):
        self.assertIn("allWarningsAsErrors = true", (APP / "app" / "build.gradle.kts").read_text(encoding="utf-8"))

    def test_ci_builds_the_app(self):
        wf = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn("python scripts/compose_check.py", wf)
        self.assertRegex(wf, re.compile(r"gradle -p tests/android-compose assembleDebug"))


if __name__ == "__main__":
    unittest.main()
