"""Measure a design system from the token files of its published package.

The files are read as text and never run. Tokens come from four shapes:
  - CSS custom properties      --name: value;
  - SCSS and LESS variables    $name: value;   @name: value;
  - JSON token trees           {"color": {"brand": {"value": "#0055FF"}}}  (Style Dictionary / DTCG)
  - JS and TS constants        name: "value",   export const NAME = "value"
References (var(--x), $x, @x, {a.b}) are resolved by name. Each token is then sorted into a kind
(colour, font size, spacing, radius, motion...) from its name and its value, and the kinds are
summarised: the palette with HEX, RGB, HSL and OKLCH, type scale, spacing base, radii, motion and
breakpoints. Every number here is computed from the files, so it is recorded as Measured. Roles
read from token names (which colour is the page background) are recorded as Inferred.
"""

from __future__ import annotations

import fnmatch
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from . import colors as C

CSS_PROP_RE = re.compile(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;{}]+?)\s*(?:!default\s*)?[;}]")
SCSS_VAR_RE = re.compile(r"(?m)^\s*\$([A-Za-z0-9_-]+)\s*:\s*([^;{}]+?)\s*(?:!default|!global)?\s*;")
LESS_VAR_RE = re.compile(r"(?m)^\s*@([A-Za-z0-9_-]+)\s*:\s*([^;{}]+?)\s*;")
JS_PAIR_RE = re.compile(r"""(?:^|[{,\s])(?:["']([A-Za-z_$][\w$.\-]*)["']|([A-Za-z_$][\w$-]*))\s*:\s*(["'`])([^"'`\n]{1,120})\3""")
JS_NUM_RE = re.compile(r"""(?:^|[{,\s])(?:["']([A-Za-z_$][\w$.\-]*)["']|([A-Za-z_$][\w$-]*))\s*:\s*(-?\d+(?:\.\d+)?)\s*[,}\n]""")
SCSS_TUPLE_RE = re.compile(r"""\(\s*['"]([\w-]+)['"]\s*,\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))\s*\)""")
SCSS_SCALE_RE = re.compile(r"""(?m)^\s*['"]?(-?[\w-]+)['"]?\s*:\s*\(\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\)""")
JS_CONST_RE = re.compile(r"""(?:export\s+)?const\s+([A-Za-z_$][\w$]*)\s*=\s*(["'`])([^"'`\n]{1,120})\2""")
MEDIA_RE = re.compile(r"@media[^{]*?\((?:min|max)-width\s*:\s*(\d+(?:\.\d+)?)(px|em|rem)\)")
FONT_SHORTHAND_RE = re.compile(r"^(?:(normal|italic|oblique)\s+)?(?:(\d{3})\s+)?(\d*\.?\d+(?:px|rem|em))\s*/\s*(\S+)\s+(.+)$")
LENGTH_RE = re.compile(r"^(-?\d*\.?\d+)(px|rem|em)?$")
REF_RES = [
    re.compile(r"^var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)$"),
    re.compile(r"^\$([\w-]+)$"),
    re.compile(r"^@([\w-]+)$"),
    re.compile(r"^\{([\w.\-]+)\}$"),
]
CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def norm_name(name: str) -> str:
    name = CAMEL_RE.sub("-", name.lstrip("-$@"))
    return re.sub(r"[_.\s/]+", "-", name).lower()


# ---------------------------------------------------------------------------------------------
# Reading token files
# ---------------------------------------------------------------------------------------------
def _flatten_json(node, path: list[str], out: list[tuple[str, str]]):
    if isinstance(node, dict):
        for key in ("value", "$value"):
            if key in node and not isinstance(node[key], (dict, list)):
                out.append(("-".join(path), str(node[key])))
                return
        for k, v in node.items():
            if k.startswith("$") and k not in ("$value",):
                continue
            _flatten_json(v, path + [str(k)], out)
    elif isinstance(node, list):
        return
    elif isinstance(node, (str, int, float)) and not isinstance(node, bool):
        out.append(("-".join(path), str(node)))


DARK_RE = re.compile(r"dark|night|inverse", re.I)
MAP_START_RE = re.compile(r"\$([A-Za-z0-9_-]+)\s*:\s*\(")
MAP_ENTRY_RE = re.compile(r"""^\s*["']?([A-Za-z0-9_-]+)["']?\s*:\s*([^,()]+(?:\([^()]*\))?[^,()]*?)\s*$""")


def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)(^|\s)//.*$", r"\1", text)


