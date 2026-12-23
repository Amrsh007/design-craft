"""Tests for the icon colour data and its pair checker.

Run: python3 -m unittest discover -s tests
"""

import copy
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import icon_colors as I  # noqa: E402
from dbkit import db  # noqa: E402
from validate_ui import parse_color  # noqa: E402

REFERENCE = ROOT / "references" / "16-icon-banner-color.md"


def rgb(value):
    return tuple(round(v) for v in parse_color(value, {})[:3])


def findings(ground, logo, *tones):
    """{check: level} for one pair."""
    return {i["check"]: i["level"] for i in I.check_pair(rgb(ground), rgb(logo), [rgb(t) for t in tones])}


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPTS / "icon_colors.py"), *args],
                          capture_output=True, text=True, encoding="utf-8")


class Data(unittest.TestCase):
    def setUp(self):
        self.data = db.icon_colors()

    def test_data_is_valid(self):
        self.assertEqual(db.icon_color_errors(self.data), [])
        self.assertEqual(len(self.data["pairs"]), 14)
        self.assertEqual(sum(g["icons"] for g in self.data["groups"]), 100)

    def test_a_value_that_does_not_follow_from_its_colour_is_caught(self):
        for path, value, message in (
            (("pairs", 0, "ground", "hex"), "#884422", "do not match"),
            (("pairs", 0, "ground", "h"), 20, "hue does not match"),
            (("pairs", 0, "contrast"), 4.5, "contrast does not match"),
            (("pairs", 1, "name"), self.data["pairs"][0]["name"], "duplicate name"),
            (("banners", "flat_at_4_5"), 40, "counts do not add up"),
        ):
            with self.subTest(path=path):
                broken = copy.deepcopy(self.data)
                target = broken
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                self.assertTrue(any(message in e for e in db.icon_color_errors(broken)), message)

    def test_the_reference_repeats_the_data(self):
        text = REFERENCE.read_text(encoding="utf-8")

        def c(value):
            return f"{value:.2f}".lstrip("0")

        for g in self.data["groups"]:
            row = (f"| {g['en']} | {g['icons']} / {g['flat']} "
                   f"| {c(g['ground_c']['median'])} ({c(g['ground_c']['p75'])}) "
                   f"| {c(g['logo_c']['median'])} ({c(g['logo_c']['p75'])}) "
                   f"| {g['contrast']['median']:.1f} ({g['contrast']['p25']:.1f}–{g['contrast']['p75']:.1f}) "
                   f"| {g['logo_share_pct_median']}% | {g['flat_at_4_5']} of {g['flat']} |")
            with self.subTest(group=g["id"]):
                self.assertTrue(row in text, row)
        b = self.data["banners"]
        for label, key, unit in (("Logo block, width of the banner", "block_width_pct", "%"),
                                 ("Logo block, height of the banner", "block_height_pct", "%"),
                                 ("Contrast", "contrast", "")):
            with self.subTest(banner=key):
                values = " | ".join(f"{b[key][q]}{unit}" for q in ("p25", "median", "p75"))
                self.assertTrue(f"| {label} | {values} |" in text, values)


