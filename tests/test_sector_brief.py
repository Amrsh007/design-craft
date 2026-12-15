"""Tests for sector icons, the sector brief generator and the optional capture tool."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import icons  # noqa: E402
import sector_brief  # noqa: E402
from dbkit import colors as C  # noqa: E402
from dbkit import db  # noqa: E402
from validate_ui import audit_ui_file  # noqa: E402


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, encoding="utf-8")


class SectorIcons(unittest.TestCase):
    def test_every_subject_area_has_icons(self):
        manifest = icons.load_manifest()
        areas = {d["id"] for d in db.taxonomy()["icon_domains"]}
        used = {d for e in manifest["icons"] for d in e.get("domains", [])}
        self.assertEqual(used, areas)
        for area in areas:
            self.assertGreaterEqual(len(icons.search("", area)), 8, area)

    def test_search_in_arabic_and_english_by_area(self):
        self.assertIn("telescope", [e["name"] for e in icons.search("تلسكوب")])
        self.assertIn("stethoscope", [e["name"] for e in icons.search("طبيب")])
        self.assertIn("trophy", [e["name"] for e in icons.search("cup", "sports")])
        self.assertTrue(icons.search("الفلك"))  # Arabic name of the astronomy area

    def test_new_icons_are_unmodified_lucide(self):
        svg = (ROOT / "icons/lucide/telescope.svg").read_text(encoding="utf-8")
        self.assertTrue(svg.startswith('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24"'))
        self.assertIn('stroke="currentColor"', svg)
        self.assertNotIn("<!--", svg)


class Brief(unittest.TestCase):
    CASES = {
        "health": "hospital appointment booking app",
        "engineering": "construction project dashboard for civil engineering",
        "sports": "تطبيق لنادي كرة قدم ونتائج المباريات",
        "science": "research laboratory data portal",
        "space": "observatory telescope mission site",
    }

    def test_sector_detection_and_directions(self):
        for sector, text in self.CASES.items():
            with self.subTest(sector=sector):
                b = sector_brief.make_brief(text)
                self.assertEqual(b["sector"]["id"], sector)
                self.assertEqual(len(b["directions"]), 3)
                self.assertTrue(b["references"])
                self.assertTrue(b["icons"])
                for d in b["directions"]:
                    self.assertTrue(d["contrast"].startswith("PASS"), d["contrast"])
                    self.assertEqual(d["confidence"], "Inferred")
                    self.assertEqual(set(d["tokens"]), {"light", "dark"})

    def test_directions_keep_clear_of_reference_colours(self):
        for sector in db.sector_rules():
            b = sector_brief.make_brief("x", sector=sector)
            ref_colours = set()
            for r in b["references"]:
                m = db.load_measurement(r["id"])
                if m:
                    ref_colours |= {p["hex"] for p in m["color"]["palette"]}
            for d in b["directions"]:
                self.assertNotIn(d["brand"], ref_colours, sector)
                gap = d["min_hue_gap_to_references"]
                if gap is not None:
                    self.assertGreaterEqual(gap, sector_brief.MIN_HUE_GAP, sector)

    def test_unknown_or_missing_sector(self):
        with self.assertRaises(ValueError):
            sector_brief.make_brief("zzz qqq")
        with self.assertRaises(ValueError):
            sector_brief.make_brief("x", sector="nope")

    def test_remix_borrows_only_patterns_the_sector_lacks(self):
        own = {p for s in db.load_sites() if s["sector"] == "government" for p in s["patterns"]}
        cp = sector_brief.cross_pollinate("government", ["culture", "sports"], seed=1)
        self.assertEqual(cp["donors"], ["culture", "sports"])
        self.assertTrue(cp["ideas"])
        for idea in cp["ideas"]:
            self.assertNotIn(idea["pattern"], own)
            self.assertTrue(set(idea["from_sectors"]) <= {"culture", "sports"})
            self.assertTrue(idea["seen_on"])
            self.assertEqual(idea["confidence"], "Inferred")

    def test_seed_is_repeatable_and_random_donors_differ_from_the_sector(self):
        a = sector_brief.cross_pollinate("health", seed=7)
        self.assertEqual(a, sector_brief.cross_pollinate("health", seed=7))
        self.assertNotIn("health", a["donors"])
        self.assertIn("cross_pollination", sector_brief.make_brief("clinic", "health", seed=7))
        self.assertNotIn("cross_pollination", sector_brief.make_brief("clinic", "health"))
        with self.assertRaises(ValueError):
            sector_brief.cross_pollinate("health", ["nope"])

    def test_html_preview_passes_the_audit_in_rtl_and_ltr(self):
        with tempfile.TemporaryDirectory() as tmp:
            for lang in ("ar", "en"):
                out = Path(tmp) / f"brief-{lang}.html"
                res = run("sector_brief.py", "hospital appointment app", "--lang", lang, "--html", str(out))
                self.assertEqual(res.returncode, 0, res.stderr)
                page = out.read_text(encoding="utf-8")
                self.assertIn(f'dir="{"rtl" if lang == "ar" else "ltr"}"', page)
                fails = [i for i in audit_ui_file(out) if i["level"] in ("FAIL", "WARN")]
                self.assertEqual(fails, [], lang)

    def test_json_output(self):
        res = run("sector_brief.py", "bank and stock trading app", "--json")
        data = json.loads(res.stdout)
        self.assertEqual(data["sector"]["id"], "finance")
        self.assertEqual(data["shared_traits"]["confidence"], "Measured")


class Capture(unittest.TestCase):
    def test_capture_tool_is_optional(self):
        res = run("capture_site.py", "--check")
        self.assertEqual(res.returncode, 0)
        self.assertIn("Playwright", res.stdout)
        self.assertIn("local-captures/", (ROOT / ".gitignore").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