def _css_props_by_block(text: str) -> list[tuple[str, str]]:
    """Custom properties, with names prefixed "dark:" when any enclosing selector or @media is dark."""
    text = _strip_comments(text)
    out: list[tuple[str, str]] = []
    stack: list[str] = []
    start = 0
    for i, ch in enumerate(text):
        if ch == "{":
            stack.append(text[start:i].strip())
            start = i + 1
        elif ch in ";}":
            chunk = text[start:i]
            m = re.match(r"\s*(--[A-Za-z0-9_-]+)\s*:\s*(.+?)\s*(?:!default|!important)?\s*$", chunk, re.S)
            if m:
                dark = any(DARK_RE.search(h) and not re.search(r"light-dark", h) for h in stack)
                out.append((("dark:" if dark else "") + m.group(1), " ".join(m.group(2).split())))
            if ch == "}" and stack:
                stack.pop()
            start = i + 1
    return out


def _scss_maps(text: str) -> list[tuple[str, str]]:
    """Entries of SCSS maps, flattened to $map-key (nested maps join their keys)."""
    text = _strip_comments(text)
    out: list[tuple[str, str]] = []
    for m in MAP_START_RE.finditer(text):
        depth, i, buf, path, keys = 1, m.end(), "", [m.group(1)], []
        while i < len(text) and depth > 0:
            ch = text[i]
            if ch == "(" and not buf.strip():
                depth += 1  # a wrapping group such as $map: ((...)), read straight through
                i += 1
                continue
            if ch == "(":
                head = MAP_ENTRY_RE.match(buf.strip().rstrip(":") + ": x") if buf.strip().endswith(":") else None
                if head:
                    keys.append(head.group(1))
                    buf = ""
                    depth += 1
                    i += 1
                    continue
                buf += ch
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
                if buf.count("(") <= buf.count(")"):
                    e = MAP_ENTRY_RE.match(buf)
                    if e:
                        out.append(("$" + "-".join(path + keys + [e.group(1)]), e.group(2).strip()))
                    buf = ""
                    if keys:
                        keys.pop()
                else:
                    buf += ch
            elif ch == "," and buf.count("(") == buf.count(")"):
                e = MAP_ENTRY_RE.match(buf)
                if e:
                    out.append(("$" + "-".join(path + keys + [e.group(1)]), e.group(2).strip()))
                buf = ""
            else:
                buf += ch
            i += 1
        e = MAP_ENTRY_RE.match(buf)
        if e and depth == 0:
            out.append(("$" + "-".join(path + keys + [e.group(1)]), e.group(2).strip()))
    return out


