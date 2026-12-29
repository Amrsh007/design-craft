#!/usr/bin/env python3
"""
Extract a draft token set from existing CSS or HTML, so a redesign starts from what the product already has.

It reads stylesheets, <style> blocks and style="" attributes, then:
  - groups near-identical colours (CIE Lab distance) and guesses roles from where each is used
    (backgrounds, text, borders, the most saturated frequent colour as the accent);
  - collects font families, font sizes, radii, spacing and shadows;
  - finds the spacing base (4 or 8) and lists values off that grid;
  - reports colours that are near duplicates of each other, the usual sign of drift;
  - keeps a dark theme apart: rules under @media (prefers-color-scheme: dark), [data-theme="dark"]
    or .dark, and the second half of light-dark(), give their own draft roles instead of
    mixing dark colours into the light palette.

The result is a draft for a person to confirm, not a verdict: roles are guesses from usage.
Standard library only (it shares the CSS reader in validate_ui.py).

Usage:
  python3 scripts/extract_tokens.py src/                       # text report
  python3 scripts/extract_tokens.py app.css --format css       # :root { --bg: ...; } draft
  python3 scripts/extract_tokens.py site/ --format json --out tokens.json
  python3 scripts/extract_tokens.py site/ --format design-md --out DESIGN.md
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_ui import _css_rules, _light_dark, _modern_color  # noqa: E402

SUFFIXES = (".css", ".scss", ".less", ".html", ".htm")
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "vendor"}

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
RGB_RE = re.compile(r"rgba?\(\s*(\d+(?:\.\d+)?)[\s,]+(\d+(?:\.\d+)?)[\s,]+(\d+(?:\.\d+)?)(?:\s*[,/]\s*(\d*\.?\d+%?))?\s*\)", re.I)
HSL_RE = re.compile(r"hsla?\(\s*(-?\d+(?:\.\d+)?)(?:deg)?[\s,]+(\d+(?:\.\d+)?)%[\s,]+(\d+(?:\.\d+)?)%(?:\s*[,/]\s*(\d*\.?\d+%?))?\s*\)", re.I)
OK_RE = re.compile(r"(?<![\w-])(oklch|oklab)\(\s*([^()]*)\)", re.I)
DECL_RE = re.compile(r"(?<![\w-])([a-zA-Z-]+|--[\w-]+)\s*:\s*([^;{}]+)")
STYLE_BLOCK_RE = re.compile(r"<style[^>]*>(.*?)</style>", re.S | re.I)
STYLE_ATTR_RE = re.compile(r"""style\s*=\s*("([^"]*)"|'([^']*)')""", re.I)
COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
RULE_RE = re.compile(r"([^{}]*)\{([^{}]*)\}")
# A selector that only applies in a dark theme: [data-theme="dark"] …, .dark …, html.theme-dark …
DARK_SELECTOR_RE = re.compile(
    r"^(?:html|:root|body)?(?:\[data-(?:theme|mode|color-scheme)=[\"']?[\w-]*dark[\w-]*[\"']?\]|\.(?:theme-)?dark)(?![\w-])", re.I)
DARK_MEDIA_RE = re.compile(r"prefers-color-scheme\s*:\s*dark", re.I)
PAGE_SELECTOR_RE = re.compile(r"(?<![\w-])(html|body|:root|main)(?![\w-])|^\s*\.(app|page|layout)\b", re.I)
# Custom property names that already say their role, checked before usage guesses.
NAMED_ROLES = [
    ("--bg", re.compile(r"^--(bg|background|color-bg|color-background|page-bg|canvas)$")),
    ("--surface", re.compile(r"^--(surface|card|card-bg|panel|color-surface|bg-elevated)$")),
    ("--ink", re.compile(r"^--(ink|text|fg|foreground|color-text|text-primary|body-color)$")),
    ("--muted", re.compile(r"^--(muted|text-muted|text-secondary|subtle|color-muted|muted-foreground)$")),
    ("--line", re.compile(r"^--(line|border|divider|color-border|hairline)$")),
    ("--accent", re.compile(r"^--(accent|primary|brand|color-primary|color-accent)$")),
    ("--accent-ink", re.compile(r"^--(accent-ink|on-primary|on-accent|primary-foreground|accent-foreground)$")),
]
LENGTH_RE = re.compile(r"(?<![\w.#-])(-?\d+(?:\.\d+)?)(px|rem|em)\b")

