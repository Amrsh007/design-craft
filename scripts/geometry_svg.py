#!/usr/bin/env python3
"""Draw Islamic geometric stars and repeating tiles as SVG, constructed rather than typed in.

Every point comes from a compass-and-straightedge step done with trigonometry (references/18 §4):
a base circle, regular polygons inscribed in it, and the intersections of their edges.

    python3 scripts/geometry_svg.py star --points 8                     # outline, 24-unit icon grid
    python3 scripts/geometry_svg.py star --points 8 --family 3 --style solid --out star.svg
    python3 scripts/geometry_svg.py star --points 12 --draw lines       # the polygons themselves
    python3 scripts/geometry_svg.py tile --points 12 --lattice hex --size 96 --out tile.svg
    python3 scripts/geometry_svg.py tile --points 8 --color "#1F3C88" --format css
    python3 scripts/geometry_svg.py --list

Stars (`star`): an n-point star {n/k} on the 24-unit icon grid, centred at (12, 12), outer points on
the base circle r = 10 (the 20-unit live area, 2 units of padding). {n/k} joins every k-th of n points
on the circle: {8/2} is two squares (the second turned 45 degrees), {6/2} two triangles, {12/3} three
squares, {8/3} one continuous eight-point star. `--draw outline` (default) traces the silhouette:
the outer points plus the n points where neighbouring edges cross, which sit on a smaller circle of
radius r_in = R * cos(pi*k/n) / cos(pi*(k-1)/n)   (R = 10: {8/2} 7.654, {8/3} 5.412).
`--draw lines` draws the polygons edge by edge instead, so the crossings stay visible.
Outline icons follow the bundled Lucide set: stroke="currentColor", fill="none", round caps and
joins, stroke 2 (use --stroke 1.5 for icons shown at 32px and above). `--style solid` fills with
currentColor. No colour is ever written into an icon.

Tiles (`tile`): one seamless cell of a periodic pattern, made with Hankin's polygons-in-contact
method: lay a tiling of regular polygons, cast two rays from the midpoint of every edge at the
contact angle, and keep each ray up to where it meets the ray from the neighbouring edge. Rays from
both sides of a shared edge meet at its midpoint and carry on straight, so the lines run unbroken
from cell to cell.
  8  square lattice   4.8.8 tiling (octagons and squares), contact angle 67.5 degrees
  12 square lattice   2-uniform 3.12.12 / 3.4.3.12 tiling (dodecagons, squares, triangles), 75 degrees
  6  hex lattice      6.6.6 tiling (hexagons), 60 degrees: the interlaced six-point star pattern
  12 hex lattice      3.12.12 tiling (dodecagons and triangles), 75 degrees
  10 square lattice   not a true tiling: no periodic pattern has ten-fold symmetry, and no edge-to-edge
                      tiling of regular polygons has decagons. The cell holds one {10/3} star with
                      its points carried out to the cell edges; the star's two mirror lines make the
                      edges meet, so it repeats seamlessly, but the symmetry of the whole is only
                      four-fold. A true ten-fold field needs a quasi-periodic (Penrose / girih) layout.
A square cell is size x size. A hex cell is size x size*sqrt(3) (the smallest rectangle that repeats
a hexagonal lattice). Lines that cross the cell edge are written whole and cut by the viewBox, so the
edge pixels match the neighbouring cell exactly.

Background tiles sit at 5-8% opacity so text contrast is unchanged (18 §4); --opacity outside that
range prints a warning. The colour must be a hex value, because currentColor does not reach inside a
CSS data URI. Patterns are ornament: religious calligraphy, Quranic text above all, is never a pattern.

Standard library only. Exit 2 on invalid options.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path
from urllib.parse import quote

CENTRE = 12.0          # icon grid centre (24-unit grid)
R_OUTER = 10.0         # base circle: 20-unit live area, 2-unit padding
POINTS = (6, 8, 10, 12)
OPACITY_RANGE = (0.05, 0.08)
SVG_NS = "http://www.w3.org/2000/svg"

# points -> {lattice: (tiling name, Hankin contact angle in degrees)}; first lattice is the default.
TILINGS = {
    6: {"hex": ("6.6.6 hexagons", 60.0)},
    8: {"square": ("4.8.8 octagons and squares", 67.5)},
    10: {"square": ("single {10/3} star cell (not a ten-fold tiling)", 0.0)},
    12: {"hex": ("3.12.12 dodecagons and triangles", 75.0),
         "square": ("3.12.12 / 3.4.3.12 dodecagons, squares and triangles", 75.0)},
}


# --- numbers and SVG text ---------------------------------------------------------------------
def fmt(v: float) -> str:
    """Round to 3 decimals and drop trailing zeros (and -0)."""
    s = f"{round(v, 3):.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def polar(r: float, deg: float, cx: float = CENTRE, cy: float = CENTRE) -> tuple[float, float]:
    """Point on a circle; 0 degrees is up (12 o'clock) and angles run clockwise on screen."""
    a = math.radians(deg - 90.0)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def path_closed(pts) -> str:
    return "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"


# --- stars ------------------------------------------------------------------------------------
def valid_families(n: int) -> list[int]:
    """k for which {n/k} is a real star: 2 <= k < n/2."""
    return [k for k in range(2, (n + 1) // 2) if 2 * k < n]


def inner_radius(n: int, k: int, r: float = R_OUTER) -> float:
    """Radius of the crossings of neighbouring edges of {n/k}.

    The edge from outer point 0 to point k is a chord at distance r*cos(pi*k/n) from the centre,
    with its normal at angle pi*k/n. The edge from point 1 to point 1-k is its mirror image about
    the bisector of points 0 and 1 (angle pi/n), so the two cross on that bisector. The bisector is
    pi*(k-1)/n away from the chord's normal, so the crossing is at r*cos(pi*k/n) / cos(pi*(k-1)/n).
    For k = 2 this is r*cos(2*pi/n) / cos(pi/n): 7.654 for {8/2} with r = 10.
    """
    return r * math.cos(math.pi * k / n) / math.cos(math.pi * (k - 1) / n)


def star_outer(n: int, r: float = R_OUTER) -> list[tuple[float, float]]:
    return [polar(r, 360.0 * i / n) for i in range(n)]


def star_outline(n: int, k: int, r: float = R_OUTER) -> list[tuple[float, float]]:
    """Silhouette of {n/k}: 2n points alternating between r and the inner radius."""
    ri = inner_radius(n, k, r)
    pts = []
    for i in range(n):
        pts.append(polar(r, 360.0 * i / n))
        pts.append(polar(ri, 360.0 * (i + 0.5) / n))
    return pts


def star_polygons(n: int, k: int, r: float = R_OUTER) -> list[list[tuple[float, float]]]:
    """{n/k} as its gcd(n, k) separate closed polygons, each joining every k-th point."""
    outer = star_outer(n, r)
    d = math.gcd(n, k)
    polys = []
    for start in range(d):
        idx, seq = start, []
        while True:
            seq.append(outer[idx])
            idx = (idx + k) % n
            if idx == start:
                break
        polys.append(seq)
    return polys


def star_svg(n: int, k: int = 2, style: str = "outline", draw: str = "outline", stroke: float = 2.0) -> str:
    if draw == "lines":
        d = " ".join(path_closed(p) for p in star_polygons(n, k))
    else:
        d = path_closed(star_outline(n, k))
    head = f'<svg xmlns="{SVG_NS}" width="24" height="24" viewBox="0 0 24 24"'
    if style == "solid":
        paint = ' fill="currentColor" stroke="none"'
        if draw == "lines":
            paint = ' fill="currentColor" fill-rule="evenodd" stroke="none"'
    else:
        paint = (f' fill="none" stroke="currentColor" stroke-width="{fmt(stroke)}"'
                 ' stroke-linecap="round" stroke-linejoin="round"')
    return f'{head}{paint}><path d="{d}" /></svg>'


# --- tilings ----------------------------------------------------------------------------------
def regular(cx: float, cy: float, n: int, apothem: float, first_vertex_deg: float) -> list[tuple[float, float]]:
    """Regular n-gon by its apothem; angles in plain math degrees (counter-clockwise from +x)."""
    rc = apothem / math.cos(math.pi / n)
    return [(cx + rc * math.cos(math.radians(first_vertex_deg + 360.0 * i / n)),
             cy + rc * math.sin(math.radians(first_vertex_deg + 360.0 * i / n))) for i in range(n)]


def square_lattice(size: float, points: int, reach: int = 1):
    """Polygons of the 4.8.8 (8) or dodecagon/square/triangle (12) tiling around one size x size cell."""
    polys = []
    tan = math.tan(math.pi / points)
    edge = size * tan                     # edge of the big polygon whose flat-to-flat width is size
    for i in range(-reach, reach + 2):
        for j in range(-reach, reach + 2):
            x, y = i * size, j * size
            if points == 8:
                polys.append(regular(x + size / 2, y + size / 2, 8, size / 2, 22.5))
                polys.append(regular(x, y, 4, edge / 2, 0.0))              # diamond at the cell corner
            else:
                polys.append(regular(x + size / 2, y + size / 2, 12, size / 2, 15.0))
                polys.append(regular(x, y, 4, edge / 2, 45.0))             # axis-aligned square
                apex = size / 2 - edge / 2                                 # triangle tips on the axes
                half = edge / 2
                polys.append([(x - half, y + half), (x + half, y + half), (x, y + apex)])
                polys.append([(x - half, y - half), (x + half, y - half), (x, y - apex)])
                polys.append([(x + half, y - half), (x + half, y + half), (x + apex, y)])
                polys.append([(x - half, y - half), (x - half, y + half), (x - apex, y)])
    return polys


def hex_lattice(width: float, points: int, reach: int = 1):
    """Polygons of the 6.6.6 (6) or 3.12.12 (12) tiling around one width x width*sqrt(3) cell.

    Lattice spacing a = width, vectors (a, 0) and (a/2, a*sqrt(3)/2); the rectangle holds lattice
    points at its corners and its centre.
    """
    a = width
    h = a * math.sqrt(3) / 2
    centres = [(i * a + (j % 2) * a / 2, j * h)
               for j in range(-2 * reach, 2 * reach + 3) for i in range(-reach - 1, reach + 2)]
    polys = []
    for cx, cy in centres:
        if points == 6:
            polys.append(regular(cx, cy, 6, a / 2, 30.0))
        else:
            polys.append(regular(cx, cy, 12, a / 2, 15.0))
    if points == 12:
        # One small triangle in every gap between three dodecagons, its edges facing them.
        tri_apothem = a / math.sqrt(3) - a / 2
        lookup = {(round(x, 6), round(y, 6)) for x, y in centres}
        for cx, cy in centres:
            for (bx, by), (qx, qy) in (((cx + a, cy), (cx + a / 2, cy + h)),
                                       ((cx + a / 2, cy + h), (cx - a / 2, cy + h))):
                if (round(bx, 6), round(by, 6)) not in lookup or (round(qx, 6), round(qy, 6)) not in lookup:
                    continue
                gx, gy = (cx + bx + qx) / 3, (cy + by + qy) / 3
                tri = []
                for px, py in ((cx, cy), (bx, by), (qx, qy)):
                    dx, dy = gx - px, gy - py
                    dist = math.hypot(dx, dy)
                    tri.append((gx + 2 * tri_apothem * dx / dist, gy + 2 * tri_apothem * dy / dist))
                polys.append(tri)
    return polys


def _rotate(vx: float, vy: float, deg: float) -> tuple[float, float]:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return vx * c - vy * s, vx * s + vy * c


def _ray_meet(p, u, q, v):
    """Where ray p + t*u meets ray q + s*v (t, s >= 0), or None."""
    den = u[0] * v[1] - u[1] * v[0]
    if abs(den) < 1e-12:
        return None
    wx, wy = q[0] - p[0], q[1] - p[1]
    t = (wx * v[1] - wy * v[0]) / den
    s = (wx * u[1] - wy * u[0]) / den
    if t < -1e-9 or s < -1e-9:
        return None
    return p[0] + t * u[0], p[1] + t * u[1]


def hankin(poly, theta: float):
    """Polygons-in-contact motif for one polygon: segments from edge midpoints to ray crossings."""
    n = len(poly)
    gx, gy = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
    mids, fwd, back = [], [], []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ln = math.hypot(x1 - x0, y1 - y0)
        ex, ey = (x1 - x0) / ln, (y1 - y0) / ln
        inward = []
        for base in ((ex, ey), (-ex, -ey)):
            cands = [_rotate(*base, theta), _rotate(*base, -theta)]
            inward.append(max(cands, key=lambda d: d[0] * (gx - mx) + d[1] * (gy - my)))
        mids.append((mx, my))
        fwd.append(inward[0])     # heads toward vertex i+1
        back.append(inward[1])    # heads toward vertex i
    segs = []
    for i in range(n):
        j = (i + 1) % n           # edges i and j share vertex i+1
        hit = _ray_meet(mids[i], fwd[i], mids[j], back[j])
        if hit:
            segs.append((mids[i], hit))
            segs.append((mids[j], hit))
    return segs


def ten_fold_cell(size: float):
    """One {10/3} star in a square cell, every point carried straight out to the cell edge."""
    c = size / 2
    r = size * 0.32
    k = 3
    ri = inner_radius(10, k, r)
    segs = []
    outline = []
    for i in range(10):
        outline.append(polar(r, 36.0 * i, c, c))
        outline.append(polar(ri, 36.0 * (i + 0.5), c, c))
    for a, b in zip(outline, outline[1:] + outline[:1]):
        segs.append((a, b))
    for i in range(10):
        deg = 36.0 * i
        dx, dy = math.sin(math.radians(deg)), -math.cos(math.radians(deg))
        t = min(c / abs(dx) if abs(dx) > 1e-12 else math.inf, c / abs(dy) if abs(dy) > 1e-12 else math.inf)
        segs.append((polar(r, deg, c, c), (c + dx * t, c + dy * t)))
    return segs


def tile_geometry(points: int, lattice: str, size: float, stroke: float = 1.0):
    """(width, height, segments) for one seamless cell."""
    if points == 10:
        return size, size, ten_fold_cell(size)
    theta = TILINGS[points][lattice][1]
    if lattice == "square":
        width, height, polys = size, size, square_lattice(size, points)
    else:
        width, height, polys = size, size * math.sqrt(3), hex_lattice(size, points)
    pad = stroke
    seen, segs = set(), []
    for poly in polys:
        for a, b in hankin(poly, theta):
            if max(a[0], b[0]) < -pad or min(a[0], b[0]) > width + pad:
                continue
            if max(a[1], b[1]) < -pad or min(a[1], b[1]) > height + pad:
                continue
            key = tuple(sorted(((round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3)))))
            if key in seen or key[0] == key[1]:
                continue
            seen.add(key)
            segs.append((a, b))
    return width, height, segs


def tile_svg(points: int, lattice: str, size: float, color: str = "#000000", opacity: float = 0.06,
             stroke: float = 1.0, quote_char: str = '"') -> str:
    width, height, segs = tile_geometry(points, lattice, size, stroke)
    d = " ".join(f"M{fmt(a[0])} {fmt(a[1])} L{fmt(b[0])} {fmt(b[1])}" for a, b in segs)
    q = quote_char
    w, h = fmt(width), fmt(height)
    return (f"<svg xmlns={q}{SVG_NS}{q} width={q}{w}{q} height={q}{h}{q} viewBox={q}0 0 {w} {h}{q}>"
            f"<g fill={q}none{q} stroke={q}{color}{q} stroke-width={q}{fmt(stroke)}{q} "
            f"stroke-linecap={q}round{q} stroke-linejoin={q}round{q} opacity={q}{fmt(opacity)}{q}>"
            f"<path d={q}{d}{q}/></g></svg>")


def tile_css(points: int, lattice: str, size: float, color: str = "#000000", opacity: float = 0.06,
             stroke: float = 1.0, selector: str = "") -> str:
    """A CSS rule with the tile as a URL-encoded SVG data URI and its exact background-size."""
    svg = tile_svg(points, lattice, size, color, opacity, stroke, quote_char="'")
    uri = "data:image/svg+xml," + quote(svg, safe=" '/:=.,-")
    w, h = fmt(size), fmt(size * math.sqrt(3) if lattice == "hex" else size)
    sel = selector or f".pattern-{points}-{lattice}"
    return (f"{sel} {{\n"
            f"  /* {TILINGS[points][lattice][0]}; {fmt(opacity * 100)}% opacity, check text contrast on top */\n"
            f'  background-image: url("{uri}");\n'
            f"  background-size: {w}px {h}px;\n"
            f"  background-repeat: repeat;\n"
            f"}}\n")


# --- CLI --------------------------------------------------------------------------------------
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def list_text() -> str:
    lines = ["Stars (24-unit icon grid, outer r = 10, centre 12,12):"]
    for n in POINTS:
        fams = ", ".join(f"{{{n}/{k}}} inner r {inner_radius(n, k):.3f}" for k in valid_families(n))
        lines.append(f"  star --points {n:<3} --family {'|'.join(map(str, valid_families(n))):<5} {fams}")
    lines.append("  styles: outline (stroke currentColor) | solid (fill currentColor); --draw outline|lines")
    lines.append("Tiles (seamless cells, --format svg|css):")
    for n in POINTS:
        for lat, (name, theta) in TILINGS[n].items():
            angle = f", contact {fmt(theta)} deg" if theta else ""
            lines.append(f"  tile --points {n:<3} --lattice {lat:<7} {name}{angle}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Constructed Islamic geometric stars and tiles as SVG")
    parser.add_argument("--list", action="store_true", help="List the stars and tiles this can draw")
    sub = parser.add_subparsers(dest="cmd")
    p_star = sub.add_parser("star", help="An n-point star icon on the 24-unit grid")
    p_star.add_argument("--points", type=int, choices=POINTS, required=True)
    p_star.add_argument("--family", type=int, default=2, help="k in {n/k}, 2 <= k < n/2: 2 (default) or 3, more for 10 and 12 (see --list)")
    p_star.add_argument("--style", choices=("outline", "solid"), default="outline")
    p_star.add_argument("--draw", choices=("outline", "lines"), default="outline",
                        help="outline: silhouette (default); lines: the polygons with their crossings")
    p_star.add_argument("--stroke", type=float, default=2.0, help="Stroke width for outline style (default 2)")
    p_star.add_argument("--out", help="Write to this file instead of stdout")
    p_tile = sub.add_parser("tile", help="One seamless pattern cell, as SVG or a CSS background rule")
    p_tile.add_argument("--points", type=int, choices=POINTS, required=True)
    p_tile.add_argument("--lattice", choices=("square", "hex"), help="Default: hex for 6 and 12, square for 8 and 10")
    p_tile.add_argument("--size", type=int, default=96, help="Cell width in px, 24-1024 (default 96)")
    p_tile.add_argument("--color", default="#000000", help="Hex line colour (default #000000)")
    p_tile.add_argument("--opacity", type=float, default=0.06, help="0.05-0.08 for backgrounds (default 0.06)")
    p_tile.add_argument("--stroke", type=float, default=1.0, help="Line width in px (default 1)")
    p_tile.add_argument("--format", choices=("svg", "css"), default="svg")
    p_tile.add_argument("--selector", default="", help="CSS selector for --format css")
    p_tile.add_argument("--out", help="Write to this file instead of stdout")
    return parser


def write(text: str, out: str | None) -> None:
    if out:
        Path(out).write_text(text + ("" if text.endswith("\n") else "\n"), encoding="utf-8")
        print(f"Wrote {out}", file=sys.stderr)
    else:
        print(text)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list:
        print(list_text())
        return 0
    if not args.cmd:
        parser.error("choose star or tile, or pass --list")

    if args.cmd == "star":
        if args.family not in valid_families(args.points):
            parser.error(f"--family {args.family} is not a star for {args.points} points; "
                         f"use {' or '.join(map(str, valid_families(args.points)))}")
        if not 0.5 <= args.stroke <= 3:
            parser.error("--stroke must be between 0.5 and 3 on the 24-unit grid")
        write(star_svg(args.points, args.family, args.style, args.draw, args.stroke), args.out)
        return 0

    lattice = args.lattice or next(iter(TILINGS[args.points]))
    if lattice not in TILINGS[args.points]:
        parser.error(f"{args.points} points draws on: {', '.join(TILINGS[args.points])}")
    if not 24 <= args.size <= 1024:
        parser.error("--size must be between 24 and 1024")
    if not HEX_RE.match(args.color):
        parser.error("--color must be a hex colour like #1F3C88 (currentColor does not work in a data URI)")
    if not 0 < args.opacity <= 1:
        parser.error("--opacity must be above 0 and at most 1")
    if not 0.25 <= args.stroke <= args.size / 8:
        parser.error("--stroke must be at least 0.25 and at most size/8")
    lo, hi = OPACITY_RANGE
    if not lo <= args.opacity <= hi:
        print(f"Warning: opacity {args.opacity} is outside {lo}-{hi}; background ornament stays at 5-8% "
              "so text contrast holds (references/18 §4).", file=sys.stderr)
    color = args.color.upper()
    if args.format == "css":
        text = tile_css(args.points, lattice, args.size, color, args.opacity, args.stroke, args.selector)
    else:
        text = tile_svg(args.points, lattice, args.size, color, args.opacity, args.stroke)
    write(text, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
