#!/usr/bin/env python3
"""
Export a design-craft palette and/or style system as a DESIGN.md file.

DESIGN.md (https://www.npmjs.com/package/@google/design.md) puts machine-readable tokens in
YAML front matter and the reasoning behind them in markdown sections, so a direction chosen on
the redesign board survives into every later session. Google's optional checker
(`npx @google/design.md lint DESIGN.md`) needs npm and a network; design-craft neither ships nor
runs it. Values come from references/catalog-data.json, the palette tools and the Arabic size
table; nothing is invented.

Usage:
  python3 scripts/export_design_md.py --list
  python3 scripts/export_design_md.py --heritage mamluk-cairo --lang ar --out DESIGN.md
  python3 scripts/export_design_md.py --brand "#1F7A6D" --out DESIGN.md
  python3 scripts/export_design_md.py --style ember-paper --out DESIGN.md
  python3 scripts/export_design_md.py --heritage sand-sky --style ember-paper --take type,shape

Colour source: --heritage ID (data/heritage-palettes.json), --image PATH (scripts/image_palette.py),
--brand HEX (scripts/palette.py), or a catalogue --style alone. A palette source needs no style:
type, shapes, spacing and motion then come from design-craft's defaults (references/02, 01, 03).
With --style as well, only the parts named by --take come from the style (default
type,shape,space,motion: numbers only); its product description, "Built for", mood tags, radius
notes and motion prose come along only with --take copy. A style alone exports as itself.

Both light and dark are exported when the source has both (every palette source, and a style whose
accent can build its other mode): the --mode colours (default light, or the style's mode) carry the
plain names, the other mode carries a -dark or -light suffix. --lang ar adds Arabic families paired
with the Latin ones (references/07 §4) at the size scripts/arabic_size.py gives; it is on by
default for an Arabic-world palette or an Arabic style. Radii come from one place (the style's
--radius-card and inner radius, or the defaults), so the YAML, the Shapes section and the concentric
rule agree.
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


ARABIC_WORLD = {"mesopotamia-levant", "najd-asir", "damascus-umayyad", "andalusia-alhambra", "mamluk-cairo",
                "maghreb-zellige", "sanaa-yemen", "gulf-modern"}
PARTS = ("type", "shape", "space", "motion", "copy")
DEFAULT_TAKE = ("type", "shape", "space", "motion")

# design-craft's own defaults, used for every part a style does not provide (Inferred):
# type on the 1.25 scale (references/02), an 8px grid and concentric radii (references/01),
# the web "arrive" curve and the hover/enter timings (references/03).
BASE = {
    "id": "design-craft-base", "name_en": "design-craft base", "name_ar": "أساس design-craft",
    "mode": "light", "tags": [], "summary_en": "",
    "tokens": {
        "--radius-card": "12px", "--radius-btn": "8px",
        "--font-display": "'IBM Plex Sans', system-ui, sans-serif",
        "--font-body": "'IBM Plex Sans', system-ui, sans-serif",
        "--shadow": "0 1px 2px rgba(0,0,0,0.06), 0 4px 12px rgba(0,0,0,0.06)",
    },
    "engineering": {
        "architecture": None, "base_grid_px": 8, "container_max_px": 1200,
        "columns": "12 columns with 24px gutters; 4 columns with 16px gutters on phones",
        "card_padding_px": 16, "inner_radius_px": 8, "min_tap_target_px": 44,
        "type_scale": {"display": "39px / 1.1 / -0.02em", "h1": "31px / 1.15", "h2": "25px / 1.2",
                       "body": "16px / 1.55", "caption": "13px / 1.4", "mono": "13px / 1.4 / tabular-nums"},
        "motion": {"curve": "cubic-bezier(0.22, 1, 0.36, 1)", "hover_ms": 120, "transition_ms": 220,
                   "press_scale": 0.97, "spring": ""},
        "breakpoints_px": [360, 768, 1024, 1280],
    },
}


def px(value) -> int:
    m = re.match(r"^\s*(-?\d+(?:\.\d+)?)px\s*$", str(value))
    return round(float(m.group(1))) if m else 0


def generic(stack: str) -> str:
    return "serif" if re.search(r"(?<!sans-)\bserif\b", stack) else "sans-serif"


def arabic_partner(latin_stack: str) -> dict:
    """An Arabic family for a Latin stack (references/07 §4 table) and its size from scripts/arabic_size.py."""
    import arabic_size
    arabic = "Noto Naskh Arabic" if generic(latin_stack) == "serif" else "IBM Plex Sans Arabic"
    table = arabic_size.load_table()
    latin = first_family(latin_stack)
    rec = arabic_size.recommend(arabic_size.lookup(table, latin, "latin_x_em"),
                                arabic_size.lookup(table, arabic, "arabic_body_em"))
    why = (f"measured for {arabic} + {latin}" + (", kept inside 1.05-1.20" if rec["clamped"] else "")
           if rec["basis"] == "measured" else f"{latin} is not in the measured table, so the default")
    return {"family": arabic, "stack": f"'{arabic}', {latin_stack}", "scale": rec["scale"], "why": why}


def colour_sets(colours: dict) -> dict:
    """{'light': {...}, 'dark': {...}} -> the seven roles in hex per mode."""
    from palette import hexa
    return {mode: {var: hexa(c[var[2:]]) for var, _, _ in COLOR_ROLES} for mode, c in colours.items()}


def style_sets(system: dict) -> dict:
    """The style's own colours, plus its other mode built from its accent when it is a hex colour."""
    own = {var: system["tokens"][var] for var, _, _ in COLOR_ROLES}
    sets = {system["mode"]: own}
    accent = system["tokens"].get("--accent", "").strip()
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", accent):
        from palette import build as build_palette
        other = "dark" if system["mode"] == "light" else "light"
        sets[other] = colour_sets({other: build_palette(accent)[other]})[other]
    return sets


