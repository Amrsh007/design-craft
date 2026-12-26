"""Tests for scripts/image_palette.py: the PNG decoder, k-means, roles, contrast and the export flags.

Every image is written at runtime with the small PNG encoder below. Pillow is never needed.
Run: python3 -m unittest discover -s tests
"""

import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import export_tokens  # noqa: E402
import heritage_palette  # noqa: E402
import image_palette  # noqa: E402
import validate_ui  # noqa: E402
from palette import hexa, to_oklch  # noqa: E402

SAND, SLATE, RED = (232, 220, 192), (106, 123, 140), (200, 32, 42)


# --- a tiny PNG encoder (colour types 0, 2, 3, 4, 6; 8-bit; filters 0-4) -----------------------
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if pa <= pb and pa <= pc else (b if pb <= pc else c)


def _filter(ftype, line, prev, bpp):
    out = bytearray()
    for i, x in enumerate(line):
        left = line[i - bpp] if i >= bpp else 0
        up = prev[i]
        upleft = prev[i - bpp] if i >= bpp else 0
        pred = (0, left, up, (left + up) >> 1, _paeth(left, up, upleft))[ftype]
        out.append((x - pred) & 255)
    return bytes([ftype]) + bytes(out)


def encode_png(width, height, pixels, ctype=2, palette=None, trns=None, filters=(0,), interlace=0):
    """pixels: one tuple of samples per pixel (palette images: (index,)). Row y uses filters[y % len]."""
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = width * bpp
    prev, raw = bytes(stride), bytearray()
    for y in range(height):
        line = bytes(v for px in pixels[y * width:(y + 1) * width] for v in px)
        raw += _filter(filters[y % len(filters)], line, prev, bpp)
        prev = line

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, ctype, 0, 0, interlace))
    if palette:
        out += chunk(b"PLTE", bytes(v for c in palette for v in c))
    if trns:
        out += chunk(b"tRNS", trns)
    return out + chunk(b"IDAT", zlib.compress(bytes(raw))) + chunk(b"IEND", b"")


def scene(width=40, height=30):
    """A large pale-sand area (top 2/3), a grey-blue band, a small saturated red block (2.5%)."""
    px = []
    for y in range(height):
        for x in range(width):
            px.append(RED if x >= width - 6 and y >= height - 5 else SLATE if y >= 20 else SAND)
    return px


def decode(data):
    w, h, rows = image_palette.read_png(data)
    return w, h, [px for row in rows for px in row]


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8")


class Decoder(unittest.TestCase):
    def test_rgb_all_filters(self):
        w, h = 7, 10
        px = [((x * 37 + y * 11) % 256, (x * 5 + y * 90) % 256, (x * y * 13) % 256) for y in range(h) for x in range(w)]
        for filters in ((0,), (1,), (2,), (3,), (4,), (0, 1, 2, 3, 4)):
            with self.subTest(filters=filters):
                self.assertEqual(decode(encode_png(w, h, px, 2, filters=filters)),
                                 (w, h, [(*p, 255) for p in px]))

    def test_rgba_and_grey(self):
        w, h = 5, 6
        rgba = [((x * 50) % 256, (y * 40) % 256, 99, (x * y * 30) % 256) for y in range(h) for x in range(w)]
        self.assertEqual(decode(encode_png(w, h, rgba, 6, filters=(4, 3, 2, 1, 0)))[2], rgba)
        grey = [((x * 40 + y) % 256,) for y in range(h) for x in range(w)]
        self.assertEqual(decode(encode_png(w, h, grey, 0, filters=(1, 4)))[2], [(g, g, g, 255) for (g,) in grey])
        ga = [((x * 40) % 256, (y * 50) % 256) for y in range(h) for x in range(w)]
        self.assertEqual(decode(encode_png(w, h, ga, 4, filters=(3, 2)))[2], [(g, g, g, a) for g, a in ga])

    def test_palette_with_transparency(self):
        pal = [SAND, SLATE, RED]
        w, h = 6, 5
        idx = [((x + y) % 3,) for y in range(h) for x in range(w)]
        data = encode_png(w, h, idx, 3, palette=pal, trns=bytes([255, 128]), filters=(0, 1, 2, 3, 4))
        want = [(*pal[i], (255, 128, 255)[i]) for (i,) in idx]
        self.assertEqual(decode(data)[2], want)

    def test_transparent_pixels_are_skipped(self):
        px = [(10, 20, 30, 0)] * 50 + [(*RED, 255)] * 50
        pixels = image_palette.downscale(10, 10, iter([px[i * 10:(i + 1) * 10] for i in range(10)]))
        self.assertEqual({rgb for rgb, _ in pixels}, {tuple(float(v) for v in RED)})
        self.assertAlmostEqual(sum(w for _, w in pixels), 50)

    def test_downscale_to_long_side(self):
        rows = ([(1, 2, 3, 255)] * 1000 for _ in range(250))
        pixels = image_palette.downscale(1000, 250, rows)
        self.assertEqual(len(pixels), 200 * 50)
        self.assertAlmostEqual(sum(w for _, w in pixels), 250000)

    def test_bad_files(self):
        good = encode_png(4, 4, [SAND] * 16)
        with self.assertRaisesRegex(image_palette.ImageError, "checksum"):
            image_palette.read_png(good[:40] + bytes([good[40] ^ 0xFF]) + good[41:])
        with self.assertRaisesRegex(image_palette.ImageError, "truncated"):
            image_palette.read_png(good[:-20])
        with self.assertRaisesRegex(image_palette.ImageError, "Pillow"):
            image_palette.read_png(encode_png(4, 4, [SAND] * 16, interlace=1))
        with self.assertRaises(image_palette.ImageError):
            image_palette.read_png(b"GIF89a not a png")


