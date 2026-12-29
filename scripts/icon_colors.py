#!/usr/bin/env python3
"""Check the ground and logo colours of an app icon, a logo tile or a TV banner.

The limits come from references/16-icon-banner-color.md: colours measured on real icons
(data/icon-colors.json) and published experiments on colour pairs. They describe a quiet, premium
look. Only contrast under 3:1 fails; every other finding is a warning, because the rest is direction,
not law. A playful product may leave the rules on purpose.

    python3 scripts/icon_colors.py "#043342" "#EAF4F8"
    python3 scripts/icon_colors.py "#0B0B0D" "#C9A866" --tone "#947943" --tone "#E3CC98"
    python3 scripts/icon_colors.py "oklch(0.28 0.07 300)" white --format json
    python3 scripts/icon_colors.py --list                 # the measured pairs, for study

Give the ground first, then the logo's main tone; --tone adds each further step inside the logo.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dbkit.colors import hue_distance  # noqa: E402
from dbkit.db import icon_colors  # noqa: E402
from palette import from_oklch, hexa, to_oklch  # noqa: E402
from validate_ui import contrast_ratio, parse_color, quality_score, use_utf8_output  # noqa: E402

NEUTRAL_C = 0.03      # under this a colour counts as neutral, as in dbkit.colors.is_neutral
ROUND = 0.005         # the limits are given to two decimals, so compare at that precision
SAME_HUE = 20         # degrees; the sector brief uses the same distance to call two hues different
CONTRAST_AIM, CONTRAST_TONE, CONTRAST_FLOOR = 6.0, 4.5, 3.0

# Where one hue family ends and the next begins: halfway between the hues that the 2011 experiments
# tested, converted to OKLCH from the paper's appendix (red 21, orange 57, yellow 96, green 160,
# cyan 188, blue 235, purple 315). Yellow runs on to 115 so that CSS olive (h 110) falls in it.
HUES = [(39, "red"), (77, "orange"), (115, "yellow"), (174, "green"), (212, "teal"), (275, "blue"),
        (348, "purple"), (360, "red")]


def hue_name(h: float) -> str:
    return next(name for limit, name in HUES if h % 360 < limit)


def _within(value: float, low: float, high: float) -> bool:
    return low - ROUND <= value <= high + ROUND


def _lch(rgb) -> str:
    big_l, c, h = to_oklch(rgb)
    return f"L {big_l:.2f} C {c:.3f}" + (f" h {h:.0f}" if c >= 0.005 else "")


def _ratio(a, b) -> float:
    return contrast_ratio((*a[:3], 1.0), (*b[:3], 1.0))


def ground_kind(rgb) -> str:
    """light, neutral or coloured: each has its own rule for the logo."""
    big_l, c, _ = to_oklch(rgb)
    return "light" if big_l >= 0.90 else "neutral" if c < NEUTRAL_C else "coloured"


def check_ground(rgb) -> tuple[str, str]:
    big_l, c, h = to_oklch(rgb)
    kind, name, where = ground_kind(rgb), hue_name(h), _lch(rgb)
    if kind == "light":
        ok = c <= 0.015 + 0.0005
        return ("PASS", f"{where}: white or nearly white") if ok else (
            "WARN", f"{where}: a light ground stays white or keeps C at .015 or less")
    if kind == "neutral":
        ok = big_l <= 0.35 + ROUND
        return ("PASS", f"{where}: black or a dark, nearly grey ground") if ok else (
            "WARN", f"{where}: mid grey; the measured neutral grounds are black, near black (L .35 or less) or white")
    if name == "orange":
        return "WARN", f"{where}: orange or brown ground; orange grounds were liked least and dark orange is among the least liked colours"
    if name == "yellow":
        return "WARN", f"{where}: yellow or olive ground; dark yellow is among the least liked colours. Keep the hue for a muted metal logo on black"
    if name == "red" and c > 0.08 + ROUND:
        ok = c <= 0.20 + ROUND and big_l <= 0.53 + ROUND
        return ("PASS", f"{where}: deep red, the one saturated ground the measured houses use") if ok else (
            "WARN", f"{where}: bright red; pairs on a saturated red ground were liked least. Go deeper (L .42 to .53, C .20 or less)")
    top = 0.46 if name == "teal" else 0.34
    if big_l <= top + ROUND and c <= 0.08 + ROUND:
        return "PASS", f"{where}: dark and quiet {name}"
    quiet = from_oklch(0.30, 0.07, h)
    return "WARN", f"{where}: a coloured ground stays at L {top:.2f} or less and C .08 or less; the same {name} there is {hexa(quiet)}"


def check_logo(rgb, ground) -> tuple[str, str]:
    big_l, c, h = to_oklch(rgb)
    ground_c, ground_h = to_oklch(ground)[1:]
    kind, where = ground_kind(ground), _lch(rgb)
    near_white = big_l >= 0.93 - ROUND and c <= 0.025 + 0.0005
    metal_hue = 60 <= h <= 110 and c >= NEUTRAL_C
    if kind == "light":
        ok = big_l <= 0.32 + ROUND
        return ("PASS", f"{where}: one dark colour on a light ground") if ok else (
            "WARN", f"{where}: on a light ground use one dark colour (L .20 to .32) or black")
    if near_white:
        return "PASS", f"{where}: white or nearly white"
    if kind == "coloured":
        extra = "; metal belongs on black or a cool, nearly grey ground" if metal_hue else ""
        return "WARN", f"{where}: on a coloured ground the logo stays nearly neutral (L .93 or more, C .025 or less){extra}"
    if metal_hue:
        if not (_within(big_l, 0.68, 0.78) and _within(c, 0.07, 0.10) and 72 - 1 <= h <= 98 + 1):
            return "WARN", f"{where}: reads as {'yellow' if c > 0.10 + ROUND else 'beige or brown'}, not metal; gold is L .68 to .78, C .07 to .10, h 72 to 98"
        if ground_c >= 0.01 and not 150 <= ground_h <= 330:
            return "WARN", f"{where}: muted gold, but the ground is a warm grey; use black or a cool grey"
        return "PASS", f"{where}: muted gold on black or a cool, nearly grey ground"
    if c <= 0.02 + ROUND and big_l >= 0.71 - ROUND:
        return "PASS", f"{where}: silver or light grey"
    if c < NEUTRAL_C:
        return "WARN", f"{where}: grey is dull here; the measured silvers start at L .71"
    return "WARN", f"{where}: coloured logo on a dark neutral ground; the measured ones are white, silver or muted gold"


def check_contrast(ratio: float, tone: bool = False) -> tuple[str, str]:
    aim = CONTRAST_TONE if tone else CONTRAST_AIM
    if ratio >= aim:
        return "PASS", f"{ratio:.1f}:1"
    if ratio >= CONTRAST_FLOOR:
        return "WARN", f"{ratio:.1f}:1, under the aim of {aim:g}:1"
    return "FAIL", f"{ratio:.1f}:1, under the floor of {CONTRAST_FLOOR:g}:1"


def check_pair(ground, logo, tones=()) -> list[dict]:
    """Findings for a ground, the logo's main tone and any further tones, all as (r, g, b)."""
    out = [("Ground colour", *check_ground(ground)), ("Logo colour", *check_logo(logo, ground)),
           ("Logo contrast", *check_contrast(_ratio(ground, logo)))]
    if tones:
        weakest = min(tones, key=lambda t: _ratio(ground, t))
        level, detail = check_contrast(_ratio(ground, weakest), tone=True)
        out.append(("Weakest tone", level, f"{hexa(weakest)} {detail}"))
        hues = [to_oklch(t)[2] for t in (logo, *tones) if to_oklch(t)[1] >= NEUTRAL_C]
        spread = max((hue_distance(a, b) for a in hues for b in hues), default=0)
        out.append(("One hue", "PASS" if spread <= SAME_HUE else "WARN",
                    f"steps inside the logo spread over {spread:.0f} degrees of hue"
                    + ("" if spread <= SAME_HUE else "; keep one hue and move lightness only")))
    return [{"level": level, "check": check, "detail": detail} for check, level, detail in out]


