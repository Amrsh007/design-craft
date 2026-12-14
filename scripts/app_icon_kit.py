#!/usr/bin/env python3
"""
Build a web and app icon kit from one square SVG mark.

Usage:
  python3 app_icon_kit.py --svg mark.svg --bg "#C8472A" --out icon-kit/ [--name "My App"] [--theme "#C8472A"]

Always written (standard library only):
  favicon.svg            the mark on its background, rounded, for <link rel="icon" type="image/svg+xml">
  icon-maskable.svg      full-bleed background, mark scaled into the 80% maskable safe zone
  site.webmanifest       name, colours and the icon list
  head-tags.html         the <link> and <meta> tags to paste into <head>

Written only when `cairosvg` is installed (pip install cairosvg; optional, never required):
  favicon-32.png, apple-touch-icon.png (180), icon-192.png, icon-512.png, icon-maskable-512.png
Without it the script lists the PNG sizes still needed, so any converter can finish the kit.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PNG_SIZES = [
    ("favicon-32.png", 32, "favicon"),
    ("apple-touch-icon.png", 180, "favicon"),
    ("icon-192.png", 192, "favicon"),
    ("icon-512.png", 512, "favicon"),
    ("icon-maskable-512.png", 512, "maskable"),
]
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def inner_svg(svg_text: str) -> tuple[str, str]:
    """Return (viewBox, inner markup) of the source mark."""
    svg_text = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->", "", svg_text, flags=re.S).strip()
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", svg_text, re.S | re.I)
    if not m:
        raise ValueError("The input is not an <svg> document")
    attrs, body = m.group(1), m.group(2)
    vb = re.search(r'viewBox=["\']([^"\']+)["\']', attrs)
    if vb:
        view_box = vb.group(1)
    else:
        w = re.search(r'width=["\']([\d.]+)', attrs)
        h = re.search(r'height=["\']([\d.]+)', attrs)
        if not (w and h):
            raise ValueError("The mark needs a viewBox or width and height")
        view_box = f"0 0 {w.group(1)} {h.group(1)}"
    # Keep presentation attributes set on the root (stroke, fill, stroke-width) on a wrapping group.
    keep = " ".join(re.findall(r'\b(?:fill|stroke|stroke-width|stroke-linecap|stroke-linejoin)=["\'][^"\']*["\']', attrs))
    return view_box, (f"<g {keep}>{body.strip()}</g>" if keep else body.strip())


def compose(view_box: str, body: str, bg: str, fg: str, scale: float, radius_pct: float) -> str:
    """Place the mark centred on a 512 canvas at `scale` of its width, over a (rounded) background."""
    x, y, w, h = (float(v) for v in view_box.replace(",", " ").split())
    size = 512 * scale
    k = size / max(w, h)
    tx = (512 - w * k) / 2 - x * k
    ty = (512 - h * k) / 2 - y * k
    r = 512 * radius_pct
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        f'<rect width="512" height="512" rx="{r:g}" fill="{bg}"/>'
        f'<g transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})" color="{fg}">{body}</g>'
        "</svg>\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Build favicon, maskable icon and manifest from one SVG mark")
    ap.add_argument("--svg", required=True, help="Square SVG mark (uses currentColor or its own colours)")
    ap.add_argument("--bg", required=True, help="Background hex, e.g. #C8472A")
    ap.add_argument("--fg", default="#FFFFFF", help="Colour for currentColor in the mark (default #FFFFFF)")
    ap.add_argument("--out", required=True, help="Output folder")
    ap.add_argument("--name", default="App", help="App name for the manifest")
    ap.add_argument("--theme", default="", help="theme_color (default: --bg)")
    args = ap.parse_args()

    for value in (args.bg, args.fg) + ((args.theme,) if args.theme else ()):
        if not HEX_RE.match(value):
            print(f"Colour must be #RGB or #RRGGBB: {value}", file=sys.stderr)
            return 2

    view_box, body = inner_svg(Path(args.svg).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    favicon = compose(view_box, body, args.bg, args.fg, scale=0.62, radius_pct=0.22)
    maskable = compose(view_box, body, args.bg, args.fg, scale=0.60, radius_pct=0)
    (out / "favicon.svg").write_text(favicon, encoding="utf-8")
    (out / "icon-maskable.svg").write_text(maskable, encoding="utf-8")

    manifest = {
        "name": args.name,
        "short_name": args.name[:12],
        "theme_color": args.theme or args.bg,
        "background_color": args.bg,
        "display": "standalone",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }
    (out / "site.webmanifest").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "head-tags.html").write_text(
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
        '<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">\n'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
        '<link rel="manifest" href="/site.webmanifest">\n'
        f'<meta name="theme-color" content="{args.theme or args.bg}">\n',
        encoding="utf-8",
    )

    try:
        import cairosvg  # optional
    except ImportError:
        cairosvg = None
    if cairosvg:
        for filename, px, kind in PNG_SIZES:
            src = maskable if kind == "maskable" else favicon
            cairosvg.svg2png(bytestring=src.encode("utf-8"), write_to=str(out / filename),
                             output_width=px, output_height=px)
        print(f"Wrote SVG, manifest, head tags and {len(PNG_SIZES)} PNGs to {out}")
    else:
        print(f"Wrote favicon.svg, icon-maskable.svg, site.webmanifest and head-tags.html to {out}")
        print("PNG step skipped (cairosvg not installed). Export these from the two SVGs with any converter:")
        for filename, px, kind in PNG_SIZES:
            print(f"  {filename}: {px}x{px} from {'icon-maskable.svg' if kind == 'maskable' else 'favicon.svg'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
