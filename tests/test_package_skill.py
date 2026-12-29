"""The light skill package (ROADMAP-v2 D3)."""

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import package_skill  # noqa: E402


class LightPackage(unittest.TestCase):
    def test_package_is_small_and_has_what_agents_need(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pkg.zip"
            count, mb = package_skill.build(out)
            names = zipfile.ZipFile(out).namelist()
        self.assertLess(mb, package_skill.LIMIT_MB)
        for need in ("design-craft/SKILL.md", "design-craft/scripts/validate_ui.py",
                     "design-craft/references/19-signature.md", "design-craft/data/heritage-palettes.json"):
            self.assertIn(need, names)
        self.assertIn("design-craft/showcase/library/index.html", names)
        self.assertFalse(any(n.startswith("design-craft/showcase/") and "/showcase/library/" not in n
                             for n in names), "only showcase/library/ ships")
        for skip in ("tests/", "evals/", "data/build/", "__pycache__"):
            self.assertFalse(any(skip in n for n in names), skip)


if __name__ == "__main__":
    unittest.main()