def _lab(rgb):
    big_l, c, h = to_oklch(rgb)
    return big_l, c * math.cos(math.radians(h)), c * math.sin(math.radians(h))


def nearest(ground, logo) -> dict:
    """The measured pair closest to this one (mean OKLab distance), so a look-alike is noticed early."""
    def distance(p):
        return sum(math.dist(_lab(mine), _lab(parse_color(p[part]["hex"], {})[:3]))
                   for part, mine in (("ground", ground), ("logo", logo))) / 2
    best = min(icon_colors()["pairs"], key=distance)
    return {"name": best["name"], "ground": best["ground"]["hex"], "logo": best["logo"]["hex"],
            "distance": round(distance(best), 3)}


def list_pairs() -> str:
    data = icon_colors()
    def cell(x):
        return f"{x['hex']} L {x['l']:.3f} C {x['c']:.3f} h {'-' if x['h'] is None else x['h']:>3}"
    lines = [f"Measured {data['measured_at']} on real icons, for study: never reuse a brand's own pair.", ""]
    lines += [f"{p['name']:<28} {p['field']:<10} {cell(p['ground'])}   {cell(p['logo'])}  {p['contrast']:>5}:1"
              for p in data["pairs"]]
    lines += ["", "Black and white only: " + ", ".join(data["black_white_only"])]
    return "\n".join(lines)


