"""Measure design tokens from live site stylesheets (CSS custom properties + CSS declarations).

Uses only the Python standard library. Never executes third-party code and never stores images,
fonts, icons, screenshots or third-party assets — only computed numbers, hex colours, font stack
names and structural signals, labelled Measured (roles and style descriptors labelled Inferred).
"""

from __future__ import annotations

import re
import statistics
from collections import Counter
from pathlib import Path

from . import colors as C
from . import measure as M

DECL_RE = re.compile(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)", re.I)
COLOR_TOKEN_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]+\)|hsla?\([^)]+\)|oklch\([^)]+\)", re.I)
PX_REM_RE = re.compile(r"(?<![\w.-])(\d*\.?\d+)(px|rem|em)\b", re.I)
DUR_RE = re.compile(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", re.I)
EASE_RE = re.compile(r"cubic-bezier\(\s*[-\d.]+\s*,\s*[-\d.]+\s*,\s*[-\d.]+\s*,\s*[-\d.]+\s*\)|\b(?:ease-in-out|ease-out|ease-in|ease|linear)\b", re.I)

BODY_SEL_RE = re.compile(r"(?:^|,|\s)(?:html|body|:root)(?:\s|,|$|\.|\[|:)", re.I)
ICON_FONT_RE = re.compile(r"font\s*awesome|material\s*(?:icons|symbols)|iconfont|icomoon|videojs|glyphicons|dashicons|slick|swiper|bootstrap-icons|ionicons|octicons|feather|lucide|icons?regular|_icons|icon-font|fa-\w|entypo|eleganticons", re.I)
ACCENT_SEL_RE = re.compile(r"(?:^|,|\s)(?:a(?::|\s|$|,|\.)|button|\.btn\b|\.button\b|\[class\*=[\"']btn|primary|cta|accent|brand|link)", re.I)
SURFACE_SEL_RE = re.compile(r"card|panel|surface|header|nav|modal|dialog|box|tile|article|section|container|wrapper|bg-", re.I)
MUTED_SEL_RE = re.compile(r"muted|subtle|secondary|caption|meta|footnote|small|date|time|label|helper|hint|gray|grey", re.I)
DARK_MEDIA_RE = re.compile(r"prefers-color-scheme\s*:\s*dark|\[data-[\w-]*(?:theme|mode|scheme)[\w-]*=[\"']?dark|\.dark\b|theme-dark", re.I)


def _iter_rules(css: str):
    """Yield (enclosing_at_rule, selector, body) for plain CSS rules."""
    css = M._strip_comments(css)
    i, n = 0, len(css)
    stack: list[str] = []
    while i < n:
        brace = css.find("{", i)
        close = css.find("}", i)
        if close != -1 and (brace == -1 or close < brace):
            if stack:
                stack.pop()
            i = close + 1
            continue
        if brace == -1:
            break
        prelude = css[i:brace].strip()
        if ";" in prelude:
            prelude = prelude.rsplit(";", 1)[-1].strip()
        if prelude.startswith("@"):
            if re.match(r"@(?:media|supports|layer|container|scope)\b", prelude, re.I):
                stack.append(prelude)
                i = brace + 1
            else:
                # Skip @keyframes, @font-face, etc.
                depth, j = 1, brace + 1
                while j < n and depth:
                    if css[j] == "{":
                        depth += 1
                    elif css[j] == "}":
                        depth -= 1
                    j += 1
                i = j
            continue
        depth, j = 1, brace + 1
        while j < n and depth:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace + 1:j - 1]
        yield " ".join(stack), prelude, body
        i = j


def _resolve_var(val: str, var_map: dict[str, str]) -> str:
    out = val.strip()
    for _ in range(4):
        if "var(" not in out:
            break
        nxt = M.INLINE_VAR_RE.sub(lambda m: var_map.get(M.norm_name(m.group(1)), m.group(0)), out)
        if nxt == out:
            break
        out = nxt
    return out


def _to_px(num: str, unit: str) -> float:
    v = float(num)
    return round(v * 16.0, 2) if unit.lower() in ("rem", "em") else round(v, 2)


