#!/usr/bin/env python3
"""
Deterministic validator for the design-craft skill AND generated UI/HTML/CSS files.

Usage:
  python validate_ui.py --skill                      # Validate skill engineering standards
  python validate_ui.py --ui path/to/file.html       # Audit HTML/CSS UI files (repeat --ui, or pass a folder)
  python validate_ui.py --all                        # Validate skill + every showcase page
  python validate_ui.py --ui app/ --format github    # Annotations for GitHub Actions (also: json, sarif)
  python validate_ui.py --rules                      # List the rule ids (DC-001 ...)

Every UI rule has a stable id. To accept a finding on purpose, put the id and a reason in a comment
in the same file: `<!-- dc-ignore DC-012: icon-only toolbar on desktop, 36px is intended -->` or
`/* dc-ignore DC-019: full-bleed marquee */`. An ignore without a reason is not honoured.

The UI audit also measures WCAG 2 contrast for the :root colour tokens (and every
[data-theme=...] override) and the declared heights of buttons, links, tabs and fields.
Pages with lang="ar" or dir="rtl" also get the RTL checks from references/07-arabic-rtl.md §10.
"""

import argparse
import functools
import html
import json
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__ (it imports font_links)

SKILL_ROOT = Path(__file__).resolve().parent.parent

# Pictographic emoji only: the U+1F000+ blocks, the BMP characters that render as emoji by
# default, and any symbol forced to emoji style with VS16 (U+FE0F). Typographic marks such as
# check, cross, star and menu glyphs stay allowed.
EMOJI_UI_RE = re.compile(
    "[\U0001F000-\U0001FAFF]"
    "|[\u231A\u231B\u23E9-\u23EC\u23F0\u23F3\u25FD\u25FE\u2614\u2615\u2648-\u2653\u267F\u2693\u26A1"
    "\u26AA\u26AB\u26BD\u26BE\u26C4\u26C5\u26CE\u26D4\u26EA\u26F2\u26F3\u26F5\u26FA\u26FD\u2705"
    "\u270A\u270B\u2728\u274C\u274E\u2753-\u2755\u2757\u2795-\u2797\u27B0\u27BF\u2B1B\u2B1C\u2B50\u2B55]"
    "|[\u2000-\u2BFF]\uFE0F"
)
# A rule for :focus, *, a or button that removes the outline (the classic "outline: none" reset).
OUTLINE_REMOVED_RE = re.compile(
    r"(?:^|[},\s])(?:(?:\*|a|button|input)(?=\s*[,{])|[\w.#\[\]=\"'-]*:focus(?![\w-]))[^{}]*\{[^{}]*outline\s*:\s*(?:none|0)\b",
    re.I)
AI_SLOP_STATS_RE = re.compile(r"(?<![\w.])(99\.9%|10K\+|100K\+|1M\+|24/7 support)(?![\w%+])", re.I)
PURPLE_BLUE_GRAD_RE = re.compile(
    r"linear-gradient\([^)]*(#8b5cf6|#7c3aed|#a855f7|#6366f1|purple)[^)]*(#3b82f6|#2563eb|#06b6d4|blue)",
    re.I,
)
RAW_HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")

# Stable rule ids for the UI audit: (id, check name, what it protects). The check name is what the
# report prints; the id is what ignores, CI annotations and SARIF use.
RULES = [
    ("DC-001", "prefers-reduced-motion", "Motion has a reduced-motion fallback"),
    ("DC-002", "focus-visible", "Keyboard focus is visible"),
    ("DC-003", "CSS Design Tokens", "Colours and sizes come from :root tokens"),
    ("DC-004", "De-AI gradient check", "No default purple-to-blue gradient"),
    ("DC-005", "De-AI copy check", "No placeholder stats such as 10K+ or 99.9%"),
    ("DC-006", "Disabled button pattern", "Disabled state is not just opacity 0.5"),
    ("DC-007", "Touch-safe hover guard", "Hover styles sit behind @media (hover: hover)"),
    ("DC-008", "CSS token discipline", "Few raw hex values outside the token blocks"),
    ("DC-009", "Local image assets", "Local <img> paths resolve"),
    ("DC-010", "De-AI emoji icons", "No emoji used as interface icons"),
    ("DC-011", "Colour contrast", "Token pairs and literal colours meet WCAG AA contrast"),
    ("DC-012", "Tap targets", "Interactive elements are at least 44px (24px floor), sizes estimated from padding when undeclared"),
    ("DC-013", "RTL root attributes", "Arabic pages set lang and dir"),
    ("DC-014", "RTL logical properties", "RTL pages use logical properties"),
    ("DC-015", "Arabic letter-spacing", "No tracking on connected Arabic letters"),
    ("DC-016", "Arabic uppercase", "No uppercase on Arabic text"),
    ("DC-017", "RTL mirroring scope", "Only direction icons are mirrored"),
    ("DC-018", "Transition all", "Transitions name their properties"),
    ("DC-019", "Horizontal overflow", "No 100vw widths or overflow-x: hidden on html/body"),
    ("DC-020", "Card in card", "No card nested inside another card"),
    ("DC-021", "Invented social proof", "No placeholder people, logos or five-star blurbs"),
    ("DC-022", "One primary action", "At most one distinct primary action per section"),
    ("DC-023", "Mobile viewport height", "Full-height panels use dvh/svh, not 100vh alone"),
    ("DC-024", "Form field names", "Every input, select and textarea has a label or aria-label"),
    ("DC-025", "Heading order", "Heading levels do not skip on the way down"),
    ("DC-026", "Image alt text", "Every <img> has an alt attribute (empty for decoration)"),
    ("DC-027", "Dialog names", "Every dialog has aria-label or aria-labelledby"),
    ("DC-028", "Field text size", "Text fields use 16px or more on phones, so iOS does not zoom"),
    ("DC-029", "Accent proportion", "At most about 3 accent-filled elements per region (60/30/10 is a starting point, so this only warns)"),
    ("DC-030", "Arabic size ratio", "Arabic text is set 1.05-1.20x its Latin partner (default 1.10, tuned per font)"),
    ("DC-031", "Signature declared", "A DESIGN.md beside the page declares at least 3 signature decisions (references/19)"),
    ("DC-032", "Identical card run", "No run of 3+ sibling cards with the same icon + title + text shape"),
    ("DC-033", "Hero stats and eyebrows", "No stat strip in the hero; eyebrows above at most half the headings"),
    ("DC-034", "Default typeface only", "Not Inter or system-ui as the only typeface"),
    ("DC-035", "Uniform radius", "Not one border-radius value on every element"),
    ("DC-036", "Repeated demo figures", "The same demo figure is not reused across pages"),
    ("DC-037", "Repeated template copy", "The same sentence is not reused across many demos (each product has its own words)"),
    ("DC-038", "Model default taste", "Not the look a model picks whatever the brief: cream + display serif + red-orange accent, Inter + slate + one big radius, or dark + neon (references/04 #13)"),
]
RULE_ID = {check: rid for rid, check, _ in RULES}
IGNORE_RE = re.compile(r"dc-ignore\s+(DC-\d{3})(?:\s*:\s*([^\n*>-][^\n]*?))?\s*(?:-->|\*/|$)", re.I | re.M)

# ---------------------------------------------------------------------------------------------
# Colour contrast (WCAG 2 relative luminance)
# ---------------------------------------------------------------------------------------------
NAMED_COLORS = {"white": (255, 255, 255), "black": (0, 0, 0)}
HEX_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
RGB_FN_RE = re.compile(r"^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)$", re.I)
VAR_FN_RE = re.compile(r"^var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)$")
MODERN_FN_RE = re.compile(r"^(hsla?|oklch|oklab)\(\s*([^()]*)\)$", re.I)

# (foreground token, background token, minimum ratio, what the pair is used for). A pair is only
# checked when the file defines both tokens, so every file answers for the tokens it declares.
TEXT_CONTRAST_PAIRS = [
    ("--ink", "--bg", 4.5, "body text"),
    ("--ink", "--surface", 4.5, "body text on cards"),
    ("--ink", "--surface-2", 4.5, "body text on raised cards"),
    ("--muted", "--bg", 4.5, "secondary text"),
    ("--muted", "--surface", 4.5, "secondary text on cards"),
    ("--accent-text", "--bg", 4.5, "accent text"),
    ("--accent-text", "--surface", 4.5, "accent text on cards"),
    ("--accent-ink", "--accent", 4.5, "label on accent buttons"),
    ("--cta-ink", "--cta-bg", 4.5, "label on the primary CTA"),
    ("--code-ink", "--code-bg", 4.5, "code text"),
]
UI_CONTRAST_MIN = 3.0  # focus rings, UI borders and icons (WCAG 1.4.11)
# Quieter text tokens (tags, captions, placeholders) are text too, so they need 4.5:1 as well.
# They are only checked when the file paints text with them: `color: var(--faint)`.
TERTIARY_TEXT_RE = re.compile(
    r"--(?:faint|subtle|tertiary|hint|caption|placeholder|muted-2|text-(?:secondary|tertiary|muted|subtle))(?![\w-])")


def tertiary_text_pairs(css: str) -> list[tuple]:
    """Extra (fg, bg, minimum, role) pairs for quiet text tokens the file uses as a text colour."""
    used = set()
    for name in re.findall(r"(?<![\w-])color\s*:\s*var\(\s*(--[\w-]+)", css):
        if TERTIARY_TEXT_RE.fullmatch(name):
            used.add(name)
    return [(name, bg, 4.5, "quiet text") for name in sorted(used) for bg in ("--bg", "--surface")]


def parse_color(value: str, tokens: dict, depth: int = 0):
    """Return (r, g, b, alpha) for hex, rgb()/rgba(), white/black and var() chains, else None.

    color-mix(), oklch() and gradients are skipped rather than guessed.
    """
    value = (value or "").strip().rstrip(";").strip()
    if depth > 8 or not value:
        return None
    m = VAR_FN_RE.match(value)
    if m:
        name, fallback = m.group(1), m.group(2)
        if name in tokens:
            return parse_color(tokens[name], tokens, depth + 1)
        return parse_color(fallback, tokens, depth + 1) if fallback else None
    if value.lower() in NAMED_COLORS:
        return (*NAMED_COLORS[value.lower()], 1.0)
    if HEX_COLOR_RE.match(value):
        h = value[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return (r, g, b, int(h[6:8], 16) / 255 if len(h) == 8 else 1.0)
    m = RGB_FN_RE.match(value)
    if m:
        r, g, b = (float(m.group(i)) for i in (1, 2, 3))
        a = m.group(4)
        alpha = 1.0 if a is None else (float(a[:-1]) / 100 if a.endswith("%") else float(a))
        return (r, g, b, alpha)
    m = MODERN_FN_RE.match(value)
    if m:
        return _modern_color(m.group(1).lower(), m.group(2))
    return None


def _alpha(text):
    if text is None:
        return 1.0
    return float(text[:-1]) / 100 if text.endswith("%") else float(text)


def _modern_color(fn: str, args: str):
    """hsl(), oklch() and oklab() in the space- or comma-separated syntax; None if it uses var() or none."""
    parts = re.split(r"\s*/\s*", args.strip(), maxsplit=1)
    nums = [x for x in re.split(r"[\s,]+", parts[0].strip()) if x]
    alpha_text = parts[1].strip() if len(parts) > 1 else (nums.pop() if fn in ("hsl", "hsla") and len(nums) == 4 else None)
    if len(nums) != 3 or any(not re.fullmatch(r"-?[\d.]+(?:%|deg)?", x) for x in nums):
        return None
    try:
        alpha = _alpha(alpha_text)
        a, b, c = (float(x.rstrip("%deg")) for x in nums)
    except ValueError:
        return None
    if fn in ("hsl", "hsla"):
        h, s_, l_ = a % 360, b / 100, c / 100
        k = lambda n: (n + h / 30) % 12  # noqa: E731
        f = lambda n: l_ - s_ * min(l_, 1 - l_) * max(-1, min(k(n) - 3, 9 - k(n), 1))  # noqa: E731
        return (f(0) * 255, f(8) * 255, f(4) * 255, alpha)
    big_l = a / 100 if nums[0].endswith("%") or a > 1 else a
    if fn == "oklch":
        chroma = b / 100 * 0.4 if nums[1].endswith("%") else b
        oa, ob = chroma * math.cos(math.radians(c)), chroma * math.sin(math.radians(c))
    else:
        oa = b / 100 * 0.4 if nums[1].endswith("%") else b
        ob = c / 100 * 0.4 if nums[2].endswith("%") else c
    l_ = (big_l + 0.3963377774 * oa + 0.2158037573 * ob) ** 3
    m_ = (big_l - 0.1055613458 * oa - 0.0638541728 * ob) ** 3
    s3 = (big_l - 0.0894841775 * oa - 1.2914855480 * ob) ** 3
    lin = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s3,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s3,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076127010 * s3)
    enc = [12.92 * x if x <= 0.0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - 0.055 for x in lin]
    return (*(max(0.0, min(255.0, v * 255)) for v in enc), alpha)


def _flatten(fg, bg):
    """Composite a translucent colour over an opaque one."""
    a = fg[3]
    return (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1.0)