JS_TOKEN_RE = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|(?P<str>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|(?P<word>-?[\w$.]+)|(?P<p>[{}\[\]:,=;()])|.""", re.S)


def _js_unquote(tok: str) -> str:
    body = tok[1:-1]
    return body.replace('\\"', '"').replace("\\'", "'")


def _js_walk(text: str) -> list[tuple[str, str]]:
    """Walk object and array literals in JS/TS source and return (dotted path, scalar value) pairs.

    Objects that carry both a "name" and a "value" (token lists such as [{name: "color.text", value: "#..."}])
    are returned as (name, value). Nothing is run; this only reads literals.
    """
    toks: list[tuple[str, str]] = []
    for m in JS_TOKEN_RE.finditer(text):
        if m.group("str") is not None:
            toks.append(("s", m.group("str")))
        elif m.group("word") is not None:
            toks.append(("w", m.group("word")))
        elif m.group("p") is not None:
            toks.append(("p", m.group("p")))
    consts = {name: val for name, _q, val in JS_CONST_RE.findall(text) if "${" not in val}

    def interpolate(value: str) -> str:
        """Fill `${name}` from plain string constants declared in the same file; leave anything else."""
        return re.sub(r"\$\{\s*([A-Za-z_$][\w$]*)\s*\}", lambda m: consts.get(m.group(1), m.group(0)), value)

    out: list[tuple[str, str]] = []
    stack: list[dict] = []  # each: {"seg": str, "scalars": {key: value}}
    pending: str | None = None
    i, n = 0, len(toks)

    def path(key: str) -> str:
        return "-".join([f["seg"] for f in stack if f["seg"]] + [key])

    while i < n:
        kind, val = toks[i]
        nxt = toks[i + 1] if i + 1 < n else ("", "")
        if kind in ("s", "w") and nxt == ("p", ":") and (i == 0 or toks[i - 1][1] in ("{", ",")):
            pending = _js_unquote(val) if kind == "s" else val
            i += 2
            continue
        if kind == "w" and nxt == ("p", "=") and i + 2 < n and (toks[i + 2][1] in ("{", "[") or toks[i + 2][0] == "s"):
            pending = val
            i += 2
            continue
        if kind == "p" and val in ("{", "["):
            stack.append({"seg": pending or "", "scalars": {}})
            pending = None
        elif kind == "p" and val in ("}", "]"):
            if stack:
                frame = stack.pop()
                sc = frame["scalars"]
                if "name" in sc and "value" in sc:
                    out.append((sc["name"], sc["value"]))
                else:
                    out.extend((path_k, v) for path_k, v in frame.get("emits", []))
            pending = None
        elif pending is not None and kind in ("s", "w") and nxt[1] in (",", "}", "]", ";", "") :
            value = _js_unquote(val) if kind == "s" else val
            if kind == "s" and "${" in value:
                value = interpolate(value)
            if kind == "s" or re.fullmatch(r"-?\d+(?:\.\d+)?", val):
                if value and len(value) <= 200 and "${" not in value:
                    if stack:
                        stack[-1]["scalars"][pending] = value
                        stack[-1].setdefault("emits", []).append((path(pending), value))
                    else:
                        out.append((pending, value))
            pending = None
        elif kind == "p" and val in (",", ";"):
            pending = None
        elif pending is not None and not (kind == "p" and val in ("(",)):
            pending = None if kind != "w" else pending
        i += 1
    while stack:
        frame = stack.pop()
        out.extend(frame.get("emits", []))
    return out


def read_tokens(path: Path) -> list[tuple[str, str]]:
    """All (name, raw value) pairs found in one file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    suffix = path.suffix.lower()
    pairs: list[tuple[str, str]] = []
    if suffix == ".json":
        try:
            _flatten_json(json.loads(text), [], pairs)
        except ValueError:
            pass
        return pairs
    if suffix in (".css", ".scss", ".less"):
        pairs += _css_props_by_block(text)
        if suffix == ".scss":
            pairs += [("$" + n, v) for n, v in SCSS_VAR_RE.findall(text)
                      if not v.lstrip().startswith("(") and "\n" not in v and not re.match(r"(?:join|map-merge|map-get|if|map-keys)\(", v.strip())]
            pairs += _scss_maps(text)
            pairs += [("$palette-" + n, v) for n, v in SCSS_TUPLE_RE.findall(_strip_comments(text))]
            for m in MAP_START_RE.finditer(text):
                if "scale" in m.group(1):
                    end = text.find(");", m.end())
                    for k, size, lh in SCSS_SCALE_RE.findall(text[m.end():end if end > 0 else None]):
                        pairs += [(f"${m.group(1)}-font-size-{k}", size), (f"${m.group(1)}-line-height-{k}", lh)]
        if suffix == ".less":
            pairs += [("@" + n, v) for n, v in LESS_VAR_RE.findall(text) if n not in ("media", "import")]
        return pairs
    # JS / TS: string and number literals keyed by a name
    if "--" in text and re.search(r"--[\w-]+\s*:", text):
        pairs += _css_props_by_block(text.replace("\\n", "\n").replace('\\"', '"'))
    pairs += _js_walk(text)
    return pairs


def css_signals(text: str) -> dict:
    return {
        "reduced_motion": "prefers-reduced-motion" in text,
        "dark_theme": bool(re.search(r"prefers-color-scheme\s*:\s*dark|\[data-[\w-]*(?:theme|mode|scheme)[\w-]*=[\"']?dark|\.dark\b|[-_]dark[-_.]|dark-mode|theme-dark|light-dark\(", text, re.I)),
        "focus_visible": ":focus-visible" in text,
        "logical_properties": len(re.findall(r"(?:margin|padding|inset|border)-(?:inline|block)(?:-start|-end)?\s*:", text)),
        "rtl_selectors": len(re.findall(r"\[dir=[\"']?rtl|:dir\(rtl\)|\brtl\b", text)),
        "fluid_type_clamp": len(re.findall(r"clamp\(", text)),
        "high_contrast": bool(re.search(r"prefers-contrast|forced-colors|high-?contrast", text, re.I)),
    }


def collect(folder: Path, include: list[str], exclude: list[str], scale: list[dict] | None = None) -> tuple[list[dict], dict, list[str], list[float]]:
    """Read every included file under a package folder.

    scale: optional [{"match": regex on the token name, "times": n}] for unitless values that the
    package itself multiplies by a base unit (for example a spacing map in multiples of 4px).
    """
    tokens: list[dict] = []
    signals: Counter = Counter()
    used: list[str] = []
    media: list[float] = []
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p.name != ".complete")
    for path in files:
        rel = path.relative_to(folder).as_posix()
        if include and not any(fnmatch.fnmatch(rel, g) for g in include):
            continue
        if any(fnmatch.fnmatch(rel, g) for g in exclude):
            continue
        used.append(rel)
        file_theme = "dark" if re.search(r"dark|night", rel, re.I) else "default"
        for name, value in read_tokens(path):
            value = value.strip()
            if not value or len(value) > 200:
                continue
            theme = file_theme
            if name.startswith("dark:"):
                name, theme = name[5:], "dark"
            elif re.search(r"(?:^|[-_.])(?:dark|night)(?:[-_.]|$)", norm_name(name)):
                theme = "dark"
            short = FONT_SHORTHAND_RE.match(value)
            if short and not name.startswith("dark:"):
                style, weight, size, lh, family = short.groups()
                for suffix, v in (("font-weight", weight), ("font-size", size), ("line-height", lh), ("font-family", family)):
                    if v:
                        tokens.append({"name": f"{name}-{suffix}", "key": f"{norm_name(name)}-{suffix}", "raw": v.strip(),
                                       "theme": theme, "file": rel})
                continue
            for rule in scale or []:
                if re.search(rule["match"], name) and re.fullmatch(r"-?\d*\.?\d+", value):
                    value = f"{float(value) * rule['times']:g}px"
            tokens.append({"name": name, "key": norm_name(name), "raw": value, "theme": theme, "file": rel})
        if path.suffix.lower() in (".css", ".scss", ".less"):
            text = path.read_text(encoding="utf-8", errors="replace")
            for k, v in css_signals(text).items():
                signals[k] += int(v) if not isinstance(v, bool) else (1 if v else 0)
            for num, unit in MEDIA_RE.findall(text):
                media.append(float(num) * (16 if unit in ("em", "rem") else 1))
    return tokens, dict(signals), used, media


