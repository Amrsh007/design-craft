"""Tests for scripts/geometry_svg.py: constructed stars on the 24-unit grid and seamless tiles.

Run: python3 -m unittest tests.test_geometry_svg -v
"""

import math
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
SCRIPT = SCRIPTS / "geometry_svg.py"
EXAMPLES = ROOT / "icons" / "geometry"
sys.path.insert(0, str(SCRIPTS))

import geometry_svg as geo  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"
NUM = r"-?\d+(?:\.\d+)?"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def path_points(svg_text):
    """Every coordinate pair in the <path> data of an SVG, in order."""
    root = ET.fromstring(svg_text)
    pts = []
    for path in root.iter(NS + "path"):
        nums = [float(v) for v in re.findall(NUM, path.get("d"))]
        pts += list(zip(nums[0::2], nums[1::2]))
    return root, pts


def path_segments(svg_text):
    """Tile paths are 'Mx y Lx y' pairs; return them as ((x0, y0), (x1, y1))."""
    root = ET.fromstring(svg_text)
    d = root.find(f"{NS}g/{NS}path").get("d")
    segs = [((float(a), float(b)), (float(c), float(e)))
            for a, b, c, e in re.findall(rf"M({NUM}) ({NUM}) L({NUM}) ({NUM})", d)]
    return root, segs


def crossings(segs, axis, value, lo, hi):
    """Where segments meet the line axis=value (0 = x, 1 = y), keeping hits with the other coordinate in [lo, hi]."""
    hits = []
    for a, b in segs:
        if abs(b[axis] - a[axis]) < 1e-9:
            continue  # parallel to the edge
        t = (value - a[axis]) / (b[axis] - a[axis])
        if -1e-6 <= t <= 1 + 1e-6:
            other = a[1 - axis] + t * (b[1 - axis] - a[1 - axis])
            if lo - 1e-6 <= other <= hi + 1e-6:
                hits.append(other)
    return sorted(hits)


def dist(p, q=(12.0, 12.0)):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def line_meet(p1, p2, p3, p4):
    """Intersection of the infinite lines p1p2 and p3p4."""
    d = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
    a = p1[0] * p2[1] - p1[1] * p2[0]
    b = p3[0] * p4[1] - p3[1] * p4[0]
    return ((a * (p3[0] - p4[0]) - (p1[0] - p2[0]) * b) / d,
            (a * (p3[1] - p4[1]) - (p1[1] - p2[1]) * b) / d)


ALL_STARS = [(n, k) for n in geo.POINTS for k in geo.valid_families(n)]
ALL_TILES = [(n, lat) for n in geo.POINTS for lat in geo.TILINGS[n]]


