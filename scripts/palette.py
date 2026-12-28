#!/usr/bin/env python3
"""Build a checked light + dark colour token set from one brand colour.

Every text pair is solved, not guessed: lightness is moved in OKLCH (hue and chroma kept)
until the pair passes WCAG 2 and reaches the APCA target, then the whole set is run through
validate_ui.check_contrast as a final check.

    python3 scripts/palette.py "#1F7A6D"
    python3 scripts/palette.py "oklch(0.55 0.15 250)" --format json
    python3 scripts/palette.py "#C2410C" --scheme media --out tokens.css

Neutrals take a faint tint of the brand hue (--tint 0 for pure greys). Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_ui import apca_lc, check_contrast, contrast_ratio, parse_color  # noqa: E402

# Lightness (OKLCH L) of the neutral ladder before solving, per theme.
NEUTRALS = {
    "light": {"bg": 0.975, "surface": 0.995, "surface-2": 0.945, "line": 0.900, "line-strong": 0.830},
    "dark": {"bg": 0.165, "surface": 0.205, "surface-2": 0.245, "line": 0.300, "line-strong": 0.370},
}
STATUS_HUES = {"success": 150.0, "danger": 27.0, "warn": 75.0}
# (minimum WCAG ratio, minimum |APCA Lc|) per text role.
TARGETS = {"ink": (7.0, 90), "muted": (4.5, 63), "accent-text": (4.5, 60), "status": (4.5, 60)}


# --- OKLCH <-> sRGB ---------------------------------------------------------------------------
def _lin(c: float) -> float:
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _enc(c: float) -> float:
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def to_oklch(rgb) -> tuple[float, float, float]:
    r, g, b = (_lin(c) for c in rgb[:3])
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    big_l = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b2 = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return big_l, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360


def _raw_rgb(big_l: float, c: float, h: float):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = (big_l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (big_l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (big_l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076127010 * s_)


def from_oklch(big_l: float, c: float, h: float) -> tuple[int, int, int]:
    """sRGB for an OKLCH colour, lowering chroma until it fits the gamut (hue and lightness kept)."""
    big_l = max(0.0, min(1.0, big_l))
    for _ in range(40):
        lin = _raw_rgb(big_l, c, h)
        if all(-1e-4 <= x <= 1 + 1e-4 for x in lin):
            break
        c *= 0.9
    return tuple(max(0, min(255, round(_enc(min(max(x, 0.0), 1.0))))) for x in lin)


def hexa(rgb) -> str:
    return "#" + "".join(f"{round(v):02X}" for v in rgb[:3])


# --- solving ----------------------------------------------------------------------------------
def _passes(rgb, backgrounds, ratio, lc) -> bool:
    return all(contrast_ratio((*rgb, 1.0), (*bg, 1.0)) >= ratio and abs(apca_lc(rgb, bg)) >= lc
               for bg in backgrounds)


def solve(big_l, c, h, backgrounds, ratio, lc, dark: bool):
    """Move lightness away from the backgrounds until the colour passes against all of them."""
    step = 0.004 if dark else -0.004
    while 0.0 <= big_l <= 1.0:
        rgb = from_oklch(big_l, c, h)
        if _passes(rgb, backgrounds, ratio, lc):
            return rgb
        big_l += step
    return from_oklch(1.0 if dark else 0.0, 0, h)


def on_colour(fill) -> tuple[int, int, int]:
    """Label colour for a filled button: whichever of near-white and near-black reads better."""
    light, dark = (255, 255, 255), (12, 14, 18)
    return light if contrast_ratio((*light, 1.0), (*fill, 1.0)) >= contrast_ratio((*dark, 1.0), (*fill, 1.0)) else dark


def build_theme(brand_rgb, theme: str, tint: float) -> dict:
    dark = theme == "dark"
    big_l, chroma, hue = to_oklch(brand_rgb)
    neutral_c = min(chroma * tint, 0.012)  # a whisper of the brand hue, never a tinted page
    t = {name: from_oklch(L, neutral_c, hue) for name, L in NEUTRALS[theme].items()}
    grounds = [t["bg"], t["surface"], t["surface-2"]]

    ink_l = 0.20 if not dark else 0.94
    t["ink"] = solve(ink_l, neutral_c * 1.5, hue, grounds, *TARGETS["ink"], dark)
    t["muted"] = solve(0.55 if not dark else 0.62, neutral_c * 1.5, hue, grounds, *TARGETS["muted"], dark)

    # Accent fill: the brand colour, lightened and calmed a little in dark mode, then nudged until a
    # label reads on it (4.5:1 and APCA Lc 60) and it stands out from the page at 3:1 (focus rings, borders).
    acc_l, acc_c = (big_l, chroma) if not dark else (max(big_l, 0.70), chroma * 0.8)
    for _ in range(200):
        fill = from_oklch(acc_l, acc_c, hue)
        label = on_colour(fill)
        if (contrast_ratio((*label, 1.0), (*fill, 1.0)) >= 4.5 and abs(apca_lc(label, fill)) >= 60
                and all(contrast_ratio((*fill, 1.0), (*g, 1.0)) >= 3.0 for g in grounds[:2])):
            break
        acc_l += 0.004 if dark else -0.004  # away from the page: darker on light, lighter on dark
    t["accent"], t["accent-ink"] = fill, label
    t["accent-text"] = solve(acc_l, acc_c, hue, grounds[:2], *TARGETS["accent-text"], dark)
    soft_l = NEUTRALS[theme]["surface-2"] + (0.03 if dark else 0.0)
    t["accent-soft"] = from_oklch(soft_l, min(acc_c * 0.35, 0.035), hue)  # selected rows, chips

    for name, status_hue in STATUS_HUES.items():
        t[name] = solve(0.55 if not dark else 0.75, 0.14 if not dark else 0.12, status_hue,
                        grounds[:2], *TARGETS["status"], dark)
    return t


def build(brand: str, tint: float = 0.1):
    rgb = parse_color(brand, {})
    if rgb is None:
        raise ValueError(f"Can't read the colour {brand!r} (use hex, rgb(), hsl() or oklch())")
    return {theme: build_theme(rgb[:3], theme, tint) for theme in ("light", "dark")}


# --- output -----------------------------------------------------------------------------------
ORDER = ["bg", "surface", "surface-2", "ink", "muted", "line", "line-strong", "accent", "accent-ink",
         "accent-text", "accent-soft", "success", "danger", "warn"]


def _block(selector: str, tokens: dict, indent: str = "") -> str:
    lines = [f"{indent}{selector} {{"]
    if selector.startswith(":root") or "dark" in selector:
        lines.append(f"{indent}  color-scheme: {'dark' if 'dark' in selector else 'light'};")
    lines += [f"{indent}  --{k}: {hexa(tokens[k])};" for k in ORDER]
    lines.append(f"{indent}}}")
    return "\n".join(lines)


def to_css(sets: dict, scheme: str = "attribute") -> str:
    light = _block(":root", sets["light"])
    if scheme == "media":
        dark = "@media (prefers-color-scheme: dark) {\n" + _block(":root", sets["dark"], "  ").replace(
            "color-scheme: light", "color-scheme: dark") + "\n}"
    elif scheme == "class":
        dark = _block(".dark", sets["dark"])
    else:
        dark = _block('[data-theme="dark"]', sets["dark"])
    return f"{light}\n{dark}\n"


def report(sets: dict) -> list[str]:
    rows = []
    for theme, t in sets.items():
        for fg, bgs in (("ink", ("bg", "surface", "surface-2")), ("muted", ("bg", "surface", "surface-2")),
                        ("accent-text", ("bg", "surface")), ("accent-ink", ("accent",)),
                        ("accent", ("bg",)), ("success", ("bg",)), ("danger", ("bg",)), ("warn", ("bg",))):
            worst = min(bgs, key=lambda b: contrast_ratio((*t[fg], 1.0), (*t[b], 1.0)))
            ratio = contrast_ratio((*t[fg], 1.0), (*t[worst], 1.0))
            rows.append(f"{theme:5}  --{fg:12} on --{worst:10} {ratio:5.2f}:1  Lc {abs(apca_lc(t[fg], t[worst])):5.1f}")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("brand", help='Brand colour: "#1F7A6D", "rgb(...)", "hsl(...)" or "oklch(...)"')
    ap.add_argument("--tint", type=float, default=0.1, help="How much brand hue the neutrals carry (0 = pure grey)")
    ap.add_argument("--scheme", choices=["attribute", "class", "media"], default="attribute",
                    help='Dark theme as [data-theme="dark"], a .dark class or prefers-color-scheme')
    ap.add_argument("--format", choices=["css", "json", "report"], default="css")
    ap.add_argument("--out", help="Write to this file instead of stdout")
    args = ap.parse_args(argv)
    try:
        sets = build(args.brand, args.tint)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2
    css = to_css(sets, args.scheme)
    verdict = check_contrast(css)[0]
    if args.format == "json":
        text = json.dumps({theme: {f"--{k}": hexa(t[k]) for k in ORDER} for theme, t in sets.items()}, indent=2) + "\n"
    elif args.format == "report":
        text = "\n".join(report(sets)) + f"\n\nvalidate_ui: {verdict['level']} {verdict['detail']}\n"
    else:
        text = css
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if verdict["level"] != "PASS":
        print(f"Contrast check: {verdict['level']} {verdict['detail']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