def relative_luminance(rgb) -> float:
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg, bg) -> float:
    hi, lo = sorted((relative_luminance(fg), relative_luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# APCA (WCAG 3 draft) lightness contrast, APCA-W3 0.0.98G-4g constants. Reported for information:
# WCAG 2 ratios above stay the pass/fail rule. |Lc| 75+ suits body text, 60+ other reading text.
APCA_BODY_LC = 75
APCA_MIN_LC = 60


def _apca_y(rgb) -> float:
    y = sum(co * (c / 255) ** 2.4 for co, c in zip((0.2126729, 0.7151522, 0.0721750), rgb[:3]))
    return y if y > 0.022 else y + (0.022 - y) ** 1.414


def apca_lc(fg, bg) -> float:
    """Signed APCA Lc of text colour `fg` on background `bg` (positive: dark text on light)."""
    yt, yb = _apca_y(fg), _apca_y(bg)
    if abs(yb - yt) < 0.0005:
        return 0.0
    if yb > yt:
        sapc = (yb ** 0.56 - yt ** 0.57) * 1.14
        out = 0.0 if sapc < 0.1 else sapc - 0.027
    else:
        sapc = (yb ** 0.65 - yt ** 0.62) * 1.14
        out = 0.0 if sapc > -0.1 else sapc + 0.027
    return out * 100


def _token_block(css: str, selector_re: str) -> dict:
    tokens = {}
    for body in re.findall(selector_re + r"\s*\{([^{}]*)\}", css, re.S):
        for name, val in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);?", body):
            tokens[name] = val.strip()
    return tokens


def _pair_colors(tokens: dict, fg_name: str, bg_name: str):
    """Opaque (fg, bg) for a token pair, compositing translucent colours over the page, or None."""
    fg, bg = parse_color(tokens.get(fg_name), tokens), parse_color(tokens.get(bg_name), tokens)
    if fg is None or bg is None:
        return None
    page = parse_color(tokens.get("--bg"), tokens) or (255, 255, 255, 1.0)
    if page[3] < 1:
        page = _flatten(page, (255, 255, 255, 1.0))
    if bg[3] < 1:
        bg = _flatten(bg, page)
    if fg[3] < 1:
        fg = _flatten(fg, bg)
    return fg, bg


def _pair_ratio(tokens: dict, fg_name: str, bg_name: str):
    pair = _pair_colors(tokens, fg_name, bg_name)
    return None if pair is None else contrast_ratio(*pair)


def focus_ring_token(css: str):
    """The custom property a :focus-visible outline paints with, e.g. --accent or --focus-ring."""
    for body in re.findall(r":focus-visible[^{}]*\{([^{}]*)\}", css):
        m = re.search(r"outline(?:-color)?\s*:[^;]*var\(\s*(--[\w-]+)", body)
        if m:
            return m.group(1)
    return None


def _css_rules(css: str, media: str = ""):
    """Yield (media prelude, selector, body) for every plain rule, looking inside @media blocks."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    i, n = 0, len(css)
    while i < n:
        brace = css.find("{", i)
        if brace < 0:
            return
        prelude = css[i:brace].strip().split(";")[-1].strip()
        depth, j = 1, brace + 1
        while j < n and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        body = css[brace + 1:j - 1]
        if prelude.lower().startswith("@media"):
            yield from _css_rules(body, f"{media} {prelude}".strip())
        elif re.match(r"@(?:supports|layer|scope|container)\b", prelude, re.I):
            yield from _css_rules(body, media)
        elif not prelude.startswith("@"):
            yield media, prelude, body
        i = j


THEME_SELECTOR_RE = re.compile(
    r"^(?:html|:root)?(?:\[data-(?:theme|mode|color-scheme)=[\"']?([\w-]+)[\"']?\]|\.((?:theme-)?(?:dark|light)))$", re.I)


def _light_dark(value: str, dark: bool) -> str:
    """Pick one side of light-dark(a, b) for a theme; other values pass through."""
    m = re.fullmatch(r"light-dark\((.*)\)", value.strip(), re.S)
    if not m:
        return value
    depth, args, start = 0, [], 0
    for k, ch in enumerate(m.group(1)):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if ch == "," and depth == 0:
            args.append(m.group(1)[start:k])
            start = k + 1
    args.append(m.group(1)[start:])
    return args[1 if dark and len(args) > 1 else 0].strip()


def theme_tokens(css: str) -> list[tuple[str, dict]]:
    """(label, tokens) per colour theme: :root/html, then [data-theme=x], .dark classes and
    @media (prefers-color-scheme: dark) overrides, each laid over the base. light-dark() resolves per theme."""
    base, overrides = {}, {}
    for media, selector, body in _css_rules(css):
        decls = {k: v.strip() for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);?", body)}
        if not decls:
            continue
        scheme = re.search(r"prefers-color-scheme\s*:\s*(dark|light)", media, re.I)
        if media and not scheme:
            continue  # width or hover queries rarely carry colours
        for item in (x.strip() for x in selector.split(",")):
            if item in (":root", "html"):
                if scheme and scheme.group(1).lower() == "dark":
                    overrides.setdefault("dark, system", {}).update(decls)
                else:
                    base.update(decls)
                continue
            m = THEME_SELECTOR_RE.match(item)
            if m:
                overrides.setdefault((m.group(1) or m.group(2)).lower(), {}).update(decls)
    if not base:
        return []
    themes = []
    # A page that only ships dark says so with `color-scheme: dark` (not "light dark").
    base_dark = bool(re.search(r"(?<![\w-])color-scheme\s*:\s*dark\s*[;}]", css))
    for label, tokens in [("", base)] + [(f" [{k}]", {**base, **v}) for k, v in sorted(overrides.items())]:
        dark = "dark" in label or (not label and base_dark)
        themes.append((label, {k: _light_dark(v, dark) for k, v in tokens.items()}))
    if not overrides and any("light-dark(" in v for v in base.values()):
        themes.append((" [dark, light-dark]", {k: _light_dark(v, True) for k, v in base.items()}))
    return themes



# Text that is read on the page background directly, so a colour-only rule can be measured against it.
TEXT_ELEMENT_SELECTOR_RE = re.compile(r"^(?:html|body|main|p|h[1-6]|li|dd|dt|small|label|figcaption|blockquote|footer|td|th)$", re.I)
BG_DECL_RE = re.compile(r"(?:^|;)\s*background(?:-color)?\s*:\s*([^;]+)", re.I)
FG_DECL_RE = re.compile(r"(?:^|;)\s*color\s*:\s*([^;]+)", re.I)
INLINE_STYLE_RE = re.compile(r"\bstyle\s*=\s*\"([^\"]*)\"|\bstyle\s*=\s*'([^']*)'", re.I)


def _decl_color(regex, body: str, tokens: dict):
    m = regex.search(body)
    if not m:
        return None
    value = m.group(1).strip()
    value = re.sub(r"\s*!important$", "", value)
    if regex is BG_DECL_RE:  # a shorthand may carry an image or position after the colour
        first = re.split(r"\s+(?![^()]*\))", value)[0]
        value = first if parse_color(first, tokens) else value
    c = parse_color(value, tokens)
    return c if c and c[3] >= 0.99 else None


def _large_text(body: str) -> bool:
    size = re.search(r"font-size\s*:\s*(\d+(?:\.\d+)?)(px|rem)", body, re.I)
    if not size:
        return False
    px = float(size.group(1)) * (16 if size.group(2).lower() == "rem" else 1)
    bold = re.search(r"font-weight\s*:\s*(?:bold|[7-9]00)", body, re.I)
    return px >= 24 or (px >= 18.66 and bool(bold))


def check_literal_contrast(css: str, markup: str) -> list[str]:
    """Contrast of colours written in rules and inline styles, not only token pairs (DC-011).

    Measured: a rule (or style attribute) that sets both color and background, and a
    colour-only rule on a plain text element, read against the page background.
    """
    themes = theme_tokens(css)
    tokens = themes[0][1] if themes else {}
    page_bg = (255, 255, 255, 1.0)
    for media, selector, body in _css_rules(css):
        if media:
            continue
        if any(part.strip().lower() in ("html", "body") for part in selector.split(",")):
            c = _decl_color(BG_DECL_RE, body, tokens)
            if c:
                page_bg = c
    fails = []

    def measure(label, fg, bg, body):
        ratio = contrast_ratio(fg, bg)
        minimum = 3.0 if _large_text(body) else 4.5
        if ratio < minimum:
            fails.append(f"{label[:40]} = {ratio:.2f}:1 (needs {minimum:g}:1)")

    for media, selector, body in _css_rules(css):
        if "prefers-color-scheme" in media or "forced-colors" in media or "print" in media:
            continue
        if re.search(r":(?:disabled|placeholder)|::placeholder|\[disabled\]|\[aria-disabled", selector, re.I):
            continue  # WCAG exempts disabled controls; placeholders are judged elsewhere
        fg = _decl_color(FG_DECL_RE, body, tokens)
        if not fg:
            continue
        bg = _decl_color(BG_DECL_RE, body, tokens)
        # Pairs made only of tokens are already measured per theme by check_contrast.
        raw = (FG_DECL_RE.search(body).group(1) + " " + (BG_DECL_RE.search(body).group(1) if BG_DECL_RE.search(body) else ""))
        if "var(" in raw and not re.search(r"#[0-9a-f]{3,8}\b|rgba?\(|\b(?:white|black)\b", raw, re.I):
            continue
        if bg:
            measure(selector.strip(), fg, bg, body)
        elif all(TEXT_ELEMENT_SELECTOR_RE.match(part.strip()) for part in selector.split(",")):
            measure(f"{selector.strip()} on the page background", fg, page_bg, body)
    for m in INLINE_STYLE_RE.finditer(markup or ""):
        body = m.group(1) or m.group(2) or ""
        fg, bg = _decl_color(FG_DECL_RE, body, tokens), _decl_color(BG_DECL_RE, body, tokens)
        if fg and bg:
            measure(f'style="{body.strip()}"', fg, bg, body)
    return fails


# What the page paints (DC-011): text colours resolved per element against the nearest background.
STATE_PSEUDO_RE = re.compile(
    r":(?:hover|focus|focus-visible|focus-within|active|visited|disabled|checked|target|placeholder-shown|"
    r"invalid|valid|indeterminate|empty|has|is|where|host|defined|popover-open|open|modal|fullscreen)\b"
    r"|::(?:placeholder|selection|marker|backdrop|first-line|first-letter|file-selector-button|-webkit-[\w-]+|-moz-[\w-]+)", re.I)
STRUCTURAL_PSEUDO_RE = re.compile(r":(?:nth-[\w-]+|first-child|last-child|first-of-type|last-of-type|only-child|"
                                  r"only-of-type|root|lang|dir)(?:\([^()]*\))?", re.I)
NOT_PSEUDO_RE = re.compile(r":not\(([^()]*)\)", re.I)
SCRIPTED_TEXT_TAGS = {"p", "a", "li", "span", "h1", "h2", "h3", "h4", "h5", "h6", "small", "strong", "em", "b",
                      "td", "th", "label", "dd", "dt", "figcaption", "time", "blockquote", "cite", "q"}
COMPOUND_RE = re.compile(r"^([a-zA-Z][\w-]*|\*)?((?:[.#][\w-]+)*)$")
FONT_SHORTHAND_SIZE_RE = re.compile(
    r"(?:^|\s)(\d+(?:\.\d+)?)(px|rem|em)(?:\s*/\s*[^\s,]+)?\s+[\"'\w-]", re.I)


def _compound(part: str):
    """(tag, classes, ids, negated compounds) for `li`, `.rel`, `a.card#x`, `.btn:not(.btn-primary)`; None if it holds more."""
    nots = []
    for arg in NOT_PSEUDO_RE.findall(part):
        inner = _compound(arg) if not NOT_PSEUDO_RE.search(arg) else None
        if inner is None or "," in arg:
            return None
        nots.append(inner)
    part = STRUCTURAL_PSEUDO_RE.sub("", NOT_PSEUDO_RE.sub("", part.strip()))
    m = COMPOUND_RE.match(part)
    if not m or not part:
        return None
    tag = (m.group(1) or "").lower()
    rest = m.group(2) or ""
    return (tag if tag != "*" else "", frozenset(re.findall(r"\.([\w-]+)", rest)),
            frozenset(re.findall(r"#([\w-]+)", rest)), tuple(nots))


def _selector_chain(part: str):
    """([(combinator, compound), ...] right-most last, pseudo-element or "") for descendant and child
    selectors made of simple compounds; None for attribute, state and sibling selectors."""
    part = part.strip()
    if not part or "[" in part or STATE_PSEUDO_RE.search(part) or re.search(r"[+~]", part):
        return None
    pseudo = ""
    m = re.search(r"::?(before|after)\s*$", part, re.I)
    if m:
        pseudo, part = m.group(1).lower(), part[:m.start()]
    chain, combinator = [], " "
    for piece in re.findall(r">|[^\s>]+(?:\([^()]*\)[^\s>]*)*", part.strip()):
        if piece == ">":
            combinator = ">"
            continue
        c = _compound(piece)
        if c is None:
            return None
        chain.append((combinator, c))
        combinator = " "
    return (chain, pseudo) if chain else None


def _node_matches(node, compound) -> bool:
    tag, classes, ids, nots = compound
    if tag and node.tag != tag:
        return False
    if classes and not classes <= set(node.cls.split()):
        return False
    if ids and node.attrs.get("id", "") not in ids:
        return False
    return not any(_node_matches(node, n) for n in nots)


def _chain_matches(node, ancestors, chain) -> bool:
    if not _node_matches(node, chain[-1][1]):
        return False
    if len(chain) == 1:
        return True
    if chain[-1][0] == ">":
        return bool(ancestors) and _chain_matches(ancestors[-1], ancestors[:-1], chain[:-1])
    return any(_chain_matches(ancestors[i], ancestors[:i], chain[:-1]) for i in range(len(ancestors) - 1, -1, -1))


def _specificity(chain) -> tuple:
    def one(c):
        tag, classes, ids, nots = c
        inner = [one(n) for n in nots]
        return (len(ids) + sum(i[0] for i in inner), len(classes) + sum(i[1] for i in inner),
                (1 if tag else 0) + sum(i[2] for i in inner))
    parts = [one(c) for _comb, c in chain]
    return tuple(sum(p[k] for p in parts) for k in range(3))


def _font_px(body: str, tokens: dict):
    m = re.search(r"(?:^|;)\s*font-size\s*:\s*([^;]+)", body, re.I)
    if m:
        value = m.group(1).strip()
        clamp = re.match(r"clamp\(\s*([^,]+),", value)
        return _css_px(clamp.group(1) if clamp else value, tokens)
    m = re.search(r"(?:^|;)\s*font\s*:\s*([^;]+)", body, re.I)
    if m:
        value = re.sub(r"var\(\s*(--[\w-]+)[^)]*\)", lambda v: str(tokens.get(v.group(1), v.group(0))), m.group(1))
        size = FONT_SHORTHAND_SIZE_RE.search(" " + value)
        if size:
            return float(size.group(1)) * (1 if size.group(2).lower() == "px" else 16)
    return None


def check_painted_contrast(css: str, markup: str) -> list[tuple[str, str]]:
    """(level, message) for text whose resolved colour misses WCAG AA on the nearest resolvable background.

    Each text element takes the winning `color` of the rules that match it (or of its nearest ancestor),
    var() resolved through :root and every theme block, and is measured against the closest ancestor
    background (translucent layers flattened). Text on an image, gradient or unknown background is skipped.
    Under 4.5:1 (3:1 for large or bold text) is a FAIL when the size is known; with no size, 3-4.5:1 is a WARN.
    """
    themes = theme_tokens(css)
    if not themes or not markup:
        return []
    color_rules, bg_rules, size_rules, labels = [], [], [], {}
    order = 0
    for media, selector, body in _css_rules(css):
        if media and not re.search(r"prefers-color-scheme", media, re.I):
            continue  # width, print and forced-colors queries are left out
        scheme = re.search(r"prefers-color-scheme\s*:\s*(dark|light)", media or "", re.I)
        for part in selector.split(","):
            parsed = _selector_chain(part)
            if not parsed:
                continue
            chain, pseudo = parsed
            order += 1
            key = (_specificity(chain), order)
            when = scheme.group(1).lower() if scheme else None
            # Every rule is (cascade key, chain, pseudo-element, value, colour scheme, body).
            fg = FG_DECL_RE.search(body)
            if fg:
                color_rules.append((key, chain, pseudo, fg.group(1).strip(), when, body))
                labels[id(color_rules[-1])] = " ".join(part.split())
            bg = BG_DECL_RE.search(body)
            if bg:
                bg_rules.append((key, chain, pseudo, bg.group(1).strip(), when, body))
            if re.search(r"(?:^|;)\s*font(?:-size)?\s*:", body, re.I):
                size_rules.append((key, chain, pseudo, "", when, body))

    page_bg_raw = None
    for _key, chain, _pseudo, raw, scheme, _body in sorted(bg_rules, key=lambda r: r[0]):
        if len(chain) == 1 and chain[0][1][0] in ("html", "body") and not chain[0][1][1] and scheme is None:
            page_bg_raw = raw

    matched = set()
    indexes = {}

    def index(rules):
        """Rules keyed by what their right-most compound needs (an id, a class, a tag or nothing)."""
        by = {}
        for rule in rules:
            tag, classes, ids, _nots = rule[1][-1][1]
            k = ("#" + min(ids)) if ids else ("." + min(classes)) if classes else (tag or "*")
            by.setdefault(k, []).append(rule)
        return by

    def winner(rules, node, ancestors, pseudo, dark):
        by = indexes.get(id(rules))
        if by is None:
            by = indexes[id(rules)] = index(rules)
        keys = ["*", node.tag, *("." + c for c in node.cls.split())]
        if node.attrs.get("id"):
            keys.append("#" + node.attrs["id"])
        best = None
        for rule in (r for k in keys for r in by.get(k, ())):
            key, chain, rp, _value, scheme, _body = rule
            if rp != pseudo or (scheme == "dark" and not dark) or (scheme == "light" and dark):
                continue
            if _chain_matches(node, ancestors, chain):
                matched.add(id(rule))
                if best is None or key > best[0]:
                    best = rule
        return best

    def style_decl(node, prop_re):
        m = re.search(prop_re, node.attrs.get("style", ""), re.I)
        return m.group(1).strip() if m else None

    # Custom properties declared on elements (class rules, style="--x: ...") inherit down the tree.
    var_rules = []
    for media, selector, body in _css_rules(css):
        decls = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+?)\s*(?:;|$)", body))
        if media or not decls:
            continue
        for part in selector.split(","):
            if part.strip() in (":root", "html") or THEME_SELECTOR_RE.match(part.strip()):
                continue  # theme blocks are already in theme_tokens
            parsed = _selector_chain(part)
            if parsed and not parsed[1]:
                order += 1
                var_rules.append(((_specificity(parsed[0]), order), parsed[0], "", "", None, decls))

    found, scope = {}, {}
    stack = [(child, []) for child in reversed(_tree(markup).children)]
    texts = []
    while stack:
        node, ancestors = stack.pop()
        if node.tag in ("svg", "head", "title", "meta", "link", "noscript") or node.attrs.get("aria-hidden") == "true":
            continue  # aria-hidden specimens and ornaments are decoration (WCAG 1.4.3 "incidental")
        own = dict(scope.get(id(ancestors[-1]), {})) if ancestors else {}
        for rule in sorted((r for r in var_rules if _chain_matches(node, ancestors, r[1])), key=lambda r: r[0]):
            own.update(rule[5])
        own.update(re.findall(r"(--[\w-]+)\s*:\s*([^;]+?)\s*(?:;|$)", node.attrs.get("style", "")))
        scope[id(node)] = own
        texts.append((node, ancestors))
        for child in reversed(node.children):
            stack.append((child, ancestors + [node]))

    for label, theme in themes:
        dark = "dark" in label
        for node, ancestors in texts:
            tokens = {**theme, **scope[id(node)]}
            pseudos = []
            if any(re.search(r"\w", t) for t in node.text):
                pseudos.append("")
            for pseudo in ("before", "after"):
                rule = winner(color_rules, node, ancestors, pseudo, dark)
                if rule and re.search(r"content\s*:\s*(?:\"[^\"]*\w[^\"]*\"|'[^']*\w[^']*'|counter)", rule[5], re.I):
                    pseudos.append(pseudo)
            for pseudo in pseudos:
                chain_nodes = [node] + ancestors[::-1]
                rule, fg_raw, sel = None, None, ""
                if pseudo:
                    rule = winner(color_rules, node, ancestors, pseudo, dark)
                else:
                    for n_i, n in enumerate(chain_nodes):  # colour inherits: the nearest element that sets one
                        inline = style_decl(n, r"(?:^|;)\s*color\s*:\s*([^;]+)")
                        if inline:
                            fg_raw, sel = inline, f'{n.tag} style="color:{inline}"'
                            break
                        rule = winner(color_rules, n, chain_nodes[n_i + 1:][::-1], "", dark)
                        if rule:
                            break
                if rule is not None:
                    fg_raw, sel = rule[3], labels.get(id(rule), node.tag)
                if fg_raw is None or re.match(r"(?:inherit|currentcolor|transparent)\b", fg_raw, re.I):
                    continue
                fg = parse_color(re.sub(r"\s*!important$", "", fg_raw), tokens)
                if not fg:
                    continue
                layers, bg, bg_raw = [], None, None
                steps = ([(node, pseudo)] if pseudo else []) + [(n, "") for n in chain_nodes]
                for n, n_pseudo in steps:
                    inline = None if n_pseudo else style_decl(n, r"(?:^|;)\s*background(?:-color)?\s*:\s*([^;]+)")
                    k = chain_nodes.index(n)
                    up = chain_nodes[k + 1:][::-1]  # the ancestors of the element (or of the pseudo's element)
                    b = winner(bg_rules, n, up, n_pseudo, dark) if not inline else None
                    raw = inline if inline else (b[3] if b else None)
                    if raw is None or re.match(r"(?:none|transparent|inherit|initial|unset)\b", raw, re.I):
                        continue
                    n_tokens = {**theme, **scope[id(n)]}
                    first = re.split(r"\s+(?![^()]*\))", re.sub(r"\s*!important$", "", raw))[0]
                    c = parse_color(first, n_tokens) or parse_color(raw, n_tokens)
                    if c is None or re.search(r"url\(|gradient\(", raw, re.I):
                        layers = None
                        break
                    if c[3] >= 0.99:
                        bg, bg_raw = c, raw
                        break
                    layers.append(c)
                if layers is None:
                    continue  # text on an image, a gradient or a colour that can't be read
                if bg is None and page_bg_raw:
                    bg, bg_raw = parse_color(page_bg_raw, theme), page_bg_raw
                if bg is None or bg[3] < 0.99:
                    continue
                for layer in reversed(layers):
                    bg = _flatten(layer, bg)
                if fg[3] < 0.99:
                    fg = _flatten(fg, bg)
                ratio = contrast_ratio(fg, bg)
                if ratio >= 4.5:
                    continue
                px, body = None, ""
                for n_i in range(len(chain_nodes)):  # font-size inherits
                    n, up = chain_nodes[n_i], chain_nodes[n_i + 1:][::-1]
                    inline = None if (pseudo and n_i == 0) else style_decl(n, r"(?:^|;)\s*(font(?:-size)?\s*:\s*[^;]+)")
                    size_rule = winner(size_rules, n, up, pseudo if n_i == 0 else "", dark)
                    for candidate in ([inline] if inline else []) + ([size_rule[5]] if size_rule else []):
                        px = _font_px(candidate, tokens)
                        if px is not None:
                            body = candidate
                            break
                    if px is not None:
                        break
                bold = re.search(r"font(?:-weight)?\s*:[^;]*\b(?:bold|[6-9]00)\b", body, re.I) or node.tag in ("b", "strong", "th") \
                    or re.fullmatch(r"h[1-4]", node.tag)
                if px is None and re.fullmatch(r"h[12]", node.tag):
                    px = 24.0
                large = px is not None and (px >= 24 or (px >= 18.66 and bool(bold)))
                minimum = 3.0 if large else 4.5
                if ratio >= minimum:
                    continue
                level = "FAIL" if (px is not None or ratio < 3.0) else "WARN"
                what = f"{sel.strip() or node.tag} {fg_raw} on {bg_raw}{label}"
                note = f"needs {minimum:g}:1" if px is not None else "needs 4.5:1, or 3:1 if it is large text"
                key = (sel, fg_raw, bg_raw, label)
                if key not in found:
                    found[key] = (level, f"{what[:70]} = {ratio:.2f}:1 ({note})")

    # Lists a script builds (innerHTML) are not in the static markup: read their text rules by selector,
    # against the nearest background the selector's own compounds declare, else the page background.
    for rule in color_rules:
        _key, chain, pseudo, fg_raw, scheme, body = rule
        if id(rule) in matched or scheme:
            continue
        classes = set().union(*(c[1] for _comb, c in chain))
        if not classes or not all(re.search(rf"[\"' ]{re.escape(c)}[\"' ]", markup) for c in classes):
            continue
        if pseudo:
            if not re.search(r"content\s*:\s*(?:\"[^\"]*\w[^\"]*\"|'[^']*\w[^']*'|counter)", body, re.I):
                continue
        elif chain[-1][1][0] not in SCRIPTED_TEXT_TAGS:
            continue
        for label, tokens in themes:
            fg = parse_color(re.sub(r"\s*!important$", "", fg_raw), tokens)
            if not fg or fg[3] < 0.99:
                continue
            bg_raw = None
            for i in range(len(chain), 0, -1):
                for b in bg_rules:
                    if len(b[1]) == 1 and b[1][0][1] == chain[i - 1][1] and b[2] == (pseudo if i == len(chain) else "") and not b[4]:
                        bg_raw = b[3]
                if bg_raw:
                    break
            bg_raw = bg_raw or page_bg_raw
            bg = parse_color(re.split(r"\s+(?![^()]*\))", bg_raw)[0], tokens) if bg_raw else None
            if not bg or bg[3] < 0.99 or re.search(r"url\(|gradient\(", bg_raw or "", re.I):
                continue
            ratio = contrast_ratio(fg, bg)
            px = _font_px(body, tokens)
            bold = re.search(r"font(?:-weight)?\s*:[^;]*\b(?:bold|[6-9]00)\b", body, re.I)
            large = px is not None and (px >= 24 or (px >= 18.66 and bool(bold)))
            minimum = 3.0 if large else 4.5
            if ratio >= minimum:
                continue
            sel = labels.get(id(rule), "")
            note = f"needs {minimum:g}:1" if px is not None else "needs 4.5:1, or 3:1 if it is large text"
            level = "FAIL" if (px is not None or ratio < 3.0) else "WARN"
            found.setdefault((sel, fg_raw, bg_raw, label),
                             (level, f"{sel.strip()} {fg_raw} on {bg_raw}{label}"[:70] + f" = {ratio:.2f}:1 ({note})"))
    return list(found.values())


def check_contrast(css: str) -> list[dict]:
    """Contrast of the token pairs, once per theme (see theme_tokens)."""
    themes = theme_tokens(css)
    if not themes:
        return []

    ring = focus_ring_token(css)
    pairs = TEXT_CONTRAST_PAIRS + tertiary_text_pairs(css)
    fails, warns, checked = [], [], 0
    lowest_lc = None  # (|Lc|, label) of the weakest reading-text pair, for the APCA note
    for theme, tokens in themes:
        for fg_name, bg_name, minimum, role in pairs:
            ratio = _pair_ratio(tokens, fg_name, bg_name) if fg_name in tokens and bg_name in tokens else None
            if ratio is None:
                continue
            checked += 1
            if fg_name in ("--ink", "--muted"):
                lc = abs(apca_lc(*_pair_colors(tokens, fg_name, bg_name)))
                if lowest_lc is None or lc < lowest_lc[0]:
                    lowest_lc = (lc, f"{fg_name} on {bg_name}{theme}")
            if ratio < minimum:
                fails.append(f"{fg_name} on {bg_name}{theme} = {ratio:.2f}:1 ({role}, needs {minimum}:1)")
        # Focus ring / accent UI against the page background needs 3:1.
        ui_name = ring if ring in tokens else "--accent"
        if ui_name in tokens and "--bg" in tokens:
            ratio = _pair_ratio(tokens, ui_name, "--bg")
            if ratio is not None:
                checked += 1
                if ratio < UI_CONTRAST_MIN:
                    role = "focus ring" if ui_name == ring else "accent UI / focus ring"
                    msg = f"{ui_name} on --bg{theme} = {ratio:.2f}:1 ({role}, needs {UI_CONTRAST_MIN}:1)"
                    # A light accent can still be a fine button fill; only a focus ring must pass.
                    (fails if ui_name == ring else warns).append(msg)

    if not checked:
        return [{"level": "WARN", "check": "Colour contrast", "detail": "No measurable :root colour token pairs (--ink/--bg, --accent-ink/--accent, ...)"}]
    if fails:
        return [{"level": "FAIL", "check": "Colour contrast", "detail": "; ".join(fails[:4]) + (f" (+{len(fails) - 4} more)" if len(fails) > 4 else "")}]
    if warns:
        return [{"level": "WARN", "check": "Colour contrast", "detail": "; ".join(warns[:4])}]
    detail = f"{checked} token pairs meet WCAG AA (4.5:1 text, 3:1 UI)"
    if lowest_lc:
        lc, label = lowest_lc
        note = "" if lc >= APCA_BODY_LC else (" (fine for short text, under 75 for body)" if lc >= APCA_MIN_LC
                                              else " (below 60: keep it to large or non-essential text)")
        detail += f"; lowest APCA Lc {lc:.0f} for {label}{note}"
    return [{"level": "PASS", "check": "Colour contrast", "detail": detail}]


# ---------------------------------------------------------------------------------------------
# Tap targets
# ---------------------------------------------------------------------------------------------
TAP_TARGET_MIN = 44   # design-craft rule (iOS/Web 44pt)
TAP_TARGET_FLOOR = 24  # WCAG 2.2 AA 2.5.8 absolute minimum
INTERACTIVE_TAG_RE = re.compile(r"^(button|a|input|select|summary|textarea)(?![\w-])", re.I)
INTERACTIVE_WORDS = {"btn", "button", "tab", "chip", "toggle", "cta", "pill"}
# Physical and logical sizes; values may be px, rem/em or var() tokens that resolve to them.
SIZE_DECL_RE = re.compile(
    r"(?<![\w-])(min-height|height|min-block-size|block-size|min-width|width|min-inline-size|inline-size)"
    r"\s*:\s*([^;{}]+?)\s*(?:!important\s*)?(?=;|$)", re.I)
# Screen-reader-only helpers are 1px on purpose and never a hit area.
VISUALLY_HIDDEN_SELECTOR_RE = re.compile(
    r"(?:^|[.\s])(?:sr-only|visually-hidden|visuallyhidden|screen-reader[\w-]*|assistive[\w-]*|a11y-hidden|offscreen|hidden-visually)\b", re.I)
VISUALLY_HIDDEN_BODY_RE = re.compile(r"(?<![\w-])clip\s*:\s*rect\(|clip-path\s*:\s*inset\(\s*50%", re.I)
# An absolutely placed control that is invisible (opacity 0) takes its hit area from the label around it.
INVISIBLE_CONTROL_RE = re.compile(r"(?:^|;)\s*opacity\s*:\s*0(?:\.0+)?\s*(?:;|$)", re.I)
MARKUP_TAG_RE = re.compile(r"<([a-zA-Z][\w-]*)\b([^<>]*)>")


def _markup_classes(markup: str) -> tuple[set, set]:
    """(classes used on interactive elements, every class used) in the page markup and templates."""
    interactive, seen = set(), set()
    for tag, attrs in MARKUP_TAG_RE.findall(markup):
        m = re.search(r"class\s*=\s*[\"']([^\"']+)[\"']", attrs)
        if not m:
            continue
        classes = set(m.group(1).split())
        seen |= classes
        if tag.lower() in ("button", "a", "input", "select", "summary", "textarea") or re.search(r"role\s*=\s*[\"']?(button|tab|link)", attrs):
            interactive |= classes
    return interactive, seen


def _is_interactive(selector: str, interactive_cls: set, seen_cls: set) -> bool:
    last = re.split(r"[\s>+~]+", selector.strip())[-1]
    if "::" in last:  # pseudo-elements are decoration, not hit areas
        return False
    if re.search(r"type=[\"']?(checkbox|radio|range|hidden|color)", last, re.I):
        return False  # native controls take their hit area from the wrapping <label> or row
    bare = re.sub(r":[\w-]+(\([^)]*\))?", "", last)
    if INTERACTIVE_TAG_RE.match(bare) or re.search(r"role=[\"']?(button|tab|link)", bare):
        return True
    for cls in re.findall(r"\.([\w-]+)", bare):
        if cls in interactive_cls:
            return True
        if cls not in seen_cls and INTERACTIVE_WORDS & set(re.split(r"[-_]", cls.lower())):
            return True  # class built at runtime: judge it by its name
    return False



BUTTONISH_SELECTOR_RE = re.compile(r"button|\bbtn|\[role=[\"']?button|\bchip\b|\btab\b", re.I)


def _used_as_control(selector: str, interactive_cls: set) -> bool:
    last = re.split(r"[\s>+~]+", selector.strip())[-1]
    bare = re.sub(r":[\w-]+(\([^)]*\))?", "", last)
    return bool(re.match(r"button\b", bare, re.I) or re.search(r"role=[\"']?button", bare)
                or any(c in interactive_cls for c in re.findall(r"\.([\w-]+)", bare)))


def _css_px(value: str, tokens: dict, depth: int = 0):
    """A length in px: px, rem/em (16px), 0, var() through the custom properties, min()/max()/clamp().

    None when it can't be told (calc, %, viewport units, auto)."""
    v = re.sub(r"\s*!important$", "", (value or "").strip())
    if depth > 8 or not v:
        return None
    m = VAR_FN_RE.match(v)
    if m:
        if m.group(1) in tokens:
            return _css_px(tokens[m.group(1)], tokens, depth + 1)
        return _css_px(m.group(2), tokens, depth + 1) if m.group(2) else None
    m = re.fullmatch(r"([\d.]+)(px|rem|em)?", v, re.I)
    if m:
        if not m.group(2):
            return 0.0 if float(m.group(1)) == 0 else None
        return float(m.group(1)) * (1 if m.group(2).lower() == "px" else 16)
    m = re.fullmatch(r"(min|max|clamp)\((.*)\)", v, re.I | re.S)
    if m:
        args, depth_p, start = [], 0, 0
        for k, ch in enumerate(m.group(2)):
            depth_p += {"(": 1, ")": -1}.get(ch, 0)
            if ch == "," and depth_p == 0:
                args.append(m.group(2)[start:k])
                start = k + 1
        args.append(m.group(2)[start:])
        vals = [_css_px(a, tokens, depth + 1) for a in args]
        fn = m.group(1).lower()
        if fn == "clamp":  # the smallest it can render is its lower bound
            return vals[0] if len(vals) == 3 else None
        known = [x for x in vals if x is not None]
        if not known:
            return None
        return max(known) if fn == "max" else (min(known) if len(known) == len(vals) else None)
    return None


def _paddings(body: str, tokens: dict) -> dict:
    """Padding per side in px from padding, padding-block/-inline and the single sides (None if unknown)."""
    side = {"top": None, "bottom": None, "left": None, "right": None}
    for prop, value in re.findall(r"(?:^|;)\s*(padding(?:-[a-z-]+)?)\s*:\s*([^;]+)", body, re.I):
        parts = [_css_px(x, tokens) for x in re.split(r"\s+(?![^()]*\))", re.sub(r"\s*!important$", "", value.strip()))]
        prop = prop.lower()
        if prop == "padding":
            if not 1 <= len(parts) <= 4:
                continue
            t, r = parts[0], parts[1] if len(parts) > 1 else parts[0]
            b = parts[2] if len(parts) > 2 else t
            l = parts[3] if len(parts) > 3 else r
            side.update(top=t, right=r, bottom=b, left=l)
        elif prop in ("padding-block", "padding-inline"):
            a, b = parts[0], parts[1] if len(parts) > 1 else parts[0]
            if prop == "padding-block":
                side.update(top=a, bottom=b)
            else:
                side.update(left=a, right=b)
        else:
            name = {"padding-block-start": "top", "padding-block-end": "bottom", "padding-inline-start": "left",
                    "padding-inline-end": "right"}.get(prop, prop.replace("padding-", ""))
            if name in side and parts:
                side[name] = parts[0]
    return side


def _line_box(body: str, tokens: dict) -> float:
    size = re.search(r"(?:^|;)\s*font-size\s*:\s*([^;]+)", body, re.I)
    font = (_css_px(size.group(1), tokens) if size else None) or 16.0
    lh = re.search(r"(?:^|;)\s*line-height\s*:\s*([\d.]+)(px)?\s*(?:;|$)", body, re.I)
    return (float(lh.group(1)) if lh.group(2) else float(lh.group(1)) * font) if lh else font * 1.2


def _padded_height(selector_text: str, body: str, tokens: dict | None = None):
    """Height of a button-like control from its vertical padding and line box, when it declares no size.

    Only for button-like selectors with px padding; links inside text are exempt (WCAG 2.5.8 inline).
    """
    if not BUTTONISH_SELECTOR_RE.search(selector_text) or re.search(r"display\s*:\s*(?:none|contents)", body, re.I):
        return None
    pad = _paddings(body, tokens or {})
    if pad["top"] is None or pad["bottom"] is None:
        return None
    return pad["top"] + pad["bottom"] + _line_box(body, tokens or {})


def _all_custom_properties(css: str) -> dict:
    """Custom properties from every rule, :root and html last so they win (enough to size controls)."""
    found, root = {}, {}
    for _media, selector, body in _css_rules(css):
        decls = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+?)\s*(?:;|$)", body))
        if any(part.strip() in (":root", "html") for part in selector.split(",")):
            root.update(decls)
        else:
            for k, v in decls.items():
                found.setdefault(k, v)
    return {**found, **root}


