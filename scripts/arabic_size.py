#!/usr/bin/env python3
"""How much larger to set Arabic than its Latin partner, from measured letter heights.

At the same font-size, Arabic letter bodies usually look smaller than Latin lower case. design-craft
sets Arabic between 1.05x and 1.20x the Latin size of the same role, starting at 1.10x, and tunes the
number per font pair by matching heights:

    scale = Latin x-height / Arabic body height      (both in em, then kept inside 1.05-1.20)

The Latin x-height is the top of "x". The Arabic body height is the median top of five isolated
letters that have no ascender (heh, meem, waw, sad, seen), the Arabic counterpart of x-height.

    python3 scripts/arabic_size.py --list                         # the measured pairs
    python3 scripts/arabic_size.py --arabic Cairo --latin Inter   # one pair from the table
    python3 scripts/arabic_size.py --measure Cairo.ttf Inter.ttf  # measure your own font files

--measure needs the fontTools package (pip install fonttools); the table and the maths need nothing.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "arabic-font-metrics.json"

SCALE_MIN, SCALE_MAX, SCALE_DEFAULT = 1.05, 1.20, 1.10
# Isolated Arabic letters with no ascender or descender above the baseline band.
ARABIC_BODY_LETTERS = ("\u0647", "\u0645", "\u0648", "\u0635", "\u0633")


def recommend(latin_x: float | None, arabic_body: float | None) -> dict:
    """Scale for Arabic text from the two heights in em; the default 1.10 when either is unknown."""
    if not latin_x or not arabic_body:
        return {"scale": SCALE_DEFAULT, "raw": None, "clamped": False, "basis": "default"}
    raw = latin_x / arabic_body
    scale = min(max(raw, SCALE_MIN), SCALE_MAX)
    return {"scale": round(scale, 2), "raw": round(raw, 3), "clamped": abs(scale - raw) > 1e-9,
            "basis": "measured"}


def in_range(scale: float) -> bool:
    return SCALE_MIN - 1e-9 <= scale <= SCALE_MAX + 1e-9


# --- measuring font files (optional fontTools) ------------------------------------------------
def _glyph_top(font, char: str) -> float | None:
    from fontTools.pens.boundsPen import BoundsPen  # noqa: PLC0415

    name = font.getBestCmap().get(ord(char))
    if name is None:
        return None
    glyphs = font.getGlyphSet()
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds[3] if pen.bounds else None


def measure_arabic(path: str) -> dict:
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    font = TTFont(path)
    upm = font["head"].unitsPerEm
    tops = [t for t in (_glyph_top(font, ch) for ch in ARABIC_BODY_LETTERS) if t]
    if len(tops) < 3:
        raise ValueError(f"{path}: fewer than three Arabic body letters found")
    return {"upm": upm, "arabic_body_em": round(statistics.median(tops) / upm, 4)}


def measure_latin(path: str) -> dict:
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    font = TTFont(path)
    upm = font["head"].unitsPerEm
    top = _glyph_top(font, "x")
    if not top:
        raise ValueError(f"{path}: no lower-case x")
    return {"upm": upm, "latin_x_em": round(top / upm, 4)}


# --- table ------------------------------------------------------------------------------------
def load_table() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def lookup(table: dict, family: str, key: str) -> float | None:
    for f in table["fonts"]:
        if f["family"].lower() == family.lower():
            return f.get(key)
    return None


def css_snippet(scale: float) -> str:
    """The scale applied once: a bare `:lang(ar)` rule in em would match every nested element and compound."""
    return (
        f":root {{ --ar-scale: {scale}; }}\n"
        "/* Arabic page (<html lang=\"ar\">): scale once at the root and size type in rem */\n"
        "html:lang(ar) { font-size: calc(100% * var(--ar-scale)); line-height: 1.75; }\n"
        "/* Arabic block inside a Latin page: scale its outermost element only and size type inside it in em */\n"
        ":lang(ar):not(html):not(:lang(ar) *) { font-size: calc(1em * var(--ar-scale)); line-height: 1.75; }"
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--list", action="store_true", help="Print the measured pairs from the table")
    ap.add_argument("--arabic", help="Arabic family from the table")
    ap.add_argument("--latin", help="Latin family from the table")
    ap.add_argument("--measure", nargs=2, metavar=("ARABIC_FONT", "LATIN_FONT"),
                    help="Measure two font files (needs fontTools)")
    ap.add_argument("--format", choices=["text", "json", "css"], default="text")
    args = ap.parse_args(argv)
    table = load_table()

    if args.list:
        for pair in table["pairs"]:
            r = recommend(lookup(table, pair["latin"], "latin_x_em"), lookup(table, pair["arabic"], "arabic_body_em"))
            note = f"(measured {r['raw']:.3f}, kept in range)" if r["clamped"] else f"(measured {r['raw']:.3f})"
            print(f"{pair['arabic']:22s} + {pair['latin']:16s} {r['scale']:.2f}x {note}")
        return 0

    if args.measure:
        try:
            ar, la = measure_arabic(args.measure[0]), measure_latin(args.measure[1])
        except ImportError:
            print("--measure needs fontTools: pip install fonttools", file=sys.stderr)
            return 2
        except (ValueError, OSError) as err:
            print(err, file=sys.stderr)
            return 2
        result = recommend(la["latin_x_em"], ar["arabic_body_em"]) | ar | la
    elif args.arabic or args.latin:
        result = recommend(lookup(table, args.latin or "", "latin_x_em"),
                           lookup(table, args.arabic or "", "arabic_body_em"))
    else:
        result = recommend(None, None)

    if args.format == "json":
        print(json.dumps(result, indent=2))
    elif args.format == "css":
        print(css_snippet(result["scale"]))
    else:
        why = {"default": "no measurement, so the default",
               "measured": f"measured ratio {result['raw']}" + (", kept inside 1.05-1.20" if result["clamped"] else "")}
        print(f"Arabic scale {result['scale']:.2f}x ({why[result['basis']]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