SPACING_PROPS = re.compile(r"^(margin|padding|gap|row-gap|column-gap|inset|top|right|bottom|left)(-|$)")
MERGE_DISTANCE = 2.3      # Lab distance under which two colours count as one (about one just-noticeable step)
NEAR_DUP_DISTANCE = 10.0  # Lab distance under which two kept colours look like drift


# ---------------------------------------------------------------------------------------------
# Colour maths
# ---------------------------------------------------------------------------------------------
def _hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    h, s, l = (h % 360) / 360, s / 100, l / 100
    if s == 0:
        v = round(l * 255)
        return v, v, v

    def hue(p, q, t):
        t %= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return tuple(round(hue(p, q, h + d) * 255) for d in (1 / 3, 0, -1 / 3))


def _alpha(raw: str | None) -> float:
    if not raw:
        return 1.0
    return float(raw[:-1]) / 100 if raw.endswith("%") else float(raw)


def parse_colors(value: str) -> list[tuple[int, int, int, float]]:
    """Every literal colour in a declaration value, in order."""
    found = []
    for m in HEX_RE.finditer(value):
        h = m.group(0)[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        found.append((m.start(), (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16),
                                  int(h[6:8], 16) / 255 if len(h) == 8 else 1.0)))
    for m in RGB_RE.finditer(value):
        r, g, b = (min(255, round(float(m.group(i)))) for i in (1, 2, 3))
        found.append((m.start(), (r, g, b, _alpha(m.group(4)))))
    for m in HSL_RE.finditer(value):
        found.append((m.start(), (*_hsl_to_rgb(float(m.group(1)), float(m.group(2)), float(m.group(3))),
                                  _alpha(m.group(4)))))
    for m in OK_RE.finditer(value):
        c = _modern_color(m.group(1).lower(), m.group(2))
        if c:
            found.append((m.start(), (*(min(255, max(0, round(v))) for v in c[:3]), c[3])))
    return [c for _, c in sorted(found)]


def to_hex(rgb) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb[:3])


def to_lab(rgb) -> tuple[float, float, float]:
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb[:3])
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def lab_distance(a, b) -> float:
    return math.dist(to_lab(a), to_lab(b))


def chroma(rgb) -> float:
    _, a, b = to_lab(rgb)
    return math.hypot(a, b)


def lightness(rgb) -> float:
    return to_lab(rgb)[0]


def contrast(a, b) -> float:
    def lum(c):
        def ch(v):
            v /= 255
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------------------------------------
# Reading files
# ---------------------------------------------------------------------------------------------
def collect_files(targets: list[str]) -> list[Path]:
    files = []
    for target in targets:
        p = Path(target)
        if p.is_dir():
            files += sorted(q for q in p.rglob("*") if q.suffix.lower() in SUFFIXES
                            and not SKIP_DIRS.intersection(q.parts))
        elif p.is_file():
            files.append(p)
    return files


def theme_of(media: str, selector: str) -> str:
    """"dark" when a rule only applies in a dark theme, else "light"."""
    if DARK_MEDIA_RE.search(media):
        return "dark"
    items = [x.strip() for x in selector.split(",") if x.strip()]
    if items and all(DARK_SELECTOR_RE.match(x) for x in items):
        return "dark"
    return "light"


def dark_mechanism(media: str, selector: str) -> str:
    if DARK_MEDIA_RE.search(media):
        return "media"
    return "class" if re.match(r"^(?:html|:root|body)?\.", selector.strip()) else "attribute"