def check_tap_targets(css: str, markup: str) -> list[dict]:
    """Declared heights (and icon-button widths) of buttons, links, tabs and fields vs 44px.

    Reads physical and logical sizes (inline-size, block-size and their min-), var() tokens and px/rem
    values; padding adds to a content-box size and gives the height of an unsized button-like control.
    Screen-reader-only helpers (.sr-only, clip patterns) are skipped."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    interactive_cls, seen_cls = _markup_classes(markup)
    tokens = _all_custom_properties(css)
    border_box = bool(re.search(r"box-sizing\s*:\s*border-box", css, re.I))
    rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
    # Heights declared by single-class rules, so a modifier (.btn-icon { padding: 0 }) on an element whose
    # base class (.btn { min-block-size: 44px }) sets the height is not estimated from its padding alone.
    class_height = {}
    for selector_text, body in rules:
        for prop, value in SIZE_DECL_RE.findall(body):
            if "height" in prop.lower() or "block" in prop.lower():
                px = _css_px(value, tokens)
                for part in selector_text.split(","):
                    m = re.fullmatch(r"\s*(?:[a-z]+)?\.([\w-]+)\s*", part, re.I)
                    if m and px:
                        class_height[m.group(1)] = max(px, class_height.get(m.group(1), 0))
    element_classes = [set(m.group(1).split()) for m in re.finditer(r"class\s*=\s*[\"']([^\"']+)[\"']", markup or "")]

    def base_height(sel: str):
        """The smallest height that the other classes of every element using this selector declare."""
        last = re.split(r"[\s>+~]+", sel.strip())[-1]
        want = set(re.findall(r"\.([\w-]+)", re.sub(r":[\w-]+(\([^)]*\))?", "", last)))
        users = [c for c in element_classes if want and want <= c]
        if not users:
            return None
        found = [max([class_height[c] for c in classes - want if c in class_height] or [0]) for classes in users]
        return min(found) or None

    tree_nodes = []
    if markup:
        stack = [(child, []) for child in _tree(markup).children]
        while stack:
            node, ancestors = stack.pop()
            tree_nodes.append((node, ancestors))
            stack.extend((child, ancestors + [node]) for child in node.children)

    def native_choice(sel: str) -> bool:
        """Every element the selector matches is a checkbox or radio, whose hit area is its label (2.5.8)."""
        parsed = _selector_chain(sel)
        if not parsed or not tree_nodes:
            return False
        hits = [n for n, anc in tree_nodes if _chain_matches(n, anc, parsed[0])]
        return bool(hits) and all(n.tag == "input" and n.attrs.get("type", "").lower() in ("checkbox", "radio")
                                  for n in hits)

    small = {}
    for selector_text, body in rules:
        if selector_text.strip().startswith("@"):
            continue
        if VISUALLY_HIDDEN_SELECTOR_RE.search(selector_text) or VISUALLY_HIDDEN_BODY_RE.search(body):
            continue
        if INVISIBLE_CONTROL_RE.search(body) and re.search(r"position\s*:\s*(?:absolute|fixed)", body, re.I):
            continue
        sizes = {}
        for prop, value in SIZE_DECL_RE.findall(body):
            px = _css_px(value, tokens)
            if px:  # 0 is a flex reset (min-width: 0), not a size
                sizes[prop.lower()] = px
        pad = _paddings(body, tokens)
        content_box = not border_box or re.search(r"box-sizing\s*:\s*content-box", body, re.I)

        def axis(names, a, b):
            vals = [sizes[n] for n in names if n in sizes]
            if not vals:
                return None
            extra = (pad[a] or 0) + (pad[b] or 0) if content_box else 0
            return max(vals) + extra

        height = axis(("min-height", "height", "min-block-size", "block-size"), "top", "bottom")
        estimated = False
        padded = _padded_height(selector_text, body, tokens)
        if height is None:
            height = padded
            if height is None:
                continue
            estimated = True
        elif padded is not None and not any(n in sizes for n in ("height", "block-size")):
            height = max(height, padded)  # a min-height grows with its padding and line box
        width = axis(("min-width", "width", "min-inline-size", "inline-size"), "left", "right")
        smallest = min(height, width) if width is not None else height
        if smallest >= TAP_TARGET_MIN:
            continue
        for sel in selector_text.split(","):
            size = smallest
            if estimated:
                # An estimate from padding counts only for controls the markup really uses as such,
                # and gives way to a height that another class on the same elements declares.
                if not _used_as_control(sel, interactive_cls):
                    continue
                base = base_height(sel)
                if base:
                    size = min(max(height, base), width) if width is not None else max(height, base)
                    if size >= TAP_TARGET_MIN:
                        continue
            if _is_interactive(sel, interactive_cls, seen_cls) and not native_choice(sel):
                small[sel.strip()] = min(size, small.get(sel.strip(), size))

    if not small:
        return [{"level": "PASS", "check": "Tap targets", "detail": f"No interactive selector declares a size under {TAP_TARGET_MIN}px"}]
    listed = ", ".join(f"{sel} {px:g}px" for sel, px in sorted(small.items(), key=lambda kv: kv[1])[:5])
    more = f" (+{len(small) - 5} more)" if len(small) > 5 else ""
    if min(small.values()) < TAP_TARGET_FLOOR:
        return [{"level": "FAIL", "check": "Tap targets", "detail": f"Below the {TAP_TARGET_FLOOR}px WCAG floor: {listed}{more}"}]
    return [{"level": "WARN", "check": "Tap targets", "detail": f"Under {TAP_TARGET_MIN}px: {listed}{more}"}]



# ---------------------------------------------------------------------------------------------
# Arabic / RTL checks (references/07-arabic-rtl.md §10), for pages whose <html> is Arabic or RTL
# ---------------------------------------------------------------------------------------------
HTML_TAG_RE = re.compile(r"<html\b([^>]*)>", re.I)
CSS_RULE_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
PHYSICAL_PROP_RE = re.compile(
    r"(?:^|;)\s*(?:(?:margin|padding|border)-(?:left|right)(?:-[a-z]+)?|left|right|"
    r"border-(?:top|bottom)-(?:left|right)-radius)\s*:"
    r"|(?:^|;)\s*(?:text-align|float|clear)\s*:\s*(?:left|right)\b",
    re.I,
)
# The lookahead starts with \s so `:\s*` cannot give back a space and let `0` or `normal` through.
TRACKING_RE = re.compile(
    r"(?:^|;)\s*letter-spacing\s*:\s*(?!\s|[+-]?(?:0+(?:\.0*)?|\.0+)(?:em|px|rem|ch|ex|%)?\s*(?:!important\s*)?(?:;|$)"
    r"|normal\b)[^;]+", re.I)
UPPERCASE_RE = re.compile(r"(?:^|;)\s*text-transform\s*:\s*uppercase", re.I)
MIRROR_RE = re.compile(r"scaleX\(\s*-1\s*\)|scale\(\s*-1\s*,\s*1\s*\)", re.I)
# Selectors that already say which direction or script they are for are left alone.
SCOPED_SELECTOR_RE = re.compile(r"\[dir|:dir\(|:lang\((?!ar)|\[lang=\"?(?!ar)", re.I)
ICON_SELECTOR_RE = re.compile(r"icon|svg|chevron|arrow|caret|flip|mirror", re.I)


def _html_attrs(content: str) -> tuple[str, str]:
    m = HTML_TAG_RE.search(content)
    attrs = m.group(1) if m else ""
    lang = re.search(r"\blang=[\"']?([\w-]+)", attrs, re.I)
    direction = re.search(r"\bdir=[\"']?(\w+)", attrs, re.I)
    return (lang.group(1).lower() if lang else ""), (direction.group(1).lower() if direction else "")


def check_rtl(content: str, css: str) -> list[dict]:
    lang, direction = _html_attrs(content)
    if not (lang.startswith("ar") or direction == "rtl"):
        return []
    issues = []
    if lang and direction:
        issues.append({"level": "PASS", "check": "RTL root attributes", "detail": f'lang="{lang}" dir="{direction}"'})
    elif lang.startswith("ar"):
        issues.append({"level": "FAIL", "check": "RTL root attributes", "detail": 'lang="ar" without dir="rtl": layout stays left-to-right'})
    else:
        issues.append({"level": "WARN", "check": "RTL root attributes", "detail": 'dir="rtl" without lang: fonts, voice and :lang() rules miss Arabic'})

    physical, tracking, uppercase, mirrored = [], [], [], []
    for selector, body in CSS_RULE_RE.findall(css):
        sel = " ".join(selector.split())
        if sel.startswith("@") or ":root" in sel or SCOPED_SELECTOR_RE.search(sel):
            continue
        if PHYSICAL_PROP_RE.search(body):
            physical.append(sel)
        if TRACKING_RE.search(body):
            tracking.append(sel)
        if UPPERCASE_RE.search(body):
            uppercase.append(sel)
        if MIRROR_RE.search(body) and not ICON_SELECTOR_RE.search(sel):
            mirrored.append(sel)

    def report(name, hits, fix):
        if hits:
            sample = ", ".join(hits[:3]) + (" …" if len(hits) > 3 else "")
            issues.append({"level": "WARN", "check": name, "detail": f"{len(hits)} rule(s): {sample}; {fix}"})
        else:
            issues.append({"level": "PASS", "check": name, "detail": "Clean"})

    report("RTL logical properties", physical, "use margin-inline-*, inset-inline-*, text-align: start")
    report("Arabic letter-spacing", tracking, "connected Arabic letters take no tracking; scope it to :lang(en)")
    report("Arabic uppercase", uppercase, "Arabic has no case; scope uppercase to :lang(en)")
    report("RTL mirroring scope", mirrored, "flip direction icons only, never containers")
    return issues


# ---------------------------------------------------------------------------------------------
# Layout and copy rules (DC-018 ... DC-023)
# ---------------------------------------------------------------------------------------------
TRANSITION_ALL_RE = re.compile(r"transition(?:-property)?\s*:\s*all\b", re.I)
OVERFLOW_X_RE = re.compile(r"(?:^|[\s,}])(?:html|body)\s*(?:,\s*(?:html|body)\s*)?\{[^{}]*overflow-x\s*:\s*hidden", re.I)
VW_WIDTH_RE = re.compile(r"(?<![\w-])(?:min-|max-)?width\s*:\s*100vw", re.I)
# 100vh on phones is the height with the address bar hidden, so a full-height panel runs under it.
VH_HEIGHT_RE = re.compile(r"(?<![\w-])((?:min-|max-)?(?:height|block-size))\s*:\s*[^;{}]*\b100vh\b", re.I)
DYNAMIC_VH_RE = re.compile(r"\d(?:dvh|svh|lvh)\b", re.I)
CARD_CLASS_RE = re.compile(r"^(?:card|[\w-]+-card)$")
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SOCIAL_PROOF_RE = re.compile(
    r"\b(?:John|Jane) Doe\b|\bLorem ipsum\b|\bAcme (?:Inc|Corp)\b|\u2605{5}"
    r"|\bTrusted by (?:over )?\d[\d,.]*\+?\s*(?:k\s*)?(?:teams|companies|customers|users|developers)\b",
    re.I,
)
PRIMARY_CLASS_RE = re.compile(r"\b(?:btn-primary|btn-main|button-primary|cta-primary)\b")
PRIMARY_EL_RE = re.compile(
    r"<(button|a)\b([^>]*\bclass\s*=\s*[\"'][^\"']*\b(?:btn-primary|btn-main|button-primary|cta-primary)\b[^\"']*[\"'][^>]*)>(.*?)</\1>",
    re.I | re.S,
)
# A primary action is judged per region: a section, a dialog or a card each get their own.
SECTION_SPLIT_RE = re.compile(
    r"<(?:section|header|footer|article|aside|dialog|form|nav)\b"
    r"|<[a-zA-Z][\w-]*\b[^>]*(?:role\s*=\s*[\"']dialog|class\s*=\s*[\"'][^\"']*\b(?:card|[\w-]+-card|modal[\w-]*)\b)",
    re.I,
)


def _strip_tags(markup: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", markup).split())


def check_layout_rules(css: str, markup: str) -> list[dict]:
    issues = []
    css_nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    hits = len(TRANSITION_ALL_RE.findall(css_nc))
    issues.append({"level": "WARN", "check": "Transition all",
                   "detail": f"{hits} rule(s) use transition: all; list the properties (transform, opacity, color)"}
                  if hits else {"level": "PASS", "check": "Transition all", "detail": "Transitions name their properties"})

    found = []
    if OVERFLOW_X_RE.search(css_nc):
        found.append("overflow-x: hidden on html/body hides the element that overflows")
    if VW_WIDTH_RE.search(css_nc):
        found.append("width: 100vw is wider than the page when a scrollbar shows; use 100%")
    issues.append({"level": "WARN", "check": "Horizontal overflow", "detail": "; ".join(found)}
                  if found else {"level": "PASS", "check": "Horizontal overflow", "detail": "No 100vw or hidden horizontal overflow"})

    tall = []
    for _media, selector, body in _css_rules(css_nc):
        for m in VH_HEIGHT_RE.finditer(body):
            # `min-height: 100vh; min-height: 100dvh;` is the usual fallback pair and passes.
            if not re.search(rf"(?<![\w-]){m.group(1)}\s*:[^;{{}}]*{DYNAMIC_VH_RE.pattern}", body, re.I):
                tall.append(selector.split(",")[0].strip()[:40])
    issues.append({"level": "WARN", "check": "Mobile viewport height",
                   "detail": f"{len(tall)} rule(s) size to 100vh only: {', '.join(sorted(set(tall))[:3])}; "
                             "add a 100dvh (or 100svh) line after it so phone address bars don't cover the bottom"}
                  if tall else {"level": "PASS", "check": "Mobile viewport height", "detail": "No 100vh-only heights"})

    # Card in card: walk the markup and keep a stack of open elements.
    stack, nested = [], set()
    clean = re.sub(r"<(script|style|template)\b.*?</\1>|<!--.*?-->", "", markup, flags=re.S | re.I)
    for m in re.finditer(r"<(/?)([a-zA-Z][\w-]*)\b([^<>]*?)(/?)>", clean):
        closing, tag, attrs, self_close = m.group(1), m.group(2).lower(), m.group(3), m.group(4)
        if closing:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    del stack[i:]
                    break
            continue
        if tag in VOID_TAGS or self_close:
            continue
        cm = re.search(r"class\s*=\s*[\"']([^\"']*)[\"']", attrs)
        is_card = bool(cm and any(CARD_CLASS_RE.match(c) for c in cm.group(1).split()))
        if is_card and any(open_card for _, open_card, _ in stack):
            outer = next(name for _, open_card, name in reversed(stack) if open_card)
            nested.add(f".{outer} > .{next(c for c in cm.group(1).split() if CARD_CLASS_RE.match(c))}")
        name = next((c for c in cm.group(1).split() if CARD_CLASS_RE.match(c)), "") if cm else ""
        stack.append((tag, is_card, name))
    issues.append({"level": "WARN", "check": "Card in card",
                   "detail": f"{len(nested)} nesting(s): {', '.join(sorted(nested)[:3])}; use a divider, spacing or a plain list inside the card"}
                  if nested else {"level": "PASS", "check": "Card in card", "detail": "No nested cards"})

    text = _strip_tags(clean)
    proof = sorted(set(m.group(0) for m in SOCIAL_PROOF_RE.finditer(text)))
    issues.append({"level": "WARN", "check": "Invented social proof",
                   "detail": f"Placeholder proof found: {proof[:4]}; use real names and numbers or leave the block out"}
                  if proof else {"level": "PASS", "check": "Invented social proof", "detail": "No placeholder people, logos or ratings"})

    crowded = []
    chunks = SECTION_SPLIT_RE.split(clean)
    for idx, chunk in enumerate(chunks):
        labels = set()
        for el in PRIMARY_EL_RE.finditer(chunk):
            if re.search(r"\bdisabled\b|aria-disabled\s*=\s*[\"']true|btn-disabled", el.group(2), re.I):
                continue  # a disabled sample in a component sheet is not a competing action
            label = re.search(r"data-en\s*=\s*[\"']([^\"']+)", el.group(2))
            labels.add((label.group(1) if label else _strip_tags(el.group(3))).strip().lower())
        labels.discard("")
        if len(labels) > 1:
            crowded.append(" / ".join(sorted(labels)[:3]))
    issues.append({"level": "WARN", "check": "One primary action",
                   "detail": f"{len(crowded)} section(s) with competing primary buttons: {crowded[0]}; keep one, make the rest quiet"}
                  if crowded else {"level": "PASS", "check": "One primary action", "detail": "One distinct primary action per section"})
    return issues


# Colour proportion and Arabic size (DC-029, DC-030)
# ---------------------------------------------------------------------------------------------
ACCENT_FILL_RE = re.compile(r"(?<![\w-])background(?:-color)?\s*:[^;{}]*var\(\s*--(?:accent|cta-bg|primary)\s*[,)]", re.I)
ACCENT_FILL_MAX = 3
# Data marks and tiny glyphs carry colour by design and cover little area: chart bars, dots, swatches,
# meters, progress fills, logo marks. They are not counted.
DATA_MARK_CLASS_RE = re.compile(r"(?:^|[-_])(?:bars?|dots?|swatch(?:es)?|charts?|spark\w*|meters?|progress|track|fill|marks?|legend)(?:[-_]|$)", re.I)
AR_SCALE_MIN, AR_SCALE_MAX = 1.05, 1.20
# Whole-language selectors only (`:lang(ar)`, `html[lang="ar"]`, `[dir="rtl"]`), not `[dir=rtl] .tag`.
# `:lang(ar):not(html):not(:lang(ar) *)` is the outermost Arabic block only, so it scales once too.
AR_SELECTOR_RE = re.compile(
    r"^(html|body|:root)?(:lang\(\s*ar\s*\)|\[lang\s*[|^]?=\s*[\"']?ar[\w-]*[\"']?\]|\[dir\s*=\s*[\"']?rtl[\"']?\])"
    r"((?::not\(\s*html\s*\))?:not\(\s*(?::lang\(\s*ar\s*\)|\[lang[^\]]*\])\s+\*\s*\))?$", re.I)
# A font-size relative to the parent (em, %, larger/smaller), which multiplies on every nested match.
RELATIVE_FONT_SIZE_RE = re.compile(r"(?<![\w-])font-size\s*:\s*[^;]*(?:\d(?:em|%)(?![\w-])|\b(?:larger|smaller)\b)", re.I)
AR_SCALE_TOKEN_RE = re.compile(r"--(?:ar|arabic)-(?:scale|size-ratio|font-scale)\s*:\s*([\d.]+)\s*[;}]", re.I)
FONT_SIZE_SCALE_RE = re.compile(
    r"(?<![\w-])font-size\s*:\s*(?:([\d.]+)em|([\d.]+)%|calc\(\s*1em\s*\*\s*([\d.]+)\s*\)|calc\(\s*([\d.]+)\s*\*\s*1em\s*\))", re.I)


def _accent_fill_classes(css: str) -> list[set]:
    """Class sets of plain rules (no state pseudo-classes) that paint their background with the accent."""
    found = []
    for _media, selector, body in _css_rules(css):
        if not ACCENT_FILL_RE.search(body):
            continue
        for part in selector.split(","):
            part = part.strip()
            if not part or ":" in part or "[" in part:
                continue  # :hover, :checked, [aria-selected] are states of an element counted elsewhere
            last = re.split(r"[\s>+~]+", part)[-1]
            classes = set(re.findall(r"\.([\w-]+)", last))
            if classes and not any(DATA_MARK_CLASS_RE.search(c) for c in classes):
                found.append(classes)
    return found


def check_colour_rules(css: str, markup: str) -> list[dict]:
    issues = []
    css_nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    fills = _accent_fill_classes(css_nc)
    worst, worst_n = "", 0
    if fills and markup:
        clean = re.sub(r"<(script|style|template)\b.*?</\1>|<!--.*?-->", "", markup, flags=re.S | re.I)
        for chunk in SECTION_SPLIT_RE.split(clean):
            n = 0
            for cm in re.finditer(r"<[a-zA-Z][\w-]*\b[^>]*\bclass\s*=\s*[\"']([^\"']*)[\"']", chunk):
                have = set(cm.group(1).split())
                if any(req <= have for req in fills):
                    n += 1
            if n > worst_n:
                worst_n, worst = n, " ".join(_strip_tags(chunk).split()[:6])
    issues.append({"level": "WARN", "check": "Accent proportion",
                   "detail": f"{worst_n} accent-filled elements in one region (\"{worst}...\"); 60/30/10 is a starting point: "
                             "keep about 3 accent fills per screen, or add `dc-ignore DC-029: <reason>` when a heritage "
                             "palette breaks it on purpose (references/17-palette-sources.md)"}
                  if worst_n > ACCENT_FILL_MAX else
                  {"level": "PASS", "check": "Accent proportion",
                   "detail": f"At most {worst_n} accent-filled element(s) per region" if fills else "No accent-filled rules to count"})

    scales = []
    for m in AR_SCALE_TOKEN_RE.finditer(css_nc):
        scales.append(("--ar-scale", float(m.group(1))))
    compounding = []
    for _media, selector, body in _css_rules(css_nc):
        matches = [m for m in (AR_SELECTOR_RE.match(part.strip()) for part in selector.split(",")) if m]
        if not matches:
            continue
        # Bare :lang(ar) / [lang=ar] (no html, body or :root, no :not(:lang(ar) *)) in em or % compounds.
        if RELATIVE_FONT_SIZE_RE.search(body) and any(
                not m.group(1) and not m.group(3) and not m.group(2).lower().startswith("[dir") for m in matches):
            compounding.append(selector.split(",")[0].strip()[:30])
        for m in FONT_SIZE_SCALE_RE.finditer(body):
            em, pct, c1, c2 = m.groups()
            value = float(em or c1 or c2) if (em or c1 or c2) else float(pct) / 100
            scales.append((selector.split(",")[0].strip()[:30], value))
    off = [f"{where} {v:g}" for where, v in scales if not AR_SCALE_MIN - 1e-9 <= v <= AR_SCALE_MAX + 1e-9]
    if compounding:
        issues.append({"level": "WARN", "check": "Arabic size ratio",
                       "detail": f"Arabic scale compounds: {', '.join(compounding[:3])} sets font-size in em/% and matches "
                                 "every nested element (about 2x four levels down); scale once with "
                                 "`html:lang(ar) { font-size: calc(100% * var(--ar-scale)); }` and rem type, or "
                                 "`:lang(ar):not(html):not(:lang(ar) *)` for an Arabic block in a Latin page "
                                 "(scripts/arabic_size.py --format css)"})
    elif off:
        issues.append({"level": "WARN", "check": "Arabic size ratio",
                       "detail": f"Arabic scale outside 1.05-1.20: {', '.join(off[:3])}; start at 1.10 and tune with "
                                 "scripts/arabic_size.py (matches Arabic body height to the Latin x-height)"})
    else:
        issues.append({"level": "PASS", "check": "Arabic size ratio",
                       "detail": f"Arabic scale {', '.join(f'{v:g}' for _, v in scales[:3])} inside 1.05-1.20" if scales
                       else "No Arabic scale declared"})
    return issues


UNNAMED_INPUT_TYPES = {"hidden", "submit", "button", "reset", "image"}
ATTR_RE = re.compile(r"([\w:-]+)(?:\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s\"'>]+))?")


def _attrs(text: str) -> dict:
    return {k.lower(): (v or "").strip("\"'") for k, v in ATTR_RE.findall(text)}


FONT_SIZE_RE = re.compile(
    r"(?:(?<![\w-])font-size\s*:\s*|(?<![\w-])font\s*:(?:[^;{}#/]*?\s|\s*))(\d+(?:\.\d+)?)(px|rem)(?=/|\s|;|}|$)",
    re.I,
)
NON_TEXT_INPUT_RE = re.compile(r"type\s*=\s*[\"']?(checkbox|radio|range|hidden|color|submit|button|reset|image|file)", re.I)


VIEWPORT_ZOOM_BLOCK_RE = re.compile(
    r"<meta\b[^>]*name\s*=\s*[\"']viewport[\"'][^>]*content\s*=\s*[\"'][^\"']*?"
    r"((?:maximum-scale\s*=\s*1(?:\.0+)?(?![\d.]))|(?:user-scalable\s*=\s*(?:no|0)))", re.I)


def check_field_text_size(css: str, markup: str) -> list[dict]:
    """iOS Safari zooms the page when a focused field's text is under 16px."""
    field_cls, other_cls = set(), set()
    for tag, attrs in MARKUP_TAG_RE.findall(markup):
        m = re.search(r"class\s*=\s*[\"']([^\"']+)[\"']", attrs)
        if not m:
            continue
        is_field = tag.lower() in ("input", "select", "textarea") and not NON_TEXT_INPUT_RE.search(attrs)
        (field_cls if is_field else other_cls).update(m.group(1).split())
    field_cls -= other_cls  # a class shared with buttons or links is not a field class

    small = set()
    for media, selector, body in _css_rules(css):
        if re.search(r"min-width\s*:\s*(?:[6-9]\d\d|\d{4,})px", media):
            continue  # desktop-only sizes cannot zoom a phone
        for part in selector.split(","):
            last = re.split(r"[\s>+~]+", part.strip())[-1]
            if "::" in last or NON_TEXT_INPUT_RE.search(last):
                continue
            bare = re.sub(r":[\w-]+(\([^)]*\))?|\[[^\]]*\]", "", last)
            if not (re.match(r"(input|select|textarea)\b", bare)
                    or any(c in field_cls for c in re.findall(r"\.([\w-]+)", bare))):
                continue
            for m in FONT_SIZE_RE.finditer(body):
                px = float(m.group(1)) * (16 if m.group(2).lower() == "rem" else 1)
                if px < 16:
                    small.add(f"{part.strip()[:40]} ({m.group(1)}{m.group(2)})")
    zoom_block = VIEWPORT_ZOOM_BLOCK_RE.search(markup or css)
    if zoom_block:
        return [{"level": "FAIL", "check": "Field text size",
                 "detail": f"The viewport meta blocks zoom ({zoom_block.group(1)}); people with low vision cannot "
                           "enlarge text (WCAG 1.4.4). Remove it and set field text to 16px instead"}]
    return [{"level": "WARN", "check": "Field text size",
             "detail": f"{len(small)} field rule(s) under 16px: {', '.join(sorted(small)[:3])}; iPhone zooms the page "
                       "when such a field is focused. Use 16px, or keep the small size inside @media (min-width: 768px)"}
            if small else {"level": "PASS", "check": "Field text size", "detail": "Text fields are 16px or more"}]


