"""Signature step and anti-sameness rules (references/19-signature.md, ROADMAP-v2 S1-S5)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import signature_check  # noqa: E402
import validate_ui  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


def by_id(issues):
    return {i["id"]: i for i in issues if i.get("id")}


class AntiSameness(unittest.TestCase):
    def test_slop_landing_fails_the_new_rules(self):
        issues = by_id(validate_ui.audit_ui_file(FIX / "slop-landing.html"))
        for rid in ("DC-032", "DC-033", "DC-034", "DC-035"):
            with self.subTest(rid=rid):
                self.assertEqual(issues[rid]["level"], "FAIL", issues[rid]["detail"])
        self.assertEqual(issues["DC-031"]["level"], "WARN")

    def test_same_page_in_an_app_only_warns(self):
        text = (FIX / "slop-landing.html").read_text(encoding="utf-8").replace('content="landing"', 'content="app"')
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "app.html"
            page.write_text(text, encoding="utf-8")
            issues = by_id(validate_ui.audit_ui_file(page))
        self.assertEqual(issues["DC-032"]["level"], "WARN")
        self.assertEqual(issues["DC-034"]["level"], "PASS")  # Inter is fine in a product screen

    def test_signature_section_in_design_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            page.write_text((FIX / "signature-good.html").read_text(encoding="utf-8"), encoding="utf-8")
            (Path(tmp) / "DESIGN.md").write_text("# X\n\n## Signature\n- Proportion: TODO: pick\n- Layout: bands\n", encoding="utf-8")
            self.assertEqual(by_id(validate_ui.audit_ui_file(page))["DC-031"]["level"], "WARN")
            (Path(tmp) / "DESIGN.md").write_text(
                "# X\n\n## Signature\n- Proportion: 2:3 for crops\n- Layout: ablaq bands on Home\n"
                "- Type: Amiri + IBM Plex Sans Arabic, Damascene naskh\n\n## Colors\n", encoding="utf-8")
            self.assertEqual(by_id(validate_ui.audit_ui_file(page))["DC-031"]["level"], "PASS")

    def test_repeated_figures_across_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            pages = []
            for i in range(3):
                p = Path(tmp) / f"p{i}.html"
                p.write_text(f"<p>Revenue $184,920 and +18.4% MoM, order {i}</p>", encoding="utf-8")
                pages.append(p)
            result = validate_ui.check_repeated_figures(pages)[0]
        self.assertEqual(result["level"], "WARN")
        self.assertIn("$184,920", result["detail"])

    def test_nothing_on_the_showcase_is_held_any_more(self):
        self.assertEqual(validate_ui.SHOWCASE_PENDING, {})
        issues = validate_ui.audit_ui_file(ROOT / "showcase" / "arabic" / "store.html")
        self.assertFalse([i for i in issues if i["level"] == "IGNORED" and "ROADMAP-v2" in i["detail"]])
        self.assertEqual(by_id(issues)["DC-032"]["level"], "PASS")

    def test_showcase_declares_its_own_signature(self):
        issues = by_id(validate_ui.audit_ui_file(ROOT / "showcase" / "index.html"))
        self.assertEqual(issues["DC-031"]["level"], "PASS")
        self.assertEqual(issues["DC-032"]["level"], "PASS")  # the directory is bands now, not icon cards
        ok, message = signature_check.verdict(signature_check.fingerprint(ROOT / "showcase" / "index.html"))
        self.assertTrue(ok, message)


class SignatureCheck(unittest.TestCase):
    def test_generic_page_has_no_signature(self):
        ok, _ = signature_check.verdict(signature_check.fingerprint(FIX / "slop-landing.html"))
        self.assertFalse(ok)

    def test_page_with_signature(self):
        fp = signature_check.fingerprint(FIX / "signature-good.html")
        ok, message = signature_check.verdict(fp)
        self.assertTrue(ok, message)
        self.assertIn("2/3", fp["evidence"]["proportion"])

    def test_swap_with_only_colour_changes_fails(self):
        text = (FIX / "signature-good.html").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp) / "other.html"
            other.write_text(text.replace("#f4f1ea", "#eef3f8").replace("#1d1a16", "#0e1a26"), encoding="utf-8")
            ok, _ = signature_check.swap(signature_check.fingerprint(FIX / "signature-good.html"),
                                         signature_check.fingerprint(other))
        self.assertFalse(ok)

    def test_cli_exit_codes(self):
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts" / "signature_check.py"), *map(str, a)],
                                        capture_output=True, text=True)
        self.assertEqual(run(FIX / "signature-good.html").returncode, 0)
        self.assertEqual(run(FIX / "slop-landing.html").returncode, 1)


def _fp(body: str, css: str = "") -> dict:
    """Fingerprint a small page written to a temporary file."""
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "p.html"
        page.write_text(f"<!doctype html><html><head><style>{css}</style></head><body>{body}</body></html>", encoding="utf-8")
        return signature_check.fingerprint(page)


CARDS = '<div class="c"><h3>A</h3><p>x</p></div><div class="c"><h3>B</h3><p>y</p></div><div class="c"><h3>C</h3><p>z</p></div><div class="c"><h3>D</h3><p>w</p></div>'


class EvidenceNeedsStructure(unittest.TestCase):
    """A class name or data-motif alone proves nothing; the CSS has to build the layout or draw the motif."""

    LAYOUTS = {  # kind: (markup, CSS that builds it, CSS that only names it)
        "bands": ('<main><section class="band">a</section><section class="band">b</section><section class="band">c</section></main>',
                  ".band{padding:24px}.band:nth-child(even){background:#eee}",
                  ".band{padding:24px}"),
        "registers": ('<div class="registers"><p>a</p><p>b</p><p>c</p></div>',
                      ".registers>*{border-block-end:1px solid #000}",
                      ".registers{display:grid;grid-template-columns:repeat(3,1fr)}"),
        "ablaq": ('<hr class="ablaq">', ".ablaq{block-size:8px;background:repeating-linear-gradient(90deg,#222 0 18px,#ddd 18px 36px)}",
                  ".ablaq{block-size:8px;background:#222}"),
        "field-border": ('<div class="field-border"><p>field</p></div>',
                         ".field-border{padding:16px;background-image:repeating-linear-gradient(45deg,#a00 0 4px,#fff 4px 8px)}",
                         ".field-border{padding:16px;border:1px solid #ccc;background:#a00}"),
        "quadrants": (f'<div class="quadrants">{CARDS}</div>', ".quadrants{display:grid;grid-template-columns:1fr 1fr}",
                      ".quadrants{display:grid;grid-template-columns:repeat(4,1fr)}"),
        "medallion": ('<div class="medallion"><svg viewBox="0 0 24 24"><path d="M12 2L22 12L12 22L2 12Z"/></svg></div>',
                      ".medallion{inline-size:96px;border-radius:50%;margin:0 auto;display:grid;place-items:center}",
                      ".medallion{inline-size:96px;border-radius:8px}"),
        "ma-space": ('<div class="ma-space"><p>a</p><p>b</p></div>',
                     ".ma-space{display:grid;grid-template-columns:1fr 2fr}.ma-space>*{grid-column:2}",
                     ".ma-space{display:grid;grid-template-columns:1fr 2fr}"),
        "tatami": ('<div class="tatami"><p>a</p><p>b</p><p>c</p></div>',
                   ".tatami{display:grid;grid-template-columns:2fr 1fr}.tatami>:first-child{grid-row:span 2}",
                   ".tatami{display:grid;grid-template-columns:2fr 1fr}"),
        "kente-strips": ('<div class="kente-strips"><p>a</p><p>b</p><p>c</p></div>',
                         ".kente-strips{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,160px))}",
                         ".kente-strips{display:block}"),
    }

    def test_each_layout_counts_only_when_built(self):
        for kind, (markup, built, named) in self.LAYOUTS.items():
            with self.subTest(kind=kind):
                self.assertIn(kind, _fp(markup, built)["evidence"]["layout_pattern"])
                fp = _fp(markup, named)
                self.assertNotIn(kind, fp["evidence"]["layout_pattern"])
                self.assertIn(kind, fp["details"]["layout_rejected"])  # and the reason is reported

    def test_band_class_on_a_card_grid_does_not_pass(self):
        fp = _fp(f'<section class="band grid">{CARDS}</section>', ".grid{display:grid;grid-template-columns:repeat(4,1fr)}")
        self.assertEqual(fp["evidence"]["layout_pattern"], [])
        self.assertIn("bands", fp["details"]["layout_rejected"])

    def test_bands_side_by_side_are_not_bands(self):
        fp = _fp('<div class="row"><section class="band">a</section><section class="band">b</section></div>',
                 ".row{display:grid;grid-template-columns:1fr 1fr}.band{border-block-start:1px solid #000}")
        self.assertIn("side by side", fp["details"]["layout_rejected"]["bands"])

    def test_motif_needs_drawing(self):
        seal = ".seal{inline-size:88px;border-radius:999px;box-shadow:inset 0 0 0 4px #b00,inset 0 0 0 6px #fff}"
        self.assertTrue(_fp('<div class="seal" data-motif="hanko-seal"><span>PAID</span></div>', seal)["evidence"]["motif"])
        self.assertFalse(_fp('<div class="seal"><span>PAID</span></div>', seal)["evidence"]["motif"])  # drawn but not named
        fp = _fp('<div class="badge" data-motif="star"><span>PAID</span></div>', ".badge{padding:8px}")
        self.assertFalse(fp["evidence"]["motif"])  # named but nothing drawn
        self.assertIn("nothing is drawn", fp["details"]["motif_rejected"][0])
        hidden = _fp('<div data-motif="star" hidden><svg><path d="M0 0L9 9"/></svg></div>')
        self.assertFalse(hidden["evidence"]["motif"])
        svg = _fp('<p data-motif="mamluk-star"><svg viewBox="0 0 24 24"><path d="M12 2L14 7L12 22Z"/></svg></p>')
        self.assertTrue(svg["evidence"]["motif"])

    def test_an_unnamed_icon_is_not_a_motif(self):
        self.assertFalse(_fp('<button><svg class="icon"><path d="M0 0L9 9"/></svg>Go</button>')["evidence"]["motif"])

    def test_tile_class_without_a_tile_is_not_a_motif(self):
        self.assertFalse(_fp('<div class="pattern-8-square">x</div>', ".pattern-8-square{background-image:none}")["evidence"]["motif"])

    def test_geometry_tile_applied_through_another_selector(self):
        css = ".pattern-6-hex, .q::after{background-image:url(\"data:image/svg+xml,%3Csvg%3E%3C/svg%3E\")}.q::after{content:''}"
        fp = _fp('<div class="q">x</div>', css)
        self.assertTrue(fp["evidence"]["motif"], fp["details"])


class Proportion(unittest.TestCase):
    def test_adjacent_tracks_of_a_multi_track_grid(self):
        self.assertTrue(signature_check._heritage_ratio("1fr 2fr 1fr"))
        self.assertTrue(signature_check._heritage_ratio("minmax(0, 2fr) minmax(0, 3fr) 120px"))
        self.assertFalse(signature_check._heritage_ratio("repeat(3, 1fr)"))
        self.assertFalse(signature_check._heritage_ratio("1fr minmax(0, 1.3fr) 1fr"))  # 1:1.3 is not 3:4
        self.assertFalse(signature_check._heritage_ratio("16 / 9"))

    def test_spacing_and_type_scales(self):
        two_three = _fp("<p>x</p>", ":root{--s1:8px;--s2:12px;--s3:18px;--s4:27px}")["evidence"]["proportion"]
        self.assertTrue(any("2:3" in p for p in two_three), two_three)
        root2 = _fp("<p>x</p>", ":root{--t-sm:0.75rem;--t-body:1.0625rem;--t-h2:1.5rem;--t-h1:2.125rem}")["evidence"]["proportion"]
        self.assertTrue(any("1:√2" in p for p in root2), root2)
        default = _fp("<p>x</p>", ":root{--t-1:16px;--t-2:20px;--t-3:25px;--t-4:31.25px}")["evidence"]["proportion"]
        self.assertEqual(default, [])  # the default 1.25 type scale is not a chosen proportion
        radii = _fp("<p>x</p>", ":root{--r-sm:4px;--r-md:8px;--r-lg:16px}")["evidence"]["proportion"]
        self.assertEqual(radii, [])


class Readout(unittest.TestCase):
    def test_shapes_look_through_main_and_wrappers(self):
        body = ('<header><b>Clinic</b><button>Theme</button></header><main><div class="booking"><h1>Book</h1>'
                '<form><input><input><input><button>Send</button></form></div></main>')
        self.assertEqual(_fp(body)["shapes"], ["nav", "form"])

    def test_template_match_lists_shared_and_missing_shapes(self):
        fp = signature_check.fingerprint(FIX / "slop-landing.html")
        tm = fp["template_match"]
        self.assertEqual(sorted(tm["shared"] + tm["page_only"]), sorted(fp["shapes"]))
        self.assertTrue(tm["template_only"])

    def test_colours_only_control(self):
        text = (FIX / "signature-good.html").read_text(encoding="utf-8")
        a = signature_check.fingerprint(FIX / "signature-good.html")
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "copy.html"
            copy.write_text(text.replace("#f4f1ea", "#eef3f8").replace("#e3dccb", "#c9d6e3"), encoding="utf-8")
            b = signature_check.fingerprint(copy)
            moved = Path(tmp) / "moved.html"
            moved.write_text(text.replace("2fr 3fr", "1fr 1fr"), encoding="utf-8")
            c = signature_check.fingerprint(moved)
        self.assertTrue(signature_check.control(a, b)[0])
        self.assertFalse(signature_check.swap(a, b)[0])
        self.assertFalse(signature_check.control(a, c)[0])
        self.assertTrue(signature_check.swap(a, c)[0])


class DesignMdSignature(unittest.TestCase):
    def test_export_has_a_signature_section_with_the_source(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "export_design_md.py"), "--style", "ember-paper",
                              "--heritage", "ottoman-iznik", "--mode", "light"], capture_output=True, text=True).stdout
        self.assertIn("## Signature", out)
        self.assertIn("Source: Ottoman Iznik", out)
        self.assertGreaterEqual(out.count("TODO"), 5)


if __name__ == "__main__":
    unittest.main()
