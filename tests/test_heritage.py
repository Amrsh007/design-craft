"""Tests for heritage palettes, the Arabic size rule, DC-029/DC-030 and platform motion in the exports.

Run: python3 -m unittest discover -s tests
"""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import arabic_size  # noqa: E402
import export_tokens  # noqa: E402
import heritage_palette  # noqa: E402
import validate_ui  # noqa: E402
from palette import hexa, to_oklch  # noqa: E402


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8")


class HeritagePalettes(unittest.TestCase):
    def test_every_palette_passes_contrast_in_both_themes(self):
        for p in heritage_palette.load():
            with self.subTest(palette=p["id"]):
                sets, _ = heritage_palette.build(p["id"])
                verdict = validate_ui.check_contrast(heritage_palette.to_css(sets, p["id"]))[0]
                self.assertEqual(verdict["level"], "PASS", verdict["detail"])
                for theme in ("light", "dark"):
                    self.assertNotIn(hexa(sets[theme]["ink"]), ("#000000", "#FFFFFF"))  # 02 §1: no pure black or white ink

    def test_every_dark_ground_is_a_tinted_near_black(self):
        """references/02 §3: the dark canvas sits at OKLCH L 0.14-0.24 with chroma at most 0.04."""
        lo, hi = heritage_palette.DARK_CANVAS_L
        self.assertEqual((lo, hi, heritage_palette.DARK_CANVAS_C), (0.14, 0.24, 0.04))
        doc = (ROOT / "references" / "02-color-type-darkmode.md").read_text(encoding="utf-8")
        self.assertIn("oklch(0.14–0.24 L, chroma ≤ 0.04)", doc)
        for p in heritage_palette.load():
            with self.subTest(palette=p["id"]):
                for colour in ([p["dark_bg"]] if p.get("dark_bg") else []):  # the data itself
                    big_l, c, _ = to_oklch(heritage_palette.rgb(colour))
                    self.assertTrue(lo <= big_l <= hi and c <= 0.04, f"dark_bg {colour}: L {big_l:.3f} C {c:.3f}")
                sets, notes = heritage_palette.build(p["id"])  # and what the generator writes
                big_l, c, _ = to_oklch(sets["dark"]["bg"])
                self.assertTrue(lo <= big_l <= hi and c <= 0.04, f"--bg {hexa(sets['dark']['bg'])}: L {big_l:.3f} C {c:.3f}")
                self.assertFalse([n for n in notes if "colour field" in n])

    def test_a_saturated_dark_is_moved_into_the_canvas_bound(self):
        canvas, moved = heritage_palette.dark_canvas(heritage_palette.rgb("#12355B"))
        big_l, c, h = to_oklch(canvas)
        self.assertTrue(moved)
        self.assertLessEqual(big_l, 0.24)
        self.assertLessEqual(c, 0.04)
        self.assertLess(abs(h - to_oklch(heritage_palette.rgb("#12355B"))[2]), 3)  # hue kept
        self.assertEqual(heritage_palette.dark_canvas(heritage_palette.rgb("#141A2B")), (heritage_palette.rgb("#141A2B"), False))

    def test_brand_palette_dark_ground_meets_the_bound(self):
        for brand in ("#1F7A6D", "#E11D48", "#2563EB"):
            grounds = re.findall(r"--bg:\s*(#[0-9A-Fa-f]{6})", run(SCRIPTS / "palette.py", brand).stdout)
            big_l, c, _ = to_oklch(heritage_palette.rgb(grounds[1]))  # light first, then dark
            self.assertTrue(0.14 <= big_l <= 0.24 and c <= 0.04, f"{brand}: {grounds[1]}")

    def test_changed_colours_keep_their_hue(self):
        for p in heritage_palette.load():
            sets, _ = heritage_palette.build(p["id"])
            light = sets["light"]
            for token, source in (("accent-2", p["light"]["accent-2"]), ("accent-text", p["light"]["primary"])):
                src = heritage_palette.rgb(source)
                if hexa(light[token]) == hexa(src):
                    continue
                with self.subTest(palette=p["id"], token=token):
                    h1, h2 = to_oklch(src)[2], to_oklch(light[token])[2]
                    self.assertLess(min(abs(h1 - h2), 360 - abs(h1 - h2)), 6.0)

    def test_data_is_complete(self):
        data = json.loads((ROOT / "data" / "heritage-palettes.json").read_text(encoding="utf-8"))
        ids = [p["id"] for p in data["palettes"]]
        self.assertEqual(len(ids), len(set(ids)))
        for p in data["palettes"]:
            with self.subTest(palette=p["id"]):
                for key in ("bg", "ink", "primary", "accent-2"):
                    self.assertIn(key, p["light"])
                self.assertTrue(p["name_ar"] and p["rule"])
                self.assertTrue((ROOT / "references" / "17-palette-sources.md").read_text(encoding="utf-8").count(f"`{p['id']}`"))

    def test_mix_only_warns(self):
        self.assertEqual(heritage_palette.check_mix([60, 30, 10])["level"], "PASS")
        self.assertEqual(heritage_palette.check_mix([50, 30, 20])["level"], "WARN")
        self.assertEqual(heritage_palette.check_mix([50, 30, 10])["level"], "FAIL")  # does not add up
        out = run(SCRIPTS / "heritage_palette.py", "ottoman-iznik", "--mix", "50,25,25")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("WARN", out.stderr)

    def test_cli(self):
        self.assertEqual(run(SCRIPTS / "heritage_palette.py", "--list").returncode, 0)
        self.assertEqual(run(SCRIPTS / "heritage_palette.py", "nowhere").returncode, 2)
        rep = run(SCRIPTS / "heritage_palette.py", "sand-sky", "--format", "report")
        self.assertEqual(rep.returncode, 0, rep.stderr)
        self.assertIn("validate_ui: PASS", rep.stdout)