def check_markup_a11y(markup: str) -> list[dict]:
    """Names and structure a screen reader needs, read from the static markup only."""
    clean = re.sub(r"<(script|style|template)\b.*?</\1>|<!--.*?-->", "", markup, flags=re.S | re.I)
    tags = [(m.group(1), m.group(2).lower(), _attrs(m.group(3)))
            for m in re.finditer(r"<(/?)([a-zA-Z][\w-]*)\b([^<>]*)>", clean)]
    label_for = {a.get("for") for c, t, a in tags if t == "label" and not c and a.get("for")}

    unnamed, depth = [], 0
    headings, jumps = [], []
    no_alt, nameless_dialogs = 0, []
    for closing, tag, a in tags:
        if tag == "label":
            depth += -1 if closing else 1
            depth = max(depth, 0)
            continue
        if closing:
            continue
        named = any(a.get(k) for k in ("aria-label", "aria-labelledby", "title"))
        if tag in ("input", "select", "textarea"):
            if tag == "input" and a.get("type", "text").lower() in UNNAMED_INPUT_TYPES:
                continue
            if not (named or depth or a.get("id") in label_for):
                unnamed.append(a.get("name") or a.get("id") or a.get("placeholder") or tag)
        elif re.fullmatch(r"h[1-6]", tag):
            level = int(tag[1])
            if headings and level > headings[-1] + 1:
                jumps.append(f"h{headings[-1]} to h{level}")
            headings.append(level)
        elif tag == "img" and "alt" not in a:
            no_alt += 1
        elif tag == "dialog" or a.get("role") in ("dialog", "alertdialog"):
            if not (a.get("aria-label") or a.get("aria-labelledby")):
                nameless_dialogs.append(a.get("id") or tag)

    issues = []
    issues.append({"level": "WARN", "check": "Form field names",
                   "detail": f"{len(unnamed)} field(s) with no label: {', '.join(unnamed[:3])}; "
                             "add <label for>, wrap it in <label>, or give it aria-label (a placeholder is not a name)"}
                  if unnamed else {"level": "PASS", "check": "Form field names", "detail": "Every field has a name"})
    issues.append({"level": "WARN", "check": "Heading order",
                   "detail": f"Heading levels skip: {', '.join(sorted(set(jumps))[:3])}; go down one level at a time "
                             "and size headings with CSS, not by picking a smaller tag"}
                  if jumps else {"level": "PASS", "check": "Heading order", "detail": "Heading levels do not skip"})
    issues.append({"level": "WARN", "check": "Image alt text",
                   "detail": f"{no_alt} <img> without alt; describe it, or use alt=\"\" when it is decoration"}
                  if no_alt else {"level": "PASS", "check": "Image alt text", "detail": "Every image has alt"})
    issues.append({"level": "WARN", "check": "Dialog names",
                   "detail": f"{len(nameless_dialogs)} dialog(s) with no name: {', '.join(nameless_dialogs[:3])}; "
                             "point aria-labelledby at its heading"}
                  if nameless_dialogs else {"level": "PASS", "check": "Dialog names", "detail": "Every dialog has a name"})
    return issues