class Rules(unittest.TestCase):
    def test_measured_pairs_warn_only_where_the_reference_says(self):
        expected = {"MUBI": {"Ground colour", "Logo colour"}, "Omega": {"Logo contrast"},
                    "Patek Philippe (PP Training)": {"Logo contrast"}}
        for p in db.icon_colors()["pairs"]:
            with self.subTest(pair=p["name"]):
                got = findings(p["ground"]["hex"], p["logo"]["hex"])
                self.assertNotIn("FAIL", got.values())
                self.assertEqual({k for k, v in got.items() if v == "WARN"}, expected.get(p["name"], set()))

    def test_disliked_grounds_warn(self):
        for name, ground in (("olive", "#808000"), ("dark olive", "#3B3B10"), ("brown", "#5C4033"),
                             ("orange", "#E8772E"), ("bright red", "#E50914"), ("vivid blue", "#1D4ED8"),
                             ("mid grey", "#777777"), ("cream too strong", "#FBEFD0")):
            with self.subTest(ground=name):
                self.assertEqual(I.check_ground(rgb(ground))[0], "WARN")

    def test_quiet_grounds_pass(self):
        for ground in ("#043342", "#4A0E0E", "#000000", "#0B0B0D", "#FFFFFF", "oklch(0.28 0.07 300)"):
            with self.subTest(ground=ground):
                self.assertEqual(I.check_ground(rgb(ground))[0], "PASS")

    def test_the_quieter_colour_it_suggests_passes(self):
        for ground in ("#1D4ED8", "#16A34A", "#7C3AED", "#0EA5A5", "#2563EB"):
            with self.subTest(ground=ground):
                suggested = re.search(r"#[0-9A-F]{6}", I.check_ground(rgb(ground))[1])
                self.assertIsNotNone(suggested)
                self.assertEqual(I.check_ground(rgb(suggested.group()))[0], "PASS")

    def test_metal_is_muted_and_sits_on_black_or_a_cool_grey(self):
        self.assertEqual(findings("#0B0B0D", "#C9A866")["Logo colour"], "PASS")
        self.assertEqual(findings("#333A40", "#C9A866")["Logo colour"], "PASS")
        self.assertEqual(findings("#0B0B0D", "#FFD700")["Logo colour"], "WARN")    # a yellow, not a metal
        self.assertEqual(findings("#043342", "#C9A866")["Logo colour"], "WARN")    # on a coloured ground
        self.assertEqual(findings("#2A251E", "#C9A866")["Logo colour"], "WARN")    # on a warm grey

    def test_contrast_steps(self):
        self.assertEqual([I.check_contrast(r)[0] for r in (6, 5.9, 3, 2.9)], ["PASS", "WARN", "WARN", "FAIL"])
        self.assertEqual([I.check_contrast(r, tone=True)[0] for r in (4.5, 4.4, 2.9)], ["PASS", "WARN", "FAIL"])

    def test_tones_keep_one_hue_and_the_weakest_one_is_judged(self):
        good = findings("#0B0B0D", "#C9A866", "#947943", "#E3CC98")
        self.assertEqual(set(good.values()), {"PASS"})
        self.assertEqual(findings("#0B0B0D", "#C9A866", "#E3CC98", "#3A2F1A")["Weakest tone"], "FAIL")
        self.assertEqual(findings("#0B0B0D", "#C9A866", "#4C7FA0")["One hue"], "WARN")


class Cli(unittest.TestCase):
    def test_json_and_exit_codes(self):
        ok = run("#043342", "#EAF4F8", "--format", "json", "--strict")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        report = json.loads(ok.stdout)
        self.assertEqual((report["ground"], report["logo"], report["score"]), ("#043342", "#EAF4F8", 100))
        self.assertIn("nearest_measured", report)
        self.assertEqual(run("#E50914", "#FFFFFF").returncode, 0)                 # warnings only
        self.assertEqual(run("#E50914", "#FFFFFF", "--strict").returncode, 1)
        self.assertEqual(run("#777777", "#888888").returncode, 1)                 # under 3:1

    def test_a_colour_it_cannot_judge_is_refused(self):
        for bad in ("nonsense", "rgba(0,0,0,.5)"):
            with self.subTest(colour=bad):
                out = run(bad, "#FFFFFF")
                self.assertEqual(out.returncode, 2)
                self.assertIn("Can't use", out.stderr)

    def test_a_brands_own_pair_is_recognised(self):
        p = db.icon_colors()["pairs"][0]
        near = I.nearest(rgb(p["ground"]["hex"]), rgb(p["logo"]["hex"]))
        self.assertEqual((near["name"], near["distance"]), (p["name"], 0))

    def test_list_shows_every_measured_name(self):
        out = run("--list").stdout
        data = db.icon_colors()
        for name in [p["name"] for p in data["pairs"]] + data["black_white_only"]:
            self.assertIn(name, out)


class Wiring(unittest.TestCase):
    def test_the_reference_is_found_from_the_skill_and_the_prompts(self):
        for path in ("SKILL.md", "README.md", "platforms/cursor-rule.mdc"):
            self.assertIn("references/16-icon-banner-color.md", (ROOT / path).read_text(encoding="utf-8"), path)
        for path in ("02-color-type-darkmode.md", "05-domains-apps-web-desktop-icons.md", "08-icon-system.md",
                     "10-platform-conventions.md", "13-site-database.md", "15-research-notes.md"):
            self.assertIn("16-icon-banner-color.md", (ROOT / "references" / path).read_text(encoding="utf-8"), path)

    def test_every_example_pair_in_the_docs_passes(self):
        seen = 0
        for path in (REFERENCE, ROOT / "references" / "08-icon-system.md", ROOT / "README.md"):
            for line in re.findall(r"icon_colors\.py (\"[^\n`]+)", path.read_text(encoding="utf-8")):
                colours = re.findall(r"\"([^\"]+)\"|(?<= )(white)\b", line)
                ground, logo, *tones = [a or b for a, b in colours]
                with self.subTest(file=path.name, pair=(ground, logo)):
                    self.assertEqual(set(findings(ground, logo, *tones).values()), {"PASS"})
                seen += 1
        self.assertGreaterEqual(seen, 5)


if __name__ == "__main__":
    unittest.main()
