#!/usr/bin/env python3
"""
Export one design-craft style system as a DESIGN.md file.

DESIGN.md (https://www.npmjs.com/package/@google/design.md) puts machine-readable tokens in
YAML front matter and the reasoning behind them in markdown sections. Coding agents and the
`npx @google/design.md lint DESIGN.md` checker both read it, so a direction chosen on the
redesign board survives into every later session. Values come only from
references/catalog-data.json; nothing is invented.

Usage:
  python3 scripts/export_design_md.py --list
  python3 scripts/export_design_md.py --style ember-paper --out DESIGN.md
  python3 scripts/export_design_md.py --style ember-paper --brand "#1F7A6D" --mode dark --out DESIGN.md

--heritage ID does the same with a palette traced to nature, an era or a region
(data/heritage-palettes.json), and --image PATH with a palette traced from a photo, painting or
scene (scripts/image_palette.py). --brand keeps the style's type, radii, spacing and motion and builds the colours from one brand
colour with scripts/palette.py (contrast-checked for light and dark).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_signature  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent
CATALOG = SKILL_ROOT / "references" / "catalog-data.json"

COLOR_ROLES = [
    ("--bg", "background", "Page canvas behind everything."),
    ("--surface", "surface", "Cards, sheets, panels and inputs."),
    ("--ink", "ink", "Headings and body text."),
    ("--muted", "muted", "Secondary text: labels, metadata, helper copy."),
    ("--line", "line", "1px dividers and control borders."),
    ("--accent", "primary", "The one accent: primary action, selection, focus ring."),
    ("--accent-ink", "on-primary", "Text and icons placed on the accent."),
]
TYPE_LEVELS = ["display", "h1", "h2", "body", "caption", "mono"]
DIMENSION_RE = re.compile(r"^-?\d+(?:\.\d+)?(?:px|em|rem)$")


def load_systems() -> list[dict]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def first_family(stack: str) -> str:
    return stack.split(",")[0].strip().strip("'\"")


def max_size(size: str) -> str:
    """`clamp(32px, 4.5vw, 56px)` -> `56px`: DESIGN.md wants a plain dimension."""
    m = re.match(r"clamp\((.+)\)$", size.strip())
    if m:
        size = m.group(1).split(",")[-1].strip()
    return size if DIMENSION_RE.match(size) else ""


def parse_type(spec: str) -> tuple[dict, str]:
    """`56px / 1.06 / -0.03em` -> typography fields, plus any free-text note."""
    parts = [p.strip() for p in spec.split("/")]
    fields: dict = {}
    note = ""
    size = max_size(parts[0]) if parts else ""
    if size:
        fields["fontSize"] = size
    if len(parts) > 1:
        try:
            fields["lineHeight"] = float(parts[1])
        except ValueError:
            note = parts[1]
    if len(parts) > 2:
        tail = parts[2].replace("+", "")
        if DIMENSION_RE.match(tail):
            if not re.match(r"^-?0(?:\.0+)?em$", tail):
                fields["letterSpacing"] = tail
        else:
            note = parts[2]
            weight = re.match(r"^([1-9]00)\b", tail)
            if weight:
                fields["fontWeight"] = int(weight.group(1))
            if "tabular" in tail:
                fields["fontFeature"] = "tnum"
    return fields, note


def q(value) -> str:
    """Quote a YAML scalar."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def with_brand(system: dict, brand: str, mode: str | None = None) -> dict:
    """The same style with its colour roles built from one brand colour for one mode."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from palette import build as build_palette, hexa  # noqa: E402
    mode = mode or system["mode"]
    colours = build_palette(brand)[mode]
    tokens = dict(system["tokens"])
    for var, _, _ in COLOR_ROLES:
        tokens[var] = hexa(colours[var[2:]])
    return {**system, "tokens": tokens, "mode": mode, "brand": brand,
            "name_en": f"{system['name_en']} ({brand}, {mode})",
            "summary_en": f"{system['summary_en']} Colours rebuilt from the brand colour {brand} for {mode} mode."}


def with_heritage(system: dict, palette_id: str, mode: str | None = None) -> dict:
    """The same style with its colour roles from a palette traced to nature, an era or a region."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from heritage_palette import build as build_heritage, find  # noqa: E402
    from palette import hexa  # noqa: E402
    mode = mode or system["mode"]
    source = find(palette_id)
    colours = build_heritage(palette_id)[0][mode]
    tokens = dict(system["tokens"])
    for var, _, _ in COLOR_ROLES:
        tokens[var] = hexa(colours[var[2:]])
    return {**system, "tokens": tokens, "mode": mode, "heritage": source,
            "name_en": f"{system['name_en']} ({source['name_en']}, {mode})",
            "summary_en": f"{system['summary_en']} Colours from the {source['name_en']} palette for {mode} mode."}