def validate_skill() -> list[dict]:
    issues = []
    skill_md = SKILL_ROOT / "SKILL.md"
    if not skill_md.exists():
        return [{"level": "FAIL", "check": "SKILL.md exists", "detail": "Missing SKILL.md"}]

    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        issues.append({"level": "FAIL", "check": "YAML frontmatter", "detail": "Missing or invalid YAML frontmatter"})
        return issues

    fm, body = m.group(1), m.group(2)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not desc_m:
        issues.append({"level": "FAIL", "check": "description present", "detail": "Missing description in YAML"})
    else:
        desc_words = len(desc_m.group(1).strip().split())
        if desc_words > 40:
            issues.append({"level": "FAIL", "check": "description <= 40 words", "detail": f"Found {desc_words} words"})
        else:
            issues.append({"level": "PASS", "check": "description <= 40 words", "detail": f"{desc_words} words"})

    body_words = len(body.split())
    if body_words > 500:
        issues.append({"level": "FAIL", "check": "SKILL.md core <= 500 words", "detail": f"Found {body_words} words"})
    else:
        issues.append({"level": "PASS", "check": "SKILL.md core <= 500 words", "detail": f"{body_words} words"})

    required_phrases = ["Priority", "Escape Hatch", "Tool-less", "references/"]
    for phrase in required_phrases:
        if phrase.lower() not in body.lower():
            issues.append({"level": "FAIL", "check": f"Contains '{phrase}'", "detail": "Missing required guardrail section"})
        else:
            issues.append({"level": "PASS", "check": f"Contains '{phrase}'", "detail": "Present"})

    if desc_m:
        leak_markers = ["step 1", "then run", "references/", "scripts/", ".py"]
        leaks = [lm for lm in leak_markers if lm in desc_m.group(1).lower()]
        if leaks:
            issues.append({"level": "FAIL", "check": "description has no workflow leaks", "detail": f"Found {leaks}"})
        else:
            issues.append({"level": "PASS", "check": "description has no workflow leaks", "detail": "Clean"})

    # Check referenced files exist
    for rel in re.findall(r"`((?:references|templates|scripts|showcase|platforms|icons)/[^`\s,]+)`", body):
        if not (SKILL_ROOT / rel).exists():
            issues.append({"level": "FAIL", "check": f"Link {rel}", "detail": "File does not exist"})
        else:
            issues.append({"level": "PASS", "check": f"Link {rel}", "detail": "Exists"})

    issues.append(check_icon_set())
    return issues