def measure_css_blobs(blobs: list[tuple[str, str]]) -> dict:
    """Measure one live site from [(source_name, css_text), ...].

    Combines CSS custom properties (resolved by name) with compiled CSS rule declarations so
    sites without an npm token package still get full, deterministic colour, contrast, typography,
    spacing, radius, shadow, motion, breakpoint and accessibility-signal measurements.
    """
    var_tokens: list[dict] = []
    signals: Counter = Counter()
    media_widths: list[float] = []

    for fname, text in blobs:
        if not text:
            continue
        for name, raw in M._css_props_by_block(text):
            raw = raw.strip()
            if not raw or len(raw) > 200:
                continue
            theme = "default"
            if name.startswith("dark:"):
                name, theme = name[5:], "dark"
            elif re.search(r"(?:^|[-_.])(?:dark|night)(?:[-_.]|$)", M.norm_name(name)):
                theme = "dark"
            var_tokens.append({"name": name, "key": M.norm_name(name), "raw": raw, "theme": theme, "file": fname})
        for k, v in M.css_signals(text).items():
            signals[k] += int(v) if not isinstance(v, bool) else (1 if v else 0)
        for num, unit in M.MEDIA_RE.findall(text):
            media_widths.append(_to_px(num, unit))

    M.resolve(var_tokens)
    var_map: dict[str, str] = {}
    for t in var_tokens:
        if t["theme"] == "default":
            var_map.setdefault(t["key"], t["value"])

    # Start with standard custom-property summary so token-named roles & stats stay consistent.
    base_summary = M.summarise(var_tokens, dict(signals), media_widths)

    # Now mine compiled CSS declarations across every stylesheet.
    color_counts: Counter = Counter()
    color_themes: dict[str, set[str]] = {}
    color_props: dict[str, list[str]] = {}
    bg_cands: Counter = Counter()
    surface_cands: Counter = Counter()
    text_cands: Counter = Counter()
    muted_cands: Counter = Counter()
    border_cands: Counter = Counter()
    accent_cands: Counter = Counter()
    dark_decl_count = 0

    font_stacks: Counter = Counter()
    font_sizes: set[float] = set(base_summary["typography"]["sizes_px"])
    font_weights: set[int] = set(base_summary["typography"]["weights"])
    line_heights: set[float] = set(base_summary["typography"]["line_heights"])
    letter_spacings: set[str] = set(base_summary["typography"]["letter_spacing"])
    spacings: set[float] = set(base_summary["spacing"]["values_px"])
    radii: set[float] = set(base_summary["radius"]["values_px"])
    pill = bool(base_summary["radius"]["pill"])
    shadows: list[str] = list(base_summary["shadow"]["examples"])
    shadow_set: set[str] = set(shadows)
    durations: set[float] = set(base_summary["motion"]["durations_ms"])
    easings: list[str] = list(base_summary["motion"]["easings"])
    z_indices: set[int] = set(base_summary["z_index"])
    border_widths: set[float] = set(base_summary["border_widths_px"])

    for p in base_summary["color"]["palette"]:
        color_counts[p["hex"]] += p["uses"]
        color_themes.setdefault(p["hex"], set()).update(p["themes"])
        color_props.setdefault(p["hex"], []).extend(p.get("tokens", []))

    for f in base_summary["typography"]["families"]:
        font_stacks[f["stack"]] += f["uses"]

    decl_total = 0
    for _fname, text in blobs:
        for at_rule, sel, body in _iter_rules(text):
            if not body.strip():
                continue
            is_dark = bool(DARK_MEDIA_RE.search(at_rule) or DARK_MEDIA_RE.search(sel))
            theme = "dark" if is_dark else "default"
            is_body = bool(BODY_SEL_RE.search(sel)) and len(sel) < 80
            is_accent = bool(ACCENT_SEL_RE.search(sel))
            is_surface = bool(SURFACE_SEL_RE.search(sel))
            is_muted = bool(MUTED_SEL_RE.search(sel))

            for prop_raw, val_raw in DECL_RE.findall(body):
                prop = prop_raw.lower()
                if prop.startswith("--"):
                    continue
                decl_total += 1
                val = _resolve_var(val_raw.split("!important")[0].strip(), var_map)
                if not val or val in ("inherit", "initial", "unset", "none", "auto", "transparent", "currentcolor"):
                    continue

                if prop in ("color", "background", "background-color", "border-color", "border", "border-top", "border-bottom", "border-left", "border-right", "fill", "stroke"):
                    for cm in COLOR_TOKEN_RE.findall(val):
                        parsed = C.parse(cm)
                        if not parsed:
                            continue
                        rgb, alpha = parsed
                        if alpha < 0.99:
                            continue
                        hx = C.to_hex(rgb)
                        color_counts[hx] += 1
                        color_themes.setdefault(hx, set()).add(theme)
                        if len(color_props.setdefault(hx, [])) < 4 and prop not in color_props[hx]:
                            color_props[hx].append(prop)
                        if is_dark:
                            dark_decl_count += 1
                            continue
                        if prop in ("background", "background-color"):
                            if is_body:
                                bg_cands[hx] += 10
                            elif is_accent and not C.is_neutral(rgb):
                                accent_cands[hx] += 4
                            elif is_surface:
                                surface_cands[hx] += 2
                        elif prop == "color":
                            if is_body:
                                text_cands[hx] += 10
                            elif is_muted:
                                muted_cands[hx] += 3
                            elif is_accent and not C.is_neutral(rgb):
                                accent_cands[hx] += 3
                            elif C.is_neutral(rgb):
                                text_cands[hx] += 1
                        elif prop.startswith("border"):
                            if C.is_neutral(rgb):
                                border_cands[hx] += 2
                            elif is_accent:
                                accent_cands[hx] += 1
                        if not C.is_neutral(rgb) and prop in ("color", "background", "background-color"):
                            accent_cands[hx] += 1

                elif prop == "font-family":
                    cleaned = val.strip().rstrip(";")
                    if M._looks_like_font_stack(cleaned) and not ICON_FONT_RE.search(cleaned):
                        font_stacks[cleaned] += 1

                elif prop == "font-size":
                    m = re.match(r"^(\d*\.?\d+)(px|rem|em)$", val, re.I)
                    if m:
                        pxv = _to_px(m.group(1), m.group(2))
                        if 8 <= pxv <= 160:
                            font_sizes.add(pxv)

                elif prop == "font-weight":
                    if re.fullmatch(r"\d{3}", val) and 100 <= int(val) <= 950:
                        font_weights.add(int(val))

                elif prop == "line-height":
                    if re.fullmatch(r"\d*\.?\d+", val) and 0.8 <= float(val) <= 2.5:
                        line_heights.add(round(float(val), 3))
                    else:
                        m = re.match(r"^(\d*\.?\d+)(px|rem|em)$", val, re.I)
                        if m:
                            pxv = _to_px(m.group(1), m.group(2))
                            if 8 <= pxv <= 120:
                                line_heights.add(pxv)

                elif prop == "letter-spacing":
                    if re.fullmatch(r"-?\d*\.?\d+(?:px|em|rem)", val, re.I) and val != "0px":
                        letter_spacings.add(val)

                elif prop in ("padding", "padding-top", "padding-bottom", "padding-left", "padding-right",
                              "padding-inline", "padding-block", "margin", "margin-top", "margin-bottom",
                              "margin-inline", "margin-block", "gap", "row-gap", "column-gap"):
                    for num, unit in PX_REM_RE.findall(val):
                        pxv = _to_px(num, unit)
                        if 1 <= pxv <= 256 and pxv == round(pxv):
                            spacings.add(pxv)

                elif prop.startswith("border") and "radius" in prop:
                    if re.search(r"\b(?:50%|100%|999\d*px)\b", val):
                        pill = True
                    for num, unit in PX_REM_RE.findall(val):
                        pxv = _to_px(num, unit)
                        if 0 <= pxv < 999:
                            radii.add(pxv)
                        elif pxv >= 999:
                            pill = True

                elif prop == "box-shadow":
                    if re.search(r"\d+px", val) and len(val) < 160 and val not in shadow_set:
                        shadow_set.add(val)
                        shadows.append(val)

                elif prop in ("transition", "transition-duration", "animation-duration"):
                    for num, unit in DUR_RE.findall(val):
                        msv = round(float(num) * (1000.0 if unit.lower() == "s" else 1.0), 1)
                        if 10 <= msv <= 5000:
                            durations.add(msv)
                    for em in EASE_RE.findall(val):
                        ec = em.strip()
                        if ec not in easings and len(easings) < 8:
                            easings.append(ec)

                elif prop in ("transition-timing-function", "animation-timing-function"):
                    for em in EASE_RE.findall(val):
                        ec = em.strip()
                        if ec not in easings and len(easings) < 8:
                            easings.append(ec)

                elif prop == "z-index":
                    if re.fullmatch(r"-?\d+", val):
                        zv = int(val)
                        if -10 <= zv <= 100000:
                            z_indices.add(zv)

                elif prop in ("border-width", "border-top-width", "border-bottom-width"):
                    m = re.match(r"^(\d*\.?\d+)(px)$", val, re.I)
                    if m:
                        bw = float(m.group(1))
                        if 0 < bw <= 16:
                            border_widths.add(bw)

    # Build palette from merged colour counts
    palette = []
    for hx, count in color_counts.most_common(40):
        rgb = C.parse(hx)[0]
        entry = C.describe(rgb)
        entry.update({
            "family": C.hue_family(rgb),
            "temperature": C.temperature(rgb),
            "uses": count,
            "tokens": color_props.get(hx, [])[:4],
            "themes": sorted(color_themes.get(hx, {"default"})),
        })
        palette.append(entry)

    # Roles: keep CSS-variable-inferred roles first, then supplement missing core roles from CSS rules
    roles = dict(base_summary["color"]["roles"])
    role_notes = list(base_summary["color"]["role_notes"])

    if "background" not in roles:
        if bg_cands:
            hx = bg_cands.most_common(1)[0][0]
            roles["background"] = {"hex": hx, "token": "body/html background", "confidence": "Inferred"}
        elif palette:
            # Prefer a very light or very dark high-usage neutral canvas colour
            light_neutrals = [p for p in palette if p["family"] == "neutral" and C.to_oklch(p["rgb"])[0] >= 0.94]
            dark_neutrals = [p for p in palette if p["family"] == "neutral" and C.to_oklch(p["rgb"])[0] <= 0.16]
            pick = (light_neutrals or dark_neutrals or [palette[0]])[0]
            roles["background"] = {"hex": pick["hex"], "token": "canvas neutral", "confidence": "Inferred"}

    bg_hex = roles.get("background", {}).get("hex")
    bg_rgb = C.parse(bg_hex)[0] if bg_hex else None

    if "surface" not in roles and surface_cands:
        for hx, _ in surface_cands.most_common(8):
            if hx != bg_hex and C.is_neutral(C.parse(hx)[0]):
                roles["surface"] = {"hex": hx, "token": "surface/card background", "confidence": "Inferred"}
                break

    if "text" not in roles:
        pool = [hx for hx, _ in text_cands.most_common(15)] + [p["hex"] for p in palette if p["family"] == "neutral"]
        for hx in pool:
            rgb = C.parse(hx)[0]
            if bg_rgb is None or C.contrast(rgb, bg_rgb) >= 4.5:
                roles["text"] = {"hex": hx, "token": "body text color", "confidence": "Inferred"}
                break

    if "muted" not in roles:
        text_hex = roles.get("text", {}).get("hex")
        pool = [hx for hx, _ in muted_cands.most_common(15)] + [p["hex"] for p in palette if p["family"] == "neutral"]
        for hx in pool:
            if hx in (bg_hex, text_hex):
                continue
            rgb = C.parse(hx)[0]
            if bg_rgb is None or 3.0 <= C.contrast(rgb, bg_rgb) < 12.0:
                roles["muted"] = {"hex": hx, "token": "secondary text color", "confidence": "Inferred"}
                break

    if "border" not in roles and border_cands:
        for hx, _ in border_cands.most_common(8):
            if hx != bg_hex:
                roles["border"] = {"hex": hx, "token": "border-color", "confidence": "Inferred"}
                break

    if "accent" not in roles:
        pool = [hx for hx, _ in accent_cands.most_common(20)] + [p["hex"] for p in palette if p["family"] != "neutral"]
        for hx in pool:
            rgb = C.parse(hx)[0]
            if C.is_neutral(rgb):
                continue
            if bg_rgb is None or C.contrast(rgb, bg_rgb) >= 1.5:
                roles["accent"] = {"hex": hx, "token": "link/button accent", "confidence": "Inferred"}
                break

    # Recompute WCAG contrast on finalized roles
    contrast = {}
    if bg_rgb is not None:
        for r in ("text", "muted", "accent"):
            if r in roles:
                ratio = C.contrast(C.parse(roles[r]["hex"])[0], bg_rgb)
                contrast[f"{r}_on_background"] = {"ratio": ratio, "wcag": C.wcag_level(ratio)}

    chroma = [p for p in palette if p["family"] != "neutral"]
    fam_counts = Counter(p["family"] for p in palette)
    temp_counts = Counter(p["temperature"] for p in palette)
    lights = [C.to_oklch(p["rgb"])[0] for p in palette]
    chromas = [C.to_oklch(p["rgb"])[1] for p in palette]
    main_hues = [C.to_oklch(p["rgb"])[2] for p in sorted(chroma, key=lambda p: -p["uses"])[:4]]

    color_block = {
        "unique": len(palette),
        "token_count": sum(color_counts.values()),
        "neutrals": fam_counts.get("neutral", 0),
        "chromatic": len(chroma),
        "families": dict(fam_counts.most_common()),
        "temperature": dict(temp_counts),
        "lightness_quartiles": [round(q, 3) for q in statistics.quantiles(lights, n=4)] if len(lights) >= 4 else None,
        "chroma_quartiles": [round(q, 3) for q in statistics.quantiles(chromas, n=4)] if len(chromas) >= 4 else None,
        "harmony": C.harmony(main_hues) if palette else "Unavailable",
        "harmony_confidence": "Inferred" if palette else "Unavailable",
        "roles": roles,
        "role_notes": role_notes,
        "contrast": contrast,
        "semantic_present": sorted(r for r in ("success", "warning", "danger", "info") if r in roles),
        "dark_theme_tokens": base_summary["color"]["dark_theme_tokens"] + dark_decl_count,
        "palette": palette,
    }

    # Typography block
    families = []
    for stack, n in font_stacks.most_common(12):
        if ICON_FONT_RE.search(stack):
            continue
        primary = M._family_primary(stack)
        if ICON_FONT_RE.search(primary):
            continue
        families.append({
            "stack": stack,
            "primary": primary,
            "uses": n,
            "generic_fallback": any(g in stack.lower() for g in M.GENERIC),
            "arabic": bool(M.ARABIC_FONT_RE.search(stack)),
            "mono": bool(re.search(r"mono|code|courier|consol", stack, re.I)),
        })
        if len(families) >= 8:
            break
    sizes_sorted = sorted(font_sizes)[:40]
    body_px = min(sizes_sorted, key=lambda s: abs(s - 16)) if sizes_sorted else None
    type_block = {
        "families": families,
        "arabic_family": next(
            (part.strip().strip("'\"") for f in families for part in f["stack"].split(",")
             if M.ARABIC_FONT_RE.search(part) and part.strip().strip("'\"").lower() != "tahoma"),
            None,
        ),
        "mono_family": next((f["primary"] for f in families if f["mono"]), None),
        "ui_family": M._ui_family(families) or (families[0]["primary"] if families else None),
        "sizes_px": sizes_sorted,
        "size_count": len(sizes_sorted),
        "body_px_nearest_16": body_px,
        "scale_ratio": M._ratio(sizes_sorted),
        "weights": sorted(font_weights),
        "line_heights": sorted(line_heights)[:20],
        "letter_spacing": sorted(letter_spacings)[:12],
    }

    # Spacing, shape, motion, breakpoints
    sp_sorted = sorted(spacings)[:40]
    base_px, on_grid = M._base(sp_sorted)
    rad_sorted = sorted(r for r in radii if r < 999)[:20]
    bps_media = sorted(set(round(v) for v in media_widths if 240 <= v <= 4000))[:16]
    bps_final = base_summary["breakpoints_px"] or bps_media[:12]

    counts = {
        "tokens": len(var_tokens) + decl_total,
        "colors": len(palette),
        "custom_properties": len(var_tokens),
        "css_declarations": decl_total,
    }
    return {
        "counts": counts,
        "color": color_block,
        "typography": type_block,
        "spacing": {"values_px": sp_sorted, "base_px": base_px, "on_4px_grid_pct": on_grid},
        "radius": {"values_px": rad_sorted, "pill": pill},
        "shadow": {"count": len(shadows), "examples": shadows[:3]},
        "motion": {"durations_ms": sorted(durations)[:20], "easings": easings[:8]},
        "breakpoints_px": bps_final,
        "media_query_widths_px": bps_media,
        "z_index": sorted(z_indices)[:20],
        "border_widths_px": sorted(border_widths)[:10],
        "signals": dict(signals),
    }


def measure_dir(folder: Path) -> dict:
    blobs = [(p.name, p.read_text(encoding="utf-8", errors="replace")) for p in sorted(folder.glob("*.css"))]
    return measure_css_blobs(blobs)
