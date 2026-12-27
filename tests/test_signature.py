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


class DesignMdSignature(unittest.TestCase):
    def test_export_has_a_signature_section_with_the_source(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "export_design_md.py"), "--style", "ember-paper",
                              "--heritage", "ottoman-iznik", "--mode", "light"], capture_output=True, text=True).stdout
        self.assertIn("## Signature", out)
        self.assertIn("Source: Ottoman Iznik", out)
        self.assertGreaterEqual(out.count("TODO"), 5)


if __name__ == "__main__":
    unittest.main()