def main(argv=None) -> int:
    use_utf8_output()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ground", nargs="?", help='Ground colour: hex, rgb(), hsl() or "oklch(L C h)"')
    ap.add_argument("logo", nargs="?", help="The logo's main tone")
    ap.add_argument("--tone", action="append", default=[], help="A further tone inside the logo, such as a fold (repeatable)")
    ap.add_argument("--list", action="store_true", help="Print the measured pairs and exit")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--strict", action="store_true", help="Exit 1 on warnings too, not only on failures")
    args = ap.parse_args(argv)
    if args.list:
        print(json.dumps(icon_colors(), indent=1, ensure_ascii=False) if args.format == "json" else list_pairs())
        return 0
    if not (args.ground and args.logo):
        ap.error("give the ground and the logo colour, or --list")
    colours = []
    for value in (args.ground, args.logo, *args.tone):
        parsed = parse_color(value, {})
        if parsed is None or parsed[3] < 1:
            print(f"Can't use {value!r}: give a solid hex, rgb(), hsl() or oklch() colour", file=sys.stderr)
            return 2
        colours.append(tuple(round(v) for v in parsed[:3]))
    ground, logo, *tones = colours
    issues, near = check_pair(ground, logo, tones), nearest(ground, logo)
    if args.format == "json":
        print(json.dumps({"ground": hexa(ground), "logo": hexa(logo), "tones": [hexa(t) for t in tones],
                          "score": quality_score(issues), "issues": issues, "nearest_measured": near},
                         indent=2, ensure_ascii=False))
    else:
        print(f"{hexa(logo)} on {hexa(ground)}")
        for it in issues:
            print(f"  [{it['level']}] {it['check']}: {it['detail']}")
        print(f"Nearest measured pair: {near['name']} ({near['logo']} on {near['ground']}), OKLab distance {near['distance']}")
        print("Still to judge by eye: 48 px, on a dark and a light wallpaper, beside the other candidates.")
    bad = ("FAIL", "WARN") if args.strict else ("FAIL",)
    return 1 if any(it["level"] in bad for it in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
