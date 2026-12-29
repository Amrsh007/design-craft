"""export_design_md.py: palette sources without a style, no borrowed product copy, Arabic pairs,
one source for radii, and light + dark in one file (NOTES 3.3)."""

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import arabic_size  # noqa: E402
import export_design_md as E  # noqa: E402
from heritage_palette import build as build_heritage  # noqa: E402
from palette import hexa  # noqa: E402


def export(*args):
    return subprocess.run([sys.executable, str(SCRIPTS / "export_design_md.py"), *args],
                          capture_output=True, text=True, encoding="utf-8")


def yaml_block(text: str) -> str:
    return text.split("---", 2)[1]


class PaletteWithoutStyle(unittest.TestCase):
    def test_heritage_alone_works(self):
        out = export("--heritage", "sand-sky")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('background: "#F6F1E7"', out.stdout)
        self.assertIn("**Palette source:** Sand & Sky", out.stdout)
        self.assertNotIn("Style system", out.stdout)
        self.assertIn("**Defaults:**", out.stdout)
        self.assertIn("Source: Sand & Sky", out.stdout)

    def test_brand_alone_works_and_nothing_at_all_is_an_error(self):
        self.assertEqual(export("--brand", "#1F7A6D").returncode, 0)
        self.assertEqual(export().returncode, 2)
        self.assertEqual(export("--heritage", "sand-sky", "--take", "type").returncode, 2)  # --take needs --style
        self.assertEqual(export("--heritage", "sand-sky", "--style", "plain-press", "--take", "colour").returncode, 2)


class NoBorrowedCopy(unittest.TestCase):
    def test_style_parts_only_what_was_asked(self):
        out = export("--heritage", "sand-sky", "--style", "plain-press").stdout
        style = next(s for s in E.load_systems() if s["id"] == "plain-press")
        for copy in ("click audio", "Built for", "trend book", "**Mood:**", style["summary_en"]):
            self.assertNotIn(copy, out)
        self.assertIn('fontFamily: "Instrument Sans"', out)  # type was taken
        self.assertIn("taken: type, shape, space, motion", out)
        typed = export("--heritage", "sand-sky", "--style", "plain-press", "--take", "type").stdout
        self.assertIn("card: 12px", typed)  # shape is the default, not the style's 0px
        self.assertIn("**Defaults:** shape, space, motion", typed)
        copied = export("--heritage", "sand-sky", "--style", "plain-press", "--take", "type,copy").stdout
        self.assertIn("trend book", copied)
        self.assertIn("**Built for:** brand-icon-kit", copied)

    def test_a_style_alone_still_exports_as_itself(self):
        out = export("--style", "quiet-ledger").stdout
        self.assertIn("Calm billing", out)
        self.assertIn("**Built for:**", out)


class ArabicFamilies(unittest.TestCase):
    def test_arabic_palette_adds_an_arabic_family_with_its_latin_pair(self):
        out = export("--heritage", "mamluk-cairo")
        self.assertIn("Arabic families added", out.stderr)
        table = arabic_size.load_table()
        scale = arabic_size.recommend(arabic_size.lookup(table, "IBM Plex Sans", "latin_x_em"),
                                      arabic_size.lookup(table, "IBM Plex Sans Arabic", "arabic_body_em"))["scale"]
        self.assertIn('body-ar:\n    fontFamily: "IBM Plex Sans Arabic"\n    fontSize: "%dpx"' % round(16 * scale), out.stdout)
        self.assertIn("`'IBM Plex Sans Arabic', 'IBM Plex Sans', system-ui, sans-serif`", out.stdout)
        self.assertNotIn("body-ar", export("--heritage", "mamluk-cairo", "--lang", "en").stdout)
        self.assertNotIn("body-ar", export("--heritage", "sand-sky").stdout)

    def test_serif_body_gets_a_naskh_and_unknown_pairs_say_default(self):
        out = export("--heritage", "sand-sky", "--style", "plain-press", "--lang", "ar").stdout
        self.assertIn('fontFamily: "Noto Naskh Arabic"', out)  # Instrument Serif body
        self.assertIn("Instrument Serif is not in the measured table, so the default", out)
        self.assertIn("1.1x", out)


class RadiiAgree(unittest.TestCase):
    def test_every_style_has_one_set_of_radius_numbers(self):
        for s in E.load_systems():
            with self.subTest(style=s["id"]):
                out = export("--style", s["id"]).stdout
                card = int(re.search(r"^  card: (\d+)px$", out, re.M).group(1))
                inner = int(re.search(r"^  inner: (\d+)px$", out, re.M).group(1))
                self.assertIn(f"- **Radii:** card {card}px, inner {inner}px", out)
                self.assertNotIn("R_outer", out)
                self.assertLessEqual(inner, card)
                if card:
                    self.assertIn(f"{inner}px = max(4px, {card}px - {card - inner}px)", out)

    def test_quiet_ledger_no_longer_contradicts_itself(self):
        out = export("--style", "quiet-ledger", "--heritage", "sand-sky").stdout
        self.assertIn("card 22px, inner 16px", out)
        self.assertNotIn("24px", out.split("## Shapes", 1)[1].split("##", 1)[0])


class LightAndDark(unittest.TestCase):
    def test_palette_exports_both_modes(self):
        sets = build_heritage("mamluk-cairo")[0]
        out = export("--heritage", "mamluk-cairo", "--lang", "en").stdout
        self.assertIn(f'background: "{hexa(sets["light"]["bg"])}"', out)
        self.assertIn(f'background-dark: "{hexa(sets["dark"]["bg"])}"', out)
        self.assertIn('backgroundColor: "{colors.primary-dark}"', out)
        self.assertIn("| background | ", out)
        dark = export("--heritage", "mamluk-cairo", "--lang", "en", "--mode", "dark").stdout
        self.assertIn(f'background: "{hexa(sets["dark"]["bg"])}"', dark)
        self.assertIn(f'background-light: "{hexa(sets["light"]["bg"])}"', dark)

    def test_style_alone_builds_its_other_mode_from_its_accent(self):
        out = export("--style", "ember-paper").stdout
        self.assertIn("background-dark:", out)
        self.assertIn("**Mode:** light; dark colours carry the `-dark` suffix.", out)


class Template(unittest.TestCase):
    def test_lint_is_optional_and_the_template_knows_both_modes_and_arabic(self):
        text = (ROOT / "templates" / "design-md-template.md").read_text(encoding="utf-8")
        self.assertIn("is optional", text)
        self.assertNotIn("format is checked by", text)
        self.assertIn("background-dark", text)
        self.assertIn("body-ar", text)


if __name__ == "__main__":
    unittest.main()