FUNC_LOOKUP_RE = re.compile(r"""^[A-Za-z][\w-]*\(\s*["']?([\w-]+)["']?\s*(?:,\s*\$?[\w-]+\s*)?\)$""")


INLINE_VAR_RE = re.compile(r"var\(\s*--([\w-]+)\s*(?:,[^()]*)?\)")


def resolve(tokens: list[dict]) -> None:
    """Replace references with the value they point at, up to six hops.

    Handles var(--x), $x, @x and {a.b}, and lookup functions such as colour("blue") or
    functional-colour(text) that read a key from one of the package's own maps: the key is
    matched against map entries ending in -key, -key-primary or -key-name (then that name).
    """
    index: dict[str, str] = {}
    suffix: dict[str, list[str]] = defaultdict(list)
    for t in tokens:
        index.setdefault(t["key"], t["raw"])
        index.setdefault(norm_name(t["name"]), t["raw"])
        parts = t["key"].split("-")
        for i in range(1, min(len(parts), 4)):
            suffix["-".join(parts[-i:])].append(t["key"])

    def lookup(key: str, depth: int = 0) -> str | None:
        if depth > 3:
            return None
        key = norm_name(key)
        cands = suffix.get(key + "-primary", [])
        for full in sorted(cands, key=len):
            v = index[full]
            if C.parse(v) or LENGTH_RE.match(v.strip()):
                return v
        for full in sorted(suffix.get(key + "-name", []), key=len):
            found = lookup(index[full].strip("'\" "), depth + 1)
            if found:
                return found
        for full in sorted(suffix.get(key, []), key=len):
            v = index[full]
            if C.parse(v) or LENGTH_RE.match(v.strip()):
                return v
        return None

    for t in tokens:
        value, hops = t["raw"], 0
        while hops < 6:
            target = None
            for rx in REF_RES:
                m = rx.match(value.strip())
                if m:
                    target = norm_name(m.group(1))
                    break
            if target and target in index:
                value, hops = index[target], hops + 1
                continue
            fm = FUNC_LOOKUP_RE.match(value.strip())
            if fm and not value.strip().startswith(("var(", "calc(", "rgb", "hsl", "oklch", "url(", "cubic-bezier", "clamp(", "min(", "max(")):
                found = lookup(fm.group(1))
                if found:
                    value, hops = found, hops + 1
                    continue
            break
        if "var(" in value and value.strip().lower().startswith(("rgb", "hsl", "oklch")):
            # Colour channels kept in their own variables: hsl(var(--h), var(--s), var(--l)).
            value = INLINE_VAR_RE.sub(lambda m: index.get(norm_name(m.group(1)), m.group(0)).strip(), value)
        t["value"] = value


# ---------------------------------------------------------------------------------------------
# Sorting tokens into kinds
# ---------------------------------------------------------------------------------------------
def px(value: str) -> float | None:
    v = value.strip().lower()
    m = LENGTH_RE.match(v)
    if not m:
        return None
    n = float(m.group(1))
    unit = m.group(2) or ""
    return round(n * 16, 2) if unit in ("rem", "em") else n


def ms(value: str) -> float | None:
    m = re.match(r"^(\d*\.?\d+)(ms|s)$", value.strip().lower())
    if not m:
        return None
    return float(m.group(1)) * (1000 if m.group(2) == "s" else 1)