def with_image(system: dict, path: str, mode: str | None = None, k: int = 6, seed: int = 1) -> dict:
    """The same style with its colour roles traced from a photo, painting or scene."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from image_palette import build as build_image  # noqa: E402
    from palette import hexa  # noqa: E402
    mode = mode or system["mode"]
    colours, _, source, _ = build_image(path, k, seed)
    tokens = dict(system["tokens"])
    for var, _, _ in COLOR_ROLES:
        tokens[var] = hexa(colours[mode][var[2:]])
    return {**system, "tokens": tokens, "mode": mode, "heritage": source,
            "name_en": f"{system['name_en']} ({source['name_en']}, {mode})",
            "summary_en": f"{system['summary_en']} Colours traced from the image {Path(path).name} for {mode} mode."}


def build(system: dict) -> str:
    t, eng = system["tokens"], system["engineering"]
    motion = eng["motion"]
    display_font = first_family(t["--font-display"])
    body_font = first_family(t["--font-body"])

    y = [
        "---",
        'version: "alpha"',
        f"name: {q(system['name_en'])}",
        f"description: {q(system['summary_en'])}",
        "colors:",
    ]
    for var, name, _ in COLOR_ROLES:
        y.append(f"  {name}: {q(t[var])}")

    y.append("typography:")
    for level in TYPE_LEVELS:
        spec = eng["type_scale"].get(level)
        if not spec:
            continue
        fields, _ = parse_type(spec)
        y.append(f"  {level}:")
        y.append(f"    fontFamily: {q(display_font if level in ('display', 'h1') else body_font)}")
        for key, val in fields.items():
            y.append(f"    {key}: {q(val)}")

    y += [
        "rounded:",
        f"  card: {t['--radius-card']}",
        f"  inner: {eng['inner_radius_px']}px",
        f"  button: {t['--radius-btn']}",
        "spacing:",
        f"  base: {eng['base_grid_px']}px",
        f"  card-padding: {eng['card_padding_px']}px",
        f"  tap-target: {eng['min_tap_target_px']}px",
        f"  container-max: {eng['container_max_px']}px",
        "motion:",
        "  hover:",
        f"    duration: {motion['hover_ms']}ms",
        f"    timingFunction: {q(motion['curve'])}",
        "  transition:",
        f"    duration: {motion['transition_ms']}ms",
        f"    timingFunction: {q(motion['curve'])}",
        "components:",
        "  button-primary:",
        '    backgroundColor: "{colors.primary}"',
        '    textColor: "{colors.on-primary}"',
        '    rounded: "{rounded.button}"',
        f"    height: {eng['min_tap_target_px']}px",
        "  card:",
        '    backgroundColor: "{colors.surface}"',
        '    textColor: "{colors.ink}"',
        '    rounded: "{rounded.card}"',
        f"    padding: {eng['card_padding_px']}px",
        "  body-text:",
        '    backgroundColor: "{colors.background}"',
        '    textColor: "{colors.ink}"',
        "  secondary-text:",
        '    backgroundColor: "{colors.background}"',
        '    textColor: "{colors.muted}"',
        "  divider:",
        '    backgroundColor: "{colors.line}"',
        "    height: 1px",
        "---",
        "",
    ]

    md = [
        "## Overview",
        "",
        f"{system['summary_en']}",
        "",
        f"- **Style system:** {system['name_en']} ({system['name_ar']}), `{system['id']}` from design-craft.",
        f"- **Mode:** {system['mode']}. **Mood:** {', '.join(system['tags'])}.",
        *([f"- **Brand colour:** {system['brand']}. The colour roles below come from it (scripts/palette.py); "
           "type, radii, spacing and motion come from the style."] if system.get("brand") else []),
        *([f"- **Palette source:** {system['heritage']['name_en']} ({system['heritage']['name_ar']}). "
           f"{system['heritage']['rule']} The colour roles below come from it (scripts/"
           f"{'image' if system['heritage'].get('kind') == 'image' else 'heritage'}_palette.py, "
           "contrast solved); type, radii, spacing and motion come from the style."] if system.get("heritage") else []),
        f"- **Built for:** {eng['architecture']}.",
        "",
        "## Colors",
        "",
        "Use the roles, not raw hex values, in code. One accent per screen.",
        "",
    ]
    for var, name, role in COLOR_ROLES:
        md.append(f"- **{name} ({t[var]}):** {role}")
    md += [
        "",
        f"Contrast target: {eng['contrast_target']}.",
        "",
        "## Typography",
        "",
        f"- **Display and headings:** `{t['--font-display']}`",
        f"- **Body and UI:** `{t['--font-body']}`",
        "",
    ]
    for level in TYPE_LEVELS:
        if level in eng["type_scale"]:
            md.append(f"- **{level}:** `{eng['type_scale'][level]}`")
    md += [
        "",
        "Sizes written as `clamp()` in the scale are exported at their largest value; keep the clamp in CSS.",
        "Use `font-variant-numeric: tabular-nums` for prices, counters and tables.",
        "",
        "## Layout",
        "",
        f"- **Grid:** {eng['base_grid_px']}px base unit; columns: {eng['columns']}.",
        f"- **Container:** max {eng['container_max_px']}px.",
        f"- **Breakpoints:** {', '.join(str(b) + 'px' for b in eng['breakpoints_px'])}.",
        f"- **Touch targets:** at least {eng['min_tap_target_px']}px.",
        "",
        "## Elevation & Depth",
        "",
        f"- **Shadow:** `{t['--shadow']}`",
        "",
        "## Shapes",
        "",
        f"- **Radii:** card {t['--radius-card']}, inner {eng['inner_radius_px']}px, button {t['--radius-btn']}.",
        f"- **Concentric rule:** {eng['radius_formula']}.",
        "",
        "## Motion & Micro-interaction",
        "",
        f"- **Curve:** `{motion['curve']}`; hover {motion['hover_ms']}ms, transitions {motion['transition_ms']}ms.",
        f"- **Press:** scale {motion['press_scale']}; spring `{motion['spring']}`.",
        "- Animate `transform` and `opacity` only, never `transition: all`.",
        "- Honour `prefers-reduced-motion` (and Low Power Mode on iOS) with an instant crossfade.",
        "",
        "## Signature",
        "",
    ]
    if system.get("signature") and not system.get("signature_source"):
        # The system's own declared signature (catalog-data.json); a new palette source keeps the TODO lines.
        md += demo_signature.design_md_lines(system, display_font, body_font)
    else:
        md += [
        f"Source: {system.get('signature_source') or 'TODO: the one palette origin (nature, era, region, artwork or image)'}",
        "- Proportion: TODO: one ratio from references/18 §1 and what it sizes (page split, card, crop, spacing)",
        "- Layout: TODO: one heritage pattern (bands, field + border, four quadrants, strips, ma, medallion) and the screen it replaces a card grid on",
        (f"- Type: TODO: why {display_font} and {body_font} belong to this source, or a better pair" if display_font != body_font
         else f"- Type: TODO: why {display_font} alone fits this source, or a second face with a reason"),
        "- Motif: TODO: one geometric star or tile (scripts/geometry_svg.py) and its one place per screen",
        "- Motion: TODO: the one animated moment and its curve; everything else stays calm",
        "",
        "Replace every TODO before building (references/19-signature.md). validate_ui.py DC-031 checks that at least 3 are filled.",
        ]
    md += [
        "",
        "## Components",
        "",
        "- **button-primary:** primary (accent) fill, on-primary text, button radius, full tap-target height.",
        "- **divider:** 1px line color between rows and sections.",
        "- **card:** surface fill, ink text, card radius and card padding; nested elements use the inner radius.",
        "- Every component needs hover, active, focus-visible, disabled, loading, empty, error and RTL states.",
        "",
        "## Do's and Don'ts",
        "",
        "- **Do** keep these tokens as the single source of truth and reference them by name.",
        "- **Do** check contrast in every state, including focus rings and disabled text.",
        "- **Don't** add a second accent, scatter raw hex values, or mix icon libraries.",
        "- **Don't** override a project's existing brand colors with this file unless the user chose this style.",
        "",
    ]
    return "\n".join(y + md)


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a design-craft style system as DESIGN.md")
    parser.add_argument("--style", help="Style system id, e.g. ember-paper (see --list)")
    parser.add_argument("--out", help="Output path (default: print to stdout)")
    parser.add_argument("--list", action="store_true", help="List style ids and names")
    parser.add_argument("--brand", help="Build the colours from this brand colour, e.g. \"#1F7A6D\"")
    parser.add_argument("--heritage", help="Take the colours from a heritage palette, e.g. ottoman-iznik "
                        "(scripts/heritage_palette.py --list)")
    parser.add_argument("--image", help="Trace the colours from a photo, painting or scene (PNG; other formats "
                        "with Pillow), see scripts/image_palette.py")
    parser.add_argument("--k", type=int, help="With --image: number of colour clusters, 5-8 (default 6)")
    parser.add_argument("--seed", type=int, help="With --image: k-means seed (default 1)")
    parser.add_argument("--mode", choices=["light", "dark"],
                        help="Which mode (default: the style's). Alone, builds the other mode from the system's own accent")
    args = parser.parse_args()

    systems = load_systems()
    if args.list:
        for s in systems:
            print(f"{s['id']:<28} {s['mode']:<5} {s['name_en']}")
        return 0
    if not args.style:
        parser.error("--style is required (use --list to see the ids)")
    match = next((s for s in systems if s["id"] == args.style), None)
    if not match:
        print(f"Unknown style id: {args.style}. Run with --list.", file=sys.stderr)
        return 1

    if sum(bool(v) for v in (args.brand, args.heritage, args.image)) > 1:
        parser.error("use only one of --brand, --heritage and --image")
    if args.mode and not (args.brand or args.heritage or args.image) and args.mode != match["mode"]:
        # The other mode of a system is built from its own accent, so every system has light and dark.
        accent = match["tokens"].get("--accent", "")
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", accent.strip()):
            print(f"{match['id']} has no hex accent to build {args.mode} mode from; use --brand.", file=sys.stderr)
            return 2
        match = with_brand(match, accent.strip(), args.mode)
        match["name_en"] = match["name_en"].replace(f"({accent.strip()}, ", "(")
        match.pop("brand", None)  # built from the system's own accent, not a brand the user gave
    if (args.k is not None or args.seed is not None) and not args.image:
        parser.error("--k and --seed need --image")
    if args.image:
        try:
            match = with_image(match, args.image, args.mode, 6 if args.k is None else args.k,
                               1 if args.seed is None else args.seed)
        except (ValueError, OSError) as exc:
            print(f"Can't use {args.image}: {exc}", file=sys.stderr)
            return 2
    if args.heritage:
        try:
            match = with_heritage(match, args.heritage, args.mode)
        except KeyError:
            print(f"Unknown heritage palette {args.heritage!r}. Run scripts/heritage_palette.py --list.", file=sys.stderr)
            return 2
    if (args.heritage or args.image) and match.get("heritage"):
        meta = match["heritage"]
        rule = f" - {meta['rule']}" if meta.get("rule") else ""
        match["signature_source"] = f"{meta.get('name_en')}{rule}"
    if args.brand:
        try:
            match = with_brand(match, args.brand, args.mode)
        except (ValueError, KeyError) as exc:
            print(f"Bad brand colour {args.brand!r}: {exc}", file=sys.stderr)
            return 2

    text = build(match)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out} from style `{match['id']}`.")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
