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
        b = sector_brief.make_brief("zzz qqq")  # no sector words: a general brief that says so, not an error
        self.assertEqual(b["sector"]["id"], sector_brief.GENERAL)
        self.assertIn("--sector", b["sector"]["note"])
        self.assertEqual(b["references"], [])
        self.assertEqual(len(b["directions"]), 3)
        self.assertEqual(run("sector_brief.py", "zzz qqq").returncode, 0)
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


class SectorWords(unittest.TestCase):
    """Whole-word matching, the tester's four briefs, ties and the logistics sector (NOTES 3.2)."""
    BRIEFS = {b["id"]: b["brief"] for b in json.loads((ROOT / "evals/briefs.json").read_text(encoding="utf-8"))["briefs"]}

    def test_tester_briefs_pick_sensible_sectors(self):
        want = {"saas-landing": {"finance", "technology"}, "ops-dashboard": {"logistics"},
                "news-reader": {"media"}, "clinic-booking": {"health"}, "grocery-checkout": {"commerce"}}
        for brief_id, sectors in want.items():
            with self.subTest(brief=brief_id):
                self.assertIn(sector_brief.make_brief(self.BRIEFS[brief_id])["sector"]["id"], sectors)

    def test_no_match_inside_longer_words(self):
        from dbkit.search import match_sectors, words_in
        self.assertEqual(words_in("a chart by hour", ["art"]), [])  # art inside chart
        self.assertEqual(words_in("تطبيق", ["طبي"]), [])  # طبي inside تطبيق
        self.assertEqual(words_in("في الرياض", ["رياضة"]), [])  # the city, not sport
        self.assertEqual(words_in("a parts list", ["art"]), [])
        self.assertNotIn("culture", dict(match_sectors(self.BRIEFS["ops-dashboard"])))
        self.assertNotIn("health", dict(match_sectors(self.BRIEFS["news-reader"])))

    def test_arabic_clitics_and_endings_and_english_plurals(self):
        from dbkit.search import words_in
        self.assertEqual(words_in("لعيادة والطبيب", ["عيادة", "طبيب"]), ["عيادة", "طبيب"])
        self.assertEqual(words_in("بالمستشفيات", ["مستشفى"]), ["مستشفى"])
        self.assertEqual(words_in("عيادات طبية", ["عيادة", "طبي"]), ["عيادة", "طبي"])
        self.assertEqual(words_in("late deliveries and drivers", ["delivery", "driver"]), ["delivery", "driver"])
        self.assertEqual(words_in("invoicing for freelancers", ["invoice", "freelance"]), ["invoice", "freelance"])
        self.assertEqual(words_in("a public service portal", ["public service"]), ["public service"])
        self.assertEqual(words_in("invoices and an invoice", ["invoice", "invoices"]), ["invoice"])  # one match

    def test_ties_go_by_distinct_words_then_the_documented_order(self):
        from dbkit.search import SECTOR_PRIORITY, SECTOR_WORDS, match_sectors
        self.assertEqual(sorted(SECTOR_PRIORITY), sorted(SECTOR_WORDS))
        self.assertEqual(sorted(SECTOR_WORDS), sorted(db.sector_rules()))
        self.assertEqual([s for s, _ in match_sectors("clinic booking")], ["health", "commerce"])
        b = sector_brief.make_brief("clinic booking")
        self.assertEqual(b["sector"]["runner_up"]["id"], "commerce")
        self.assertIn("SECTOR_PRIORITY", b["sector"]["tie_break"])
        b = sector_brief.make_brief(self.BRIEFS["news-reader"])
        self.assertEqual(b["sector"]["runner_up"]["id"], "technology")
        self.assertIsNone(b["sector"]["tie_break"])  # media won on two words to one
        self.assertIn("runner-up", sector_brief.to_text(b))

    def test_logistics_references_are_real_logistics_sites(self):
        b = sector_brief.make_brief(self.BRIEFS["ops-dashboard"])
        self.assertEqual({r["id"] for r in b["references"]}, {"maersk", "swiss-post"})
        self.assertIn("Industry", b["sector"]["note"])
        self.assertIn("truck", [i["name"] for i in b["icons"]])
        res = run("sitedb.py", "sector", "logistics")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("2 sites", res.stdout)

    def test_icons_stay_in_the_sector(self):
        names = [i["name"] for i in sector_brief.make_brief("x", sector="finance")["icons"]]
        self.assertNotIn("radiation", names)  # a physics icon that only touches security
        self.assertNotIn("gem", names)  # a geology icon that only touches finance
        self.assertEqual(names[:4], ["wallet", "receipt", "lock", "shield-check"])
        for sector, rules in db.sector_rules().items():
            names = [i["name"] for i in sector_brief.sector_icons(rules)]
            self.assertEqual(len(names), len(set(names)), sector)

    def test_spacing_grid_is_not_a_2px_artefact(self):
        from dbkit.measure import _base
        self.assertEqual(_base([2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64]), (4, 83.3))  # half steps under a 4px grid
        self.assertEqual(_base([1, 2, 8, 16, 24, 32, 48]), (8, 71.4))  # 1-2px hairlines do not decide it
        self.assertEqual(_base([2, 6, 10, 14, 18, 22]), (None, 0.0))  # even numbers are not a grid
        for m in (db.load_measurement(s["id"]) for s in db.load_sites()):
            if m:
                self.assertNotEqual(m["spacing"]["base_px"], 2, m["id"])
        bases = {sector_brief.make_brief("x", sector=s)["shared_traits"]["spacing_base_px"] for s in db.sector_rules()}
        self.assertGreater(len(bases), 1)
        self.assertNotIn(2, bases)


class Capture(unittest.TestCase):
    def test_capture_tool_is_optional(self):
        res = run("capture_site.py", "--check")
        self.assertEqual(res.returncode, 0)
        self.assertIn("Playwright", res.stdout)
        self.assertIn("local-captures/", (ROOT / ".gitignore").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