def check_icon_set() -> dict:
    """Every icon in icons/manifest.json exists, has a valid rtl flag, and the licence ships with it."""
    icon_root = SKILL_ROOT / "icons"
    manifest_path = icon_root / "manifest.json"
    if not manifest_path.exists():
        return {"level": "WARN", "check": "Icon set", "detail": "icons/manifest.json not found"}
    problems = []
    if not (icon_root / "LICENSE-lucide.txt").exists():
        problems.append("LICENSE-lucide.txt missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    taxonomy = SKILL_ROOT / "data" / "taxonomy.json"
    known_domains = ({d["id"] for d in json.loads(taxonomy.read_text(encoding="utf-8"))["icon_domains"]}
                     if taxonomy.exists() else set())
    for entry in manifest.get("icons", []):
        if not (icon_root / entry.get("file", "")).exists():
            problems.append(f"{entry.get('name')}: file missing")
        if entry.get("rtl") not in ("mirror", "keep"):
            problems.append(f"{entry.get('name')}: rtl must be mirror or keep")
        if not entry.get("keywords_ar"):
            problems.append(f"{entry.get('name')}: no Arabic keywords")
        unknown = set(entry.get("domains", [])) - known_domains if known_domains else set()
        if unknown:
            problems.append(f"{entry.get('name')}: unknown subject area {sorted(unknown)}")
    if problems:
        return {"level": "FAIL", "check": "Icon set", "detail": "; ".join(problems[:5])}
    count = len(manifest.get("icons", []))
    mirrored = sum(1 for e in manifest["icons"] if e["rtl"] == "mirror")
    areas = len({d for e in manifest["icons"] for d in e.get("domains", [])})
    return {"level": "PASS", "check": "Icon set",
            "detail": f"{count} icons, {mirrored} flip in RTL, {areas} subject areas, licence present"}


# Patterns that must never ship in this public repository.
HYGIENE_REGEXES = [
    ("local Windows user path", re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE)),
    ("local macOS user path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("AI provider secret key", re.compile(r"(?<![-\w])sk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("private Gmail address", re.compile(r"\b[A-Za-z0-9._%+-]+@gmail\.com\b", re.IGNORECASE)),
    ("banned vendor trace", re.compile(r"\bclaude\b|\.claude(?:-plugin)?\b|CLAUDE_PLUGIN_ROOT", re.IGNORECASE)),
]
FORBIDDEN_EXTENSIONS = {".env", ".pem", ".key", ".p12", ".docx"}
# Git-ignored working folders (downloaded package cache, local SQLite index, local captures): never committed.
LOCAL_ONLY_DIRS = ("data/.cache/", "data/build/", "local-captures/")


def check_hygiene() -> list[dict]:
    """Scan every text file for local paths, secrets and private addresses."""
    hits, forbidden = [], []
    this_file = Path(__file__).resolve()
    for path in SKILL_ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(SKILL_ROOT).as_posix()
        if rel.startswith(LOCAL_ONLY_DIRS):
            continue
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            forbidden.append(rel)
            continue
        if path.resolve() == this_file:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        hits += [f"{rel}: {label}" for label, rx in HYGIENE_REGEXES if rx.search(text)]
    issues = []
    if forbidden:
        issues.append({"level": "FAIL", "check": "No secret or document files", "detail": ", ".join(forbidden)})
    if hits:
        issues.append({"level": "FAIL", "check": "Hygiene scan", "detail": "; ".join(hits)})
    if not forbidden and not hits:
        issues.append({"level": "PASS", "check": "Hygiene scan", "detail": "No local paths, secrets or private emails"})
    return issues



# ---------------------------------------------------------------------------------------------
# Signature and anti-sameness (references/19-signature.md): character, not only correctness
# ---------------------------------------------------------------------------------------------
from html.parser import HTMLParser  # noqa: E402

PAGE_KIND_RE = re.compile(r"<meta\b[^>]*name\s*=\s*[\"']dc-page[\"'][^>]*content\s*=\s*[\"'](\w+)", re.I)
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ICONISH_RE = re.compile(r"\b(?:icon|ico|glyph|symbol|lucide)\b|^i$", re.I)
STAT_TEXT_RE = re.compile(r"^[~≈<>+−-]?[$€£¥]?\d[\d.,]*\s?(?:[%+×x]|[kKmMbB]\+?|p|ms|s)?\+?$")
DEFAULT_FACES = {"inter", "system-ui", "-apple-system", "blinkmacsystemfont", "segoe ui", "roboto",
                 "helvetica", "helvetica neue", "arial", "sans-serif", "ui-sans-serif"}
GENERIC_FACES = {"sans-serif", "serif", "monospace", "ui-monospace", "ui-sans-serif", "ui-serif", "cursive",
                 "system-ui", "emoji", "math", "fangsong", "inherit", "initial", "unset", "var"}
DEMO_FIGURE_RE = re.compile(r"(?<![\w.,])(?:[$€£]\s?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[+−-]\d{1,2}\.\d%)(?![\d])")


class _Node:
    __slots__ = ("tag", "attrs", "children", "text")

    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children, self.text = tag, attrs, [], []

    @property
    def cls(self):
        return self.attrs.get("class", "")

    def all_text(self):
        return " ".join([*self.text, *(c.all_text() for c in self.children)]).strip()

    def find_heading(self):
        return any(re.fullmatch(r"h[1-2]", n.tag) for n in self.walk())

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("#root", {})
        self.stack = [self.root]
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "template"):
            self.skip += 1
            return
        node = _Node(tag, {k: (v or "") for k, v in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template"):
            self.skip = max(0, self.skip - 1)
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.stack[-1].text.append(data.strip())


def _tree(markup: str) -> _Node:
    builder = _TreeBuilder()
    try:
        builder.feed(markup)
    except Exception:  # malformed markup: judge what was parsed
        pass
    return builder.root


def _page_kind(content: str) -> str:
    m = PAGE_KIND_RE.search(content)
    return m.group(1).lower() if m else "app"


def _sameness_level(kind: str) -> str:
    return "FAIL" if kind in ("landing", "brand") else "WARN"


def _card_shape(node: _Node):
    """(has an icon box, heading level, has a paragraph) when a block reads as an icon feature card."""
    icon = heading = para = False
    for n in node.walk():
        if n is node:
            continue
        if n.tag == "svg" or n.tag == "img" or ICONISH_RE.search(n.cls) or n.tag == "i":
            icon = icon or not heading  # the icon sits above the title
        elif re.fullmatch(r"h[2-5]", n.tag) or "title" in n.cls.split():
            heading = heading or n.tag
        elif n.tag == "p" and heading:
            para = True
    return (heading, para) if icon and heading and para else None


def check_identical_cards(markup: str, kind: str) -> list[dict]:
    runs = []
    for node in _tree(markup).walk():
        kids = [c for c in node.children if c.tag not in ("br", "hr")]
        if len(kids) < 3:
            continue
        groups = {}
        for c in kids:
            shape = _card_shape(c)
            if shape:
                groups.setdefault((c.tag, c.cls, shape), []).append(c)
        for (tag, cls, _), items in groups.items():
            if len(items) >= 3:
                runs.append(f"{len(items)}× <{tag}{' class=' + repr(cls) if cls else ''}>")
    if not runs:
        return [{"level": "PASS", "check": "Identical card run", "detail": "No run of identical icon cards"}]
    return [{"level": _sameness_level(kind), "check": "Identical card run",
             "detail": f"{len(runs)} run(s) of identical icon + title + text cards ({', '.join(runs[:3])}); "
                       "use the declared heritage layout (bands, field + border, quadrants, strips) instead"}]


def check_hero_stats_eyebrows(css: str, markup: str, kind: str) -> list[dict]:
    root = _tree(markup)
    problems = []
    hero = next((n for n in root.walk() if re.search(r"\bhero\b", n.cls)), None)
    if hero is None:
        hero = next((n for n in root.walk() if n.tag == "header" and n.find_heading()), None)
    if hero is None:  # else the first section that opens with the page title
        hero = next((n for n in root.walk() if n.tag == "section" and any(c.tag == "h1" for c in n.children)), None)
    if hero is not None:
        for node in hero.walk():
            kids = node.children
            stats = [c for c in kids if c.all_text() and len(c.all_text().split()) <= 6
                     and any(STAT_TEXT_RE.match(t) for t in c.all_text().split())]
            if len(stats) >= 3:
                problems.append(f"stat strip of {len(stats)} figures in the hero")
                break
    upper_classes = set()
    for media, selector, body in _css_rules(css):
        if re.search(r"text-transform\s*:\s*uppercase", body, re.I):
            upper_classes.update(re.findall(r"\.([\w-]+)", selector))
    headings = eyebrows = 0
    for node in root.walk():
        kids = node.children
        for i, c in enumerate(kids):
            if not re.fullmatch(r"h[1-3]", c.tag):
                continue
            headings += 1
            prev = kids[i - 1] if i else None
            named = re.search(r"eyebrow|kicker|overline|pretitle|label|tag", prev.cls, re.I) if prev is not None else None
            if prev is not None and prev.tag in ("p", "span", "div", "small") \
                    and len(prev.all_text().split()) <= (16 if named else 7) \
                    and (named or set(prev.cls.split()) & upper_classes):
                eyebrows += 1
    if headings >= 4 and eyebrows * 2 > headings:
        problems.append(f"eyebrows above {eyebrows} of {headings} headings")
    if not problems:
        return [{"level": "PASS", "check": "Hero stats and eyebrows", "detail": "No hero stat strip; eyebrows used sparingly"}]
    return [{"level": _sameness_level(kind), "check": "Hero stats and eyebrows",
             "detail": "; ".join(problems) + ". Say one specific thing in the hero; keep labels for where they help"}]


FONT_SIZE_TOKEN_RE = re.compile(
    r"(?:^|\s)(?:[\d.]+(?:px|rem|em|%|pt|vw|vh|ch|ex|lh|rlh)|xx-small|x-small|small|medium|large|x-large|xx-large|"
    r"xxx-large|smaller|larger|(?:clamp|calc|min|max)\((?:[^()]|\([^()]*\))*\))(?:\s*/\s*[^\s,\"']+)?\s+", re.I)


def _resolve_vars(value: str, tokens: dict, depth: int = 0) -> str:
    if depth > 6 or "var(" not in value:
        return value
    out = re.sub(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*))?\)",
                 lambda m: tokens.get(m.group(1), m.group(2) or ""), value)
    return _resolve_vars(out, tokens, depth + 1)


def font_families(prop: str, value: str, tokens: dict) -> list[str]:
    """The family names a font-family or font shorthand declares, in order, lower case and unquoted."""
    value = _resolve_vars(re.sub(r"\s*!important$", "", value.strip()), tokens).strip()
    if prop.lower() == "font":
        if re.fullmatch(r"(?:inherit|initial|unset|revert|caption|icon|menu|message-box|small-caption|status-bar)", value, re.I):
            return []
        sizes = list(FONT_SIZE_TOKEN_RE.finditer(value))
        if not sizes:
            return []  # a shorthand always names a size before its families
        value = value[sizes[-1].end():]
    families = []
    for part in re.split(r",(?![^()]*\))", value):
        face = part.strip().strip("\"'").strip().lower()
        if face and not face.startswith(("var(", "inherit", "initial", "unset")):
            families.append(face)
    return families


def check_default_typeface(css: str, kind: str) -> list[dict]:
    faces, primary = set(), []
    tokens = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;}{]+)", css):
        tokens[name] = value
    for prop, value in re.findall(r"(?<![\w-])(font(?:-family)?)\s*:\s*([^;}{]+)", css, re.I):
        stack = [f for f in font_families(prop, value, tokens) if not re.search(r"mono|code|courier|consolas|menlo", f)]
        if stack and stack[0] not in GENERIC_FACES - {"system-ui"} and stack[0] not in primary:
            primary.append(stack[0])
        faces |= {f for f in stack if f not in GENERIC_FACES - {"system-ui"}}
    if not faces or not faces <= DEFAULT_FACES:
        shown = primary[:6] or sorted(faces)[:6]
        return [{"level": "PASS", "check": "Default typeface only",
                 "detail": f"Typefaces: {', '.join(shown) or 'none declared'}"}]
    level = _sameness_level(kind) if kind in ("landing", "brand") else "PASS"
    return [{"level": level, "check": "Default typeface only",
             "detail": f"Only default faces ({', '.join(sorted(faces))})"
                       + ("; pick a pair that belongs to the palette source and say why (references/19 §2)"
                          if level != "PASS" else "; fine for a product screen, not for a landing page")}]


def check_uniform_radius(css: str, kind: str) -> list[dict]:
    values = []
    for _media, selector, body in _css_rules(css):
        for value in re.findall(r"(?<![\w-])border-radius\s*:\s*([^;}{]+)", body, re.I):
            v = re.sub(r"\s+", " ", value.strip().lower())
            if re.fullmatch(r"0(?:px)?|50%|9{3,}px|100(?:px|%|vmax)|inherit", v):
                continue
            values.extend([v] * len([part for part in selector.split(",") if part.strip()]))
    if len(values) >= 6 and len(set(values)) == 1:
        return [{"level": _sameness_level(kind), "check": "Uniform radius",
                 "detail": f"All {len(values)} radii are {values[0]}; nest radii concentrically with at least an inner and an "
                           "outer step (two at a quiet Character dial, more as it rises: references/11)"}]
    return [{"level": "PASS", "check": "Uniform radius", "detail": f"{len(set(values))} radius value(s)"}]


