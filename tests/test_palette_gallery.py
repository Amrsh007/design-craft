"""Tests for the palette gallery (scripts/palette_gallery.py -> showcase/palettes.html).

Run: python3 -m unittest discover -s tests
"""

import html
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import heritage_palette  # noqa: E402
import palette_gallery  # noqa: E402
import validate_ui  # noqa: E402
from palette import hexa  # noqa: E402


class PaletteGallery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "palettes.html"
        palette_gallery.generate(cls.path)
        cls.page = cls.path.read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_palette_is_on_the_page(self):
        for p in heritage_palette.load():
            with self.subTest(palette=p["id"]):
                self.assertIn(f'id="pal-{p["id"]}"', self.page)
                self.assertIn(f'data-kind="{p["kind"]}"', self.page)
                self.assertIn(p["name_ar"], self.page)
        self.assertEqual(self.page.count('<article class="pal-card"'), len(heritage_palette.load()))

    def test_numbers_come_from_the_solver(self):
        p = heritage_palette.load()[0]
        sets, _ = heritage_palette.build(p["id"])
        card = self.page[self.page.find(f'id="pal-{p["id"]}"'):]
        card = card[:card.find("</article>")]
        for theme, pre in (("light", "l"), ("dark", "d")):
            for token in heritage_palette.ORDER:
                self.assertIn(f"--{pre}-{token}:{hexa(sets[theme][token])}", card)

    def test_language_and_direction(self):
        self.assertRegex(self.page, r'<html lang="(en|ar)" dir="(ltr|rtl)"')
        self.assertIn("function applyLang", self.page)  # the shell's toggle flips lang and dir together
        self.assertIn("setAttribute('dir'", self.page)
        self.assertIn('[data-theme="dark"] .pal-card', self.page)
        # Every hex shown as text is isolated left-to-right, so it reads the same in Arabic.
        shown = re.findall(r">(#[0-9A-F]{6})</", self.page)
        wrapped = re.findall(r'<bdi dir="ltr" class="mono tok-hex">(#[0-9A-F]{6})</bdi>', self.page)
        self.assertTrue(shown)
        self.assertEqual(len(shown), len(wrapped))
        # The Arabic version of the page passes the RTL rules too.
        ar = self.page.replace('<html lang="en" dir="ltr"', '<html lang="ar" dir="rtl"', 1)
        ar_path = Path(self.tmp.name) / "palettes-ar.html"
        ar_path.write_text(ar, encoding="utf-8")
        bad = [it for it in validate_ui.audit_ui_file(ar_path) if it["level"] in ("WARN", "FAIL")]
        self.assertEqual(bad, [])

    def test_generator_is_deterministic(self):
        self.assertEqual(palette_gallery.render(), palette_gallery.render())
        self.assertEqual(palette_gallery.render(), self.page)

    def test_every_palette_passes_in_both_themes(self):
        for p in heritage_palette.load():
            with self.subTest(palette=p["id"]):
                sets, _ = heritage_palette.build(p["id"])
                verdict = validate_ui.check_contrast(heritage_palette.to_css(sets, p["id"]))[0]
                self.assertEqual(verdict["level"], "PASS", verdict["detail"])
                for theme in ("light", "dark"):
                    self.assertNotIn(hexa(sets[theme]["ink"]), ("#000000", "#FFFFFF"))

    def test_page_passes_the_ui_audit(self):
        issues = validate_ui.audit_ui_file(self.path)
        bad = [f'{it.get("id")} {it["check"]}: {it["detail"]}' for it in issues if it["level"] in ("WARN", "FAIL")]
        self.assertEqual(bad, [])
        self.assertEqual(validate_ui.quality_score(issues), 100)

    def test_committed_page_is_current(self):
        committed = ROOT / "showcase" / "palettes.html"
        self.assertTrue(committed.exists())
        self.assertEqual(committed.read_text(encoding="utf-8"), self.page,
                         "showcase/palettes.html is stale: run python3 scripts/build_showcase.py")


class GalleryNavigation(unittest.TestCase):
    def test_every_page_with_the_global_nav_links_the_gallery(self):
        showcase = ROOT / "showcase"
        pages = [p for p in showcase.rglob("*.html") if 'nav class="cat-bar"' in p.read_text(encoding="utf-8")]
        self.assertGreater(len(pages), 10)
        for page in pages:
            text = page.read_text(encoding="utf-8")
            depth = len(page.relative_to(showcase).parts) - 1
            with self.subTest(page=str(page.relative_to(showcase))):
                self.assertIn(f'href="{"../" * depth}palettes.html"', text)
        gallery = (showcase / "palettes.html").read_text(encoding="utf-8")
        self.assertIn('href="palettes.html" aria-current="page"', gallery)
        self.assertIn('href="index.html"', gallery)  # back to the overview


class GalleryReview(unittest.TestCase):
    """Fixes from opening the page in a real browser (light, dark, Arabic, English, 500 px)."""

    def setUp(self):
        self.page = (ROOT / "showcase" / "palettes.html").read_text(encoding="utf-8")
        self.data = json.loads((ROOT / "data" / "heritage-palettes.json").read_text(encoding="utf-8"))["palettes"]

    def test_rules_and_reasons_have_arabic(self):
        for p in self.data:
            with self.subTest(palette=p["id"]):
                self.assertTrue(p.get("rule_ar"))
                self.assertIn(f'data-ar="{html.escape(p["rule_ar"])}"', self.page)
                if p.get("breaks_60_30_10"):
                    self.assertTrue(p.get("breaks_60_30_10_ar"))

    def test_ornament_strip_only_when_the_source_has_one(self):
        for p in self.data:
            card = self.page.split(f'id="pal-{p["id"]}"', 1)[1].split("</article>", 1)[0]
            with self.subTest(palette=p["id"]):
                self.assertEqual('class="demo-orn"' in card, bool(p["light"].get("ornament")))

    def test_table_spans_the_card_and_arabic_headers_use_the_ui_font(self):
        self.assertIn("grid-template-columns: minmax(0, 1fr)", self.page)
        self.assertIn(":lang(ar) .index-table thead th { font-family: var(--font-ui)", self.page)


if __name__ == "__main__":
    unittest.main()

