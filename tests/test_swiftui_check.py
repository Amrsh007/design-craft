"""Tests for the SwiftUI check package (scripts/swiftui_check.py).

Run: python3 -m unittest discover -s tests
The Swift build and its tests run in CI (swiftui-macos job): they need a Mac with Xcode 16.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import compose_check  # noqa: E402
import swiftui_check  # noqa: E402

PKG = ROOT / "tests" / "swiftui-macos"


class SwiftUICheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = swiftui_check.themes()

    def test_same_themes_as_android(self):
        self.assertEqual([t["id"] for t in self.items], [t["id"] for t in compose_check.theme_specs()])

    def test_type_names_and_files_unique(self):
        names = [t["name"] for t in self.items]
        files = [t["file"] for t in self.items]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(files), len(set(files)))
        for t in self.items:
            self.assertRegex(t["name"], r"^[A-Z][A-Za-z0-9]*$")
            for suffix in ("Palette", "Type", "Metrics"):
                self.assertIn(f"enum {t['name']}{suffix} {{", t["text"])

    def test_every_top_level_type_is_prefixed(self):
        for t in self.items:
            for decl in re.findall(r"^(?:enum|struct|class|extension|let|var|func) (\w+)", t["text"], re.M):
                self.assertTrue(decl.startswith(t["name"]), f"{t['id']}: {decl}")

    def test_catalog_lists_every_theme(self):
        text = swiftui_check.catalog(self.items)
        self.assertEqual(text.count("t.append(ThemeEntry("), len(self.items))
        for t in self.items:
            self.assertIn(f"{t['name']}Palette.background", text)

    def test_write_into_a_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp)
            (pkg / "Package.swift").write_text("", encoding="utf-8")
            n = swiftui_check.write(pkg)
            gen = pkg / swiftui_check.GENERATED
            self.assertEqual(len(list(gen.glob("*.swift"))), n + 1)


class SwiftPackage(unittest.TestCase):
    def test_package_files(self):
        for rel in ("Package.swift", "Sources/ThemeCheck/ThemeSample.swift",
                    "Tests/ThemeCheckTests/ThemeCheckTests.swift"):
            self.assertTrue((PKG / rel).exists(), rel)

    def test_platforms_match_the_export_note(self):
        manifest = (PKG / "Package.swift").read_text(encoding="utf-8")
        for platform in (".macOS(.v14)", ".iOS(.v17)", ".tvOS(.v17)"):
            self.assertIn(platform, manifest)
        self.assertIn("-warnings-as-errors", manifest)

    def test_generated_sources_ignored(self):
        self.assertIn("Sources/ThemeCheck/Generated/", (PKG / ".gitignore").read_text(encoding="utf-8"))

    def test_ci_builds_and_tests_on_macos(self):
        wf = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn("runs-on: macos-", wf)
        self.assertIn("python scripts/swiftui_check.py", wf)
        self.assertIn("swift test --package-path tests/swiftui-macos", wf)
        self.assertIn("generic/platform=iOS Simulator", wf)


if __name__ == "__main__":
    unittest.main()