# What each signature line must name to count as a decision (references/19 §2, 18 §1, §2, §4, §6).
SIGNATURE_CONCRETE = {
    "proportion": (re.compile(r"\d+(?:\.\d+)?\s*[:/×]\s*(?:\d|√)|√\s*2|\bgolden\b|1\.618|φ|\bphi\b|tatami|"
                              r"18-square|canon|modulor|ibn muqla|phyllotaxis|137\.5|\d+(?:\.\d+)?fr\s+\d", re.I),
                   "a ratio such as 2:3, 1:√2 or 1:2 tatami"),
    "layout": (re.compile(r"quadrant|quarters?\b|chahar|\bbands?\b|register|field\b.{0,40}\bborder|field-border|"
                          r"\bstrips?\b|kente|\bma\b|ma-space|empty space|vanishing point|medallion|ablaq|tatami", re.I),
               "a heritage layout: bands, registers, field + border, quadrants, strips, ma, medallion or vanishing point"),
    "type": (None, "a font family, such as Amiri + IBM Plex Sans Arabic"),
    "motif": (re.compile(r"\d+\s*-?\s*(?:point|fold)|\{\d+/\d+\}|star|tile|girih|zellige|lattice|rosette|arabesque|"
                         r"seal|hanko|knot|meander|key pattern|chevron|asanoha|seigaiha|kikko|sadu|kilim|muqarnas|"
                         r"geometry_svg|svg|shapes?\b|circle|triangle|square|hexagon", re.I),
              "a named motif, such as an 8-point star tile from geometry_svg.py"),
    "motion": (re.compile(r"\d+\s*ms\b|\d(?:\.\d+)?s\b|cubic-bezier|ease|curve|spring|keyframe|decelerat|accelerat|"
                          r"linear|fade|crossfade|slide|draws?\b|rise|rises|sheen|shimmer|spotlight|stamp|scale|rotate|"
                          r"turns?\b|grows?\b|settles?|reveal", re.I),
               "the one animated moment and its curve or duration"),
}
FAMILY_SUFFIX_RE = re.compile(
    r"\b[A-Z][\w-]*(?:\s+[A-Z0-9][\w-]*)*\s+(?:Sans|Serif|Mono|Grotesk|Grotesque|Display|Text|Arabic|Kufi|Naskh|"
    r"Slab|Neue|Pro|Tight|Gothic|Mincho|Std)\b")


@functools.lru_cache(maxsize=1)
def _known_families() -> frozenset:
    """Family names the skill knows (font_links, the Arabic metrics, the catalogue tokens), lower case."""
    names = set()
    try:
        from font_links import FONT_WEIGHTS
        names |= {n.lower() for n in FONT_WEIGHTS}
    except Exception:
        pass
    root = Path(__file__).resolve().parent.parent
    try:
        data = json.loads((root / "data" / "arabic-font-metrics.json").read_text(encoding="utf-8"))
        names |= {f["family"].lower() for f in data.get("fonts", []) if f.get("family")}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    names |= {"georgia", "times new roman", "helvetica", "arial", "segoe ui", "sf pro", "new york", "palatino",
              "garamond", "baskerville", "futura", "gill sans", "frutiger", "univers", "avenir", "optima"}
    return frozenset(names)


def _names_family(text: str) -> bool:
    if re.search(r"[\"'`][^\"'`]{2,40}[\"'`]|system(?:-ui| face| font| ui)\b|-apple-system", text, re.I):
        return True
    if FAMILY_SUFFIX_RE.search(text):
        return True
    low = text.lower()
    return any(re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", low) for name in _known_families())


def _vague_signature_lines(fields: dict) -> list[str]:
    """Signature decisions that name nothing concrete (no ratio, layout, family, motif or curve)."""
    vague = []
    for key, (regex, want) in SIGNATURE_CONCRETE.items():
        value = fields.get(key)
        if not value:
            continue
        ok = _names_family(value) if key == "type" else bool(regex.search(value))
        if not ok:
            vague.append(f"{key.capitalize()}: \"{value[:30]}\" (name {want})")
    return vague


# Telltale #13 (references/04): the look a model reaches for whatever the brief says.
SERIF_FACES = {"newsreader", "fraunces", "playfair display", "instrument serif", "dm serif display", "dm serif text",
               "cormorant", "cormorant garamond", "eb garamond", "lora", "merriweather", "libre baskerville",
               "source serif 4", "source serif pro", "noto serif", "crimson pro", "crimson text", "spectral",
               "georgia", "times new roman", "pt serif", "literata", "recoleta", "gloock", "young serif",
               "bodoni moda", "libre caslon text", "libre caslon display", "gelasio", "petrona", "besley", "amiri"}
ACCENT_FAMILY_RE = re.compile(r"^--(?:accent|primary|brand|cta|highlight|seal|secondary)(?:-\d|-2|-alt|-bg|-fill)?$", re.I)
DISPLAY_SELECTOR_RE = re.compile(r"(?:^|[\s,>])(?:h1|h2)\b|display|headline|hero|title|masthead", re.I)
DISPLAY_TOKEN_RE = re.compile(r"^--(?:font-)?(?:display|heading|headline|serif|title)(?:-font)?$|^--font-(?:display|heading|head|title)", re.I)


def _hsl(rgb):
    r, g, b = (x / 255 for x in rgb[:3])
    hi, lo = max(r, g, b), min(r, g, b)
    light = (hi + lo) / 2
    if hi == lo:
        return 0.0, 0.0, light
    d = hi - lo
    sat = d / (1 - abs(2 * light - 1))
    hue = (60 * ((g - b) / d % 6) if hi == r else 60 * ((b - r) / d + 2) if hi == g else 60 * ((r - g) / d + 4))
    return hue % 360, sat, light


def _first_token(tokens: dict, names) -> tuple:
    for name in names:
        if name in tokens:
            c = parse_color(tokens[name], tokens)
            if c and c[3] >= 0.99:
                return name, c
    return None, None


def check_default_taste(css: str) -> list[dict]:
    """DC-038: WARN when the page wears one of the three default looks of references/04 telltale #13."""
    themes = theme_tokens(css)
    tokens = themes[0][1] if themes else {}
    bg_name, bg = _first_token(tokens, ("--bg", "--background", "--color-bg", "--page", "--canvas", "--paper"))
    if bg is None:
        for media, selector, body in _css_rules(css):
            if not media and any(p.strip() in ("html", "body") for p in selector.split(",")):
                bg = _decl_color(BG_DECL_RE, body, tokens) or bg
        bg_name = "page background"
    accent_name, accent = _first_token(tokens, ("--accent", "--primary", "--brand", "--cta-bg", "--color-accent", "--color-primary"))
    _ink_name, ink = _first_token(tokens, ("--ink", "--text", "--fg", "--foreground", "--color-text"))
    if bg is None or accent is None:
        return [{"level": "PASS", "check": "Model default taste", "detail": "No ground and accent tokens to judge"}]

    all_tokens = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;}{]+)", css):
        all_tokens[name] = value
    display, faces = [], set()
    for name, value in all_tokens.items():
        if DISPLAY_TOKEN_RE.search(name):
            display.append(font_families("font-family", value, all_tokens))
    for _media, selector, body in _css_rules(css):
        for prop, value in re.findall(r"(?<![\w-])(font(?:-family)?)\s*:\s*([^;]+)", body, re.I):
            stack = font_families(prop, value, all_tokens)
            faces |= {f for f in stack if f not in GENERIC_FACES - {"system-ui"} and not re.search(r"mono|code", f)}
            if DISPLAY_SELECTOR_RE.search(selector):
                display.append(stack)
    serif = [st[0] for st in display if st and (st[0] in SERIF_FACES or ("serif" in st and "sans-serif" not in st))]

    _bh, _bs, bl = _hsl(bg)
    ah, _as, _al = _hsl(accent)
    found = None
    # (a) warm cream ground + display serif + one red / orange (terracotta) accent
    cream = bl >= 0.88 and bg[0] >= bg[1] >= bg[2] and 8 <= bg[0] - bg[2] <= 60
    warm_accent = None  # the main accent or a second one (a seal, a highlight), never a status colour
    for name in [accent_name] + sorted(n for n in tokens if ACCENT_FAMILY_RE.match(n) and n != accent_name):
        c = parse_color(tokens[name], tokens)
        if c and c[3] >= 0.99:
            h, sat, light = _hsl(c)
            if (h <= 40 or h >= 345) and sat >= 0.35 and 0.25 <= light <= 0.68:
                warm_accent = name
                break
    if cream and serif and warm_accent:
        found = (f"warm cream ground ({bg_name}), display serif ({serif[0]}) and a red-orange accent ({warm_accent}); "
                 "the cream + serif + terracotta look")
    # (b) Inter (or system-ui) alone + slate neutrals + one large radius on everything
    radii = []
    for _media, selector, body in _css_rules(css):
        for value in re.findall(r"(?<![\w-])border-radius\s*:\s*([^;}{]+)", body, re.I):
            px = _css_px(value.strip(), all_tokens)
            if px is not None and px < 999:
                radii.append(px)
    if not found and faces and faces <= DEFAULT_FACES and ink is not None and len(radii) >= 4:
        ih, is_, il = _hsl(ink)
        slate = 200 <= ih <= 235 and 0.08 <= is_ <= 0.6 and il <= 0.35
        top = max(set(radii), key=radii.count)
        if slate and 12 <= top <= 24 and radii.count(top) >= 0.75 * len(radii):
            found = f"Inter / system-ui alone, slate text ({_ink_name}) and {top:g}px radius on {radii.count(top)} of {len(radii)} elements"
    # (c) dark ground + neon accent
    hi, lo = max(accent[:3]) / 255, min(accent[:3]) / 255
    hsv_s = 0 if hi == 0 else (hi - lo) / hi
    neon = hsv_s >= 0.65 and hi >= 0.85 and 55 <= ah <= 330
    if not found and relative_luminance(bg) < 0.03 and neon:
        found = f"dark ground ({bg_name}) with a neon accent ({accent_name}); the dark + neon look"
    if found:
        return [{"level": "WARN", "check": "Model default taste",
                 "detail": f"{found}. This is the look a model picks whatever the brief (references/04 #13): derive "
                           "the ground, type and accent from the product, audience and palette source "
                           "(references/17, 19), or keep it with `dc-ignore DC-038: <why this product needs it>`"}]
    return [{"level": "PASS", "check": "Model default taste", "detail": "Not one of the three default looks"}]


def check_signature(path: Path, content: str, kind: str) -> list[dict]:
    design = None
    for folder in [path.parent, *list(path.parent.parents)[:2]]:
        if (folder / "DESIGN.md").exists():
            design = folder / "DESIGN.md"
            break
    if design is None:
        level = "WARN" if kind in ("landing", "brand") else "PASS"
        return [{"level": level, "check": "Signature declared",
                 "detail": "No DESIGN.md beside the page" + ("; declare the signature (references/19)" if level != "PASS" else "")}]
    text = design.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"^## Signature\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    filled, fields = [], {}
    if m:
        for key, value in re.findall(r"^\s*[-*]\s*\**([A-Za-z ]+?)\**\s*:\s*(.+)$", m.group(1), re.M):
            if value.strip() and not re.search(r"\bTODO\b|<[^>]+>", value):
                if re.match(r"(?:none|n/a|-)\b", value.strip(), re.I):
                    continue  # a decision left out on purpose ("Motif: none")
                filled.append(key.strip().lower())
                name = next((k for k in SIGNATURE_CONCRETE if k in key.lower()), key.strip().lower())
                fields.setdefault(name, value.strip())
    if len(filled) >= 3:
        vague = _vague_signature_lines(fields)
        if vague:
            return [{"level": "WARN", "check": "Signature declared",
                     "detail": f"{design.name}: {len(vague)} signature line(s) name nothing concrete: "
                               + "; ".join(vague[:3]) + " (references/19-signature.md §2)"}]
        return [{"level": "PASS", "check": "Signature declared", "detail": f"{design.name}: {', '.join(filled)}"}]
    return [{"level": _sameness_level(kind), "check": "Signature declared",
             "detail": f"{design.name} has {len(filled)} filled signature decision(s){'' if m else ' and no ## Signature section'}; "
                       "declare proportion, layout and type at least (references/19-signature.md)"}]


def check_repeated_figures(paths: list[Path], min_files: int = 3) -> list[dict]:
    """DC-036 across pages: the same invented figure on many pages reads as a template."""
    seen = {}
    for p in paths:
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", p.read_text(encoding="utf-8", errors="ignore"), flags=re.S | re.I)
        for fig in set(DEMO_FIGURE_RE.findall(text)):
            seen.setdefault(fig, set()).add(p.name)
    repeated = sorted(((f, files) for f, files in seen.items() if len(files) >= min_files), key=lambda kv: -len(kv[1]))
    if not repeated:
        return [{"level": "PASS", "check": "Repeated demo figures", "id": "DC-036",
                 "detail": f"No figure repeated on {min_files}+ of {len(paths)} pages"}]
    listed = "; ".join(f"{f} on {len(files)} pages" for f, files in repeated[:4])
    return [{"level": "WARN", "check": "Repeated demo figures", "id": "DC-036",
             "detail": f"{listed}. Write content that belongs to each product"}]


SPEC_PAGE_RE = re.compile(r'<section class="page-view[^"]*" id="dc-page-4">.*?</section>|<dialog\b.*?</dialog>', re.S | re.I)


def check_repeated_copy(paths: list[Path], min_files: int = 5, min_chars: int = 25) -> list[dict]:
    """DC-037 across demos: a sentence shared by many products reads as one template in new colours.
    The engineering spec page and the specs drawer are left out, since their labels are meant to repeat."""
    seen = {}
    for p in paths:
        text = SPEC_PAGE_RE.sub("", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", p.read_text(encoding="utf-8", errors="ignore"),
                                           flags=re.S | re.I))
        for phrase in set(re.findall(r'data-en="([^"]{%d,})"' % min_chars, text)):
            seen.setdefault(phrase, set()).add(p.name)
    repeated = sorted(((s, files) for s, files in seen.items() if len(files) >= min_files), key=lambda kv: -len(kv[1]))
    if not repeated:
        return [{"level": "PASS", "check": "Repeated template copy", "id": "DC-037",
                 "detail": f"No sentence repeated on {min_files}+ of {len(paths)} demos"}]
    listed = "; ".join(f"'{html.unescape(s)[:48]}' on {len(files)} demos" for s, files in repeated[:3])
    return [{"level": "WARN", "check": "Repeated template copy", "id": "DC-037",
             "detail": f"{len(repeated)} sentence(s) shared: {listed}. Give each product its own brief (data/system-briefs.json)"}]


# Rules the old showcase breaks today. Its pages are rebuilt in ROADMAP-v2 W5; until then the
# findings are shown as IGNORED with that reason, never hidden. Remove an id here once its pages pass.
SHOWCASE_PENDING: dict[str, str] = {}  # empty since W5: every showcase page passes the anti-sameness rules


def _hold_pending(path: Path, issues: list[dict]) -> list[dict]:
    try:
        path.resolve().relative_to((SKILL_ROOT / "showcase").resolve())
    except ValueError:
        return issues
    out = []
    for it in issues:
        step = SHOWCASE_PENDING.get(it.get("id", ""))
        if step and it["level"] in ("WARN", "FAIL"):
            it = {**it, "level": "IGNORED", "detail": f"{it['detail']} (ignored: old showcase, redesign pending in ROADMAP-v2 {step})"}
        out.append(it)
    return out