KIND_RULES = [
    ("font-family", re.compile(r"font-?famil|typeface|(?:^|-)family(?:-|$)|font-stack|font-face(?:-|$)|(?:^|-)ff(?:-|$)|(?:^|-)fonts?-(?:sans|serif|mono|body|heading|display|base|primary|brand|text)$")),
    ("line-height", re.compile(r"line-?height|leading")),
    ("letter-spacing", re.compile(r"letter-?spacing|tracking")),
    ("font-weight", re.compile(r"font-?weight|(?:^|-)weight(?:-|$)")),
    ("font-size", re.compile(r"font-?size|(?:^|-)(?:text|type|heading|body|display|title|caption|label|headline|subtitle|paragraph|typography|fs)-?(?:size|[0-9xsml]{1,4}|small|medium|large)?(?:-|$).*size|(?:^|-)size-(?:heading|body|text)|(?:^|-)fontsize")),
    ("radius", re.compile(r"radius|rounded|corner")),
    ("shadow", re.compile(r"shadow|elevation(?!-level)")),
    ("duration", re.compile(r"duration|(?:^|-)motion-.*(?:time|speed)|(?:^|-)timing(?!-function)|transition-time|(?:^|-)delay")),
    ("easing", re.compile(r"easing|ease|curve|timing-function|bezier")),
    ("breakpoint", re.compile(r"breakpoint|(?:^|-)bp-|(?:^|-)screen-|(?:^|-)viewport-|media-(?:query|min|max)|(?:^|-)grid-breakpoint|(?:^|-)mq-")),
    ("z-index", re.compile(r"z-?index|(?:^|-)layer(?:-|$)|(?:^|-)z-")),
    ("border-width", re.compile(r"border-?width|stroke-?width|(?:^|-)border-(?:thin|thick|default|size)")),
    ("spacing", re.compile(r"spac|(?:^|-)space(?:-|$)|(?:^|-)gap(?:-|$)|(?:^|-)gutter|(?:^|-)inset|(?:^|-)padding|(?:^|-)margin|(?:^|-)sizing-?\d|(?:^|-)size-(?:\d|x+s|s|m|l|x+l)(?:-|$)|(?:^|-)layout-")),
]


def kind_of(t: dict) -> str | None:
    key, value = t["key"], t["value"]
    if C.parse(value) is not None and not re.search(r"font|radius|spac|size|shadow|width", key):
        return "color"
    for kind, rx in KIND_RULES:
        if rx.search(key):
            return kind
    if key.startswith("color") or "-color" in key or key.startswith("colour") or "-colour" in key:
        return "color" if C.parse(value) else None
    return None


# ---------------------------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------------------------
ROLE_SUFFIX = r"(?:-colou?r)?(?:-default|-primary|-base|-main|-page|-neutral|-strong|-1|-01|-raised)?(?:-colou?r)?$"
ROLE_PATTERNS = {
    "background": re.compile(r"(?:^|-)(?:background|bg|canvas|page|body-background|surface-(?:default|page|base|primary)|elevation-surface)" + ROLE_SUFFIX),
    "surface": re.compile(r"(?:^|-)(?:surface|card|panel|layer|container)" + ROLE_SUFFIX),
    "text": re.compile(r"(?:^|-)(?:text|fg|foreground|ink|content|body-(?:text|color)|on-surface|typography)" + ROLE_SUFFIX),
    "muted": re.compile(r"(?:^|-)(?:text|fg|foreground|content)-(?:secondary|subtle|subtlest|muted|weak|soft|tertiary|meta)(?:-colou?r)?$|(?:^|-)(?:muted|secondary)-(?:text|foreground)$"),
    "border": re.compile(r"(?:^|-)(?:border|line|divider|stroke|outline)(?:-default|-primary|-subtle|-base|-colou?r)?$"),
    "accent": re.compile(r"(?:^|-)(?:brand|primary|accent|interactive|action|link|cta)(?:-default|-primary|-base|-main|-colou?r|-500|-600|-background|-bg)?$"),
    "success": re.compile(r"success|positive|(?:^|-)ok(?:-|$)|(?:^|-)green-?(?:500|600)?$"),
    "warning": re.compile(r"warning|caution|attention"),
    "danger": re.compile(r"danger|error|critical|negative|destructive|alert(?:-|$)"),
    "info": re.compile(r"(?:^|-)info(?:rmation)?(?:-|$)|(?:^|-)notice"),
}
COMPONENT_RE = re.compile(r"avatar|header|display|form|breadcrumb|button|btn|badge|input|tooltip|menu|(?:^|-)nav|table|chip|"
                          r"(?:^|-)tag(?:-|$)|toast|modal|banner|ansi|chart|data-?vis|syntax|(?:^|-)code|prettylights|diff|"
                          r"helper|field|select|checkbox|radio|switch|toggle|tab(?:-|$)|progress|slider|calendar|editor|"
                          r"skeleton|scrollbar|selection|search|counter|label|icon|sidebar|footer|duet|cm-|palette|tint|shade|"
                          r"(?:^|-)(?:red|orange|yellow|green|teal|blue|purple|pink|magenta|grey|gray)(?:-|$)")


ROLE_SKIP_RE = re.compile(r"inverse|inverted|reverse|(?:^|-)on-|hover|active|pressed|disabled|selected|focus|visited|"
                          r"dark|contrast|alpha|transparent|overlay|backdrop|shadow|scrim|highlight|placeholder|"
                          r"(?:^|-)(?:white|black)(?:-|$)")


