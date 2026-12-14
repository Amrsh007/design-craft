"""Tests for the design-intelligence showcase pages."""

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import intelligence_pages  # noqa: E402
from dbkit import db  # noqa: E402
from validate_ui import audit_ui_file  # noqa: E402


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.count = intelligence_pages.generate_all(cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_all_sections_have_a_page(self):
        self.assertEqual(self.count, 12)
        self.assertEqual(len(intelligence_pages.SECTIONS), 17)
        for href, *_ in intelligence_pages.SECTIONS:
            target = href.split("#")[0]
            path = (self.out / target) if not target.startswith("..") else (ROOT / "showcase" / target[3:])
            self.assertTrue(path.exists(), href)
            if "#" in href:
                self.assertIn(f'id="{href.split("#")[1]}"', self.read(target))

    def test_directory_lists_every_site_and_reports_exist(self):
        directory, reports = self.read("directory.html"), self.read("reports.html")
        sites = db.load_sites()
        self.assertEqual(directory.count("<tr data-item"), len(sites))
        ids = set(re.findall(r'<article class="card report" id="([^"]+)"', reports))
        self.assertEqual(ids, {s["id"] for s in sites})
        for name in intelligence_pages.PAGES:
            for target in re.findall(r'href="reports\.html#([^"]+)"', self.read(name)):
                self.assertIn(target, ids, name)

    def test_measured_pages_show_only_measured_systems(self):
        measured = [s for s in db.load_sites() if s["analysis"]["depth"] == "measured"]
        self.assertEqual(self.read("systems.html").count("<tr data-item"), len(measured))
        self.assertIn("Unavailable", self.read("reports.html"))

    def test_pages_pass_the_ui_audit(self):
        for name in intelligence_pages.PAGES:
            issues = [i for i in audit_ui_file(self.out / name) if i["level"] in ("FAIL", "WARN")]
            self.assertEqual(issues, [], name)

    def test_no_third_party_assets(self):
        for name in intelligence_pages.PAGES:
            page = self.read(name)
            self.assertNotRegex(page, r"<img\b")
            self.assertNotRegex(page, r"@font-face")

    def test_committed_pages_are_up_to_date(self):
        for name in intelligence_pages.PAGES:
            self.assertEqual(self.read(name), (ROOT / "showcase/intelligence" / name).read_text(encoding="utf-8"),
                             f"showcase/intelligence/{name} is stale: run python3 scripts/build_showcase.py")


if __name__ == "__main__":
    unittest.main()