def rules_of(path: Path) -> list[tuple[str, str, str]]:
    """(theme, selector, declarations) triples; inline style="" attributes come back with selector
    "[style]". Rules nested in @media, @supports or @layer are read too; width queries count as light."""
    text = path.read_text(encoding="utf-8", errors="replace")
    rules: list[tuple[str, str, str]] = []
    if path.suffix.lower() in (".html", ".htm"):
        css = "\n".join(STYLE_BLOCK_RE.findall(text))
        rules += [("light", "[style]", m.group(2) or m.group(3) or "") for m in STYLE_ATTR_RE.finditer(text)]
    else:
        css = text
    css = COMMENT_RE.sub("", css)
    for media, selector, body in _css_rules(css):
        theme = theme_of(media, selector)
        rules.append((theme, selector, body))
        if theme == "dark":
            rules.append(("mechanism:" + dark_mechanism(media, selector), selector, ""))
        elif "light-dark(" in body:
            # The second half of light-dark() is the dark theme's value for the same property.
            dark_body = ";".join(f"{prop}:{_light_dark(value, True)}" for prop, value in DECL_RE.findall(body)
                                 if "light-dark(" in value)
            rules.append(("dark", selector, dark_body))
            rules.append(("mechanism:light-dark", selector, ""))
    return [(t, sel, body if t != "light" else _light_side(body)) for t, sel, body in rules]


def _light_side(body: str) -> str:
    if "light-dark(" not in body:
        return body
    return ";".join(f"{prop}:{_light_dark(value, False)}" for prop, value in DECL_RE.findall(body))


def declarations(body: str):
    for prop, value in DECL_RE.findall(body):
        yield prop.strip().lower() if not prop.startswith("--") else prop.strip(), value.strip()


def usage_of(prop: str, selector: str = "") -> str:
    if prop.startswith("--"):
        return "token"
    if prop.startswith("background") or prop in ("fill",):
        return "page" if PAGE_SELECTOR_RE.search(selector) else "background"
    if prop in ("color", "caret-color", "-webkit-text-fill-color"):
        return "text"
    if prop.startswith("border") or prop.startswith("outline") or prop in ("stroke", "column-rule-color"):
        return "border"
    if "shadow" in prop:
        return "shadow"
    return "other"


# ---------------------------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------------------------
def scan(files: list[Path]) -> dict:
    colors: list[tuple[tuple, str]] = []
    tokens: dict[str, str] = {}
    dark_colors: list[tuple[tuple, str]] = []
    dark_tokens: dict[str, str] = {}
    mechanisms: Counter = Counter()
    families, sizes, radii, spacing, shadows = Counter(), Counter(), Counter(), Counter(), Counter()
    rules = [r for path in files for r in rules_of(path)]
    mechanisms.update(t.split(":", 1)[1] for t, _, _ in rules if t.startswith("mechanism:"))
    for theme, selector, body in rules:
        if theme != "dark":
            continue
        for prop, value in declarations(body):
            use = usage_of(prop, selector)
            if use == "token":
                dark_tokens[prop] = value
            dark_colors += [(c, use) for c in parse_colors(value) if c[3] > 0.05]
    for selector, prop, value in (d for theme, sel, body in rules if theme == "light"
                                  for d in ((sel, pr, va) for pr, va in declarations(body))):
            use = usage_of(prop, selector)
            if use == "token":
                tokens.setdefault(prop, value)
            for c in parse_colors(value):
                if c[3] > 0.05:
                    colors.append((c, use))
            if prop == "font-family" or (use == "token" and "font" in prop and "," in value):
                families[value.split(",")[0].strip().strip("'\"")] += 1
            elif prop == "font":
                m = re.search(r"(\d+(?:\.\d+)?)(px|rem)", value)
                if m:
                    sizes[_px(m.group(1), m.group(2))] += 1
            elif prop == "font-size":
                for n, unit in LENGTH_RE.findall(value):
                    sizes[_px(n, unit)] += 1
            elif "radius" in prop:
                for n, unit in LENGTH_RE.findall(value):
                    v = _px(n, unit)
                    if 0 < v < 999:
                        radii[v] += 1
            elif SPACING_PROPS.match(prop):
                for n, unit in LENGTH_RE.findall(value):
                    v = abs(_px(n, unit))
                    if v > 0:
                        spacing[v] += 1
            elif "box-shadow" in prop and value.lower() != "none":
                shadows[re.sub(r"\s+", " ", value)] += 1
    return {"files": len(files), "colors": colors, "tokens": tokens, "families": families,
            "sizes": sizes, "radii": radii, "spacing": spacing, "shadows": shadows,
            "dark_colors": dark_colors, "dark_tokens": dark_tokens,
            "dark_mechanism": mechanisms.most_common(1)[0][0] if mechanisms else None}


def _px(n: str, unit: str) -> float:
    v = float(n) * (16 if unit in ("rem", "em") else 1)
    return round(v, 2)