STATUS_ROLES = ("success", "warning", "danger", "info")
_HUE = r"(?:^|[-_$.])(?:%s)(?:[-_\d]|$)"
HUE_CONFLICT = {"success": re.compile(_HUE % "red|orange|yellow|blue"), "warning": re.compile(_HUE % "green|blue|red|purple"),
                "danger": re.compile(_HUE % "green|blue|yellow"), "info": re.compile(_HUE % "red|green|orange|yellow")}
STATUS_NAME_RE = re.compile("|".join(ROLE_PATTERNS[r].pattern for r in STATUS_ROLES))


def _candidates(colors: list[dict], role: str) -> list[dict]:
    rx = ROLE_PATTERNS[role]
    cands = [c for c in colors if c["theme"] == "default" and rx.search(c["key"]) and c["alpha"] >= 0.99
             and not ROLE_SKIP_RE.search(c["key"])]
    if role in STATUS_ROLES:
        # A status colour is the hue itself, not the grey text that sits on it.
        cands = [c for c in cands if not C.is_neutral(c["rgb"])] or cands
        others = [ROLE_PATTERNS[r] for r in STATUS_ROLES if r != role]
        cands = [c for c in cands if not any(o.search(c["key"]) for o in others)] or cands
        # Prefer the strong hue that icons and text use over the pale tint behind a message.
        # A token named for another hue is mislabelled for this role, so it is never taken.
        cands = [c for c in cands if not HUE_CONFLICT[role].search(c["key"].lower())]
        # 1.4:1 drops the pale tints and keeps a true yellow.
        cands = [c for c in cands if C.contrast(c["rgb"], (255, 255, 255)) >= 1.4] or cands
        if cands and re.search(r"\d{2,}", cands[0]["key"]):
            # On a numbered ramp the status colour is its most saturated step.
            ramp = [c for c in cands if re.search(r"\d{2,}", c["key"])]
            cands = sorted(ramp, key=lambda c: -C.to_oklch(c["rgb"])[1]) + [c for c in cands if c not in ramp]
    else:
        # A danger background or a success border is not the page background or border.
        cands = [c for c in cands if not STATUS_NAME_RE.search(c["key"])]
    # Prefer semantic names (no palette step numbers) and the shortest, most generic name.
    cands.sort(key=lambda c: (bool(COMPONENT_RE.search(c["key"])), bool(re.search(r"\d{2,}", c["key"])),
                              len(c["key"].split("-")), len(c["key"])))
    return cands


def _role(c: dict) -> dict:
    return {"hex": C.to_hex(c["rgb"]), "token": c["name"], "confidence": "Inferred"}


def pick_roles(colors: list[dict]) -> tuple[dict, list[str]]:
    """Colour roles read from token names. Returns (roles, notes on choices made)."""
    roles: dict[str, dict] = {}
    notes: list[str] = []
    bgs = _candidates(colors, "background")
    light = [c for c in bgs if C.to_oklch(c["rgb"])[0] >= 0.9 and C.to_oklch(c["rgb"])[1] < 0.05]
    bg = (light or bgs or [None])[0]
    if bg is None:
        surf = _candidates(colors, "surface")
        bg = surf[0] if surf else None
    if bg:
        roles["background"] = _role(bg)
    for role in ROLE_PATTERNS:
        if role in roles or role == "background":
            continue
        cands = _candidates(colors, role)
        if bg and role in ("text", "muted"):
            ok = [c for c in cands if C.contrast(c["rgb"], bg["rgb"]) >= 3]
            if cands and not ok:
                notes.append(f"{role}: every {role} token fails 3:1 on the chosen background, so none was taken")
            cands = ok
        if role == "accent":
            if bg:
                cands = [c for c in cands if C.contrast(c["rgb"], bg["rgb"]) >= 1.5]
            chromatic = [c for c in cands if not C.is_neutral(c["rgb"])]
            cands = chromatic or cands
        if role in ("text", "muted") and not bg:
            cands = [c for c in cands if C.to_oklch(c["rgb"])[0] <= 0.6]
        if cands:
            roles[role] = _role(cands[0])
    return roles, notes


def _ratio(sizes: list[float]) -> float | None:
    s = sorted(set(round(x, 1) for x in sizes if 8 <= x <= 120))
    if len(s) < 3:
        return None
    ratios = [b / a for a, b in zip(s, s[1:]) if a > 0 and 1.02 < b / a < 2.2]
    return round(statistics.median(ratios), 3) if ratios else None


