"""Tests for the site database: data quality, parsers, scoring, search and reports.

Run: python3 -m unittest discover -s tests
"""

import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from dbkit import colors as C  # noqa: E402
from dbkit import db, measure, rank, report  # noqa: E402
from dbkit import search as S  # noqa: E402
from dbkit.schema import check  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPTS / "sitedb.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites = db.load_sites()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db_file = Path(cls.tmp.name) / "design.sqlite"
        db.build(cls.db_file)
        cls.con = sqlite3.connect(cls.db_file)
        cls.con.row_factory = sqlite3.Row

    @classmethod
    def tearDownClass(cls):
        cls.con.close()
        cls.tmp.cleanup()

    def test_at_least_one_hundred_distinct_sites(self):
        self.assertGreaterEqual(len(self.sites), 100)
        for key in ("id", "url", "name"):
            self.assertEqual(len({s[key] for s in self.sites}), len(self.sites), key)
        self.assertEqual(db.duplicates(self.sites)["errors"], [])

    def test_every_sector_is_represented_and_none_dominates(self):
        counts = Counter(s["sector"] for s in self.sites)
        self.assertEqual(set(counts), {s["id"] for s in db.taxonomy()["sectors"]})
        self.assertLessEqual(max(counts.values()), 12)
        self.assertLessEqual(counts["technology"] + counts["commerce"], 15)

    def test_schemas_links_and_files_are_valid(self):
        self.assertEqual(db.validate(), [])

    def test_depth_matches_the_evidence_on_disk(self):
        for s in self.sites:
            depth = s["analysis"]["depth"]
            m = db.load_measurement(s["id"])
            page = db.load_page(s["id"])
            if depth == "measured":
                self.assertIsNotNone(m, s["id"])
                for src in m["sources"]:
                    kind = src.get("kind", "npm")
                    if kind == "npm":
                        self.assertTrue(src["integrity"].startswith("sha512-"))
                    else:
                        self.assertTrue(src["integrity"].startswith("sha256-"))
                    self.assertTrue(src["files"], f"{s['id']}: no files read from {src['package']}")
            else:
                self.assertIsNone(m)
                self.assertIsNotNone(page, s["id"])
                self.assertEqual(page["status"] == "ok", depth == "page-structure")
                if page["status"] == "failed":
                    self.assertEqual(page["confidence"], "Unavailable")
                    self.assertTrue(page["note"], f"{s['id']}: failed page without a reason")

    def test_measured_values_carry_confidence_and_sources(self):
        lock = json.loads((ROOT / "data/sources/packages.lock.json").read_text(encoding="utf-8"))["packages"]
        for f in (ROOT / "data/measurements").glob("*.json"):
            m = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(m["confidence"], "Measured")
            for role in m["color"]["roles"].values():
                self.assertEqual(role["confidence"], "Inferred")
            for src in m["sources"]:
                if src.get("kind", "npm") == "npm":
                    self.assertEqual(lock[src["package"]]["integrity"], src["integrity"])
                else:
                    self.assertTrue(src["integrity"].startswith("sha256-"))
                    self.assertTrue(src["tarball"].startswith("https://"))
            for p in m["color"]["palette"]:
                self.assertEqual(C.to_hex(C.parse(p["hex"])[0]), p["hex"])

    def test_no_third_party_assets_are_committed(self):
        data = ROOT / "data"
        bad = [p for p in data.rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".woff", ".woff2", ".ttf", ".otf", ".svg")]
        self.assertEqual(bad, [])
        self.assertIn("data/.cache/", (ROOT / ".gitignore").read_text(encoding="utf-8"))

    def test_search_by_sector_and_filters(self):
        rows = S.search(self.con, sector="health")
        self.assertEqual({r["sector"] for r in rows}, {"health"})
        self.assertEqual(rows[0]["depth"], "measured")
        soft = S.search(self.con, geometry="soft")
        self.assertTrue(soft and all(r["geometry"] == "soft" for r in soft))
        dark = S.search(self.con, theme="dark", limit=100)
        self.assertTrue(dark and all(r["has_dark"] or r["default_theme"] == "dark" for r in dark))
        rtl = {r["id"] for r in S.search(self.con, rtl=True, limit=100)}
        self.assertTrue({"aljazeera-net", "bbc-arabic", "uae-gov"} <= rtl)

    def test_search_by_color_returns_nearest_measured_colour(self):
        rows = S.search(self.con, color="#0B64DD", limit=3)
        self.assertEqual(rows[0]["id"], "elastic")
        self.assertEqual(rows[0]["color_match"][0], 0.0)
        teal = S.search(self.con, color="teal", limit=100)
        self.assertTrue(teal)

    def test_search_text_in_english_and_arabic(self):
        self.assertTrue(S.search(self.con, text="booking"))
        self.assertTrue(S.search(self.con, text="مستشفى") or S.search(self.con, text="صحية"))

    def test_brief_detects_sector_in_both_languages(self):
        self.assertEqual(S.detect_sector("A hospital appointment app")[0][0], "health")
        self.assertEqual(S.detect_sector("موقع لنادي كرة قدم ونتائج المباريات")[0][0], "sports")
        self.assertEqual(S.detect_sector("لوحة مرصد فلكي وتلسكوب")[0][0], "space")

    def test_icon_search_in_english_and_arabic(self):
        self.assertTrue(S.search_icons(self.con, "calendar"))
        self.assertTrue(S.search_icons(self.con, "تقويم"))

    def test_scores_never_claim_unmeasured_criteria(self):
        self.assertEqual(sum(rank.WEIGHTS.values()), 100)
        for r in db.full_records():
            sc = r["score"]
            self.assertIsNone(sc["overall_100"])
            for key in rank.NEEDS_LIVE_REVIEW:
                self.assertIsNone(sc["criteria"][key]["score"])
                self.assertEqual(sc["criteria"][key]["confidence"], "Unavailable")
            for v in sc["criteria"].values():
                if v["score"] is not None:
                    self.assertLessEqual(v["score"], v["checked"] + 1e-6)
                    self.assertLessEqual(v["checked"], v["weight"] + 1e-6)

    def test_reports_are_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            report.build_reports(Path(tmp))
            for name in ("README.md", "sectors.json"):
                self.assertEqual((Path(tmp) / name).read_text(encoding="utf-8"),
                                 (ROOT / "data/reports" / name).read_text(encoding="utf-8"),
                                 f"data/reports/{name} is stale: run python3 scripts/sitedb.py report")

    def test_cli(self):
        self.assertEqual(run("validate").returncode, 0)
        out = run("show", "nhs")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("nhsuk-frontend@", out.stdout)
        out = run("search", "--sector", "space", "--json")
        self.assertTrue(all(r["sector"] == "space" for r in json.loads(out.stdout)))
        out = run("export", "ibm", "--format", "css")
        self.assertIn("--ref-background", out.stdout)
        self.assertIn("study and comparison only", out.stdout)
        self.assertEqual(run("export", "olympics").returncode, 1)
        out = run("compare", "nhs", "va-gov", "--json")
        self.assertEqual(len(json.loads(out.stdout)), 2)
        self.assertEqual(run("sector", "engineering").returncode, 0)


