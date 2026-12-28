"""Each of the 35 catalogue systems declares its own signature and shows it on its demo (references/19)."""

import json
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import demo_signature  # noqa: E402
import full_demos  # noqa: E402
import signature_check  # noqa: E402

SYSTEMS = json.loads((ROOT / "references" / "catalog-data.json").read_text(encoding="utf-8"))
FIELDS = ("source_en", "source_ar", "ratio", "layout", "motif", "motion", "type_en", "type_ar")


class Declarations(unittest.TestCase):
    def test_every_system_declares_all_five_decisions(self):
        for s in SYSTEMS:
            sig = s.get("signature")
            self.assertIsNotNone(sig, s["id"])
            self.assertEqual(set(sig), set(FIELDS), s["id"])
            self.assertIn(sig["ratio"], demo_signature.RATIOS, s["id"])
            self.assertIn(sig["layout"], demo_signature.LAYOUTS, s["id"])
            self.assertIn(sig["motion"], demo_signature.MOTIONS, s["id"])
            self.assertTrue(re.search(r"[\u0600-\u06FF]", sig["source_ar"] + sig["type_ar"]), s["id"])
            if sig["motif"]:
                self.assertRegex(sig["motif"], r"^(6-hex|8-square|10-square|12-hex|12-square)$", s["id"])

    def test_no_two_systems_share_a_signature(self):
        combos = Counter((s["signature"]["ratio"], s["signature"]["layout"], s["signature"]["motif"],
                          s["signature"]["motion"]) for s in SYSTEMS)
        self.assertEqual([c for c, n in combos.items() if n > 1], [])

    def test_layouts_are_spread_out(self):
        layouts = Counter(s["signature"]["layout"] for s in SYSTEMS)
        self.assertGreaterEqual(len(layouts), 8)
        self.assertLessEqual(max(layouts.values()), 6)


class Demos(unittest.TestCase):
    def test_every_demo_shows_its_signature(self):
        for s in SYSTEMS:
            page = full_demos.render_demo_html(s)
            lay = s["signature"]["layout"]
            self.assertTrue(f"sig-layout {lay}" in page or f"sig-stage {lay}" in page, s["id"])
            self.assertIn('data-en="Signature"', page, s["id"])
            if s["signature"]["motif"]:
                self.assertIn(demo_signature.motif_class(s["signature"]), page, s["id"])

    def test_generated_demos_pass_the_signature_check(self):
        for s in SYSTEMS:
            fp = signature_check.fingerprint(ROOT / "showcase" / "demos" / f"{s['id']}.html")
            ok, message = signature_check.verdict(fp)
            self.assertTrue(ok, f"{s['id']}: {message}")
            self.assertGreaterEqual(fp["signature_score"], 4, s["id"])


class Export(unittest.TestCase):
    def run_export(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "export_design_md.py"), *args],
                              capture_output=True, text=True, check=True).stdout

    def test_export_fills_the_systems_own_signature(self):
        out = self.run_export("--style", "arabic-rtl-fintech")
        section = out.split("## Signature", 1)[1].split("## Components", 1)[0]
        self.assertNotIn("TODO", section)
        self.assertIn("Córdoba", section)
        self.assertIn("--points 8 --lattice square", section)

    def test_a_new_palette_source_keeps_the_todo_lines(self):
        out = self.run_export("--style", "ember-paper", "--heritage", "ottoman-iznik", "--mode", "light")
        self.assertGreaterEqual(out.count("TODO"), 5)


if __name__ == "__main__":
    unittest.main()


class RepeatedCopy(unittest.TestCase):
    def test_rule_flags_a_shared_sentence(self):
        import tempfile
        import validate_ui
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i in range(5):
                p = Path(tmp) / f"d{i}.html"
                p.write_text(f'<h1 data-en="Interfaces engineered with optical precision.">x</h1><p data-en="Own words for product {i} only">y</p>'
                             '<section class="page-view" id="dc-page-4"><span data-en="Engineering Specifications here">z</span></section>',
                             encoding="utf-8")
                paths.append(p)
            result = validate_ui.check_repeated_copy(paths)[0]
            self.assertEqual(result["level"], "WARN")
            self.assertIn("optical precision", result["detail"])
            self.assertNotIn("Engineering Specifications", result["detail"])

    def test_current_demos_share_no_sentence(self):
        import validate_ui
        result = validate_ui.check_repeated_copy(sorted((ROOT / "showcase" / "demos").glob("*.html")))[0]
        self.assertEqual(result["level"], "PASS", result["detail"])

    def test_every_system_has_its_own_brief(self):
        briefs = json.loads((ROOT / "data" / "system-briefs.json").read_text(encoding="utf-8"))
        self.assertEqual(set(briefs), {s["id"] for s in SYSTEMS})
        headlines = [b["headline"][0] for b in briefs.values()]
        self.assertEqual(len(set(headlines)), len(headlines))
        for sid, b in briefs.items():
            self.assertIn(b["kind"], ("launch", "commerce", "editorial", "dashboard", "desktop", "component", "brand", "mobile"), sid)
            self.assertTrue(re.search(r"[\u0600-\u06FF]", b["headline"][1]), sid)