def _base(values: list[float]) -> tuple[int | None, float | None]:
    """The spacing grid (8 or 4) and the share of all steps on a 4px grid.

    The grid is the one that at least 90% of the steps from 4px up sit on. Steps under 4px are
    hairlines and half steps that nearly every system has, so they do not decide it. 2px is not
    reported as a grid: any list of even numbers sits on it, so it says nothing about the design.
    """
    vals = [v for v in values if 0 < v <= 128]
    if not vals:
        return None, None
    on4 = round(sum(1 for v in vals if abs(v / 4 - round(v / 4)) < 0.01) / len(vals) * 100, 1)
    steps = [v for v in vals if v >= 4]
    for base in (8, 4):
        if steps and sum(1 for v in steps if abs(v / base - round(v / base)) < 0.01) / len(steps) >= 0.9:
            return base, on4
    return None, on4


NOT_FONTS = {"true", "false", "normal", "swap", "fallback", "optional", "block", "auto", "inherit", "initial",
             "unset", "bold", "italic", "none", "regular", "medium", "light"}


def _looks_like_font_stack(v: str) -> bool:
    if not v or len(v) > 200 or re.search(r"[{}:$@;]|^\(|\w\(|^[\d.\-]|^u\+", v, re.I):
        return False
    first = v.split(",")[0].strip().strip("'\"").lower()
    return bool(re.match(r"[a-z]", first)) and first not in NOT_FONTS


def _family_primary(stack: str) -> str:  # noqa: D401
    """The first named family in a stack, skipping system and generic keywords."""
    parts = [p.strip().strip("'\"") for p in stack.split(",") if p.strip()]
    for p in parts:
        if p.lower() not in GENERIC and not p.lower().startswith(("ui-", "-apple", "system")):
            return p
    return parts[0] if parts else stack


def _ui_family(families: list[dict]) -> str | None:
    """The interface family: not mono, not generic, a sans stack before a serif one (Inferred from the stacks)."""
    cands = [f for f in families if not f["mono"] and f["primary"].lower() not in GENERIC and not f["arabic"]]
    def serif_only(f: dict) -> bool:
        stack, name = f["stack"].lower(), f["primary"].lower()
        by_stack = bool(re.search(r"(?:^|[\s,])serif\s*$", stack)) and "sans" not in stack
        by_name = "serif" in name and "sans" not in name
        return by_stack or by_name
    cands.sort(key=lambda f: (serif_only(f), -f["uses"]))
    return cands[0]["primary"] if cands else None