class Stars(unittest.TestCase):
    def check_star(self, svg, n, k, draw):
        root, pts = path_points(svg)
        self.assertEqual(root.tag, NS + "svg")
        self.assertEqual(root.get("viewBox"), "0 0 24 24")
        self.assertEqual((root.get("width"), root.get("height")), ("24", "24"))
        self.assertNotIn("#", svg)  # no hard-coded colour: icons take currentColor
        outer = [p for p in pts if abs(dist(p) - 10) <= 0.01]
        self.assertEqual(len(set(outer)), n)
        if draw == "outline":
            self.assertEqual(len(pts), 2 * n)
            inner = [p for p in pts if abs(dist(p) - geo.inner_radius(n, k)) <= 0.01]
            self.assertEqual(len(inner), n)
        else:
            self.assertEqual(len(pts), n)  # the polygons visit every outer point once
        for x, y in pts:
            self.assertTrue(2 <= x <= 22 and 2 <= y <= 22, (x, y))
        # n-fold rotational symmetry of the point set about the centre
        step = 2 * math.pi / n
        for x, y in pts:
            dx, dy = x - 12, y - 12
            rx = 12 + dx * math.cos(step) - dy * math.sin(step)
            ry = 12 + dx * math.sin(step) + dy * math.cos(step)
            self.assertTrue(any(dist((rx, ry), q) <= 0.01 for q in pts), (n, k, x, y))

    def test_every_star_family_and_drawing(self):
        for n, k in ALL_STARS:
            for draw in ("outline", "lines"):
                for style in ("outline", "solid"):
                    with self.subTest(n=n, k=k, draw=draw, style=style):
                        self.check_star(geo.star_svg(n, k, style, draw), n, k, draw)

    def test_all_four_point_counts_are_available(self):
        self.assertEqual(set(geo.POINTS), {6, 8, 10, 12})
        for n in geo.POINTS:
            self.assertIn(2, geo.valid_families(n))

    def test_outline_matches_the_lucide_set(self):
        root = ET.fromstring(geo.star_svg(8))
        self.assertEqual(root.get("fill"), "none")
        self.assertEqual(root.get("stroke"), "currentColor")
        self.assertEqual(root.get("stroke-width"), "2")
        self.assertEqual(root.get("stroke-linecap"), "round")
        self.assertEqual(root.get("stroke-linejoin"), "round")
        solid = ET.fromstring(geo.star_svg(8, style="solid"))
        self.assertEqual(solid.get("fill"), "currentColor")

    def test_coordinates_have_at_most_three_decimals(self):
        for n, k in ALL_STARS:
            d = ET.fromstring(geo.star_svg(n, k)).find(NS + "path").get("d")
            self.assertFalse(re.search(r"\.\d{4,}", d), d)

    def test_eight_two_inner_radius_is_the_square_edge_crossing(self):
        # Two squares inscribed in r = 10, the second turned 45 degrees; cross an edge of each.
        sq_a = [geo.polar(10, a) for a in (0, 90, 180, 270)]
        sq_b = [geo.polar(10, a) for a in (45, 135, 225, 315)]
        hit = line_meet(sq_a[0], sq_a[1], sq_b[0], sq_b[1])
        self.assertAlmostEqual(dist(hit), 7.654, places=3)
        self.assertAlmostEqual(geo.inner_radius(8, 2), dist(hit), places=9)
        self.assertAlmostEqual(geo.inner_radius(8, 2), 10 * math.cos(math.pi / 4) / math.cos(math.pi / 8), places=12)
        _, pts = path_points(geo.star_svg(8, 2))
        self.assertAlmostEqual(dist(pts[1]), 7.654, delta=0.002)

    def test_eight_three_differs_and_matches_its_edge_crossing(self):
        outer = [geo.polar(10, 45 * i) for i in range(8)]
        hit = line_meet(outer[0], outer[3], outer[1], outer[6])  # edges 0-3 and 1-6 cross between 0 and 1
        self.assertAlmostEqual(geo.inner_radius(8, 3), dist(hit), places=9)
        self.assertAlmostEqual(geo.inner_radius(8, 3), 5.412, places=3)
        self.assertNotAlmostEqual(geo.inner_radius(8, 3), geo.inner_radius(8, 2), places=1)

    def test_every_inner_radius_is_an_edge_crossing(self):
        for n, k in ALL_STARS:
            with self.subTest(n=n, k=k):
                outer = [geo.polar(10, 360.0 * i / n) for i in range(n)]
                hit = line_meet(outer[0], outer[k], outer[1], outer[(1 - k) % n])
                self.assertAlmostEqual(geo.inner_radius(n, k), dist(hit), places=9)
                angle = math.degrees(math.atan2(hit[0] - 12, 12 - hit[1])) % 360
                self.assertAlmostEqual(angle, 180.0 / n, places=6)  # on the bisector of points 0 and 1
        self.assertAlmostEqual(geo.inner_radius(5, 2) / 10, (3 - math.sqrt(5)) / 2, places=12)  # pentagram check

    def test_cli_star_writes_a_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "s.svg"
            res = run("star", "--points", 12, "--family", 3, "--stroke", 1.5, "--out", out)
            self.assertEqual(res.returncode, 0, res.stderr)
            svg = out.read_text(encoding="utf-8")
            self.check_star(svg, 12, 3, "outline")
            self.assertIn('stroke-width="1.5"', svg)