def compose(style: dict | None, take: set, sets: dict, mode: str, source: dict | None = None,
            brand: str | None = None, lang: str = "en") -> dict:
    """One export plan: which values come from the style, the defaults, the colour source and the Arabic pair."""
    base, own = BASE, style or {}

    def part(name: str) -> dict:
        return own if (style and name in take) else base

    t = {**base["tokens"]}
    for name, keys in (("type", ("--font-display", "--font-body")), ("shape", ("--radius-card", "--radius-btn", "--shadow"))):
        t.update({k: part(name)["tokens"][k] for k in keys})
    eng = {**base["engineering"]}
    eng["type_scale"] = part("type")["engineering"]["type_scale"]
    eng["inner_radius_px"] = part("shape")["engineering"]["inner_radius_px"]
    for k in ("base_grid_px", "container_max_px", "columns", "card_padding_px", "min_tap_target_px", "breakpoints_px"):
        eng[k] = part("space")["engineering"][k]
    eng["motion"] = {**part("motion")["engineering"]["motion"]}
    copy = bool(style) and "copy" in take
    if not copy:
        eng["motion"]["spring"] = ""
    plan = {"style": style, "take": take, "copy": copy, "tokens": t, "engineering": eng, "sets": sets,
            "mode": mode if mode in sets else next(iter(sets)), "source": source, "brand": brand, "lang": lang}
    if lang == "ar":
        plan["arabic"] = {"display": arabic_partner(t["--font-display"]), "body": arabic_partner(t["--font-body"])}
    return plan


