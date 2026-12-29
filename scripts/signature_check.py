#!/usr/bin/env python3
"""
Signature check: does a page have its own character, or is it a generic template in new colours?

  python3 scripts/signature_check.py page.html                 # one page: generic score + signature evidence
  python3 scripts/signature_check.py page.html --swap other.html   # swap test: same page built from another palette source
  python3 scripts/signature_check.py page.html --swap copy.html --control   # colours-only control (references/19 §5)

One page: the page's sections are reduced to shapes (nav, hero, form, stat strip, run of three cards,
pricing tiers, quotes, FAQ, table, chart, prose) and compared with a few generic templates (SaaS landing,
admin dashboard, portfolio, docs). The page is also searched for the signature decisions of
references/19-signature.md, and each one counts only when the CSS and markup build it, never because of a
class name or an attribute alone:

- proportion: a heritage ratio in an aspect-ratio, between two adjacent grid tracks, or as the step of a
  spacing or type scale;
- layout pattern: an element named for a heritage layout (bands, registers, ablaq, field-border,
  quadrants, medallion, ma-space, tatami, kente-strips) whose CSS has that layout's structure;
- motif: a named motif (data-motif, a geometry_svg.py pattern class, girih, zellige, geometry-star) on a
  visible element that draws it (inline SVG shapes, a CSS gradient or image, a mask, a clip-path shape,
  a border-image or concentric rings);
- more than one radius step, and a typeface that is not a default.

Swap test: two builds of the same design from two palette sources. If everything except the colours is
the same (structure, fonts, radii, ratios, layout, motif), the design has no signature yet. With
--control the second file is a colours-only copy and the expected result is the opposite: nothing but
colour changed, so every piece of evidence lives in the structure.

Exit code 1 when the page looks generic, the swap test finds only colour changes, or a control differs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_ui as vu  # noqa: E402

GENERIC_TEMPLATES = {
    "SaaS landing": ["hero", "stats", "cards", "cards", "tiers", "quotes", "faq", "cta"],
    "Admin dashboard": ["nav", "stats", "chart", "table", "cards"],
    "Portfolio grid": ["hero", "cards", "cards", "cta"],
    "Docs home": ["hero", "cards", "prose", "cards"],
}
# Heritage layouts (references/18 §2) by the class names that announce them. A name alone proves nothing:
# each one is checked against the structure its CSS builds (LAYOUT_RULES below).
LAYOUT_NAMES = {
    "bands": r"bands?",
    "registers": r"registers?",
    "ablaq": r"ablaq",
    "field-border": r"field-border|field-and-border",
    "quadrants": r"quadrants?|chahar-bagh",
    "medallion": r"medallion",
    "ma-space": r"ma-space",
    "tatami": r"tatami",
    "kente-strips": r"kente-strips?|weave-strips?",
}
LAYOUT_RULES = {
    "bands": "full-width sections stacked one under another, with alternating grounds or a rule between bands",
    "registers": "horizontal rows stacked one under another, with a rule (border or <hr>) between them",
    "ablaq": "alternating light and dark courses: a striped gradient, or children whose grounds alternate",
    "field-border": "an inner field inside a patterned or double-ruled frame",
    "quadrants": "a 2x2 grid, or four areas around a centre (grid-template-areas)",
    "medallion": "a centred emblem: a round or radial shape that is centred, or a middle track set off from two equal sides",
    "ma-space": "deliberate empty space: content kept off one track, or a wide empty margin on one side",
    "tatami": "mats in a module: a grid where one item spans two cells, or a ruled mat grid",
    "kente-strips": "narrow strips side by side: many narrow columns, or vertical stripes",
}
# A named motif: geometry_svg.py tile classes, data-motif, or a motif class. The name must be backed by drawing.
MOTIF_CLASS_RE = re.compile(r"^(?:pattern-(?:6|8|10|12)-(?:hex|square)|girih|zellige|geometry-(?:star|tile))$", re.I)
PATTERN_CLASS_RE = re.compile(r"\.pattern-(?:6|8|10|12)-(?:hex|square)(?![\w-])", re.I)
SVG_SHAPES = {"pattern", "path", "polygon", "polyline", "circle", "ellipse", "rect", "line", "use"}
# Ratios from references/18 §1: 2:3, 3:4, 1:2, 1:√2, golden. Screen defaults (16:9, 16:10, 4:3, 1:1) and the
# default 1.25 type scale (references/02) are not a chosen proportion.
HERITAGE_RATIOS = {2 / 3: "2:3", 3 / 4: "3:4", 1 / 2: "1:2", 1 / 2 ** 0.5: "1:√2", 1 / 1.618: "golden"}
SCALE_GROUP_SKIP_RE = re.compile(r"^--(?:r|radius|rad|z|zi|z-index|op|opacity|o|dur|duration|ease|delay|w|bw|border)$", re.I)
STATE_PSEUDO = {"hover", "focus", "active", "focus-visible", "focus-within", "checked", "disabled", "target", "visited",
                "invalid", "valid", "placeholder-shown", "empty", "open", "popover-open", "modal", "indeterminate"}
COLOR_TOKEN_RE = re.compile(r"#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch|hwb|color-mix|color)\([^()]*(?:\([^()]*\)[^()]*)*\)|"
                            r"\bvar\(--[\w-]+\)|\btransparent\b|\bcurrentcolor\b|\b(?:black|white)\b", re.I)


# --- a small CSS engine: rules, selectors, cascade per media context --------------------------------
def _split_top(text: str, sep: str) -> list[str]:
    """Split on a separator character outside parentheses, brackets and strings."""
    out, depth, quote, buf = [], 0, "", []
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = ""
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif ch == sep and depth == 0:
            out.append("".join(buf))
            buf = []
            continue
        buf.append(ch)
    out.append("".join(buf))
    return out


def _block_end(css: str, start: int) -> int:
    """Index of the brace that closes the block whose '{' is at start."""
    depth, quote, i = 0, "", start
    while i < len(css):
        ch = css[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(css)


def _decls(text: str) -> list[tuple[str, str]]:
    out = []
    for part in _split_top(text, ";"):
        if ":" in part:
            prop, value = part.split(":", 1)
            prop = prop.strip().lower()
            if prop:
                out.append((prop, re.sub(r"\s*!important\s*$", "", value.strip(), flags=re.I)))
    return out


class Compound:
    __slots__ = ("tag", "classes", "ids", "attrs", "pseudos", "element", "raw")

    def __init__(self, raw: str):
        self.raw = raw
        self.element = ""
        m = re.search(r"::?(before|after)\b", raw, re.I)
        if m:
            self.element = m.group(1).lower()
            raw = raw[:m.start()] + raw[m.end():]
        self.pseudos = re.findall(r":([\w-]+)(\([^()]*(?:\([^()]*\)[^()]*)*\))?", raw)
        bare = re.sub(r":[\w-]+(\([^()]*(?:\([^()]*\)[^()]*)*\))?", "", raw)
        self.attrs = [(a.lower(), (v or "").strip().strip("\"'")) for a, v in
                      re.findall(r"\[\s*([\w-]+)\s*(?:[~|^$*]?=\s*([^\]]+))?\]", bare)]
        bare = re.sub(r"\[[^\]]*\]", "", bare)
        self.classes = set(re.findall(r"\.([\w-]+)", bare))
        self.ids = set(re.findall(r"#([\w-]+)", bare))
        t = re.match(r"[a-zA-Z][\w-]*|\*", bare)
        self.tag = t.group(0).lower() if t else ""

    def specificity(self) -> int:
        tags = 1 if self.tag and self.tag != "*" else 0
        pseudo = sum(1 for p, _ in self.pseudos if p.lower() not in ("where", "is", "not"))
        return len(self.ids) * 100 + (len(self.classes) + len(self.attrs) + pseudo) * 10 + tags + (1 if self.element else 0)


class Selector:
    __slots__ = ("compounds", "combinators", "spec", "text")

    def __init__(self, text: str):
        self.text = text.strip()
        self.compounds, self.combinators = [], []
        pending = " "
        for p in _split_selector(self.text):
            if p in (">", "+", "~", " "):
                pending = p if p != " " or pending == " " else pending
                continue
            if self.compounds:
                self.combinators.append(pending)
            self.compounds.append(Compound(p))
            pending = " "
        if not self.compounds:
            self.compounds.append(Compound("#none-never"))
        self.spec = sum(c.specificity() for c in self.compounds)

    @property
    def last(self) -> Compound:
        return self.compounds[-1]


def _split_selector(text: str) -> list[str]:
    """Compounds and combinators of one selector, ignoring spaces inside (), [] and strings."""
    out, buf, depth, quote = [], [], 0, ""
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = ""
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if depth == 0 and (ch.isspace() or ch in ">+~"):
            if buf:
                out.append("".join(buf))
                buf = []
            out.append(" " if ch.isspace() else ch)
            continue
        buf.append(ch)
    if buf:
        out.append("".join(buf))
    return out


class Rule:
    __slots__ = ("selectors", "decls", "media", "order", "text")

    def __init__(self, selector_text, decls, media, order):
        self.text = selector_text.strip()
        self.selectors = [Selector(s) for s in _split_top(self.text, ",") if s.strip()]
        self.decls, self.media, self.order = decls, media, order


def parse_css(css: str) -> list[Rule]:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules: list[Rule] = []

    def walk(text: str, media: str | None):
        i = 0
        while i < len(text):
            brace = text.find("{", i)
            if brace < 0:
                break
            head = text[i:brace].strip()
            if ";" in head:  # @import/@charset or a stray declaration before the rule
                head = head.rsplit(";", 1)[1].strip()
            end = _block_end(text, brace)
            body = text[brace + 1:end]
            if head.startswith("@"):
                name = re.match(r"@([\w-]+)", head)
                name = name.group(1).lower() if name else ""
                if name in ("media", "supports", "layer", "container", "document", "scope"):
                    cond = head[len(name) + 1:].strip()
                    walk(body, " and ".join(x for x in (media, cond) if x) if name == "media" else media)
            elif head:
                rules.append(Rule(head, _decls(body), media, len(rules)))
            i = end + 1

    walk(css, None)
    return rules


def _nth(expr: str, index: int) -> bool:
    expr = expr.strip().lower().replace(" ", "")
    if expr == "even":
        a, b = 2, 0
    elif expr == "odd":
        a, b = 2, 1
    else:
        m = re.fullmatch(r"([+-]?\d*)n([+-]\d+)?", expr)
        if m:
            a = int(m.group(1)) if m.group(1) not in ("", "+", "-") else (-1 if m.group(1) == "-" else 1)
            b = int(m.group(2) or 0)
        elif re.fullmatch(r"[+-]?\d+", expr):
            return index == int(expr)
        else:
            return True
    if a == 0:
        return index == b
    return (index - b) % a == 0 and (index - b) // a >= 0


class Page:
    """Markup tree + style rules, with enough of the cascade to read what an element really gets."""

    def __init__(self, css: str, markup: str):
        self.rules = parse_css(css)
        self.root = vu._tree(markup)
        self.parent: dict[int, object] = {}
        for n in self.root.walk():
            for c in n.children:
                self.parent[id(c)] = n
        self.vars: dict[str, str] = {}
        for r in self.rules:  # the first value wins, so a theme override later on does not hide the base value
            for prop, value in r.decls:
                if prop.startswith("--"):
                    self.vars.setdefault(prop, value)
        self.contexts = [None] + sorted({r.media for r in self.rules if r.media})
        self._cache: dict = {}

    # values
    def resolve(self, value: str, depth: int = 0) -> str:
        if depth > 6 or "var(" not in value:
            return value

        def sub(m):
            name, fallback = m.group(1), (m.group(2) or "").lstrip(", ").strip()
            return self.vars.get(name, fallback)
        return self.resolve(re.sub(r"var\(\s*(--[\w-]+)\s*(,[^()]*(?:\([^()]*\)[^()]*)*)?\)", sub, value), depth + 1)

    # matching
    def kids(self, node) -> list:
        return [c for c in node.children if c.tag and not c.tag.startswith("#")]

    def _match(self, comp: Compound, node) -> bool:
        if node.tag.startswith("#"):
            return False
        if comp.tag and comp.tag != "*" and comp.tag != node.tag:
            return False
        if not comp.classes <= set(node.cls.split()):
            return False
        if comp.ids and node.attrs.get("id", "") not in comp.ids:
            return False
        for attr, val in comp.attrs:
            if attr not in node.attrs or (val and attr not in ("dir", "lang") and val not in node.attrs[attr]):
                return False
        for name, arg in comp.pseudos:
            name = name.lower()
            if name in STATE_PSEUDO:
                return False
            if name == "root" and node.tag != "html":
                return False
            if name in ("nth-child", "nth-of-type", "first-child", "last-child", "only-child", "nth-last-child"):
                parent = self.parent.get(id(node))
                sibs = self.kids(parent) if parent else [node]
                if name == "nth-of-type":
                    sibs = [s for s in sibs if s.tag == node.tag]
                idx = next((i for i, s in enumerate(sibs) if s is node), 0) + 1
                if name == "first-child" and idx != 1 or name == "last-child" and idx != len(sibs):
                    return False
                if name == "only-child" and len(sibs) != 1:
                    return False
                if name in ("nth-child", "nth-of-type") and not _nth((arg or "()")[1:-1], idx):
                    return False
                if name == "nth-last-child" and not _nth((arg or "()")[1:-1], len(sibs) - idx + 1):
                    return False
        return bool(comp.tag or comp.classes or comp.ids or comp.attrs or comp.pseudos)

    def targets(self, sel: Selector, node, element: str = "") -> bool:
        if sel.last.element != element or not self._match(sel.last, node):
            return False
        return self._ancestors_match(sel, len(sel.compounds) - 2, node)

    def _ancestors_match(self, sel: Selector, i: int, node) -> bool:
        if i < 0:
            return True
        comb, comp = sel.combinators[i], sel.compounds[i]
        if comb in ("+", "~"):  # siblings: accept any earlier sibling that matches
            parent = self.parent.get(id(node))
            for s in (self.kids(parent) if parent else []):
                if s is node:
                    break
                if self._match(comp, s) and self._ancestors_match(sel, i - 1, s):
                    return True
            return False
        up = self.parent.get(id(node))
        while up is not None:
            if self._match(comp, up) and self._ancestors_match(sel, i - 1, up):
                return True
            if comb == ">":
                return False
            up = self.parent.get(id(up))
        return False

    def style(self, node, ctx=None, element: str = "") -> dict:
        """The declarations that win for node (or its ::before/::after) in one media context."""
        key = (id(node), ctx, element)
        if key in self._cache:
            return self._cache[key]
        hits = []
        for r in self.rules:
            if r.media is not None and r.media != ctx:
                continue
            spec = max((s.spec for s in r.selectors if self.targets(s, node, element)), default=-1)
            if spec >= 0:
                hits.append((spec, r.order, r))
        out: dict = {}
        for _, _, r in sorted(hits, key=lambda h: (h[0], h[1])):
            for prop, value in r.decls:
                out[prop] = self.resolve(value)
        if not element:
            for prop, value in _decls(node.attrs.get("style", "")):
                out[prop] = self.resolve(value)
        self._cache[key] = out
        return out

    def styles(self, node, element: str = "", wide_only: bool = False):
        """(context, style) for every media context; wide_only drops contexts that only apply to narrow screens."""
        for ctx in self.contexts:
            if ctx and re.search(r"print|prefers-reduced|forced-colors|prefers-contrast", ctx):
                continue
            if wide_only and ctx and re.search(r"max-width", ctx) and not re.search(r"min-width", ctx):
                continue
            yield ctx, self.style(node, ctx, element)

    def visible(self, node) -> bool:
        n = node
        while n is not None:
            if "hidden" in n.attrs or re.search(r"display\s*:\s*none", n.attrs.get("style", ""), re.I) or \
                    re.search(r"(?:^|\s)(?:visually-hidden|sr-only)(?:\s|$)", n.cls) or n.tag == "template":
                return False
            n = self.parent.get(id(n))
        return True


# --- proportion ----------------------------------------------------------------------------------
def _px(value: str):
    m = re.fullmatch(r"\s*(-?\d*\.?\d+)\s*(px|rem|em)?\s*", value or "")
    if not m:
        return None
    n = float(m.group(1))
    return n * 16 if m.group(2) in ("rem", "em") else n


def _tracks(value: str) -> list[str]:
    """Grid track tokens with repeat(n, …) expanded; repeat(auto-fit|auto-fill, …) stays one 'auto:' token."""
    value = re.sub(r"\[[^\]]*\]", " ", value or "").strip()
    if not value or value in ("none", "auto", "subgrid", "inherit", "initial"):
        return []
    out = []
    for tok in _split_top(value, " "):
        tok = tok.strip()
        if not tok:
            continue
        m = re.fullmatch(r"repeat\(\s*(\d+|auto-fit|auto-fill)\s*,(.*)\)", tok, re.S)
        if m and m.group(1).isdigit():
            out += _tracks(m.group(2)) * int(m.group(1))
        elif m:
            out.append("auto:" + m.group(2).strip())
        else:
            out.append(tok)
    return out


def _fr(tok: str):
    m = re.fullmatch(r"(?:minmax\(\s*[^,]+,\s*)?(\d*\.?\d+)fr\)?", tok.strip())
    return float(m.group(1)) if m else None


def _ratio_name(a: float, b: float):
    if not a or not b:
        return None
    lo, hi = sorted((a, b))
    if (lo, hi) in ((9.0, 16.0), (10.0, 16.0)):
        return None  # screen formats, not a chosen proportion
    r = lo / hi
    return next((name for h, name in HERITAGE_RATIOS.items() if abs(r - h) / h < 0.02), None)


def _heritage_ratio(value: str) -> bool:
    """True when an aspect-ratio, or any two adjacent fr tracks of a grid, use a heritage ratio (within 2%)."""
    if "fr" in value:
        frs = [_fr(t) for t in _tracks(value)]
        return any(a and b and _ratio_name(a, b) for a, b in zip(frs, frs[1:]))
    nums = [float(n) for n in re.findall(r"\d*\.?\d+", value)]
    if len(nums) == 1:
        nums.append(1.0)
    return len(nums) == 2 and bool(_ratio_name(*nums))


def _scale_prefix(name: str) -> str:
    if re.fullmatch(r"--[a-zA-Z]+\d+", name):          # --s1, --space3
        return re.sub(r"\d+$", "", name)
    if re.fullmatch(r"--[\w]+(?:-[\w]+)+", name):       # --t-h1, --space-3, --fs-body
        return name.rsplit("-", 1)[0]
    return name


def _scales(page: Page) -> list[str]:
    """Spacing or type scales (custom properties of one prefix) whose steps keep one heritage ratio."""
    groups: dict = {}
    for name, value in page.vars.items():
        px = _px(page.resolve(value))
        prefix = _scale_prefix(name)
        if px is None or px <= 0 or prefix == name or SCALE_GROUP_SKIP_RE.match(prefix):
            continue
        groups.setdefault(prefix, set()).add(round(px, 2))
    found = []
    for prefix, members in sorted(groups.items()):
        values = sorted(members)
        if len(values) < 3:
            continue
        steps = [b / a for a, b in zip(values, values[1:])]
        best = Counter(n for n in (_ratio_name(1.0, s) for s in steps) if n)
        if best:
            name, hits = best.most_common(1)[0]
            if hits >= 2 and hits >= 0.6 * len(steps):
                found.append(f"{prefix} scale {name} ({'·'.join(f'{v:g}' for v in values)}px)")
    return found


def proportion(page: Page) -> list[str]:
    found = set()
    for r in page.rules:
        for prop, value in r.decls:
            value = page.resolve(value)
            if prop == "aspect-ratio" and _heritage_ratio(value):
                found.add(re.sub(r"\s", "", value))
            elif prop in ("grid-template-columns", "grid-template-rows") and "fr" in value and _heritage_ratio(value):
                found.add(re.sub(r"\s+", " ", value.strip()))
    return sorted(found) + _scales(page)


# --- motif ---------------------------------------------------------------------------------------
def _draws(style: dict):
    """What a style draws on its box, if anything: the evidence of a CSS-built motif."""
    for prop in ("background-image", "background", "mask", "mask-image", "-webkit-mask", "-webkit-mask-image",
                 "border-image", "border-image-source"):
        v = style.get(prop, "")
        if re.search(r"gradient\(|url\(", v, re.I):
            return f"{prop} {'image' if 'url(' in v else 'gradient'}"
    if re.search(r"^\s*(?:polygon|path|circle|ellipse)\(", style.get("clip-path", ""), re.I):
        return "clip-path shape"
    rings = [s for s in _split_top(style.get("box-shadow", ""), ",")
             if re.match(r"\s*(?:inset\s+)?0(?:px)?\s+0(?:px)?\s+0(?:px)?\s+\d", s)]
    if len(rings) >= 2:
        return "concentric rings"
    return None


def _svg_draws(node) -> bool:
    return node.tag == "svg" and any(d.tag in SVG_SHAPES for d in node.walk() if d is not node)


def _node_draws(page: Page, node):
    for d in node.walk():
        if d.tag.startswith("#"):
            continue
        if _svg_draws(d):
            return "inline SVG shapes"
        if d.tag == "img" and re.search(r"\.svg\b|data:image/svg", d.attrs.get("src", ""), re.I):
            return "SVG image"
        for element in ("", "before", "after"):
            for _, st in page.styles(d, element):
                if element and "content" not in st:
                    continue
                what = _draws(st)
                if what:
                    return what + (f" on ::{element}" if element else "")
    return None


def _label(node) -> str:
    return node.attrs.get("data-motif") or next((c for c in node.cls.split() if MOTIF_CLASS_RE.match(c)), "")


def _where(node) -> str:
    return f"{node.tag}{'.' + '.'.join(node.cls.split()[:2]) if node.cls.split() else ''}"


def motifs(page: Page) -> tuple[list[str], list[str]]:
    """(drawn motifs, named motifs that did not count and why)."""
    found, rejected, inside = [], [], set()
    # geometry_svg.py tile rules: every selector of the rule draws the tile, named or not
    tile_rules = [r for r in page.rules if PATTERN_CLASS_RE.search(r.text) and _draws(dict(r.decls))]
    for node in page.root.walk():
        if node.tag.startswith("#"):
            continue
        if id(node) in inside:
            continue
        label = _label(node)
        if not label:
            for r in tile_rules:
                hit = next((el for el in ("", "before", "after") if any(page.targets(s, node, el) for s in r.selectors)), None)
                if hit is not None and page.visible(node):
                    tile = PATTERN_CLASS_RE.search(r.text).group(0)[1:]
                    found.append(f"{tile} ({_where(node)}{'::' + hit if hit else ''}: geometry_svg tile)")
                    break
            continue
        if not page.visible(node):
            rejected.append(f"{label} on {_where(node)}: the element is hidden")
            continue
        what = _node_draws(page, node)
        if what:
            found.append(f"{label} ({_where(node)}: {what})")
            inside.update(id(d) for d in node.walk())
        else:
            rejected.append(f"{label} on {_where(node)}: named but nothing is drawn "
                            "(no SVG shape, gradient, image, mask, clip-path shape or rings)")
    return sorted(set(found)), sorted(set(rejected))


# --- layout --------------------------------------------------------------------------------------
def _layout_kind(cls: str) -> list[str]:
    kinds = []
    for part in cls.split("--"):
        for kind, pattern in LAYOUT_NAMES.items():
            if re.fullmatch(pattern, part, re.I) and kind not in kinds:
                kinds.append(kind)
    return kinds


def _none(value: str) -> bool:
    return not value or bool(re.match(r"\s*(?:0(?:px)?|none)\b", value))


def _columns(st: dict) -> int:
    """How many columns a box lays its children in (grid tracks, or a row of flex items)."""
    display = st.get("display", "")
    if "grid" in display:
        areas = re.findall(r"[\"']([^\"']+)[\"']", st.get("grid-template-areas", ""))
        if areas:
            return max(len(a.split()) for a in areas)
        tracks = _tracks(st.get("grid-template-columns", ""))
        if any(t.startswith("auto:") for t in tracks):
            return 99
        return max(1, len(tracks))
    if "flex" in display and not re.search(r"column", st.get("flex-direction", "") + st.get("flex-flow", "")):
        return 99
    return 1


def _stacked(page: Page, parent, members) -> tuple[bool, str]:
    if parent is None or len(members) < 2:
        return True, ""
    for ctx, st in page.styles(parent, wide_only=True):
        cols = _columns(st)
        if cols >= 2:
            where = "a row" if cols == 99 else f"{cols} columns"
            return False, f"they sit side by side ({where} on {_where(parent)}{' at ' + ctx if ctx else ''})"
    return True, ""


def _has_rule(st: dict) -> bool:
    for prop in ("border-block-start", "border-block-end", "border-top", "border-bottom", "border-block", "border"):
        v = st.get(prop, "")
        if v and not _none(v) and "transparent" not in v and re.search(r"\d", v):
            return True
    bg = st.get("background", "") + " " + st.get("background-image", "")
    return bool(re.search(r"gradient\(", bg) and re.search(r"/\s*100%\s+\d+px|no-repeat", bg + st.get("background-size", "")))


def _ground(st: dict) -> str:
    return re.sub(r"\s+", " ", (st.get("background-color") or st.get("background", "")).strip().lower())


def _alternates(page: Page, nodes) -> bool:
    grounds = [_ground(page.style(n)) for n in nodes]
    return len(nodes) >= 2 and len(set(grounds)) >= 2 and all(a != b for a, b in zip(grounds, grounds[1:]))


def _separated(page: Page, nodes) -> bool:
    """A rule between consecutive rows: a border on the rows, an <hr> next to them, or a rule on ::before/::after."""
    for n in nodes:
        if _has_rule(page.style(n)):
            return True
        for element in ("before", "after"):
            pst = page.style(n, None, element)
            if "content" in pst and (_has_rule(pst) or _draws(pst) or pst.get("background")):
                return True
        kids = page.kids(n)
        if kids and (kids[0].tag == "hr" or kids[-1].tag == "hr"):
            return True
        parent = page.parent.get(id(n))
        sibs = page.kids(parent) if parent else []
        i = next((k for k, s in enumerate(sibs) if s is n), 0)
        if any(s.tag == "hr" for s in sibs[max(0, i - 1):i + 2]):
            return True
    return False


def _common_ancestor(page: Page, nodes):
    def chain(n):
        out = []
        while n is not None:
            out.append(n)
            n = page.parent.get(id(n))
        return out
    others = [{id(x) for x in chain(n)} for n in nodes[1:]]
    return next((a for a in chain(nodes[0]) if all(id(a) in o for o in others)), None)


def _rows_layout(page: Page, node, named, kind: str) -> tuple[bool, str]:
    """bands and registers: stacked rows (the element's children, or several elements of that name)."""
    if len(named) >= 2:
        rows = named
        parent = _common_ancestor(page, rows)
    else:
        rows, parent = page.kids(node), node
        if kind == "bands" and any(_stripes(st.get("background", "") + st.get("background-image", ""), "horizontal")
                                   for _, st in page.styles(node)):
            return True, "bands of alternating ground drawn across the element (horizontal stripes)"
        if len(rows) < 3:
            return False, f"only one element named {kind}, and it does not hold three stacked rows"
    if parent is not None and parent not in rows:  # the rows' common parent lays them out
        ok, why = _stacked(page, parent, rows)
        if not ok:
            return False, why
    if kind == "bands" and _alternates(page, rows):
        return True, "stacked bands with alternating grounds"
    if _separated(page, rows):
        return True, f"stacked {kind} with a rule between them"
    if kind == "bands":
        return False, "stacked, but no alternating ground and no rule between the bands"
    return False, "stacked, but no rule (border or <hr>) between the registers"


def _stripes(value: str, direction: str = "") -> bool:
    """A repeating gradient of two or more colours; direction "horizontal" wants stripes that run across (180deg)."""
    m = re.search(r"repeating-linear-gradient\(\s*([^,]*)", value, re.I)
    if not m:
        return False
    if direction == "horizontal" and not re.fullmatch(r"\s*(?:180deg|0deg|to bottom|to top)\s*", m.group(1)):
        return False
    return len({c.lower() for c in COLOR_TOKEN_RE.findall(value)}) >= 2


def _ablaq(page: Page, node, named) -> tuple[bool, str]:
    for target in [node] + page.kids(node):
        for element in ("", "before", "after"):
            for _, st in page.styles(target, element):
                if element and "content" not in st:
                    continue
                for prop in ("background", "background-image", "border-image", "border-image-source"):
                    if _stripes(st.get(prop, "")):
                        return True, f"striped courses ({prop} on {_where(target)}{'::' + element if element else ''})"
    kids = page.kids(node)
    if len(kids) >= 3 and _alternates(page, kids):
        return True, "children with alternating grounds"
    return False, "no alternating light and dark courses (a striped gradient or alternating grounds)"


def _field_border(page: Page, node, named) -> tuple[bool, str]:
    kids = page.kids(node)
    if not kids:
        return False, "no inner field: the frame holds nothing"
    for _, st in page.styles(node):
        what = _draws(st)
        if what:
            return True, f"a field inside a patterned frame ({what})"
        border = any(re.search(r"\d", st.get(p, "")) and not _none(st.get(p, ""))
                     for p in ("border", "border-width", "border-inline", "border-block"))
        if border and not _none(st.get("outline", "")):
            return True, "a field inside a double-ruled frame (border + outline)"
    if len(kids) >= 2:
        for strip in (kids[0], kids[-1]):
            for _, st in page.styles(strip):
                if _draws(st):
                    return True, f"a field with a patterned border strip ({_where(strip)})"
    return False, "no patterned or double-ruled frame around the field (a plain border or ground only)"


def _quadrants(page: Page, node, named) -> tuple[bool, str]:
    for ctx, st in page.styles(node):
        at = f" at {ctx}" if ctx else ""
        areas = [a.split() for a in re.findall(r"[\"']([^\"']+)[\"']", st.get("grid-template-areas", ""))]
        if len(areas) >= 2 and max(len(a) for a in areas) >= 2:
            names = {x for row in areas for x in row if x != "."}
            if len(names) >= 4:
                return True, f"four areas{' around a centre' if len(names) >= 5 else ''} (grid-template-areas{at})"
        tracks = _tracks(st.get("grid-template-columns", ""))
        cells = len(page.kids(node)) + sum(1 for el in ("before", "after") if "content" in page.style(node, ctx, el))
        if "grid" in st.get("display", "") and len(tracks) == 2 and not any(t.startswith("auto:") for t in tracks) and cells >= 4:
            return True, f"a 2x2 grid ({cells} cells in two tracks{at})"
    return False, "not a 2x2 grid and no four grid areas around a centre"


def _round(st: dict) -> bool:
    r = st.get("border-radius", "")
    px = _px(r)
    return "50%" in r or (px is not None and px >= 999) or bool(re.match(r"\s*(?:circle|ellipse|polygon)\(", st.get("clip-path", "")))


def _centred(st: dict) -> bool:
    return bool(re.search(r"center", st.get("place-items", "") + st.get("place-content", "") + st.get("text-align", "")) or
                re.search(r"\bauto\b", st.get("margin-inline", "")) or re.match(r"\s*\S+\s+auto\b", st.get("margin", "")) or
                "center" in (st.get("justify-items"), st.get("justify-content")))


def _set_off(st: dict) -> bool:
    return any(not _none(st.get(p, "")) for p in ("outline", "border", "aspect-ratio", "box-shadow")) or _round(st) or bool(_draws(st))


def _middle_child(page: Page, node):
    parent = page.parent.get(id(node))
    sibs = page.kids(parent) if parent is not None else []
    return len(sibs) == 3 and sibs[1] is node


def _medallion(page: Page, node, named) -> tuple[bool, str]:
    kids = page.kids(node)
    for ctx, st in page.styles(node):
        tracks = _tracks(st.get("grid-template-columns", ""))
        if len(tracks) == 3 and tracks[0] == tracks[2] and len(kids) >= 3 and _set_off(page.style(kids[1], ctx)):
            return True, f"a centre track set off between two equal sides ({' '.join(tracks)})"
    for target in [node] + kids:  # the emblem is the element or one of its children
        for ctx, st in page.styles(target):
            radial = bool(re.search(r"radial-gradient|conic-gradient", st.get("background", "") + st.get("background-image", "")))
            if not (radial or _round(st)):
                continue
            middle = any(not _none(page.style(d, ctx).get("outline", "")) for d in target.walk()
                         if d is not target and not d.tag.startswith("#") and _middle_child(page, d))
            if _centred(st) or middle:
                return True, f"a centred {'radial' if radial else 'round'} emblem ({_where(target)})"
    return False, "no centred round or radial emblem, and no centre track set off between two equal sides"


def _ma_space(page: Page, node, named) -> tuple[bool, str]:
    kids = page.kids(node)
    for ctx, st in page.styles(node):
        tracks = _tracks(st.get("grid-template-columns", ""))
        if len(tracks) >= 2 and kids:
            starts = [re.match(r"\s*(\d+)", page.style(k, ctx).get("grid-column", "") or page.style(k, ctx).get("grid-column-start", ""))
                      for k in kids]
            if all(m and int(m.group(1)) >= 2 for m in starts):
                return True, "content kept off the first track, leaving it empty"
        for prop in ("padding-inline-start", "margin-inline-start", "padding-left", "margin-left"):
            v = st.get(prop, "")
            pct = re.match(r"\s*(\d+(?:\.\d+)?)%", v)
            if (pct and float(pct.group(1)) >= 15) or (_px(v) or 0) >= 96:
                return True, f"a wide empty margin on the reading side ({prop}: {v})"
        if re.search(r"\b(?:flex-)?end\b|\bright\b", st.get("justify-content", "")) or \
                any(re.search(r"\b(?:flex-)?end\b", page.style(k, ctx).get("justify-content", "")) for k in kids):
            return True, "content pushed to one side, the reading side left empty"
    return False, "no empty track and no wide empty margin: the content fills the space"


def _tatami(page: Page, node, named) -> tuple[bool, str]:
    kids = page.kids(node)
    for ctx, st in page.styles(node):
        if len(_tracks(st.get("grid-template-columns", ""))) >= 2:
            for k in kids:
                ks = page.style(k, ctx)
                if re.search(r"span\s+2|\d\s*/\s*(?:span\s*)?[3-9]", ks.get("grid-row", "") + " " + ks.get("grid-column", "")):
                    return True, "a grid where one mat spans two cells"
        size = re.findall(r"(\d+(?:\.\d+)?)px", st.get("background-size", ""))
        if re.search(r"linear-gradient", st.get("background-image", "") + st.get("background", "")) and len(size) >= 2 and \
                _ratio_name(float(size[0]), float(size[1])) == "1:2":
            return True, "a ruled 1:2 mat grid"
    return False, "no item spans two cells and no ruled mat grid"


def _kente(page: Page, node, named) -> tuple[bool, str]:
    for ctx, st in page.styles(node):
        tracks = _tracks(st.get("grid-template-columns", ""))
        auto = [t for t in tracks if t.startswith("auto:")]
        if auto and "grid" in st.get("display", ""):
            m = re.search(r"minmax\(\s*(\d+)px", auto[0])
            if m and int(m.group(1)) <= 260:
                return True, f"narrow strips side by side ({auto[0][5:]})"
        if len(tracks) >= 4:
            return True, f"{len(tracks)} narrow strips side by side"
        v = st.get("background", "") + st.get("background-image", "")
        if re.search(r"repeating-linear-gradient\(\s*90deg", v) and _stripes(v):
            return True, "vertical strips (a striped ground)"
    return False, "no narrow strips side by side (four or more columns, or vertical stripes)"


CHECKERS = {"bands": lambda p, n, named: _rows_layout(p, n, named, "bands"),
            "registers": lambda p, n, named: _rows_layout(p, n, named, "registers"),
            "ablaq": _ablaq, "field-border": _field_border, "quadrants": _quadrants, "medallion": _medallion,
            "ma-space": _ma_space, "tatami": _tatami, "kente-strips": _kente}


def layouts(page: Page) -> tuple[list[str], dict]:
    """(heritage layouts whose structure is built, {named layout: why it did not count})."""
    named: dict = {}
    for node in page.root.walk():
        if node.tag.startswith("#"):
            continue
        for cls in node.cls.split():
            for kind in _layout_kind(cls):
                if not any(node is n for n in named.setdefault(kind, [])):
                    named[kind].append(node)
    passed, rejected = [], {}
    for kind, nodes in named.items():
        reasons = []
        for node in nodes:
            ok, why = CHECKERS[kind](page, node, nodes)
            if ok:
                passed.append(kind)
                break
            reasons.append(f"{_where(node)}: {why}")
        else:
            rejected[kind] = f"needs {LAYOUT_RULES[kind]}; " + "; ".join(dict.fromkeys(reasons))
    return sorted(passed), rejected


# --- page shapes ---------------------------------------------------------------------------------
BLOCK_TAGS = ("section", "header", "nav", "aside", "footer", "article", "form")


def _read(path: Path) -> tuple[str, str, str]:
    content = path.read_text(encoding="utf-8", errors="ignore")
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", content, re.S | re.I))
    markup = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", content, flags=re.S | re.I)
    return content, css, markup


def _shape(node):
    tags = Counter(n.tag for n in node.walk())
    words = len(node.all_text().split())
    if node.tag == "nav" or (node.tag in ("aside", "header") and tags["a"] >= 4 and not tags["h1"]) or \
            (node.tag == "header" and words <= 15 and not tags["h1"]):
        return "nav"
    for inner in node.walk():
        kids = inner.children
        if len(kids) >= 3:
            shapes = [vu._card_shape(k) for k in kids]
            if sum(1 for sh in shapes if sh) >= 3:
                return "cards"
            stats = [k for k in kids if k.all_text() and len(k.all_text().split()) <= 6
                     and any(vu.STAT_TEXT_RE.match(t) for t in k.all_text().split())]
            if len(stats) >= 3:
                return "stats"
            if sum(1 for k in kids if re.search(r"[$€£]\s?\d|/\s?(?:mo|month|yr)", k.all_text())) >= 3:
                return "tiers"
    if tags["input"] + tags["select"] + tags["textarea"] >= 3 or tags["fieldset"]:
        return "form"
    if tags["h1"] and (tags["a"] or tags["button"]) and words < 120:
        return "hero"
    if tags["blockquote"] >= 2 or tags["figure"] >= 2 and tags["figcaption"] >= 2:
        return "quotes"
    if tags["details"] >= 3:
        return "faq"
    if tags["table"]:
        return "table"
    if tags["canvas"] or (tags["svg"] and re.search(r"chart|graph|spark", " ".join(n.cls for n in node.walk()), re.I)):
        return "chart"
    if tags["h2"] and (tags["a"] or tags["button"]) and words < 40:
        return "cta"
    if words >= 40:
        return "prose"
    return None


def _blocks(node) -> list:
    """The page's top-level blocks: landmarks and sections, looking through main and plain wrapper divs."""
    out = []
    for child in node.children:
        if child.tag in BLOCK_TAGS:
            out.append(child)
        elif child.tag in ("main", "div"):
            direct_heading = any(re.fullmatch(r"h[1-3]", k.tag) for k in child.children)
            inner = any(d is not child and d.tag in BLOCK_TAGS for d in child.walk())
            if direct_heading and child.all_text():
                out.append(child)
            elif inner or child.tag == "main":
                out += _blocks(child)
            elif len(child.all_text().split()) >= 40:
                out.append(child)
    return out


def structure(markup: str) -> list[str]:
    root = vu._tree(markup)
    body = next((n for n in root.walk() if n.tag == "body"), root)
    return [sh for sh in (_shape(b) for b in _blocks(body)) if sh]


def similarity(a: list[str], b: list[str]) -> float:
    ca, cb = Counter(a), Counter(b)
    union = sum((ca | cb).values())
    return sum((ca & cb).values()) / union if union else 0.0


def template_match(shapes: list[str], template: list[str]) -> dict:
    page, tpl = Counter(shapes), Counter(template)
    return {"shared": sorted((page & tpl).elements()), "template_only": sorted((tpl - page).elements()),
            "page_only": sorted((page - tpl).elements())}


# --- verdict -------------------------------------------------------------------------------------
def evidence(css: str, markup: str, page: Page | None = None) -> dict:
    page = page or Page(css, markup)
    radii = {re.sub(r"\s+", " ", page.resolve(v).strip().lower())
             for v in re.findall(r"(?<![\w-])border-radius\s*:\s*([^;}{]+)", css, re.I)}
    radii -= {"0", "0px", "50%", "inherit"}
    # The page's own kind: system faces alone are a fair choice on a product screen (DC-034), not on a landing page.
    faces = vu.check_default_typeface(css, vu._page_kind(css + markup))[0]
    return {
        "proportion": proportion(page),
        "layout_pattern": layouts(page)[0],
        "motif": bool(motifs(page)[0]),
        "radius_steps": len(radii),
        "typeface": faces["level"] == "PASS",
    }


def fingerprint(path: Path) -> dict:
    _, css, markup = _read(path)
    page = Page(css, markup)
    ev = evidence(css, markup, page)
    shapes = structure(markup)
    best = max(((name, similarity(shapes, tpl)) for name, tpl in GENERIC_TEMPLATES.items()), key=lambda kv: kv[1])
    fonts = sorted({f.strip().strip("\"'").lower() for v in re.findall(r"font-family\s*:\s*([^;}{]+)", css, re.I)
                    for f in v.split(",")})
    found_motifs, motif_rejected = motifs(page)
    return {"file": str(path), "shapes": shapes, "closest_template": best[0], "generic_similarity": round(best[1], 2),
            "template_match": template_match(shapes, GENERIC_TEMPLATES[best[0]]),
            "evidence": ev, "fonts": fonts,
            "details": {"motifs": found_motifs, "motif_rejected": motif_rejected, "layout_rejected": layouts(page)[1]},
            "signature_score": sum([bool(ev["proportion"]), bool(ev["layout_pattern"]), ev["motif"],
                                    ev["radius_steps"] >= 2, ev["typeface"]])}


def verdict(fp: dict) -> tuple[bool, str]:
    generic = fp["generic_similarity"] >= 0.6 and fp["signature_score"] < 3
    if generic:
        return False, (f"Generic: {int(fp['generic_similarity'] * 100)}% like a {fp['closest_template']} template and "
                       f"{fp['signature_score']}/5 signature decisions visible. Declare and show the signature (references/19).")
    visible = bool(fp["evidence"]["layout_pattern"]) or fp["evidence"]["motif"]
    if fp["signature_score"] < 3 or not visible:
        return False, (f"Weak signature: {fp['signature_score']}/5 decisions visible in the page; need 3, and at least one "
                       "of them a heritage layout or a geometric motif someone can see.")
    return True, f"Signature visible: {fp['signature_score']}/5 decisions; {int(fp['generic_similarity'] * 100)}% like the closest generic template."


SWAP_KEYS = ("shapes", "fonts")


def _changed(a: dict, b: dict) -> list[str]:
    return [k for k in SWAP_KEYS if a[k] != b[k]] + [k for k in a["evidence"] if a["evidence"][k] != b["evidence"][k]]


def swap(a: dict, b: dict) -> tuple[bool, str]:
    changed = _changed(a, b)
    if not changed:
        return False, ("Swap test: only the colours changed between the two sources (same shapes, fonts, proportion, "
                       "layout, motif, radii and type). The design has no signature yet.")
    kept = [k for k in (*SWAP_KEYS, *a["evidence"]) if k not in changed]
    return True, f"Swap test: more than colour changed ({', '.join(changed)}); kept: {', '.join(kept) or 'nothing'}."


def control(a: dict, b: dict) -> tuple[bool, str]:
    changed = _changed(a, b)
    if changed:
        return False, (f"Colours-only control: the copy differs in {', '.join(changed)}. A colours-only copy changes colour "
                       "values and nothing else; copy the page again and swap only its colour tokens.")
    return True, ("Colours-only control: nothing but colour changed, as expected; the evidence above lives in the "
                  "structure, not in the colours.")


def _print(path: Path, fp: dict, message: str) -> None:
    print(f"{path}: {message}")
    print(f"  shapes: {' > '.join(fp['shapes']) or 'none found'}")
    tm = fp["template_match"]
    print(f"  closest generic template: {fp['closest_template']} ({int(fp['generic_similarity'] * 100)}%): "
          f"shared {', '.join(tm['shared']) or 'none'} | template only {', '.join(tm['template_only']) or 'none'} | "
          f"page only {', '.join(tm['page_only']) or 'none'}")
    ev = fp["evidence"]
    print(f"  proportion: {', '.join(ev['proportion']) or 'none'} | layout: {', '.join(ev['layout_pattern']) or 'none'} | "
          f"motif: {'yes' if ev['motif'] else 'no'} | radius steps: {ev['radius_steps']} | typeface: {'own' if ev['typeface'] else 'default only'}")
    for m in fp["details"]["motifs"]:
        print(f"  motif drawn: {m}")
    for kind, why in fp["details"]["layout_rejected"].items():
        print(f"  layout not counted: {kind}: {why}")
    for m in fp["details"]["motif_rejected"]:
        print(f"  motif not counted: {m}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generic-template score, signature evidence and the swap test")
    parser.add_argument("page", type=Path)
    parser.add_argument("--swap", type=Path, help="The same design built from another palette source")
    parser.add_argument("--control", action="store_true",
                        help="With --swap: the other file is a colours-only copy, so only colours may differ")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.control and not args.swap:
        parser.error("--control needs --swap copy.html")
    for p in (args.page, args.swap):
        if p is not None and not p.exists():
            print(f"No such file: {p}", file=sys.stderr)
            return 2
    fp = fingerprint(args.page)
    ok, message = verdict(fp)
    result = {**fp, "ok": ok, "message": message}
    if args.swap:
        other = fingerprint(args.swap)
        swap_ok, swap_msg = (control if args.control else swap)(fp, other)
        result.update({"swap_ok": swap_ok, "swap_message": swap_msg})
        ok = ok and swap_ok
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        _print(args.page, fp, message)
        if args.swap:
            print(f"  {result['swap_message']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