class HeritageExports(unittest.TestCase):
    def test_heritage_colours_reach_every_format(self):
        base = export_tokens.gather(export_tokens.load_systems()[0])
        sets, _ = heritage_palette.build("ottoman-iznik")
        for mode in ("light", "dark"):
            d = export_tokens.with_heritage(base, "ottoman-iznik", mode)
            with self.subTest(mode=mode):
                self.assertEqual(d["colors"]["background"], hexa(sets[mode]["bg"]))
                self.assertEqual(d["colors"]["accent"], hexa(sets[mode]["accent"]))
                self.assertEqual(d["type"], base["type"])
                for fmt, writer in export_tokens.WRITERS.items():
                    self.assertNotIn("None", writer(d), fmt)
        self.assertEqual(run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--heritage", "nowhere").returncode, 2)
        both = run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--heritage", "sand-sky", "--brand", "#1F7A6D")
        self.assertEqual(both.returncode, 2)

    def test_design_md_names_the_source(self):
        out = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--heritage", "sand-sky", "--mode", "light")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("**Palette source:** Sand & Sky", out.stdout)
        self.assertIn('background: "#F6F1E7"', out.stdout)

    def test_native_exports_use_platform_motion(self):
        d = export_tokens.gather(export_tokens.load_systems()[0])
        self.assertIn("CubicBezierEasing(0.2f, 0f, 0f, 1f)", export_tokens.to_compose(d))
        self.assertIn("Cubic(0.05, 0.7, 0.1, 1.0)", export_tokens.to_flutter(d))
        swift = export_tokens.to_swiftui(d)
        self.assertIn("Animation.smooth(duration:", swift)
        self.assertIn("static let brand = Animation.timingCurve(", swift)
        self.assertIn("needs iOS 17", swift)
        flutter = export_tokens.to_flutter(d)
        self.assertIn("static const double radiusCard", flutter)  # an int const fails BorderRadius.circular()


class ArabicSize(unittest.TestCase):
    def test_maths(self):
        self.assertEqual(arabic_size.recommend(None, None)["scale"], 1.10)
        self.assertEqual(arabic_size.recommend(0.546, 0.5)["scale"], 1.09)
        capped = arabic_size.recommend(0.536, 0.349)
        self.assertEqual(capped["scale"], 1.20)
        self.assertTrue(capped["clamped"])
        self.assertEqual(arabic_size.recommend(0.5, 0.5)["scale"], 1.05)

    def test_every_listed_pair_lands_in_range(self):
        table = arabic_size.load_table()
        for pair in table["pairs"]:
            r = arabic_size.recommend(arabic_size.lookup(table, pair["latin"], "latin_x_em"),
                                      arabic_size.lookup(table, pair["arabic"], "arabic_body_em"))
            with self.subTest(pair=pair):
                self.assertEqual(r["basis"], "measured")
                self.assertTrue(arabic_size.in_range(r["scale"]))

    def test_cli(self):
        out = run(SCRIPTS / "arabic_size.py", "--arabic", "Cairo", "--latin", "Inter", "--format", "css")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("--ar-scale: 1.09", out.stdout)
        # The printed CSS scales once and carries no tracking, so the validator stays quiet on it.
        self.assertNotIn("letter-spacing", out.stdout)
        page = ('<!doctype html><html lang="ar" dir="rtl"><head><style>' + out.stdout +
                "</style></head><body><p>نص</p></body></html>")
        css = re.findall(r"<style>(.*)</style>", page, re.S)[0]
        rules = {i["check"]: i for i in validate_ui.check_colour_rules(css, "") + validate_ui.check_rtl(page, css)}
        self.assertEqual(rules["Arabic size ratio"]["level"], "PASS", rules["Arabic size ratio"]["detail"])
        self.assertEqual(rules["Arabic letter-spacing"]["level"], "PASS")
        self.assertEqual(run(SCRIPTS / "arabic_size.py", "--list").returncode, 0)


class ColourRules(unittest.TestCase):
    CSS = ":root{--accent:#1F3C88}.btn-primary{background:var(--accent)}.bar{background:var(--accent)}"

    def rule(self, css, markup, check):
        return {i["check"]: i for i in validate_ui.check_colour_rules(css, markup)}[check]

    def test_accent_proportion_warns_past_three(self):
        four = "<section>" + '<a class="btn-primary">A</a>' * 4 + "</section>"
        three = "<section>" + '<a class="btn-primary">A</a>' * 3 + "</section><section><a class=\"btn-primary\">B</a></section>"
        bars = "<section>" + '<i class="bar"></i>' * 20 + "</section>"
        self.assertEqual(self.rule(self.CSS, four, "Accent proportion")["level"], "WARN")
        self.assertEqual(self.rule(self.CSS, three, "Accent proportion")["level"], "PASS")
        self.assertEqual(self.rule(self.CSS, bars, "Accent proportion")["level"], "PASS")  # chart marks don't count
        hover_only = ".chip:hover{background:var(--accent)}"
        self.assertEqual(self.rule(hover_only, '<b class="chip"></b>' * 5, "Accent proportion")["level"], "PASS")

    def test_accent_break_can_be_accepted_with_a_reason(self):
        issues = [dict(i, id=validate_ui.RULE_ID[i["check"]]) for i in validate_ui.check_colour_rules(
            self.CSS, "<section>" + '<a class="btn-primary">A</a>' * 5 + "</section>")]
        kept = validate_ui.apply_ignores(issues, "<!-- dc-ignore DC-029: Iznik hero tiles on purpose -->")
        self.assertNotIn("WARN", [i["level"] for i in kept if i.get("id") == "DC-029"])

    def test_arabic_size_ratio(self):
        cases = {
            ":lang(ar){font-size:1.3em}": "WARN",
            ":lang(ar){font-size:1.1em}": "WARN",  # bare :lang(ar) in em compounds per nesting level
            ":lang(ar){font-size:calc(1em * var(--ar-scale))}": "WARN",
            '[lang="ar"]{font-size:110%}': "WARN",
            "html:lang(ar){font-size:calc(100% * var(--ar-scale))}:root{--ar-scale:1.1;}": "PASS",
            ":lang(ar):not(html):not(:lang(ar) *){font-size:calc(1em * 1.1)}": "PASS",
            ":lang(ar){font-size:1.1rem}": "PASS",  # rem does not compound
            'html[lang="ar"]{font-size:110%}': "PASS",
            '[dir="rtl"]{font-size:calc(1em * 1.02)}': "WARN",
            ":root{--ar-scale: 1.25;}": "WARN",
            ":root{--ar-scale: 1.15;}": "PASS",
            '[dir="rtl"] .tag{font-size:0.8em}': "PASS",  # a descendant rule is not the language scale
            "": "PASS",
        }
        for css, level in cases.items():
            with self.subTest(css=css):
                self.assertEqual(self.rule(css, "", "Arabic size ratio")["level"], level)

    def test_zero_tracking_is_not_tracking(self):
        page = '<html lang="ar" dir="rtl">'
        for body, level in {"letter-spacing: 0;": "PASS", "letter-spacing:0": "PASS", "letter-spacing: normal;": "PASS",
                            "letter-spacing:  0em !important;": "PASS", "letter-spacing: .05em;": "WARN",
                            "letter-spacing: -0.01em;": "WARN"}.items():
            with self.subTest(body=body):
                css = f":lang(ar) {{ line-height: 1.75; {body} }}"
                got = {i["check"]: i for i in validate_ui.check_rtl(page, css)}["Arabic letter-spacing"]
                self.assertEqual(got["level"], level)

    def test_rules_are_registered(self):
        ids = [rid for rid, _, _ in validate_ui.RULES]
        self.assertEqual(ids[28:30], ["DC-029", "DC-030"])
        self.assertEqual(len(ids), 38)
        self.assertEqual(ids, [f"DC-{i:03d}" for i in range(1, 39)])


if __name__ == "__main__":
    unittest.main()