ARABIC_FONT_RE = re.compile(r"arab|naskh|kufi|noto sans arabic|cairo|tajawal|almarai|dubai|amiri|reem|harmattan|lateef|scheherazade|tahoma|bbc reith qalam|nassim|frutiger arabic|helvetica neue arabic|al ?jazeera|readex|ibm plex sans arabic|ge ss|din next lt arab", re.I)
GENERIC = {"serif", "sans-serif", "monospace", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace", "cursive", "-apple-system", "blinkmacsystemfont"}


def summarise(tokens: list[dict], signals: dict, media: list[float]) -> dict:
    by_kind: dict[str, list[dict]] = defaultdict(list)
    for t in tokens:
        k = kind_of(t)
        if k:
            t["kind"] = k
            by_kind[k].append(t)

    # Colours ----------------------------------------------------------------------------------
    color_tokens = []
    for t in by_kind["color"]:
        parsed = C.parse(t["value"])
        if parsed:
            rgb, alpha = parsed
            color_tokens.append({**t, "rgb": rgb, "alpha": alpha})
    groups: dict[str, dict] = {}
    for t in color_tokens:
        if t["alpha"] < 0.99:
            continue
        hx = C.to_hex(t["rgb"])
        g = groups.setdefault(hx, {"rgb": t["rgb"], "tokens": [], "themes": set()})
        g["tokens"].append(t["name"])
        g["themes"].add(t["theme"])
    palette = []
    for hx, g in sorted(groups.items(), key=lambda kv: -len(kv[1]["tokens"])):
        entry = C.describe(g["rgb"])
        entry.update({"family": C.hue_family(g["rgb"]), "temperature": C.temperature(g["rgb"]),
                      "uses": len(g["tokens"]), "tokens": sorted(set(g["tokens"]))[:4],
                      "themes": sorted(g["themes"])})
        palette.append(entry)
    roles, role_notes = pick_roles(color_tokens)
    contrast = {}
    bg = roles.get("background") or roles.get("surface")
    if bg:
        bg_rgb = C.parse(bg["hex"])[0]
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
        "token_count": len(color_tokens),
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
        "dark_theme_tokens": sum(1 for t in color_tokens if t["theme"] == "dark"),
        "palette": palette[:40],
    }

    # Typography -------------------------------------------------------------------------------
    stacks = Counter()
    for t in by_kind["font-family"]:
        v = re.sub(r"^font-family\s*:\s*", "", t["value"].strip()).rstrip(";").strip()
        if _looks_like_font_stack(v):
            stacks[v] += 1
    families = []
    for stack, n in stacks.most_common(8):
        primary = _family_primary(stack)
        families.append({"stack": stack, "primary": primary, "uses": n,
                         "generic_fallback": any(g in stack.lower() for g in GENERIC),
                         "arabic": bool(ARABIC_FONT_RE.search(stack)),
                         "mono": bool(re.search(r"mono|code|courier|consol", stack, re.I))})
    sizes = sorted(set(v for v in (px(t["value"]) for t in by_kind["font-size"]) if v and 8 <= v <= 160))
    weights = sorted(set(int(float(t["value"])) for t in by_kind["font-weight"]
                         if re.match(r"^\d{3}(\.0)?$", t["value"].strip()) and 100 <= float(t["value"]) <= 950))
    lhs = []
    for t in by_kind["line-height"]:
        v = t["value"].strip()
        if re.match(r"^\d*\.?\d+$", v) and 0.8 <= float(v) <= 2.5:
            lhs.append(round(float(v), 3))
        elif px(v) and 8 <= px(v) <= 120:
            lhs.append(px(v))
    tracking = sorted(set(t["value"].strip() for t in by_kind["letter-spacing"]
                          if re.match(r"^-?\d*\.?\d+(px|em|rem|%)?$", t["value"].strip())))[:12]
    body = min(sizes, key=lambda s: abs(s - 16)) if sizes else None
    type_block = {
        "families": families,
        "arabic_family": next((part.strip().strip("'\"") for st in stacks for part in st.split(",")
                               if ARABIC_FONT_RE.search(part)), None),
        "mono_family": next((f["primary"] for f in families if f["mono"]), None),
        "ui_family": _ui_family(families),
        "sizes_px": sizes[:40],
        "size_count": len(sizes),
        "body_px_nearest_16": body,
        "scale_ratio": _ratio(sizes),
        "weights": weights,
        "line_heights": sorted(set(lhs))[:20],
        "letter_spacing": tracking,
    }

    # Space, shape, motion -----------------------------------------------------------------------
    spacing = sorted(set(v for v in (px(t["value"]) for t in by_kind["spacing"]) if v is not None and 0 < v <= 256))
    base, on_grid = _base(spacing)
    radii = sorted(set(v for v in (px(t["value"]) for t in by_kind["radius"]) if v is not None and v >= 0))
    pill = any(v >= 999 for v in radii) or any(t["value"].strip() in ("50%", "9999px", "100%") for t in by_kind["radius"])
    shadows = []
    for t in by_kind["shadow"]:
        v = t["value"]
        if re.search(r"\d+px", v) and len(v) < 160 and v not in shadows:
            shadows.append(v)
    durations = sorted(set(d for d in (ms(t["value"]) for t in by_kind["duration"]) if d is not None and 0 < d <= 5000))
    easings = []
    for t in by_kind["easing"]:
        v = t["value"].strip()
        if (v.startswith("cubic-bezier") or v in ("ease", "ease-in", "ease-out", "ease-in-out", "linear")) and v not in easings:
            easings.append(v)
    bps = sorted(set(v for v in (px(t["value"]) for t in by_kind["breakpoint"]) if v and 240 <= v <= 4000))
    bps_media = sorted(set(round(v) for v in media if 240 <= v <= 4000))
    zs = sorted(set(int(float(t["value"])) for t in by_kind["z-index"] if re.match(r"^-?\d+$", t["value"].strip())))
    borders = sorted(set(v for v in (px(t["value"]) for t in by_kind["border-width"]) if v is not None and 0 < v <= 16))

    return {
        "counts": {"tokens": len(tokens), **{k: len(v) for k, v in sorted(by_kind.items())}},
        "color": color_block,
        "typography": type_block,
        "spacing": {"values_px": spacing[:40], "base_px": base, "on_4px_grid_pct": on_grid},
        "radius": {"values_px": [r for r in radii if r < 999][:20], "pill": pill},
        "shadow": {"count": len(shadows), "examples": shadows[:3]},
        "motion": {"durations_ms": durations[:20], "easings": easings[:8]},
        "breakpoints_px": bps[:12],
        "media_query_widths_px": bps_media[:16],
        "z_index": zs[:20],
        "border_widths_px": borders[:10],
        "signals": signals,
    }


def measure_folder(folder: Path, include: list[str], exclude: list[str]) -> tuple[dict, list[str]]:
    tokens, signals, used, media = collect(folder, include, exclude)
    resolve(tokens)
    return summarise(tokens, signals, media), used


def measure_sources(sources: list[tuple]) -> tuple[dict, list[list[str]]]:
    """Measure one site from one or more package folders, read together so references resolve across them."""
    tokens: list[dict] = []
    signals: Counter = Counter()
    media: list[float] = []
    used_all: list[list[str]] = []
    for folder, include, exclude, *rest in sources:
        t, sig, used, med = collect(folder, include, exclude, rest[0] if rest else None)
        tokens += t
        signals.update(sig)
        media += med
        used_all.append(used)
    resolve(tokens)
    return summarise(tokens, dict(signals), media), used_all

