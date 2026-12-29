#!/usr/bin/env python3
"""Turn a photo, painting or scene into a checked design-craft palette.

The method is references/17-palette-sources.md §2.1: downscale to about 200 px, cluster the pixels
in OKLab with k-means++ (k = 5–8, weighted by pixel count), rank the clusters by area and give each
one a job. The largest, least saturated clusters become the page and the surface, the darkest middle
cluster becomes the ink, the smallest, most saturated one the accent. The ink is pushed to OKLCH
L <= .25 and the page to L >= .95, then scripts/heritage_palette.py completes the light + dark token
set and solves every text pair for WCAG 2 and APCA, keeping hue.

    python3 scripts/image_palette.py photo.png                    # CSS, light + dark
    python3 scripts/image_palette.py photo.png --format report    # clusters, roles, every ratio
    python3 scripts/image_palette.py photo.png --format palette   # a data/heritage-palettes.json entry
    python3 scripts/image_palette.py photo.png --k 8 --seed 3 --out tokens.css

PNG is read with the standard library (8-bit and 16-bit RGB, RGBA, greyscale, greyscale + alpha and
palette images, not interlaced). Other formats (JPEG, WebP...) and interlaced PNGs need Pillow,
which is used when it is installed. Fully transparent pixels are skipped.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import struct
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heritage_palette  # noqa: E402
from palette import from_oklch, hexa, to_oklch  # noqa: E402
from validate_ui import check_contrast  # noqa: E402

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}  # PNG colour type -> samples per pixel
DEPTHS = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}
LONG_SIDE = 200      # downscale target (references/17 §2.1)
K_RANGE = (5, 8)
MAX_ITER = 40        # k-means iteration cap
PAGE_L, INK_L = 0.95, 0.25   # push the page up to and the ink down to these OKLCH lightnesses
PAGE_C, INK_C, MUTED_C = 0.03, 0.05, 0.06  # chroma caps: a page, ink and secondary ink stay calm


class ImageError(ValueError):
    """The file is not an image this script can read."""


# --- PNG (standard library) -------------------------------------------------------------------
def _chunks(data: bytes):
    pos = 8
    while pos < len(data):
        if pos + 8 > len(data):
            raise ImageError("the PNG file is truncated")
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body, crc = data[pos + 8:pos + 8 + length], data[pos + 8 + length:pos + 12 + length]
        if len(body) != length or len(crc) != 4:
            raise ImageError("the PNG file is truncated")
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != struct.unpack(">I", crc)[0]:
            raise ImageError(f"the PNG file is damaged (bad checksum in its {ctype.decode('latin-1')} chunk)")
        yield ctype, body
        pos += 12 + length
        if ctype == b"IEND":
            return


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def _unfilter(raw: bytes, height: int, stride: int, bpp: int):
    """Undo the PNG filters (types 0-4) and yield each scanline."""
    prev = bytearray(stride)
    pos = 0
    for _ in range(height):
        if pos + 1 + stride > len(raw):
            raise ImageError("the PNG image data is shorter than its size says")
        ftype, line = raw[pos], bytearray(raw[pos + 1:pos + 1 + stride])
        pos += 1 + stride
        if ftype == 1:    # Sub
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ftype == 2:  # Up
            line = bytearray((x + y) & 255 for x, y in zip(line, prev))
        elif ftype == 3:  # Average
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ftype == 4:  # Paeth
            for i in range(stride):
                left, upleft = (line[i - bpp], prev[i - bpp]) if i >= bpp else (0, 0)
                line[i] = (line[i] + _paeth(left, prev[i], upleft)) & 255
        elif ftype != 0:
            raise ImageError(f"unknown PNG filter type {ftype}")
        yield line
        prev = line


def _samples(line: bytes, depth: int, count: int) -> list[int]:
    if depth == 8:
        return list(line[:count])
    if depth == 16:
        return [line[i] << 8 | line[i + 1] for i in range(0, 2 * count, 2)]
    mask, out = (1 << depth) - 1, []
    for byte in line:
        out += [(byte >> shift) & mask for shift in range(8 - depth, -1, -depth)]
    return out[:count]


def read_png(data: bytes):
    """(width, height, rows): rows yields one list of (r, g, b, a) 8-bit tuples per scanline."""
    if not data.startswith(PNG_SIGNATURE):
        raise ImageError("not a PNG file")
    ihdr = plte = trns = None
    idat = []
    for ctype, body in _chunks(data):
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body[:13]) if len(body) == 13 else None
        elif ctype == b"PLTE":
            plte = [tuple(body[i:i + 3]) for i in range(0, len(body) - 2, 3)]
        elif ctype == b"tRNS":
            trns = body
        elif ctype == b"IDAT":
            idat.append(body)
    if ihdr is None:
        raise ImageError("the PNG file has no valid IHDR header")
    width, height, depth, ctype, _, _, interlace = ihdr
    if ctype not in CHANNELS or depth not in DEPTHS[ctype]:
        raise ImageError(f"unsupported PNG format (colour type {ctype}, bit depth {depth})")
    if interlace:
        raise ImageError("interlaced PNGs need Pillow (pip install pillow), or save the PNG without interlacing")
    if width == 0 or height == 0 or not idat:
        raise ImageError("the PNG file has no image data")
    if ctype == 3 and not plte:
        raise ImageError("the palette PNG has no PLTE chunk")
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as err:
        raise ImageError(f"the PNG image data is damaged ({err})") from err

    channels = CHANNELS[ctype]
    bits = channels * depth
    stride, bpp = (width * bits + 7) // 8, max(1, bits // 8)
    count = width * channels
    if ctype == 3:
        alphas = list(trns or b"") + [255] * (len(plte) - len(trns or b""))
    key = None
    if trns and ctype in (0, 2):
        key = struct.unpack(">" + "H" * (len(trns) // 2), trns[:len(trns) // 2 * 2])
    maxv = (1 << depth) - 1

    def to8(v: int) -> int:
        return v >> 8 if depth == 16 else v * 255 // maxv

    def rows():
        for line in _unfilter(raw, height, stride, bpp):
            s = _samples(line, depth, count)
            if ctype == 0:
                yield [(to8(v), to8(v), to8(v), 0 if key and v == key[0] else 255) for v in s]
            elif ctype == 2:
                yield [(to8(r), to8(g), to8(b), 0 if key and (r, g, b) == key[:3] else 255)
                       for r, g, b in zip(s[0::3], s[1::3], s[2::3])]
            elif ctype == 3:
                try:
                    yield [(*plte[i], alphas[i]) for i in s]
                except IndexError:
                    raise ImageError("the palette PNG uses a colour index past its palette") from None
            elif ctype == 4:
                yield [(to8(v), to8(v), to8(v), to8(a)) for v, a in zip(s[0::2], s[1::2])]
            else:
                yield [(to8(r), to8(g), to8(b), to8(a)) for r, g, b, a in zip(s[0::4], s[1::4], s[2::4], s[3::4])]

    return width, height, rows()


def _read_with_pillow(path: Path, why: str):
    try:
        from PIL import Image  # optional extra, imported only when needed
    except ImportError:
        raise ImageError(why if "Pillow" in why else f"{why}; install Pillow (pip install pillow) to read "
                         "JPEG, WebP and other formats, or save the image as a PNG") from None
    try:
        with Image.open(path) as im:
            im = im.convert("RGBA")
            if max(im.size) > 2 * LONG_SIDE:
                im.thumbnail((2 * LONG_SIDE, 2 * LONG_SIDE))
            width, height = im.size
            flat = list(im.getdata())
    except Exception as err:  # Pillow raises many kinds of errors for a bad file
        raise ImageError(f"can't read the image ({err})") from err
    return width, height, (flat[y * width:(y + 1) * width] for y in range(height))


def load_pixels(path) -> list[tuple[tuple[float, float, float], float]]:
    """The image downscaled to about LONG_SIDE px: [((r, g, b), weight)], fully transparent pixels skipped."""
    path = Path(path)
    data = path.read_bytes()
    if data.startswith(PNG_SIGNATURE):
        try:
            width, height, rows = read_png(data)
        except ImageError as err:
            if "interlaced" not in str(err):
                raise
            width, height, rows = _read_with_pillow(path, str(err))
    else:
        width, height, rows = _read_with_pillow(path, "not a PNG file")
    return downscale(width, height, rows)


def downscale(width: int, height: int, rows) -> list[tuple[tuple[float, float, float], float]]:
    """Box average to LONG_SIDE px on the long side; each cell's weight is its count of opaque pixels."""
    f = max(width, height) / LONG_SIDE
    ow, oh = (max(1, round(width / f)), max(1, round(height / f))) if f > 1 else (width, height)
    cols = [x * ow // width for x in range(width)]
    sums = [[0.0, 0.0, 0.0, 0.0] for _ in range(ow * oh)]
    for y, row in enumerate(rows):
        base = (y * oh // height) * ow
        for x, (r, g, b, a) in enumerate(row[:width]):
            if a == 0:
                continue
            w = a / 255
            cell = sums[base + cols[x]]
            cell[0] += r * w
            cell[1] += g * w
            cell[2] += b * w
            cell[3] += w
    out = [((r / n, g / n, b / n), n) for r, g, b, n in sums if n > 0]
    if not out:
        raise ImageError("the image has no visible pixels (all fully transparent)")
    return out


# --- OKLab and k-means++ ----------------------------------------------------------------------
def to_oklab(rgb) -> tuple[float, float, float]:
    big_l, c, h = to_oklch(rgb)
    return big_l, c * math.cos(math.radians(h)), c * math.sin(math.radians(h))


def from_oklab(big_l: float, a: float, b: float) -> tuple[int, int, int]:
    return from_oklch(big_l, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)


def lab_points(pixels) -> list[tuple[float, float, float, float]]:
    """Pixels in OKLab, merged into bins of 0.01 (weighted mean, summed weight) so k-means stays quick."""
    bins: dict = {}
    for rgb, w in pixels:
        lab = to_oklab(rgb)
        key = tuple(round(v * 100) for v in lab)
        acc = bins.setdefault(key, [0.0, 0.0, 0.0, 0.0])
        acc[0] += lab[0] * w
        acc[1] += lab[1] * w
        acc[2] += lab[2] * w
        acc[3] += w
    return [(s0 / w, s1 / w, s2 / w, w) for s0, s1, s2, w in bins.values()]


def _d2(p, c) -> float:
    return (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2


def _pick(rng: random.Random, weights: list[float]) -> int:
    target, run = rng.random() * sum(weights), 0.0
    for i, w in enumerate(weights):
        run += w
        if run >= target and w > 0:
            return i
    return max(range(len(weights)), key=weights.__getitem__)


def kmeans(points, k: int, seed: int = 1, iters: int = MAX_ITER) -> list[dict]:
    """Weighted k-means++ in OKLab. Returns clusters sorted by area: {lab, weight, area}."""
    rng = random.Random(seed)
    k = min(k, len(points))
    centres = [points[_pick(rng, [p[3] for p in points])][:3]]
    dist = [_d2(p, centres[0]) for p in points]
    while len(centres) < k:
        weights = [p[3] * d for p, d in zip(points, dist)]
        if sum(weights) <= 0:
            break
        centres.append(points[_pick(rng, weights)][:3])
        dist = [min(d, _d2(p, centres[-1])) for p, d in zip(points, dist)]
    assign = None
    for _ in range(iters):
        new = [min(range(len(centres)), key=lambda j: _d2(p, centres[j])) for p in points]
        if new == assign:
            break
        assign = new
        for j in range(len(centres)):
            members = [p for p, a in zip(points, assign) if a == j]
            w = sum(p[3] for p in members)
            if w > 0:  # an empty cluster keeps its centre and is dropped below
                centres[j] = tuple(sum(p[i] * p[3] for p in members) / w for i in range(3))
    total = sum(p[3] for p in points)
    weights = [0.0] * len(centres)
    for p, a in zip(points, assign):
        weights[a] += p[3]
    clusters = [{"lab": c, "weight": w, "area": w / total} for c, w in zip(centres, weights) if w > 0]
    for c in clusters:
        c["rgb"] = from_oklab(*c["lab"])
        c["hex"] = hexa(c["rgb"])
        c["L"], c["C"], c["h"] = to_oklch(c["rgb"])
        c["roles"] = []
    return sorted(clusters, key=lambda c: (-c["area"], c["hex"]))


# --- roles ------------------------------------------------------------------------------------
def _ground_score(c) -> float:
    """Large, calm and light: what a page or surface is made of (sky, ground, wall)."""
    return c["area"] * (1 - 0.75 * min(c["C"] / 0.12, 1.0)) * (0.4 + 0.6 * c["L"])


def _accent_score(c) -> float:
    """Saturated first, smaller breaks a near tie (the flower, the tile, the robe)."""
    return c["C"] * (1 - 0.5 * c["area"])


def _hue_gap(h1: float, h2: float) -> float:
    d = abs(h1 - h2) % 360
    return min(d, 360 - d)


def _at(c, big_l=None, max_c=None, h=None) -> tuple[int, int, int]:
    return from_oklch(c["L"] if big_l is None else big_l,
                      c["C"] if max_c is None else min(c["C"], max_c), c["h"] if h is None else h)


def assign_roles(clusters: list[dict]) -> tuple[dict, list[str]]:
    """Give each cluster its job (references/17 §2.1). Returns ({role: rgb}, notes on what was moved)."""
    notes: list[str] = []
    unused = list(clusters)

    def take(c, role):
        c["roles"].append(role)
        if c in unused:
            unused.remove(c)
        return c

    roles = {}
    bg = take(max(clusters, key=_ground_score), "bg")
    roles["bg"] = _at(bg, max(bg["L"], PAGE_L), PAGE_C)
    if bg["L"] < PAGE_L:
        notes.append(f"--bg: {bg['hex']} -> {hexa(roles['bg'])} (page pushed to L {PAGE_L}, hue kept)")
    bg_l = to_oklch(roles["bg"])[0]

    primary = take(max(unused or clusters, key=_accent_score), "primary")
    roles["primary"] = primary["rgb"]
    if primary["C"] < 0.04:
        notes.append(f"--accent: the image has no saturated colour, so the accent is {primary['hex']} "
                     "(choose a brand accent with scripts/palette.py if it needs one)")

    grounds = [c for c in unused if c["L"] >= 0.70 and c["C"] <= 0.08]
    if grounds:
        sc = take(max(grounds, key=_ground_score), "surface")
        sl = min(max(sc["L"], 0.90), 0.99)
        if abs(sl - bg_l) < 0.015:
            sl = bg_l - 0.03
        roles["surface"] = _at(sc, sl, PAGE_C + 0.005)
    else:  # no second calm ground: one step off the page, as heritage_palette does
        roles["surface"] = from_oklch(bg_l + min(0.02, 0.995 - bg_l), *to_oklch(roles["bg"])[1:])

    second = [c for c in unused if c["C"] >= 0.05]
    if second:
        apart = [c for c in second if _hue_gap(c["h"], primary["h"]) >= 25]
        a2 = take(max(apart or second, key=_accent_score), "accent-2")
        roles["accent-2"] = a2["rgb"]
    else:  # no second saturated colour: a deeper shade of the accent
        roles["accent-2"] = _at(primary, max(primary["L"] - 0.15, 0.25), primary["C"] * 0.8)
        notes.append(f"--accent-2: derived from the accent {primary['hex']} -> {hexa(roles['accent-2'])} "
                     "(no second saturated cluster)")

    gold = [c for c in unused if c["L"] >= 0.60 and c["C"] >= 0.07]
    if gold:
        orn = take(max(gold, key=lambda c: c["C"] + (0.05 if 50 <= c["h"] <= 110 else 0.0)), "ornament")
        roles["ornament"] = orn["rgb"]
    else:
        roles["ornament"] = None

    middle = sorted((c for c in unused if c["C"] <= 0.10), key=lambda c: c["L"]) or \
        sorted(unused, key=lambda c: c["L"])
    ink_src = middle[0] if middle else min((c for c in clusters if c is not bg), key=lambda c: c["L"], default=None)
    if ink_src is not None:
        take(ink_src, "ink")
        roles["ink"] = _at(ink_src, min(max(ink_src["L"], 0.17), INK_L), INK_C)
        if ink_src["L"] > INK_L:
            notes.append(f"--ink: {ink_src['hex']} -> {hexa(roles['ink'])} (ink pushed to L {INK_L}, hue kept)")
    else:  # a one-colour image: the page's own hue, dark
        roles["ink"] = from_oklch(0.22, min(to_oklch(roles["bg"])[1], 0.02), to_oklch(roles["bg"])[2])
        notes.append(f"--ink: derived from the page hue -> {hexa(roles['ink'])} (no dark cluster)")

    rest = [c for c in unused if c["C"] <= 0.10]
    muted_src = min(rest, key=lambda c: abs(c["L"] - 0.5)) if rest else ink_src
    if muted_src is not None:
        if muted_src is not ink_src:
            take(muted_src, "muted")
        elif "muted" not in muted_src["roles"]:
            muted_src["roles"].append("muted")
        roles["muted"] = _at(muted_src, min(max(muted_src["L"], 0.35), 0.52), MUTED_C)
    else:
        il, ic, ih = to_oklch(roles["ink"])
        roles["muted"] = from_oklch(0.48, ic, ih)
    for c in unused:
        c["roles"].append("-")
    return roles, notes


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "image"


def palette_from_image(path, k: int = 6, seed: int = 1) -> tuple[dict, list[dict], list[str]]:
    """(heritage-style palette entry, clusters, notes on colours pushed before solving)."""
    if not K_RANGE[0] <= k <= K_RANGE[1]:
        raise ImageError(f"--k must be between {K_RANGE[0]} and {K_RANGE[1]}")
    path = Path(path)
    clusters = kmeans(lab_points(load_pixels(path)), k, seed)
    roles, notes = assign_roles(clusters)
    area = {r: next((c["area"] for c in clusters if r in c["roles"]), 0.0) for r in ("bg", "primary")}
    p = {
        "id": f"image-{_slug(path.stem)}",
        "name_en": f"Image: {path.stem}",
        "name_ar": f"صورة: {path.stem}",
        "kind": "image",
        "study": None,
        "light": {name: (hexa(roles[name]) if roles[name] is not None else None)
                  for name in ("bg", "surface", "ink", "muted", "primary", "accent-2", "ornament")},
        "dark_bg": None,
        "rule": (f"Traced from {path.name}: {len(clusters)} OKLab k-means clusters (seed {seed}). "
                 f"Page from the largest calm area ({area['bg']:.0%}), accent from the smallest "
                 f"saturated one ({area['primary']:.0%}); ink pushed to L {INK_L}, page to L {PAGE_L}."),
    }
    return p, clusters, notes


def build(path, k: int = 6, seed: int = 1) -> tuple[dict, list[str], dict, list[dict]]:
    """(token sets per theme, notes on every colour change, palette entry, clusters)."""
    p, clusters, notes = palette_from_image(path, k, seed)
    sets = {theme: heritage_palette.build_theme(p, theme, notes) for theme in ("light", "dark")}
    return sets, notes, p, clusters


def to_css(sets: dict, p: dict) -> str:
    body = heritage_palette.to_css(sets, p["id"]).split("\n", 1)[1]
    return f"/* design-craft image palette: {p['name_en']} (scripts/image_palette.py) */\n{body}"


def report(sets: dict, notes: list[str], p: dict, clusters: list[dict]) -> list[str]:
    rows = [f"{p['name_en']} · {p['name_ar']}  (image)", p["rule"], "", "Clusters by area:"]
    for c in clusters:
        rows.append(f"  {c['hex']}  {c['area']:6.1%}  oklch({c['L']:.3f} {c['C']:.3f} {c['h']:5.1f})  "
                    f"{', '.join(c['roles'])}")
    rows.append("")
    return rows + heritage_palette.report(sets, notes, p)[3:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image", help="A PNG (any format with Pillow installed)")
    ap.add_argument("--k", type=int, default=6, help=f"Number of clusters, {K_RANGE[0]}-{K_RANGE[1]} (default 6)")
    ap.add_argument("--seed", type=int, default=1, help="Seed for k-means++ (same seed, same palette)")
    ap.add_argument("--format", choices=["css", "json", "report", "palette"], default="css")
    ap.add_argument("--out", help="Write to this file instead of stdout")
    args = ap.parse_args(argv)
    try:
        sets, notes, p, clusters = build(args.image, args.k, args.seed)
    except (ImageError, OSError) as err:
        print(f"Can't use {args.image}: {err}", file=sys.stderr)
        return 2
    css = to_css(sets, p)
    verdict = check_contrast(css)[0]
    if args.format == "json":
        text = json.dumps({theme: {f"--{k}": hexa(t[k]) for k in heritage_palette.ORDER}
                           for theme, t in sets.items()}, indent=2) + "\n"
    elif args.format == "palette":
        text = json.dumps(p, indent=2, ensure_ascii=False) + "\n"
    elif args.format == "report":
        text = "\n".join(report(sets, notes, p, clusters)) + f"\n\nvalidate_ui: {verdict['level']} {verdict['detail']}\n"
    else:
        text = css
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if verdict["level"] == "FAIL":
        print(f"Contrast check: {verdict['level']} {verdict['detail']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