def audit_ui_file(path: Path) -> list[dict]:
    issues = []
    if not path.exists():
        return [{"level": "FAIL", "check": "File exists", "detail": str(path)}]

    content = path.read_text(encoding="utf-8", errors="ignore")

    # 1. Reduced motion support
    if "prefers-reduced-motion" in content:
        issues.append({"level": "PASS", "check": "prefers-reduced-motion", "detail": "Supported"})
    else:
        issues.append({"level": "WARN", "check": "prefers-reduced-motion", "detail": "Missing @media (prefers-reduced-motion: reduce)"})

    # 2. Focus-visible accessibility
    if "focus-visible" in content:
        issues.append({"level": "PASS", "check": "focus-visible", "detail": "Keyboard focus ring styled"})
    elif OUTLINE_REMOVED_RE.search(content):
        issues.append({"level": "FAIL", "check": "focus-visible",
                       "detail": "The focus outline is removed (outline: none/0) with no :focus-visible replacement; "
                                 "keyboard users cannot see focus (WCAG 2.4.7)"})
    else:
        issues.append({"level": "WARN", "check": "focus-visible", "detail": "No :focus-visible rule detected"})

    # 3. Semantic CSS custom properties (:root)
    if ":root" in content and "--" in content:
        issues.append({"level": "PASS", "check": "CSS Design Tokens", "detail": ":root custom properties present"})
    else:
        issues.append({"level": "FAIL", "check": "CSS Design Tokens", "detail": "Missing :root CSS tokens"})

    # 4. AI Slop purple-blue gradient check
    if PURPLE_BLUE_GRAD_RE.search(content):
        issues.append({"level": "WARN", "check": "De-AI gradient check", "detail": "Detected cliché purple→blue gradient"})
    else:
        issues.append({"level": "PASS", "check": "De-AI gradient check", "detail": "No cliché purple→blue gradient"})

    # 5. Fake placeholder stats check
    slop_stats = AI_SLOP_STATS_RE.findall(content)
    if slop_stats:
        issues.append({"level": "WARN", "check": "De-AI copy check", "detail": f"Generic stats found: {set(slop_stats)}"})
    else:
        issues.append({"level": "PASS", "check": "De-AI copy check", "detail": "No fake 10K+/99.9% stats"})

    # 6. Disabled opacity: 0.5 anti-pattern
    if re.search(r":disabled\s*\{[^}]*opacity\s*:\s*0?\.5", content, re.S):
        issues.append({"level": "WARN", "check": "Disabled button pattern", "detail": "Found opacity: 0.5 on :disabled; prefer explicit state colors or aria-busy"})
    else:
        issues.append({"level": "PASS", "check": "Disabled button pattern", "detail": "Clean"})

    # 7. Touch-safe hover guard (@media (hover: hover))
    if "hover: hover" in content:
        issues.append({"level": "PASS", "check": "Touch-safe hover guard", "detail": "@media (hover: hover) present"})
    else:
        issues.append({"level": "WARN", "check": "Touch-safe hover guard", "detail": "Missing @media (hover: hover) guard for pointer-only hover states"})

    # 8. Raw hex leakage outside :root / [data-theme] inside every <style> block
    style_blocks = re.findall(r"<style[^>]*>(.*?)</style>", content, re.S | re.I)
    if style_blocks:
        css_body = re.sub(r":root\s*\{[^}]*\}", "", "\n".join(style_blocks), flags=re.S)
        css_body = re.sub(r"\[data-theme[^\]]*\]\s*\{[^}]*\}", "", css_body, flags=re.S)
        hex_leaks = len(RAW_HEX_RE.findall(css_body))
        if hex_leaks <= 5:
            issues.append({"level": "PASS", "check": "CSS token discipline", "detail": f"{hex_leaks} raw hex outside :root"})
        else:
            issues.append({"level": "WARN", "check": "CSS token discipline", "detail": f"{hex_leaks} raw hex values outside :root; move to CSS custom properties"})

    # 9. Check local relative image assets resolve cleanly (excluding <script> template strings)
    html_no_script = re.sub(r"<script[^>]*>.*?</script>", "", content, flags=re.S | re.I)
    broken_imgs = []
    for src in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html_no_script, re.I):
        if src.startswith(("http://", "https://", "data:")) or "${" in src:
            continue
        target = (path.parent / src).resolve()
        if not target.exists():
            broken_imgs.append(src)
    if broken_imgs:
        issues.append({"level": "FAIL", "check": "Local image assets", "detail": f"{len(broken_imgs)} broken paths: {broken_imgs[:3]}"})
    else:
        issues.append({"level": "PASS", "check": "Local image assets", "detail": "All local <img> paths verified"})

    # 10. Emoji used as UI icons (De-AI telltale #4), in markup and in scripts that build markup
    no_comments = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    no_comments = re.sub(r"<style[^>]*>.*?</style>", "", no_comments, flags=re.S | re.I)
    emoji = EMOJI_UI_RE.findall(no_comments)
    if emoji:
        sample = " ".join(sorted(set(emoji))[:8])
        issues.append({"level": "WARN", "check": "De-AI emoji icons", "detail": f"{len(emoji)} emoji found ({sample}); use one vector icon set"})
    else:
        issues.append({"level": "PASS", "check": "De-AI emoji icons", "detail": "No emoji used as icons"})

    # 11-12. Measured accessibility: WCAG contrast of the colour tokens, and tap-target sizes.
    if path.suffix.lower() == ".css":
        css_all, markup = content, ""
    else:
        css_all = "\n".join(style_blocks)
        markup = re.sub(r"<style[^>]*>.*?</style>", "", content, flags=re.S | re.I)
    contrast = check_contrast(css_all)
    literal_fails = check_literal_contrast(css_all, markup)
    if literal_fails:
        detail = "Literal colours: " + "; ".join(literal_fails[:4]) + (f" (+{len(literal_fails) - 4} more)" if len(literal_fails) > 4 else "")
        token_fail = next((i for i in contrast if i["level"] == "FAIL"), None)
        if token_fail:
            detail = token_fail["detail"] + "; " + detail
        contrast = [{"level": "FAIL", "check": "Colour contrast", "detail": detail}]
    # Text the page paints, resolved per element against its nearest background (not only token pairs).
    painted = check_painted_contrast(css_all, markup)
    if painted:
        worst = "FAIL" if any(level == "FAIL" for level, _ in painted) else "WARN"
        msgs = [m for _, m in sorted(painted, key=lambda lm: lm[0] != "FAIL")]
        detail = "Painted text: " + "; ".join(msgs[:4]) + (f" (+{len(msgs) - 4} more)" if len(msgs) > 4 else "")
        prior = next((i for i in contrast if i["level"] in ("FAIL", "WARN")), None)
        level = "FAIL" if worst == "FAIL" or (prior and prior["level"] == "FAIL") else "WARN"
        contrast = [{"level": level, "check": "Colour contrast", "detail": (prior["detail"] + "; " if prior else "") + detail}]
    issues.extend(contrast)
    issues.extend(check_tap_targets(css_all, markup))

    # 13. Arabic / RTL rules (only for pages whose <html> is Arabic or RTL).
    issues.extend(check_rtl(content, css_all))

    # 14. Layout and copy rules.
    issues.extend(check_layout_rules(css_all, markup))

    # 15. Names and structure for screen readers (HTML only).
    if markup:
        issues.extend(check_markup_a11y(markup))
    issues.extend(check_field_text_size(css_all, markup))

    # 16. Colour proportion and Arabic size (60/30/10 and 1.05-1.20 only warn).
    issues.extend(check_colour_rules(css_all, markup))

    # 17. Signature and anti-sameness (references/19): WARN in product screens, FAIL on landing/brand pages.
    kind = _page_kind(content)
    issues.extend(check_signature(path, content, kind))
    if markup:
        issues.extend(check_identical_cards(markup, kind))
        issues.extend(check_hero_stats_eyebrows(css_all, markup, kind))
    issues.extend(check_default_typeface(css_all, kind))
    issues.extend(check_uniform_radius(css_all, kind))
    issues.extend(check_default_taste(css_all))

    return _hold_pending(path, apply_ignores(issues, content))


def apply_ignores(issues: list[dict], content: str) -> list[dict]:
    """Tag each finding with its rule id and honour `dc-ignore DC-xxx: reason` comments in the file."""
    reasons, bare = {}, set()
    for rid, reason in IGNORE_RE.findall(content):
        rid = rid.upper()
        if reason and reason.strip():
            reasons[rid] = reason.strip()
        else:
            bare.add(rid)
    out = []
    for it in issues:
        rid = RULE_ID.get(it["check"])
        if rid:
            it = {**it, "id": rid}
            if it["level"] in ("WARN", "FAIL") and rid in reasons:
                it = {**it, "level": "IGNORED", "detail": f"{it['detail']} (ignored: {reasons[rid]})"}
        out.append(it)
    for rid in sorted(bare - set(reasons)):
        out.append({"level": "WARN", "check": "Ignore without reason", "id": rid,
                    "detail": f"dc-ignore {rid} has no reason after a colon, so it is not honoured"})
    return out


FAIL_COST, WARN_COST = 15, 4  # the same weights evals/run_eval.py uses


def quality_score(issues: list[dict]) -> int:
    """0-100: 100 minus 15 per failure and 4 per warning, floored at 0. Rule breaks only, not taste."""
    fails = sum(1 for it in issues if it["level"] == "FAIL")
    warns = sum(1 for it in issues if it["level"] == "WARN")
    return max(0, 100 - FAIL_COST * fails - WARN_COST * warns)


def print_report(title: str, issues: list[dict], compact: bool = False) -> int:
    fails = sum(1 for it in issues if it["level"] == "FAIL")
    warns = sum(1 for it in issues if it["level"] == "WARN")
    ignored = sum(1 for it in issues if it["level"] == "IGNORED")
    passes = len(issues) - fails - warns - ignored
    extra = f", {ignored} IGNORED" if ignored else ""
    if compact and not fails and not warns:
        print(f"[OK] {title}: {passes} PASS{extra}, score 100")
        return 0
    print(f"\n=== {title} ===")
    for it in issues:
        rid = f"{it['id']} " if it.get("id") else ""
        print(f"  [{it['level']:4s}] {rid}{it['check']}: {it['detail']}")
    print(f"Summary: {passes} PASS, {warns} WARN, {fails} FAIL{extra}, score {quality_score(issues)}/100")
    return fails


def github_annotations(results: list[tuple[str, list[dict]]]) -> str:
    """`::error` / `::warning` lines that GitHub Actions turns into annotations on the files."""
    def esc(value: str, prop: bool = False) -> str:
        value = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        return value.replace(":", "%3A").replace(",", "%2C") if prop else value
    lines = []
    for path, issues in results:
        for it in issues:
            if it["level"] not in ("WARN", "FAIL"):
                continue
            kind = "error" if it["level"] == "FAIL" else "warning"
            title = f"{it.get('id', 'DC-SKILL')} {it['check']}"
            lines.append(f"::{kind} file={esc(path, True)},title={esc(title, True)}::{esc(it['detail'])}")
    return "\n".join(lines)


def sarif_report(results: list[tuple[str, list[dict]]]) -> dict:
    """SARIF 2.1.0 for GitHub code scanning and other SARIF viewers."""
    rules = [{"id": rid, "name": check.replace(" ", ""), "shortDescription": {"text": desc},
              "helpUri": "https://github.com/Amrsh007/design-craft/blob/main/references/04-de-ai-audit-checklist.md"}
             for rid, check, desc in RULES]
    out = []
    for path, issues in results:
        for it in issues:
            if it["level"] not in ("WARN", "FAIL") or not it.get("id"):
                continue
            out.append({"ruleId": it["id"], "level": "error" if it["level"] == "FAIL" else "warning",
                        "message": {"text": f"{it['check']}: {it['detail']}"},
                        "locations": [{"physicalLocation": {"artifactLocation": {"uri": path}}}]})
    return {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0",
            "runs": [{"tool": {"driver": {"name": "design-craft validate_ui", "informationUri": "https://github.com/Amrsh007/design-craft",
                                          "rules": rules}}, "results": out}]}


def collect_ui_paths(targets: list[str]) -> list[Path]:
    paths = []
    for target in targets:
        p = Path(target)
        if p.is_dir():
            paths += sorted(q for q in p.rglob("*") if q.suffix.lower() in (".html", ".htm", ".css")
                            and "node_modules" not in q.parts)
        else:
            paths.append(p)
    return paths


def use_utf8_output() -> None:
    """Windows pipes default to cp1252, which cannot print the arrows and emoji in these reports."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    use_utf8_output()
    parser = argparse.ArgumentParser(description="Deterministic validator for design-craft skill and UI files")
    parser.add_argument("--skill", action="store_true", help="Validate SKILL.md and skill folder")
    parser.add_argument("--ui", action="append", default=[], help="HTML/CSS file or folder to audit (repeatable)")
    parser.add_argument("--format", choices=["text", "json", "github", "sarif"], default="text", help="Output format")
    parser.add_argument("--rules", action="store_true", help="List the UI rule ids and exit")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings too, not only on failures")
    parser.add_argument("--output", help="Write json/sarif output to this file instead of stdout")
    parser.add_argument("--all", action="store_true", help="Validate skill and every showcase page (hubs, demos, arabic/, library/)")
    args = parser.parse_args()

    if args.rules:
        for rid, check, desc in RULES:
            print(f"{rid}  {check}: {desc}")
        return

    if args.format != "text":
        results = []
        if args.skill or args.all:
            results.append(("SKILL.md", validate_skill() + check_hygiene()))
        targets = list(args.ui)
        if args.all:
            targets.append(str(SKILL_ROOT / "showcase"))
        for p in collect_ui_paths(targets):
            results.append((p.as_posix(), audit_ui_file(p)))
        bad_levels = ("FAIL", "WARN") if args.strict else ("FAIL",)
        fails = sum(1 for _, issues in results for it in issues if it["level"] in bad_levels)
        if args.format == "json":
            text = json.dumps([{"file": f, "score": quality_score(i), "issues": i} for f, i in results],
                              indent=2, ensure_ascii=False)
        elif args.format == "github":
            text = github_annotations(results)
        else:
            text = json.dumps(sarif_report(results), indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(text + "\n", encoding="utf-8")
        else:
            print(text)
        sys.exit(1 if fails else 0)

    total_fails = 0
    warn_count = 0
    if args.skill or args.all or (not args.ui):
        total_fails += print_report("Skill Engineering Audit", validate_skill() + check_hygiene())

    ui_paths = list(collect_ui_paths(args.ui))
    if len(ui_paths) > 2:
        figures = check_repeated_figures([p for p in ui_paths if p.suffix.lower() in (".html", ".htm")])
        warn_count += sum(1 for it in figures if it["level"] == "WARN")
        print_report("Pages: repeated demo figures", figures, compact=True)
    for p in ui_paths:
        issues = audit_ui_file(p)
        warn_count += sum(1 for it in issues if it["level"] == "WARN")
        total_fails += print_report(f"UI Audit: {p}", issues, compact=len(args.ui) > 1 or Path(args.ui[0]).is_dir())

    if args.all:
        showcase_dir = SKILL_ROOT / "showcase"
        if showcase_dir.exists():
            # Hub pages, the 35 multi-page demos and the Arabic-first demos.
            pages = (sorted(showcase_dir.glob("*.html")) + sorted((showcase_dir / "demos").glob("*.html"))
                     + sorted((showcase_dir / "arabic").glob("*.html"))
                     + sorted((showcase_dir / "library").glob("*.html"))
                     + sorted((showcase_dir / "intelligence").glob("*.html"))
                     + sorted((showcase_dir / "study").glob("*.html")))
            print()
            for page in pages:
                rel = page.relative_to(showcase_dir).as_posix()
                total_fails += print_report(f"Showcase Audit: {rel}", audit_ui_file(page), compact=True)
            demos = sorted((showcase_dir / "demos").glob("*.html"))
            if demos:
                figures = _hold_pending(demos[0], check_repeated_figures(demos))
                total_fails += print_report("Showcase Audit: repeated demo figures", figures, compact=True)
                copy = _hold_pending(demos[0], check_repeated_copy(demos))
                total_fails += print_report("Showcase Audit: repeated template copy", copy, compact=True)

    sys.exit(1 if total_fails > 0 or (args.strict and warn_count) else 0)


if __name__ == "__main__":
    main()