def plan_text(plan: dict) -> tuple[str, str]:
    """(name, description) without borrowing the style's product copy unless --take copy."""
    style, source, brand = plan["style"], plan["source"], plan["brand"]
    taken = [p for p in DEFAULT_TAKE if p in plan["take"]]
    if style and not source and not brand:
        return style["name_en"], style["summary_en"]
    origin = (f"the {source['name_en']} palette" if source else f"the brand colour {brand}")
    name = source["name_en"] if source else f"Brand {brand}"
    if style and taken:
        name = f"{name} + {style['name_en']}"
        desc = f"Colours from {origin}; {', '.join(taken)} from the {style['name_en']} style system."
    else:
        desc = (f"Colours from {origin}; type, shapes, spacing and motion are design-craft defaults until the "
                "Signature step sets them.")
    if plan["copy"]:
        desc += f" {style['summary_en']}"
    return name, desc


def build(plan: dict) -> str:
    t, eng, style = plan["tokens"], plan["engineering"], plan["style"]
    motion = eng["motion"]
    display_font = first_family(t["--font-display"])
    body_font = first_family(t["--font-body"])
    name, description = plan_text(plan)
    mode, sets = plan["mode"], plan["sets"]
    other = [m for m in sets if m != mode]
    card, inner, button = px(t["--radius-card"]), eng["inner_radius_px"], t["--radius-btn"]
    arabic = plan.get("arabic")

    y = ["---", 'version: "alpha"', f"name: {q(name)}", f"description: {q(description)}", "colors:"]
    for var, role, _ in COLOR_ROLES:
        y.append(f"  {role}: {q(sets[mode][var])}")
    for m in other:
        for var, role, _ in COLOR_ROLES:
            y.append(f"  {role}-{m}: {q(sets[m][var])}")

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
    if arabic:
        for level, role, lh in (("display", "display", 1.3), ("body", "body", 1.75)):
            fields, _ = parse_type(eng["type_scale"].get(level, ""))
            size = px(fields.get("fontSize", "16px")) or 16
            y += [f"  {level}-ar:", f"    fontFamily: {q(arabic[role]['family'])}",
                  f"    fontSize: {q(str(round(size * arabic[role]['scale'])) + 'px')}", f"    lineHeight: {lh}"]

    y += [
        "rounded:",
        f"  card: {card}px",
        f"  inner: {inner}px",
        f"  button: {button}",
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
    ]
    for m in other:  # the same components in the other mode, so every colour is used by one
        y += [
            f"  button-primary-{m}:",
            f'    backgroundColor: "{{colors.primary-{m}}}"',
            f'    textColor: "{{colors.on-primary-{m}}}"',
            '    rounded: "{rounded.button}"',
            f"    height: {eng['min_tap_target_px']}px",
            f"  card-{m}:",
            f'    backgroundColor: "{{colors.surface-{m}}}"',
            f'    textColor: "{{colors.ink-{m}}}"',
            '    rounded: "{rounded.card}"',
            f"    padding: {eng['card_padding_px']}px",
            f"  body-text-{m}:",
            f'    backgroundColor: "{{colors.background-{m}}}"',
            f'    textColor: "{{colors.ink-{m}}}"',
            f"  secondary-text-{m}:",
            f'    backgroundColor: "{{colors.background-{m}}}"',
            f'    textColor: "{{colors.muted-{m}}}"',
            f"  divider-{m}:",
            f'    backgroundColor: "{{colors.line-{m}}}"',
            "    height: 1px",
        ]
    y += ["---", ""]

    source = plan["source"]
    tool = "image" if source and source.get("kind") == "image" else "heritage"
    taken = [p for p in DEFAULT_TAKE if p in plan["take"]] if style else []
    md = ["## Overview", "", description, ""]
    if style:
        used = "everything" if not (source or plan["brand"]) else (", ".join(taken) or "nothing but the name")
        md.append(f"- **Style system:** {style['name_en']} ({style['name_ar']}), `{style['id']}` from design-craft; "
                  f"taken: {used}.")
    md.append(f"- **Mode:** {mode}" + (f"; {other[0]} colours carry the `-{other[0]}` suffix." if other else "."))
    if plan["copy"] and style.get("tags"):
        md.append(f"- **Mood:** {', '.join(style['tags'])}.")
    if plan["brand"]:
        md.append(f"- **Brand colour:** {plan['brand']}. The colour roles below come from it (scripts/palette.py).")
    if source:
        md.append(f"- **Palette source:** {source['name_en']} ({source['name_ar']}). {source.get('rule', '')} "
                  f"The colour roles below come from it (scripts/{tool}_palette.py, contrast solved).")
    if not style or len(taken) < len(DEFAULT_TAKE):
        missing = [p for p in DEFAULT_TAKE if p not in taken]
        md.append(f"- **Defaults:** {', '.join(missing)} are design-craft defaults (references/02, 01, 03); "
                  "replace them in the Signature step.")
    if plan["copy"] and style["engineering"].get("architecture"):
        md.append(f"- **Built for:** {style['engineering']['architecture']}.")
    if arabic:
        md.append("- **Language:** Arabic first (RTL), with Latin families paired for mixed text.")
    md += ["", "## Colors", "", "Use the roles, not raw hex values, in code. One accent per screen.", ""]
    head = "| Role | " + " | ".join([mode] + other) + " | Use |"
    md += [head, "|---" * (len(other) + 3) + "|"]
    for var, role, use in COLOR_ROLES:
        md.append(f"| {role} | " + " | ".join(sets[m][var] for m in [mode] + other) + f" | {use} |")
    own_colours = style and not (source or plan["brand"])
    target = (style["engineering"]["contrast_target"] if own_colours else
              "WCAG AA in every mode listed (4.5:1 text, 3:1 UI), solved by the palette tool")
    md += ["", f"Contrast target: {target}.", "", "## Typography", "",
           f"- **Display and headings:** `{t['--font-display']}`", f"- **Body and UI:** `{t['--font-body']}`"]
    if arabic:
        for role in ("display", "body"):
            a = arabic[role]
            md.append(f"- **Arabic {role}:** `{a['stack']}`, at {a['scale']}x the Latin size ({a['why']}; "
                      "scripts/arabic_size.py)")
    md.append("")
    for level in TYPE_LEVELS:
        if level in eng["type_scale"]:
            md.append(f"- **{level}:** `{eng['type_scale'][level]}`")
    md += ["", "Sizes written as `clamp()` in the scale are exported at their largest value; keep the clamp in CSS.",
           "Use `font-variant-numeric: tabular-nums` for prices, counters and tables."]
    if arabic:
        md.append("Arabic: line height 1.75 for body text; no added letter-spacing, capitals or italic "
                  "(references/07-arabic-rtl.md §4).")
    md += [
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
        f"- **Radii:** card {card}px, inner {inner}px, button {button}.",
    ]
    if card:
        md.append(f"- **Concentric rule:** inner radius = max(4px, card radius - inset): {inner}px = max(4px, "
                  f"{card}px - {card - inner}px).")
    else:
        md.append("- **Concentric rule:** square corners: card and inner radius are both 0.")
    note = style["engineering"].get("radius_formula", "") if plan["copy"] else ""
    if note and not note.startswith("R_inner"):  # the R_inner formula is the rule above, from the same numbers
        md.append(f"- **Style note:** {note}.")
    md += [
        "",
        "## Motion & Micro-interaction",
        "",
        f"- **Curve:** `{motion['curve']}`; hover {motion['hover_ms']}ms, transitions {motion['transition_ms']}ms.",
        f"- **Press:** scale {motion['press_scale']}" + (f"; spring `{motion['spring']}`." if motion.get("spring") else "."),
        "- Animate `transform` and `opacity` only, never `transition: all`.",
        "- Honour `prefers-reduced-motion` (and Low Power Mode on iOS) with an instant crossfade.",
        "",
        "## Signature",
        "",
    ]
    if own_colours and style.get("signature"):
        # The system's own declared signature (catalog-data.json); a new palette source keeps the TODO lines.
        md += demo_signature.design_md_lines(style, display_font, body_font)
    else:
        rule = f" - {source['rule']}" if source and source.get("rule") else ""
        origin = (f"{source['name_en']}{rule}" if source else
                  "TODO: the one palette origin (nature, era, region, artwork or image)")
        md += [
        f"Source: {origin}",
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Export a design-craft palette or style system as DESIGN.md")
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
                        help="Which mode carries the plain colour names (default: light, or the style's own mode)")
    parser.add_argument("--take", help="With --style and a colour source: parts to take from the style, "
                        f"comma-separated from {', '.join(PARTS)} (default {','.join(DEFAULT_TAKE)})")
    parser.add_argument("--lang", choices=["ar", "en"],
                        help="ar adds Arabic families paired with the Latin ones (default: ar for an Arabic-world "
                        "palette or an Arabic style, else en)")
    args = parser.parse_args(argv)

    systems = load_systems()
    if args.list:
        for s in systems:
            print(f"{s['id']:<28} {s['mode']:<5} {s['name_en']}")
        return 0
    if sum(bool(v) for v in (args.brand, args.heritage, args.image)) > 1:
        parser.error("use only one of --brand, --heritage and --image")
    if not (args.style or args.brand or args.heritage or args.image):
        parser.error("give a colour source (--heritage, --image or --brand) and/or --style (use --list to see the ids)")
    if (args.k is not None or args.seed is not None) and not args.image:
        parser.error("--k and --seed need --image")
    style = None
    if args.style:
        style = next((s for s in systems if s["id"] == args.style), None)
        if not style:
            print(f"Unknown style id: {args.style}. Run with --list.", file=sys.stderr)
            return 1
    take = set(PARTS)
    if args.take is not None:
        if not style:
            parser.error("--take needs --style")
        take = {x.strip() for x in args.take.split(",") if x.strip()}
        unknown = take - set(PARTS)
        if unknown:
            parser.error(f"unknown part(s) for --take: {', '.join(sorted(unknown))}; choose from {', '.join(PARTS)}")
    elif args.brand or args.heritage or args.image:
        take = set(DEFAULT_TAKE)

    source, brand = None, None
    if args.heritage:
        from heritage_palette import build as build_heritage, find
        try:
            source = find(args.heritage)
            sets = colour_sets(build_heritage(args.heritage)[0])
        except KeyError:
            print(f"Unknown heritage palette {args.heritage!r}. Run scripts/heritage_palette.py --list.", file=sys.stderr)
            return 2
    elif args.image:
        from image_palette import build as build_image
        try:
            colours, _, source, _ = build_image(args.image, 6 if args.k is None else args.k, 1 if args.seed is None else args.seed)
        except (ValueError, OSError) as exc:
            print(f"Can't use {args.image}: {exc}", file=sys.stderr)
            return 2
        sets = colour_sets(colours)
    elif args.brand:
        from palette import build as build_palette
        try:
            sets = colour_sets(build_palette(args.brand))
        except (ValueError, KeyError) as exc:
            print(f"Bad brand colour {args.brand!r}: {exc}", file=sys.stderr)
            return 2
        brand = args.brand
    else:
        sets = style_sets(style)
        if args.mode and args.mode not in sets:
            print(f"{style['id']} has no hex accent to build {args.mode} mode from; use --brand.", file=sys.stderr)
            return 2

    lang = args.lang
    if lang is None:
        arabic = (args.heritage in ARABIC_WORLD) or bool(style and "arabic" in style["id"])
        lang = "ar" if arabic else "en"
        if arabic:
            print("Arabic families added (Arabic-world palette or Arabic style); --lang en leaves them out.",
                  file=sys.stderr)
    mode = args.mode or (style["mode"] if style else "light")
    plan = compose(style, take, sets, mode, source, brand, lang)
    text = build(plan)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}" + (f" with parts of style `{style['id']}`." if style else "."))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