def cluster_colors(colors: list[tuple[tuple, str]], merge: float = MERGE_DISTANCE) -> list[dict]:
    """Group near-identical colours; the most used member names the group."""
    counts = Counter(c[:3] for c, _ in colors)
    uses: dict[tuple, Counter] = {}
    for c, use in colors:
        uses.setdefault(c[:3], Counter())[use] += 1
    groups: list[dict] = []
    for rgb, n in counts.most_common():
        for g in groups:
            if lab_distance(rgb, g["rgb"]) < merge:
                g["count"] += n
                g["members"].append(to_hex(rgb))
                g["uses"].update(uses[rgb])
                break
        else:
            groups.append({"rgb": rgb, "hex": to_hex(rgb), "count": n, "members": [to_hex(rgb)],
                           "uses": Counter(uses[rgb])})
    groups.sort(key=lambda g: -g["count"])
    return groups


def near_duplicates(groups: list[dict], limit: float = NEAR_DUP_DISTANCE) -> list[dict]:
    pairs = []
    for i, a in enumerate(groups):
        for b in groups[i + 1:]:
            d = lab_distance(a["rgb"], b["rgb"])
            if d < limit:
                pairs.append({"a": a["hex"], "b": b["hex"], "distance": round(d, 1)})
    return sorted(pairs, key=lambda p: p["distance"])


def named_roles(tokens: dict[str, str]) -> dict[str, str]:
    """Roles the stylesheet already names, e.g. --primary: #1F5D3A gives --accent."""
    roles = {}
    for role, pattern in NAMED_ROLES:
        for name, value in tokens.items():
            colors = parse_colors(value)
            if pattern.match(name) and len(colors) == 1 and role not in roles:
                c = colors[0]
                roles[role] = to_hex(c) if c[3] >= 1 else "rgba({}, {}, {}, {:g})".format(*c[:3], round(c[3], 3))
    return roles


def guess_roles(groups: list[dict], known: dict[str, str] | None = None) -> dict[str, str]:
    """Role guesses from usage, after any roles the custom properties already name.
    Each colour gets at most one role."""
    roles: dict[str, str] = dict(known or {})
    taken: set[str] = set(roles.values())
    if len(roles) == len(NAMED_ROLES):
        return roles

    def pick(candidates, role):
        for g in candidates:
            if g["hex"] not in taken:
                roles[role] = g["hex"]
                taken.add(g["hex"])
                return g
        return None

    def by_use(*uses):
        return sorted((g for g in groups if any(g["uses"][u] for u in uses)),
                      key=lambda g: -sum(g["uses"][u] for u in uses))

    def known(role):
        hexv = roles.get(role)
        return next((g for g in groups if g["hex"] == hexv), None) if hexv else None

    # The page background: what html/body/main paint, else the most used quiet background.
    bg = known("--bg") or pick(by_use("page") + [g for g in by_use("background") if chroma(g["rgb"]) <= 25]
                               + by_use("background") + groups, "--bg")
    if not bg:
        return roles
    texts = sorted(by_use("text"), key=lambda g: -contrast(g["rgb"], bg["rgb"]))
    texts.sort(key=lambda g: -g["uses"]["text"])
    ink = known("--ink") or pick([g for g in texts if contrast(g["rgb"], bg["rgb"]) >= 4.5] or texts, "--ink")
    # Accent: the most used colour with real chroma, from any property.
    vivid = [g for g in groups if chroma(g["rgb"]) > 25]
    accent = known("--accent") or pick(sorted(vivid, key=lambda g: -g["count"]), "--accent")
    if "--surface" not in roles:
        surfaces = [g for g in by_use("background", "page") if abs(lightness(g["rgb"]) - lightness(bg["rgb"])) < 12
                    and chroma(g["rgb"]) <= 25]
        pick(surfaces, "--surface")
    if ink and "--muted" not in roles:
        mids = [g for g in texts if g["hex"] not in taken and contrast(g["rgb"], bg["rgb"]) >= 3
                and chroma(g["rgb"]) <= 25]
        pick(mids, "--muted")
    if "--line" not in roles:
        pick([g for g in by_use("border") if chroma(g["rgb"]) <= 25], "--line")
    if accent and "--accent-ink" not in roles:
        on_accent = sorted(groups, key=lambda g: -contrast(g["rgb"], accent["rgb"]))
        best = on_accent[0] if on_accent else None
        if best and contrast(best["rgb"], accent["rgb"]) >= 4.5:
            roles["--accent-ink"] = best["hex"]
    return roles