class Parsers(unittest.TestCase):
    def test_scss_maps_and_wrapped_maps(self):
        pairs = dict(measure._scss_maps('$a: (("text": (name: "black"), "x": #000, nested: (y: 2px)));'))
        self.assertEqual(pairs["$a-text-name"], '"black"')
        self.assertEqual(pairs["$a-x"], "#000")
        self.assertEqual(pairs["$a-nested-y"], "2px")

    def test_css_props_know_their_theme(self):
        pairs = measure._css_props_by_block(":root{--a:#fff} [data-theme=dark]{--a:#000} @media (prefers-color-scheme: dark){:root{--b:red}}")
        self.assertEqual(pairs, [("--a", "#fff"), ("dark:--a", "#000"), ("dark:--b", "red")])

    def test_js_literals_are_read_not_run(self):
        pairs = dict(measure._js_walk('const p = {brand: {"100": "#001536"}}; var t = [{"value": "#EF", "name": "color.bg"}]; export const X = "#fff";'))
        self.assertEqual(pairs["p-brand-100"], "#001536")
        self.assertEqual(pairs["color.bg"], "#EF")
        self.assertEqual(pairs["X"], "#fff")

    def test_lookup_functions_resolve_through_maps(self):
        toks = [{"name": n, "key": measure.norm_name(n), "raw": v, "theme": "default", "file": "x"} for n, v in (
            ("$pal-black-primary", "#0b0c0c"), ("$fn-text-name", '"black"'), ("$text-colour", "fn-colour(text)"))]
        measure.resolve(toks)
        self.assertEqual(toks[2]["value"], "#0b0c0c")

    def test_roles_skip_inverse_tokens_and_check_contrast(self):
        def tok(name, hexv):
            rgb = C.parse(hexv)[0]
            return {"name": name, "key": measure.norm_name(name), "rgb": rgb, "alpha": 1, "theme": "default"}
        roles, notes = measure.pick_roles([tok("--bg", "#ffffff"), tok("--text-inverse", "#ffffff"), tok("--text", "#222222"),
                                           tok("--brand", "#0055ff")])
        self.assertEqual(roles["text"]["hex"], "#222222")
        self.assertEqual(roles["accent"]["hex"], "#0055FF")
        self.assertEqual(notes, [])

    def test_js_template_literals_use_constants_from_the_same_file(self):
        text = "const base = ', Arial, sans-serif';\nexport const FF_SANS = `Brand Sans${base}`;\nexport const BAD = `x${missing}`;"
        pairs = dict(measure._js_walk(text))
        self.assertEqual(pairs["FF_SANS"], "Brand Sans, Arial, sans-serif")
        self.assertNotIn("BAD", pairs)

    def test_colour_channels_kept_in_variables_resolve(self):
        toks = [{"key": k, "name": "--" + k, "raw": v} for k, v in
                [("brand-h", "210"), ("brand-s", "60%"), ("brand-l", "40%"),
                 ("brand", "hsl(var(--brand-h), var(--brand-s), var(--brand-l))")]]
        measure.resolve(toks)
        self.assertEqual(C.parse(toks[-1]["value"]), C.parse("hsl(210, 60%, 40%)"))

    def test_status_roles_take_the_strong_hue_not_the_tint_or_the_grey_text(self):
        def col(key, hexv):
            return {"key": key, "name": "--" + key, "theme": "default", "alpha": 1.0, "rgb": C.parse(hexv)[0]}
        colors = [col("bg", "#ffffff"), col("danger-background", "#fde8e8"), col("danger-text", "#333333"),
                  col("danger", "#c40000"), col("alert-info-fg", "#0050cc"), col("information-red", "#c40606")]
        roles, _ = measure.pick_roles(colors)
        self.assertEqual(roles["background"]["token"], "--bg")
        self.assertEqual(roles["danger"]["hex"], "#C40000")
        self.assertNotIn("info", {k for k, v in roles.items() if v["hex"] == "#C40606"})

    def test_a_measured_site_with_an_unread_page_scores_no_structure(self):
        m = json.loads((ROOT / "data" / "measurements" / "mygov-scot.json").read_text(encoding="utf-8"))
        page = {"status": "failed", "top_nav": [], "sections": [], "features": [], "language_options": []}
        ia = rank.score_measurement(m, page)["criteria"]["information_architecture"]
        self.assertEqual(ia["confidence"], "Unavailable")

    def test_consistency_rejects_labels_without_measurements(self):
        m = {"color": {"palette": [], "harmony": "achromatic", "roles": {}, "contrast": {}},
             "typography": {"sizes_px": [16.0], "scale_ratio": 1.2, "body_px_nearest_16": 16.0, "ui_family": "X", "families": []},
             "spacing": {"base_px": None, "values_px": []}}
        problems = db.consistency(m)
        self.assertEqual(len(problems), 3)
        for f in sorted((ROOT / "data" / "measurements").glob("*.json")):
            self.assertEqual(db.consistency(json.loads(f.read_text(encoding="utf-8"))), [], f.name)

    def test_schema_checker(self):
        schema = {"type": "object", "required": ["a"], "additionalProperties": False,
                  "properties": {"a": {"type": "string", "pattern": "^x"}, "b": {"type": "array", "minItems": 1}}}
        self.assertEqual(check({"a": "xy"}, schema), [])
        self.assertTrue(check({"a": "y", "c": 1}, schema))
        self.assertTrue(check({"b": []}, schema))


if __name__ == "__main__":
    unittest.main()