class Tiles(unittest.TestCase):
    def test_every_tile_parses_and_has_its_size(self):
        for n, lat in ALL_TILES:
            for size in (48, 96):
                with self.subTest(n=n, lattice=lat, size=size):
                    root, segs = path_segments(geo.tile_svg(n, lat, size))
                    w = float(root.get("width"))
                    h = float(root.get("height"))
                    self.assertEqual(w, size)
                    self.assertAlmostEqual(h, size * math.sqrt(3) if lat == "hex" else size, places=3)
                    self.assertEqual(root.get("viewBox"), f"0 0 {root.get('width')} {root.get('height')}")
                    self.assertGreater(len(segs), 4)

    def test_edges_line_up_for_a_seamless_repeat(self):
        for n, lat in ALL_TILES:
            with self.subTest(n=n, lattice=lat):
                root, segs = path_segments(geo.tile_svg(n, lat, 96))
                w, h = float(root.get("width")), float(root.get("height"))
                for axis, far, span in ((0, w, h), (1, h, w)):
                    near_hits = crossings(segs, axis, 0.0, 0.0, span)
                    far_hits = crossings(segs, axis, far, 0.0, span)
                    self.assertTrue(near_hits, f"nothing crosses the {'xy'[axis]} = 0 edge")
                    for v in near_hits:
                        self.assertTrue(any(abs(v - u) <= 0.01 for u in far_hits), (axis, v, far_hits))
                    for v in far_hits:
                        self.assertTrue(any(abs(v - u) <= 0.01 for u in near_hits), (axis, v, near_hits))

    def test_whole_pattern_is_periodic(self):
        # A segment that reaches past the right or bottom edge must also be drawn one period back,
        # where its copy crosses the left or top edge. (The ten-fold cell stops at its edges.)
        for n, lat in ALL_TILES:
            if n == 10:
                continue
            with self.subTest(n=n, lattice=lat):
                root, segs = path_segments(geo.tile_svg(n, lat, 96))
                w, h = float(root.get("width")), float(root.get("height"))
                checked = 0
                for a, b in segs:
                    for axis, period in ((0, w), (1, h)):
                        if not (max(a[axis], b[axis]) > period + 0.01 and min(a[axis], b[axis]) > 0.01):
                            continue
                        shift = (period, 0) if axis == 0 else (0, period)
                        ta = (a[0] - shift[0], a[1] - shift[1])
                        tb = (b[0] - shift[0], b[1] - shift[1])
                        found = any((dist(p, ta) <= 0.01 and dist(q, tb) <= 0.01)
                                    or (dist(p, tb) <= 0.01 and dist(q, ta) <= 0.01) for p, q in segs)
                        self.assertTrue(found, (a, b, axis))
                        checked += 1
                self.assertGreater(checked, 0)

    def test_colour_and_opacity_are_written(self):
        root = ET.fromstring(geo.tile_svg(8, "square", 96, "#1F3C88", 0.07))
        g = root.find(NS + "g")
        self.assertEqual(g.get("stroke"), "#1F3C88")
        self.assertEqual(g.get("opacity"), "0.07")
        self.assertEqual(g.get("fill"), "none")

    def test_css_data_uri_decodes_to_valid_svg(self):
        for n, lat in ALL_TILES:
            with self.subTest(n=n, lattice=lat):
                css = geo.tile_css(n, lat, 96, "#1F3C88", 0.06)
                m = re.search(r'background-image: url\("([^"]+)"\);', css)
                self.assertIsNotNone(m, css)
                uri = m.group(1)
                self.assertTrue(uri.startswith("data:image/svg+xml,"))
                payload = uri.split(",", 1)[1]
                for raw in ('"', "#", "<", ">", "%3c%3c"):
                    self.assertNotIn(raw, payload)
                root = ET.fromstring(unquote(payload))
                self.assertEqual(root.tag, NS + "svg")
                self.assertEqual(root.find(NS + "g").get("stroke"), "#1F3C88")
                h = 96 * math.sqrt(3) if lat == "hex" else 96
                size = re.search(rf"background-size: ({NUM})px ({NUM})px;", css)
                self.assertEqual(float(size.group(1)), 96)
                self.assertAlmostEqual(float(size.group(2)), h, places=3)
                self.assertEqual(root.get("height"), size.group(2))

    def test_cli_css_output(self):
        res = run("tile", "--points", 12, "--lattice", "square", "--color", "#1F3C88", "--format", "css",
                  "--selector", ".hero")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(res.stdout.startswith(".hero {"))
        self.assertIn("background-size: 96px 96px;", res.stdout)
        self.assertEqual(res.stderr, "")

    def test_opacity_outside_range_warns_but_succeeds(self):
        for value in ("0.2", "0.01"):
            res = run("tile", "--points", 8, "--opacity", value)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Warning", res.stderr)
            ET.fromstring(res.stdout)
        for value in ("0.05", "0.06", "0.08"):
            res = run("tile", "--points", 8, "--opacity", value)
            self.assertEqual(res.returncode, 0)
            self.assertEqual(res.stderr, "")

    def test_all_four_point_counts_tile(self):
        self.assertEqual({n for n, _ in ALL_TILES}, {6, 8, 10, 12})
        self.assertIn("square", geo.TILINGS[8])
        self.assertIn("hex", geo.TILINGS[6])
        self.assertEqual(set(geo.TILINGS[12]), {"square", "hex"})


