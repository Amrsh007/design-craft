"""Colour parsing and colour science: HEX, RGB, HSL and OKLCH, WCAG contrast and hue families."""

from __future__ import annotations

import math
import re

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
FUNC_RE = re.compile(r"^(rgba?|hsla?|oklch)\(\s*([^()]*)\)$", re.I)
NAMED = {"white": (255, 255, 255), "black": (0, 0, 0)}


def _num(token: str, scale: float = 1.0) -> float:
    token = token.strip()
    if token.endswith("%"):
        return float(token[:-1]) / 100 * scale
    if token.endswith("deg"):
        return float(token[:-3])
    return float(token)


def _hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    h, s, l = (h % 360) / 360, max(0.0, min(1.0, s)), max(0.0, min(1.0, l))
    if s == 0:
        v = round(l * 255)
        return v, v, v
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    def hue(t: float) -> float:
        t %= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    return tuple(round(hue(h + o) * 255) for o in (1 / 3, 0, -1 / 3))  # type: ignore[return-value]


def _oklch_to_rgb(l: float, c: float, h: float) -> tuple[int, int, int]:
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    lin = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)

    def enc(v: float) -> int:
        v = max(0.0, min(1.0, v))
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        return round(v * 255)

    return tuple(enc(v) for v in lin)  # type: ignore[return-value]


def parse(value: str) -> tuple[tuple[int, int, int], float] | None:
    """Parse one CSS colour value into (rgb, alpha). Returns None for anything else."""
    v = value.strip().strip("'\"").strip()
    low = v.lower()
    if low in NAMED:
        return NAMED[low], 1.0
    if HEX_RE.match(v):
        h = v[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        alpha = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return rgb, alpha  # type: ignore[return-value]
    m = FUNC_RE.match(v)
    if not m:
        return None
    kind, body = m.group(1).lower(), m.group(2)
    if "var(" in body or "calc(" in body or "from" in body:
        return None
    parts = [p for p in re.split(r"[\s,/]+", body.strip()) if p]
    try:
        alpha = _num(parts[3], 1.0) if len(parts) > 3 else 1.0
        if kind.startswith("rgb"):
            rgb = tuple(max(0, min(255, round(_num(p, 255.0)))) for p in parts[:3])
        elif kind.startswith("hsl"):
            rgb = _hsl_to_rgb(_num(parts[0]), _num(parts[1], 1.0) if parts[1].endswith("%") else float(parts[1]) / 100,
                              _num(parts[2], 1.0) if parts[2].endswith("%") else float(parts[2]) / 100)
        else:
            l = _num(parts[0], 1.0) if parts[0].endswith("%") else float(parts[0])
            c = _num(parts[1], 0.4) if parts[1].endswith("%") else float(parts[1])
            h = 0.0 if parts[2] == "none" else _num(parts[2])
            rgb = _oklch_to_rgb(l, c, h)
    except (ValueError, IndexError):
        return None
    if len(rgb) != 3:
        return None
    return rgb, max(0.0, min(1.0, alpha))  # type: ignore[return-value]


def to_hex(rgb) -> str:
    return "#" + "".join(f"{c:02X}" for c in rgb)


def to_hsl(rgb) -> tuple[int, int, int]:
    r, g, b = (c / 255 for c in rgb)
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0, 0, round(l * 100)
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = (g - b) / d + (6 if g < b else 0)
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return round(h * 60) % 360, round(s * 100), round(l * 100)


def to_oklch(rgb) -> tuple[float, float, float]:
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    A = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    B = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(A, B)
    H = math.degrees(math.atan2(B, A)) % 360 if C > 0.002 else 0.0
    return round(L, 3), round(C, 3), round(H, 1)


def oklch_css(rgb) -> str:
    l, c, h = to_oklch(rgb)
    return f"oklch({l:.3f} {c:.3f} {h:.1f})"


def luminance(rgb) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def wcag_level(ratio: float) -> str:
    if ratio >= 7:
        return "AAA"
    if ratio >= 4.5:
        return "AA"
    if ratio >= 3:
        return "AA-large"
    return "fail"


def is_neutral(rgb) -> bool:
    return to_oklch(rgb)[1] < 0.03


HUE_FAMILIES = [(20, "red"), (50, "orange"), (100, "yellow"), (165, "green"), (215, "teal"),
                (270, "blue"), (320, "violet"), (350, "magenta"), (360, "red")]


def hue_family(rgb) -> str:
    if is_neutral(rgb):
        return "neutral"
    h = to_oklch(rgb)[2]
    for limit, name in HUE_FAMILIES:
        if h < limit:
            return name
    return "red"


def temperature(rgb) -> str:
    """Warm, cool or neutral, from the OKLCH hue."""
    if is_neutral(rgb):
        return "neutral"
    h = to_oklch(rgb)[2]
    return "warm" if (h < 110 or h >= 330) else "cool"


def hue_distance(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def harmony(hues: list[float]) -> str:
    """Name the relation between the main chromatic hues (an analytical label, not a measurement)."""
    if not hues:
        return "achromatic"
    hues = sorted(set(round(h) for h in hues))
    if len(hues) == 1:
        return "monochromatic"
    spread = max(hue_distance(a, b) for a in hues for b in hues)
    if spread <= 60:
        return "analogous"
    if any(150 <= hue_distance(a, b) <= 210 for a in hues for b in hues):
        if len(hues) >= 3 and any(100 <= hue_distance(a, b) <= 140 for a in hues for b in hues):
            return "triadic"
        return "complementary"
    if len(hues) >= 3 and any(100 <= hue_distance(a, b) <= 140 for a in hues for b in hues):
        return "triadic"
    return "mixed"


def describe(rgb) -> dict:
    h, s, l = to_hsl(rgb)
    return {"hex": to_hex(rgb), "rgb": list(rgb), "hsl": [h, s, l], "oklch": oklch_css(rgb)}