class Palette(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.png = Path(cls.tmp.name) / "dunes.png"
        cls.png.write_bytes(encode_png(40, 30, scene(), 2, filters=(0, 1, 2, 3, 4)))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_kmeans_is_deterministic(self):
        points = [(i / 50, ((i * 7) % 11 - 5) / 50, ((i * 3) % 13 - 6) / 50, 1 + i % 4) for i in range(60)]
        a = image_palette.kmeans(points, 6, seed=4)
        b = image_palette.kmeans(points, 6, seed=4)
        self.assertEqual([c["lab"] for c in a], [c["lab"] for c in b])
        self.assertAlmostEqual(sum(c["area"] for c in a), 1.0)
        self.assertEqual(image_palette.build(self.png, 6, 1)[2], image_palette.build(self.png, 6, 1)[2])

    def test_roles_follow_the_scene(self):
        sets, notes, p, clusters = image_palette.build(self.png)
        by_role = {r: c for c in clusters for r in c["roles"]}
        self.assertEqual(by_role["bg"]["hex"], hexa(SAND))
        self.assertEqual(by_role["primary"]["hex"], hexa(RED))
        self.assertEqual(by_role["ink"]["hex"], hexa(SLATE))
        self.assertEqual(set(p), {"id", "name_en", "name_ar", "kind", "study", "light", "dark_bg", "rule"})
        self.assertEqual((p["kind"], p["study"], p["dark_bg"]), ("image", None, None))
        self.assertEqual(set(p["light"]), {"bg", "surface", "ink", "muted", "primary", "accent-2", "ornament"})
        self.assertGreaterEqual(to_oklch(heritage_palette.rgb(p["light"]["bg"]))[0], 0.95 - 0.005)
        self.assertLessEqual(to_oklch(heritage_palette.rgb(p["light"]["ink"]))[0], 0.25 + 0.005)
        red_h = to_oklch(RED)[2]
        for token in ("accent", "accent-text"):
            h = to_oklch(sets["light"][token])[2]
            self.assertLess(min(abs(h - red_h), 360 - abs(h - red_h)), 5.0, token)
        bg_h, page_h = to_oklch(SAND)[2], to_oklch(sets["light"]["bg"])[2]
        self.assertLess(min(abs(bg_h - page_h), 360 - abs(bg_h - page_h)), 5.0)

    def test_completed_set_passes_contrast(self):
        sets, _, p, _ = image_palette.build(self.png)
        verdict = validate_ui.check_contrast(image_palette.to_css(sets, p))[0]
        self.assertEqual(verdict["level"], "PASS", verdict["detail"])
        for theme in ("light", "dark"):
            css = image_palette.to_css({"light": sets[theme], "dark": sets[theme]}, p)
            self.assertEqual(validate_ui.check_contrast(css)[0]["level"], "PASS", theme)

    def test_cli(self):
        for fmt in ("css", "json", "report", "palette"):
            with self.subTest(fmt=fmt):
                out = run(SCRIPTS / "image_palette.py", str(self.png), "--format", fmt)
                self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("validate_ui: PASS", run(SCRIPTS / "image_palette.py", str(self.png), "--format", "report").stdout)
        self.assertIn('"kind": "image"', run(SCRIPTS / "image_palette.py", str(self.png), "--format", "palette").stdout)
        self.assertEqual(run(SCRIPTS / "image_palette.py", str(Path(self.tmp.name) / "missing.png")).returncode, 2)
        bad = Path(self.tmp.name) / "broken.png"
        bad.write_bytes(self.png.read_bytes()[:60])
        self.assertEqual(run(SCRIPTS / "image_palette.py", str(bad)).returncode, 2)
        self.assertEqual(run(SCRIPTS / "image_palette.py", str(self.png), "--k", "3").returncode, 2)

    def test_export_tokens_image(self):
        base = export_tokens.gather(export_tokens.load_systems()[0])
        sets = image_palette.build(self.png)[0]
        for mode in ("light", "dark"):
            d = export_tokens.with_image(base, str(self.png), mode)
            with self.subTest(mode=mode):
                self.assertEqual(d["colors"]["background"], hexa(sets[mode]["bg"]))
                self.assertEqual(d["type"], base["type"])
                for fmt, writer in export_tokens.WRITERS.items():
                    self.assertNotIn("None", writer(d), fmt)
        for fmt in export_tokens.WRITERS:
            out = run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--image", str(self.png),
                      "--mode", "dark", "--format", fmt)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertNotIn("None", out.stdout, fmt)
        both = run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--image", str(self.png), "--heritage", "sand-sky")
        self.assertEqual(both.returncode, 2)
        self.assertEqual(run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--image", "missing.png").returncode, 2)

    def test_export_design_md_image(self):
        out = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--image", str(self.png), "--mode", "light")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("**Palette source:** Image: dunes", out.stdout)
        self.assertIn("scripts/image_palette.py", out.stdout)
        bg = image_palette.build(self.png)[0]["light"]["bg"]
        self.assertIn(f'background: "{hexa(bg)}"', out.stdout)
        both = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--image", str(self.png), "--brand", "#1F7A6D")
        self.assertEqual(both.returncode, 2)


if __name__ == "__main__":
    unittest.main()
