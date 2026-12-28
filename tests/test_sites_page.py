"""The real sites page (ROADMAP-v3 V1): every measured site drawn in its measured design."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sites_page  # noqa: E402
from dbkit import colors as C  # noqa: E402


class SitesPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = sites_page.load_specs()
        cls.page = sites_page.render()

    def test_every_measured_site_has_a_specimen(self):
        self.assertGreaterEqual(len(self.specs), 100)
        for sp in self.specs:
            self.assertIn(f'id="site-{sp["id"]}"', self.page)

    def test_specimen_text_is_readable(self):
        for sp in self.specs:
            ratio = C.contrast(C.parse(sp["ink"])[0], C.parse(sp["bg"])[0])
            self.assertGreaterEqual(ratio, 4.5, sp["id"])
            ratio = C.contrast(C.parse(sp["accent_ink"])[0], C.parse(sp["accent"])[0])
            self.assertGreaterEqual(ratio, 3.0, sp["id"])

    def test_specimens_differ(self):
        looks = {(sp["bg"], sp["accent"], sp["radius"], sp["font"]) for sp in self.specs}
        self.assertGreater(len(looks), len(self.specs) * 0.9)

    def test_one_band_per_sector_and_reports_linked(self):
        sectors = {sp["sector"] for sp in self.specs}
        self.assertEqual(len(re.findall(r'class="sector-reg registers"', self.page)), len(sectors))
        self.assertIn("intelligence/reports.html#", self.page)

    def test_home_has_the_band(self):
        home = (ROOT / "showcase" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="sites.html"', home)
        self.assertIn('class="sites-band"', home)


if __name__ == "__main__":
    unittest.main()
