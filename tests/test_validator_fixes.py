"""Tests for the validator fixes from the independent run: DC-011 painted text, DC-012 logical sizes,
DC-031 concrete signature lines, DC-034 font shorthand and DC-038 model default taste.

Run: python3 -m unittest discover -s tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_ui  # noqa: E402


def tap(css, markup):
    return validate_ui.check_tap_targets(css, markup)[0]


class TapTargets(unittest.TestCase):
    def test_logical_sizes_and_tokens_count(self):
        btn = '<button class="btn-icon" aria-label="Refresh">x</button>'
        for css in (".btn-icon{inline-size:44px;block-size:44px;padding:0}",
                    ":root{--tap:44px}.btn-icon{inline-size:var(--tap);block-size:var(--tap);padding:0}",
                    ".btn-icon{min-inline-size:2.75rem;min-block-size:2.75rem}",
                    ":root{--tap:var(--base-tap);--base-tap:44px}.btn-icon{min-block-size:var(--tap)}"):
            with self.subTest(css=css):
                self.assertEqual(tap(css, btn)["level"], "PASS", tap(css, btn)["detail"])
        self.assertEqual(tap(".btn{block-size:30px}", '<button class="btn">Go</button>')["level"], "WARN")
        self.assertEqual(tap(".btn{inline-size:20px;block-size:20px}", '<button class="btn">Go</button>')["level"], "FAIL")

    def test_modifier_takes_the_height_of_its_base_class(self):
        css = ":root{--tap:44px}.btn{min-block-size:var(--tap);padding-inline:16px}.btn-icon{inline-size:var(--tap);padding:0}"
        self.assertEqual(tap(css, '<button class="btn btn-icon">x</button>')["level"], "PASS")
        self.assertEqual(tap(css, '<button class="btn-icon">x</button>')["level"], "FAIL")

    def test_padding_adds_to_a_content_box_size(self):
        markup = '<button class="btn">Go</button>'
        self.assertEqual(tap(".btn{height:32px;padding:6px 12px}", markup)["level"], "PASS")
        self.assertEqual(tap("*{box-sizing:border-box}.btn{height:32px;padding:6px 12px}", markup)["level"], "WARN")
        self.assertEqual(tap(".btn{min-height:30px;padding:12px 16px;line-height:1.5}", markup)["level"], "PASS")
        self.assertEqual(tap(".btn{min-width:0;min-height:44px}", markup)["level"], "PASS")  # min-width: 0 is a reset

    def test_visually_hidden_helpers_and_native_choices_are_not_targets(self):
        skip = '<a class="sr-only" href="#main">Skip</a>'
        self.assertEqual(tap(".sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}", skip)["level"], "PASS")
        self.assertEqual(tap(".x{position:absolute;width:1px;height:1px;clip-path:inset(50%)}",
                             '<a class="x" href="#">Skip</a>')["level"], "PASS")
        hidden_radio = '<label class="doc"><input type="radio" name="d"> Dr A</label>'
        self.assertEqual(tap(".doc input{position:absolute;opacity:0;inline-size:1px;block-size:1px}", hidden_radio)["level"], "PASS")
        self.assertEqual(tap(".choice input{inline-size:20px;block-size:20px}",
                             '<label class="choice"><input type="radio" name="p"> A</label>')["level"], "PASS")


class PaintedContrast(unittest.TestCase):
    BASE = ":root{--bg:#FBF7EE;--ink:#1B1A17;--ornament:#C79A3A;--ornament-text:#825603}body{background:var(--bg);color:var(--ink)}"

    def test_decoration_token_on_text_is_caught(self):
        css = self.BASE + ".rel li::before{content:counter(rel);font:700 1.4rem/1.2 serif;color:var(--ornament)}"
        markup = '<ol class="rel"><li><a href="#">One</a></li></ol>'
        found = validate_ui.check_painted_contrast(css, markup)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][0], "FAIL")
        self.assertIn("var(--ornament) on var(--bg) = 2.42:1 (needs 3:1)", found[0][1])
        fixed = css.replace("color:var(--ornament)}", "color:var(--ornament-text)}")
        self.assertEqual(validate_ui.check_painted_contrast(fixed, markup), [])

    def test_list_built_by_a_script_is_read_by_selector(self):
        css = self.BASE + ".rel li::before{content:counter(rel);font:700 1.4rem/1.2 serif;color:var(--ornament)}"
        markup = "<div id=\"box\"></div><script>box.innerHTML = '<ol class=\"rel\">' + items + '</ol>';</script>"
        found = validate_ui.check_painted_contrast(css, markup)
        self.assertTrue(found and found[0][0] == "FAIL", found)

    def test_cascade_and_nearest_background(self):
        css = (":root{--bg:#fff;--text:#111827;--primary:#4f46e5;--on:#fff}body{background:var(--bg)}"
               ".btn-primary{background:var(--primary);color:var(--on)}.menu a{color:var(--text)}")
        # .menu a (0,1,1) beats .btn-primary (0,1,0): dark text lands on the indigo button.
        found = validate_ui.check_painted_contrast(css, '<nav class="menu"><a class="btn btn-primary" href="#">Start</a></nav>')
        self.assertTrue(any("2.82:1" in m for _, m in found), found)
        self.assertEqual(validate_ui.check_painted_contrast(css, '<a class="btn-primary" href="#">Start</a>'), [])

    def test_child_combinator_and_not_are_honoured(self):
        css = (":root{--bg:#0A0B0F;--accent:#A3E635;--accent-ink:#0E1A02;--muted:#8A93A8}body{background:var(--bg)}"
               ".btn{background:var(--accent);color:var(--accent-ink)}.wrap > *{background:transparent}"
               ".row .btn:not(.btn-main){color:var(--muted);background:none}")
        markup = '<div class="wrap"><div><button class="btn btn-main">OK</button></div></div><div class="row"><button class="btn btn-main">Go</button></div>'
        self.assertEqual(validate_ui.check_painted_contrast(css, markup), [])

    def test_unknown_background_is_skipped(self):
        css = ":root{--bg:#fff;--soft:#ccc}body{background:var(--bg)}.hero{background:url(a.jpg)}.hero p{color:var(--soft)}"
        self.assertEqual(validate_ui.check_painted_contrast(css, '<section class="hero"><p>Hi</p></section>'), [])

    def test_unknown_size_between_3_and_4_5_only_warns(self):
        css = ":root{--bg:#fff;--grey:#888}body{background:var(--bg)}.note{color:var(--grey)}"
        found = validate_ui.check_painted_contrast(css, '<p class="note">Hi</p>')
        self.assertEqual([lvl for lvl, _ in found], ["WARN"])


class SignatureSubstance(unittest.TestCase):
    def check(self, signature):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            page.write_text("<html></html>", encoding="utf-8")
            (Path(tmp) / "DESIGN.md").write_text("# D\n\n## Signature\n" + signature + "\n## Colors\n", encoding="utf-8")
            return validate_ui.check_signature(page, "", "landing")[0]

    def test_vague_lines_warn(self):
        got = self.check("- Proportion: nice\n- Layout: good\n- Type: pretty\n")
        self.assertEqual(got["level"], "WARN")
        self.assertIn("Proportion", got["detail"])

    def test_concrete_lines_pass(self):
        got = self.check("- Proportion: 2:3, page split 40/60\n- Layout: horizontal bands on Home\n"
                         "- Type: Amiri for headings + IBM Plex Sans Arabic for UI\n- Motif: none\n"
                         "- Motion: the band rule draws in, 320ms emphasized-decelerate\n")
        self.assertEqual(got["level"], "PASS", got["detail"])

    def test_catalogue_signatures_are_concrete(self):
        import subprocess, json, re
        ids = [s["id"] for s in json.loads((ROOT / "references" / "catalog-data.json").read_text(encoding="utf-8"))]
        for sid in ids:
            out = subprocess.run([sys.executable, str(ROOT / "scripts" / "export_design_md.py"), "--style", sid],
                                 capture_output=True, text=True).stdout
            block = re.search(r"^## Signature\s*$(.*?)(?=^## |\Z)", out, re.M | re.S).group(1)
            with self.subTest(style=sid):
                self.assertEqual(self.check(block)["level"], "PASS")


class TypefaceShorthand(unittest.TestCase):
    def test_shorthand_lists_families_only(self):
        css = (':root{--font-display:"Newsreader", Georgia, serif;--font-ui:"Instrument Sans", system-ui, sans-serif;'
               "--t-h1:clamp(32px, 5vw, 56px)}body{font:400 17px/1.55 var(--font-ui)}"
               "h1{font:500 var(--t-h1)/1.04 var(--font-display)}.seal small{font:500 10px/1.2 var(--font-ui)}")
        detail = validate_ui.check_default_typeface(css, "landing")[0]["detail"]
        self.assertEqual(detail, "Typefaces: instrument sans, newsreader")
        self.assertEqual(validate_ui.font_families("font", "italic 700 1rem/1 'Fraunces', serif", {}), ["fraunces", "serif"])
        self.assertEqual(validate_ui.font_families("font", "inherit", {}), [])


class DefaultTaste(unittest.TestCase):
    def level(self, css):
        return validate_ui.check_default_taste(css)[0]["level"]

    def test_three_default_looks_warn(self):
        cream = ":root{--bg:#F5EFE3;--ink:#1D1A16;--accent:#C2502E;--font-display:'Fraunces',serif}h1{font-family:var(--font-display)}"
        second_accent = ":root{--bg:#F4EFE4;--ink:#22201E;--accent:#1F3A5F;--accent-2:#B33A24;--font-display:'Newsreader',serif}"
        slate = (":root{--bg:#F8FAFC;--ink:#0F172A;--accent:#4F46E5}body{font-family:Inter,system-ui,sans-serif}"
                 + "".join(f".c{i}{{border-radius:16px}}" for i in range(5)))
        neon = ":root{--bg:#07080B;--ink:#EEE;--accent:#22D3EE}"
        for css in (cream, second_accent, slate, neon):
            with self.subTest(css=css[:40]):
                self.assertEqual(self.level(css), "WARN")

    def test_derived_looks_pass(self):
        teal = ":root{--bg:#F5EFE3;--ink:#1D1A16;--accent:#1F5E63;--font-display:'Fraunces',serif}h1{font-family:var(--font-display)}"
        cream_sans = ":root{--bg:#F5EFE3;--ink:#1D1A16;--accent:#C2502E}body{font-family:'Manrope',sans-serif}"
        dark_calm = ":root{--bg:#101214;--ink:#EEE;--accent:#7FA7C9}"
        for css in (teal, cream_sans, dark_calm):
            with self.subTest(css=css[:40]):
                self.assertEqual(self.level(css), "PASS")

    def test_registered_and_ignorable(self):
        self.assertEqual(validate_ui.RULE_ID["Model default taste"], "DC-038")
        issues = [dict(i, id="DC-038") for i in validate_ui.check_default_taste(":root{--bg:#07080B;--accent:#22D3EE}")]
        kept = validate_ui.apply_ignores(issues, "/* dc-ignore DC-038: a night-club ticket app */")
        self.assertNotIn("WARN", [i["level"] for i in kept])


if __name__ == "__main__":
    unittest.main()
