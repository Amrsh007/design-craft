#!/usr/bin/env python3
"""Turn a palette traced to nature, an era or a region into checked design-craft tokens.

The source colours come from data/heritage-palettes.json (see references/17-palette-sources.md).
Each palette is completed into the same token set scripts/palette.py writes (--bg, --surface,
--ink, --muted, --accent, --accent-ink, --accent-text, status colours, a dark theme), plus the
heritage extras --accent-2 and --ornament. Every text pair is solved for WCAG 2 and APCA: a colour
that fails is darkened (lightened in dark mode) with its hue kept, and the report says so.

    python3 scripts/heritage_palette.py --list
    python3 scripts/heritage_palette.py ottoman-iznik                  # CSS, light + dark
    python3 scripts/heritage_palette.py ottoman-iznik --format report  # every ratio, every change
    python3 scripts/heritage_palette.py sand-sky --mix 50,30,20        # check a planned colour mix

60/30/10 is a starting point, not a law: a mix with more than 10% accent or under 60% ground prints
a warning and still exits 0. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import (STATUS_HUES, TARGETS, from_oklch, hexa, on_colour, solve, to_oklch,  # noqa: E402
                     _block)
from validate_ui import apca_lc, check_contrast, contrast_ratio, parse_color  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "heritage-palettes.json"
ORDER = ["bg", "surface", "surface-2", "ink", "muted", "line", "line-strong", "accent", "accent-ink",
         "accent-text", "accent-soft", "accent-2", "ornament", "ornament-ink", "success", "danger", "warn"]
MIX_START = (60, 30, 10)  # ground, secondary, accent: the starting point
# Body text: 7:1 and APCA Lc 75 (references/02 §2). palette.py aims for Lc 90 on its own neutrals; on
# warm heritage grounds that target would push the ink to pure black, which 02 §1 rules out.
INK_TARGET = (7.0, 75)
# Dark canvas (references/02 §3): a tinted near-black, OKLCH lightness 0.14-0.24 and chroma at most 0.04.
# A lighter or more saturated dark from the source (a Prussian blue, a dusk navy) is a colour field for a
# band or panel, not the page; a dark_bg outside the bound is brought into it with its hue kept.
DARK_CANVAS_L = (0.14, 0.24)
DARK_CANVAS_C = 0.04


def load() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))["palettes"]


def find(pid: str) -> dict:
    for p in load():
        if p["id"] == pid:
            return p
    raise KeyError(pid)


def rgb(hex_value: str) -> tuple[int, int, int]:
    c = parse_color(hex_value, {})
    if c is None:
        raise ValueError(f"Can't read {hex_value!r}")
    return c[:3]


def _ratio(a, b) -> float:
    return contrast_ratio((*a, 1.0), (*b, 1.0))


def _keep_or_solve(name, source, grounds, target, dark, notes, start_l=None):
    """The source colour if it passes against every ground, else the nearest lightness that does."""
    ratio, lc = target
    if source is not None and all(_ratio(source, g) >= ratio and abs(apca_lc(source, g)) >= lc for g in grounds):
        return source
    if source is not None:
        big_l, c, h = to_oklch(source)
    else:
        big_l, c, h = start_l
    out = solve(big_l, c, h, grounds, ratio, lc, dark)
    if source is not None:
        notes.append(f"--{name}: {hexa(source)} -> {hexa(out)} (lightness moved, hue kept)")
    return out


def _accent_fill(source, grounds, dark, notes):
    big_l, c, h = to_oklch(source)
    if dark:
        big_l, c = max(big_l, 0.70), c * 0.8
    start = from_oklch(big_l, c, h) if dark else source
    fill = start
    for _ in range(200):
        label = on_colour(fill)
        if (_ratio(label, fill) >= 4.5 and abs(apca_lc(label, fill)) >= 60
                and all(_ratio(fill, g) >= 3.0 for g in grounds)):
            break
        big_l += 0.004 if dark else -0.004
        fill = from_oklch(big_l, c, h)
    if not dark and hexa(fill) != hexa(source):
        notes.append(f"--accent: {hexa(source)} -> {hexa(fill)} (button fill solved for its label and 3:1 on the page)")
    return fill, on_colour(fill)


def dark_canvas(colour) -> tuple[tuple[int, int, int], bool]:
    """The colour brought inside the dark-canvas bound, hue kept; True when it had to move."""
    big_l, c, h = to_oklch(colour)
    lo, hi = DARK_CANVAS_L
    if lo <= big_l <= hi and c <= DARK_CANVAS_C:
        return tuple(colour), False
    return from_oklch(min(max(big_l, lo + 0.005), hi - 0.005), min(c, DARK_CANVAS_C - 0.002), h), True


def _ladder(bg, steps):
    big_l, c, h = to_oklch(bg)
    return [from_oklch(min(max(big_l + d, 0.0), 1.0), c, h) for d in steps]


def build_theme(p: dict, theme: str, notes: list) -> dict:
    src = p["light"]
    dark = theme == "dark"
    t = {}
    if not dark:
        t["bg"] = rgb(src["bg"])
        bl = to_oklch(t["bg"])[0]
        t["surface"] = rgb(src["surface"]) if "surface" in src else _ladder(t["bg"], [min(0.02, 0.995 - bl)])[0]
        t["surface-2"], t["line"], t["line-strong"] = _ladder(t["bg"], [-0.03, -0.075, -0.145])
    else:
        if p.get("dark_bg"):
            t["bg"], moved = dark_canvas(rgb(p["dark_bg"]))
            if moved:
                notes.append(f"dark --bg {p['dark_bg']} is a colour field, not a canvas (references/02 §3): "
                             f"canvas {hexa(t['bg'])}; keep {p['dark_bg']} for one band or panel")
        else:  # night of the palette's own primary hue
            _, pc, ph = to_oklch(rgb(src["primary"]))
            t["bg"] = from_oklch(0.18, min(pc * 0.25, 0.03), ph)
        t["surface"], t["surface-2"], t["line"], t["line-strong"] = _ladder(t["bg"], [0.04, 0.08, 0.135, 0.205])
    grounds = [t["bg"], t["surface"], t["surface-2"]]

    if not dark:
        t["ink"] = _keep_or_solve("ink", rgb(src["ink"]), grounds, INK_TARGET, False, notes)
        muted = rgb(src["muted"]) if "muted" in src else None
        il, ic, ih = to_oklch(t["ink"])
        t["muted"] = _keep_or_solve("muted", muted, grounds, TARGETS["muted"], False, notes, (0.55, ic, ih))
    else:
        bl_, bc, bh = to_oklch(rgb(src["bg"]))  # the light page colour becomes the dark ink
        t["ink"] = solve(0.94, bc, bh, grounds, *INK_TARGET, True)
        t["muted"] = solve(0.72, bc * 1.2, bh, grounds, *TARGETS["muted"], True)

    t["accent"], t["accent-ink"] = _accent_fill(rgb(src["primary"]), grounds[:2], dark, notes)
    al, ac, ah = to_oklch(rgb(src["primary"]))
    start = (max(al, 0.72), ac * 0.85, ah) if dark else (al, ac, ah)
    t["accent-text"] = (solve(*start, grounds[:2], *TARGETS["accent-text"], True) if dark else
                        _keep_or_solve("accent-text", rgb(src["primary"]), grounds[:2], TARGETS["accent-text"], False, notes))
    soft_l = to_oklch(t["surface-2"])[0] + (0.03 if dark else 0.0)
    t["accent-soft"] = from_oklch(soft_l, min(ac * 0.35, 0.035), ah)

    a2 = rgb(src["accent-2"])
    if dark:
        l2, c2, h2 = to_oklch(a2)
        t["accent-2"] = solve(max(l2, 0.72), c2 * 0.85, h2, grounds[:2], *TARGETS["accent-text"], True)
    else:
        t["accent-2"] = _keep_or_solve("accent-2", a2, grounds[:2], TARGETS["accent-text"], False, notes)

    # Ornament (gold, yellow, turquoise): decoration and fills, never small text. Kept as the source
    # colour; --ornament-ink is the text colour that reads on it.
    orn = rgb(src["ornament"]) if src.get("ornament") else t["accent"]
    t["ornament"] = orn
    t["ornament-ink"] = on_colour(orn)

    for name, status_hue in STATUS_HUES.items():
        t[name] = solve(0.55 if not dark else 0.75, 0.14 if not dark else 0.12, status_hue,
                        grounds[:2], *TARGETS["status"], dark)
    return t


def build(pid: str) -> tuple[dict, list[str]]:
    p = find(pid)
    notes: list[str] = []
    sets = {theme: build_theme(p, theme, notes) for theme in ("light", "dark")}
    return sets, notes


def to_css(sets: dict, pid: str) -> str:
    def block(sel, t):
        text = _block(sel, {k: t[k] for k in ORDER if k in t})
        # palette._block writes its own ORDER; append the heritage extras it does not know.
        extra = "".join(f"  --{k}: {hexa(t[k])};\n" for k in ("accent-2", "ornament", "ornament-ink"))
        return text[:-1] + extra + "}"
    dark_sel = '[data-theme="dark"]'  # kept out of the f-string: Python 3.10 refuses a backslash there
    return (f"/* design-craft heritage palette: {pid} (data/heritage-palettes.json) */\n"
            f"{block(':root', sets['light'])}\n{block(dark_sel, sets['dark'])}\n")


def check_mix(mix: list[int]) -> dict:
    ground, secondary, accent = mix
    if sum(mix) != 100:
        return {"level": "FAIL", "detail": f"the mix adds up to {sum(mix)}%, not 100%"}
    over = []
    if accent > MIX_START[2]:
        over.append(f"accent {accent}% is over 10%")
    if ground < MIX_START[0]:
        over.append(f"ground {ground}% is under 60%")
    if over:
        return {"level": "WARN", "detail": "; ".join(over) + ": 60/30/10 is a starting point, so check the screen "
                "with the blur test and keep the dense colour to hero, onboarding or ornament areas"}
    return {"level": "PASS", "detail": f"{ground}/{secondary}/{accent} is inside the 60/30/10 starting point"}


def report(sets: dict, notes: list[str], p: dict) -> list[str]:
    rows = [f"{p['name_en']} · {p['name_ar']}  ({p['kind']}, study {p['study']})", p["rule"], ""]
    for theme, t in sets.items():
        for fg, bgs in (("ink", ("bg", "surface", "surface-2")), ("muted", ("bg", "surface", "surface-2")),
                        ("accent-text", ("bg", "surface")), ("accent-2", ("bg", "surface")),
                        ("accent-ink", ("accent",)), ("accent", ("bg",)), ("ornament-ink", ("ornament",)),
                        ("ornament", ("bg",)), ("success", ("bg",)), ("danger", ("bg",)), ("warn", ("bg",))):
            worst = min(bgs, key=lambda b: _ratio(t[fg], t[b]))
            ratio = _ratio(t[fg], t[worst])
            tag = "  (decoration only)" if fg == "ornament" and ratio < 3 else ""
            rows.append(f"{theme:5}  --{fg:12} {hexa(t[fg])} on --{worst:10} {ratio:5.2f}:1  "
                        f"Lc {abs(apca_lc(t[fg], t[worst])):5.1f}{tag}")
    rows += ["", "Changes to the source colours:"] + ([f"  {n}" for n in notes] or ["  none, every source colour passed"])
    if p.get("breaks_60_30_10"):
        rows += ["", f"WARN 60/30/10: {p['breaks_60_30_10']}"]
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("palette", nargs="?", help="Palette id (see --list)")
    ap.add_argument("--list", action="store_true", help="List the palettes")
    ap.add_argument("--format", choices=["css", "json", "report"], default="css")
    ap.add_argument("--mix", help="Planned area mix ground,secondary,accent in percent, e.g. 60,30,10")
    ap.add_argument("--out", help="Write to this file instead of stdout")
    args = ap.parse_args(argv)

    if args.list or not args.palette:
        for p in load():
            flag = "  breaks 60/30/10 on purpose" if p.get("breaks_60_30_10") else ""
            print(f"{p['id']:24s} {p['kind']:10s} {p['name_en']} · {p['name_ar']}{flag}")
        return 0 if args.list else 2
    try:
        p = find(args.palette)
    except KeyError:
        print(f"Unknown palette '{args.palette}'. Run --list.", file=sys.stderr)
        return 2
    sets, notes = build(args.palette)
    css = to_css(sets, args.palette)
    verdict = check_contrast(css)[0]
    if args.format == "json":
        text = json.dumps({theme: {f"--{k}": hexa(t[k]) for k in ORDER} for theme, t in sets.items()}, indent=2) + "\n"
    elif args.format == "report":
        text = "\n".join(report(sets, notes, p)) + f"\n\nvalidate_ui: {verdict['level']} {verdict['detail']}\n"
    else:
        text = css
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if args.mix:
        try:
            mix = [int(v) for v in args.mix.split(",")]
            assert len(mix) == 3
        except (ValueError, AssertionError):
            print("--mix takes three whole numbers: ground,secondary,accent", file=sys.stderr)
            return 2
        res = check_mix(mix)
        print(f"Mix: {res['level']} {res['detail']}", file=sys.stderr)
        if res["level"] == "FAIL":
            return 2
    if p.get("breaks_60_30_10") and args.format != "report":
        print(f"WARN 60/30/10: {p['breaks_60_30_10']}", file=sys.stderr)
    if verdict["level"] == "FAIL":
        print(f"Contrast check: {verdict['level']} {verdict['detail']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # e.g. `--list | head`: the reader closed the pipe early
        import os
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        raise SystemExit(0)