def spacing_base(spacing: Counter) -> tuple[int, list[float]]:
    total = sum(spacing.values()) or 1
    on8 = sum(n for v, n in spacing.items() if v % 8 == 0) / total
    base = 8 if on8 >= 0.8 else 4
    off = sorted(v for v in spacing if v % base and v not in (1, 2))
    return base, off


def type_ratio(sizes: Counter) -> float | None:
    common = sorted(v for v, n in sizes.items() if n >= 2 and 10 <= v <= 96) or sorted(v for v in sizes if 10 <= v <= 96)
    if len(common) < 3:
        return None
    steps = [b / a for a, b in zip(common, common[1:]) if b / a > 1.04]
    if not steps:
        return None
    steps.sort()
    return round(steps[len(steps) // 2], 3)


def analyse(targets: list[str]) -> dict:
    files = collect_files(targets)
    data = scan(files)
    groups = cluster_colors(data["colors"])
    roles = guess_roles(groups, named_roles(data["tokens"]))
    dark_roles: dict[str, str] = {}
    if data["dark_colors"]:
        # Tokens the dark theme leaves alone keep their light value; usage guesses only see dark rules.
        dark_known = named_roles({**data["tokens"], **data["dark_tokens"]})
        dark_known = {k: v for k, v in dark_known.items()
                      if any(pattern.match(n) for role, pattern in NAMED_ROLES if role == k for n in data["dark_tokens"])}
        dark_roles = guess_roles(cluster_colors(data["dark_colors"]), dark_known)
    base, off_grid = spacing_base(data["spacing"])
    radii = [v for v, _ in sorted(data["radii"].items())]
    sizes = sorted(data["sizes"])
    return {
        "files": data["files"],
        "roles": roles,
        "dark_roles": dark_roles,
        "dark_mechanism": data["dark_mechanism"] if dark_roles else None,
        "palette": [{"hex": g["hex"], "count": g["count"], "merged": g["members"][1:],
                     "used_for": [u for u, _ in g["uses"].most_common(3)]} for g in groups[:24]],
        "near_duplicates": near_duplicates(groups[:24]),
        "existing_tokens": data["tokens"],
        "fonts": [f for f, _ in data["families"].most_common(4)],
        "font_sizes": sizes,
        "type_ratio": type_ratio(data["sizes"]),
        "radii": radii,
        "spacing": sorted(data["spacing"]),
        "spacing_base": base,
        "off_grid_spacing": off_grid,
        "shadows": [s for s, _ in data["shadows"].most_common(3)],
    }


# ---------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------
def _num(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else str(v)


def radius_scale(radii: list[float]) -> dict[str, str]:
    small = [r for r in radii if r < 999]
    if not small:
        return {}
    picks = {"--r-sm": small[0], "--r-md": small[len(small) // 2], "--r-lg": small[-1]}
    return {k: f"{_num(v)}px" for k, v in picks.items()}


def to_css(r: dict) -> str:
    lines = ["/* Draft tokens extracted by design-craft extract_tokens.py. Confirm each role before use. */", ":root {"]
    for name, value in r["roles"].items():
        lines.append(f"  {name}: {value};")
    for name, value in radius_scale(r["radii"]).items():
        lines.append(f"  {name}: {value};")
    steps = (4, 8, 12, 16, 24, 32) if r["spacing_base"] == 4 else (8, 16, 24, 32, 48, 64)
    for i, value in enumerate(steps, start=1):
        lines.append(f"  --space-{i}: {value}px;")
    if r["fonts"]:
        lines.append(f"  --font-ui: \"{r['fonts'][0]}\", system-ui, sans-serif;")
    lines.append("}")
    dark = r.get("dark_roles") or {}
    if dark:
        body = [f"  {name}: {value};" for name, value in dark.items()]
        how = r.get("dark_mechanism")
        if how == "class":
            lines += [".dark {"] + body + ["}"]
        elif how == "attribute":
            lines += ['[data-theme="dark"] {'] + body + ["}"]
        else:
            lines += ["@media (prefers-color-scheme: dark) {", "  :root {"] + ["  " + b for b in body] + ["  }", "}"]
    return "\n".join(lines) + "\n"


def to_design_md(r: dict) -> str:
    names = {"--bg": "background", "--surface": "surface", "--ink": "ink", "--muted": "muted",
             "--line": "line", "--accent": "primary", "--accent-ink": "on-primary"}
    out = ["---", "name: Extracted draft", "colors:"]
    for token, value in r["roles"].items():
        out.append(f"  {names.get(token, token.lstrip('-'))}: \"{value}\"")
    radii = radius_scale(r["radii"])
    if radii:
        out.append("rounded:")
        for token, value in radii.items():
            out.append(f"  {token.replace('--r-', '')}: {value}")
    out.append("spacing:")
    out.append(f"  base: {r['spacing_base']}px")
    out += ["---", "", "# Extracted draft", "",
            f"Read from {r['files']} file(s). Roles are guesses from where each colour is used; confirm them,",
            "then replace this note with the reasoning behind each choice.", ""]
    if r.get("dark_roles"):
        out += ["## Dark theme", "", "Draft roles read from the dark rules; check them against the light ones above.", ""]
        out += [f"- {names.get(k, k.lstrip('-'))}: `{v}`" for k, v in r["dark_roles"].items()]
        out.append("")
    if r["near_duplicates"]:
        out += ["## Drift to resolve", ""]
        out += [f"- `{p['a']}` and `{p['b']}` are nearly the same colour (distance {p['distance']})."
                for p in r["near_duplicates"][:8]]
        out.append("")
    if r["off_grid_spacing"]:
        out += ["## Spacing off the grid", "",
                f"These values are not multiples of {r['spacing_base']}px: "
                + ", ".join(f"{_num(v)}px" for v in r["off_grid_spacing"][:16]) + ".", ""]
    return "\n".join(out)


def to_text(r: dict) -> str:
    out = [f"Read {r['files']} file(s).", "", "Colour roles (guessed from usage):"]
    out += [f"  {k:<12} {v}" for k, v in r["roles"].items()] or ["  (no colours found)"]
    if r.get("dark_roles"):
        out += ["", f"Dark theme roles (from {r['dark_mechanism'] or 'dark rules'}):"]
        out += [f"  {k:<12} {v}" for k, v in r["dark_roles"].items()]
    out += ["", "Palette (most used first):"]
    for p in r["palette"][:12]:
        merged = f"  merged {', '.join(p['merged'][:3])}" if p["merged"] else ""
        out.append(f"  {p['hex']}  x{p['count']:<4} {'/'.join(p['used_for'])}{merged}")
    if r["near_duplicates"]:
        out += ["", "Near duplicates (likely drift, pick one):"]
        out += [f"  {p['a']} ~ {p['b']}  (distance {p['distance']})" for p in r["near_duplicates"][:8]]
    out += ["", f"Fonts: {', '.join(r['fonts']) or 'none set'}",
            f"Font sizes: {', '.join(_num(v) + 'px' for v in r['font_sizes']) or 'none'}"
            + (f"  (median step {r['type_ratio']})" if r["type_ratio"] else ""),
            f"Radii: {', '.join(_num(v) + 'px' for v in r['radii']) or 'none'}",
            f"Spacing base: {r['spacing_base']}px"]
    if r["off_grid_spacing"]:
        out.append("Off the grid: " + ", ".join(_num(v) + "px" for v in r["off_grid_spacing"][:16]))
    if r["existing_tokens"]:
        out.append(f"Already defined custom properties: {len(r['existing_tokens'])}")
    return "\n".join(out) + "\n"


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Extract a draft token set from existing CSS/HTML")
    ap.add_argument("paths", nargs="+", help="CSS, SCSS, LESS or HTML files, or folders")
    ap.add_argument("--format", choices=["text", "json", "css", "design-md"], default="text")
    ap.add_argument("--out", help="Write to this file instead of stdout")
    args = ap.parse_args()

    result = analyse(args.paths)
    if not result["files"]:
        print("No CSS, SCSS, LESS or HTML files found.", file=sys.stderr)
        return 1
    text = {"text": to_text, "css": to_css, "design-md": to_design_md,
            "json": lambda r: json.dumps(r, indent=2, ensure_ascii=False) + "\n"}[args.format](result)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