class Cli(unittest.TestCase):
    def test_list(self):
        res = run("--list")
        self.assertEqual(res.returncode, 0)
        for word in ("{6/2}", "{8/2}", "{8/3}", "{10/3}", "{12/2}", "--lattice hex", "--lattice square"):
            self.assertIn(word, res.stdout)

    def test_invalid_options_exit_2(self):
        cases = [
            ("star", "--points", 7),
            ("star", "--points", 6, "--family", 3),
            ("star", "--points", 8, "--stroke", 9),
            ("star",),
            ("tile", "--points", 7),
            ("tile", "--points", 6, "--lattice", "square"),
            ("tile", "--points", 8, "--color", "red"),
            ("tile", "--points", 8, "--color", "currentColor"),
            ("tile", "--points", 8, "--size", 4),
            ("tile", "--points", 8, "--opacity", 0),
            ("tile", "--points", 8, "--format", "png"),
            (),
        ]
        for args in cases:
            with self.subTest(args=args):
                self.assertEqual(run(*args).returncode, 2)


class Examples(unittest.TestCase):
    # file -> the command in icons/geometry/README.md that makes it
    MADE_BY = {
        "star-6.svg": ("star", "--points", "6"),
        "star-8.svg": ("star", "--points", "8"),
        "star-10.svg": ("star", "--points", "10", "--family", "3"),
        "star-12.svg": ("star", "--points", "12", "--family", "4"),
        "star-8-solid.svg": ("star", "--points", "8", "--style", "solid"),
        "tile-8-square.svg": ("tile", "--points", "8", "--lattice", "square", "--size", "96"),
        "tile-6-hex.svg": ("tile", "--points", "6", "--lattice", "hex", "--size", "96"),
        "tile-12-hex.svg": ("tile", "--points", "12", "--lattice", "hex", "--size", "96"),
        "tile-12-square.svg": ("tile", "--points", "12", "--lattice", "square", "--size", "96"),
        "tile-10-square.svg": ("tile", "--points", "10", "--size", "96"),
    }

    def test_examples_match_the_generator(self):
        readme = (EXAMPLES / "README.md").read_text(encoding="utf-8")
        for name, args in self.MADE_BY.items():
            with self.subTest(file=name):
                text = (EXAMPLES / name).read_text(encoding="utf-8")
                ET.fromstring(text)
                res = run(*args)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(text.strip(), res.stdout.strip())
                self.assertIn(" ".join(args), readme)
        self.assertEqual({p.name for p in EXAMPLES.glob("*.svg")}, set(self.MADE_BY))

    def test_readme_keeps_calligraphy_out_of_patterns(self):
        readme = (EXAMPLES / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn("calligraphy", readme)


if __name__ == "__main__":
    unittest.main()
