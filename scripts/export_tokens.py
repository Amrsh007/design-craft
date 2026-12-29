#!/usr/bin/env python3
"""
Export one design-craft style system's tokens to a platform's own theme format.

Usage:
  python3 scripts/export_tokens.py --list
  python3 scripts/export_tokens.py --style ember-paper --format flutter  --out lib/theme/app_theme.dart
  python3 scripts/export_tokens.py --style ember-paper --format qss      --out app/theme.qss
  python3 scripts/export_tokens.py --style ember-paper --format compose  --out ui/theme/Theme.kt
  python3 scripts/export_tokens.py --style ember-paper --format compose --package com.example.app.ui.theme
  python3 scripts/export_tokens.py --style ember-paper --format swiftui  --out Theme.swift
  python3 scripts/export_tokens.py --style ember-paper --format tailwind4 --out app.css
  python3 scripts/export_tokens.py --style ember-paper --format dtcg     --out tokens.json
  python3 scripts/export_tokens.py --style ember-paper --format css

  # Your own brand colour on a style's type, radii and motion, once per mode:
  python3 scripts/export_tokens.py --style ember-paper --brand "#1F7A6D" --mode light --format flutter --out lib/theme/light.dart
  python3 scripts/export_tokens.py --style ember-paper --brand "#1F7A6D" --mode dark  --format flutter --out lib/theme/dark.dart

  # A palette traced to nature, an era or a region (scripts/heritage_palette.py --list):
  python3 scripts/export_tokens.py --style ember-paper --heritage ottoman-iznik --mode light --format compose

  # A palette traced from a photo, painting or scene (scripts/image_palette.py):
  python3 scripts/export_tokens.py --style ember-paper --image photo.png --mode dark --format flutter

Formats: flutter (ThemeData + ColorScheme), qss (PySide6 / PyQt style sheet), compose (Jetpack
Compose ColorScheme + Typography + Shapes), swiftui (Color and Font extensions), tailwind4 (CSS-first
@theme block), dtcg (W3C Design Tokens Community Group JSON), css (:root custom properties).

Every value comes from references/catalog-data.json, except the colours when --brand is given: those
come from scripts/palette.py, which solves each text pair for WCAG and APCA from the one brand colour
(--heritage and --image do the same with scripts/heritage_palette.py and scripts/image_palette.py). Sizes in a clamp() use their largest value,
because native platforms scale text with the user's own setting (Dynamic Type, font scale) instead.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from export_design_md import first_family, load_systems, max_size  # noqa: E402

FORMATS = ["flutter", "qss", "compose", "swiftui", "tailwind4", "dtcg", "css"]
COLOR_KEYS = [("--bg", "background"), ("--surface", "surface"), ("--ink", "ink"), ("--muted", "muted"),
              ("--line", "line"), ("--accent", "accent"), ("--accent-ink", "onAccent")]
KOTLIN_PACKAGE_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$")
TYPE_LEVELS = ["display", "h1", "h2", "body", "caption", "mono"]
WEIGHTS = {"display": 700, "h1": 700, "h2": 600, "body": 400, "caption": 500, "mono": 500}


# ---------------------------------------------------------------------------------------------
# Value parsing
# ---------------------------------------------------------------------------------------------
def rgba(value: str) -> tuple[int, int, int, float]:
    value = value.strip()
    m = re.match(r"^#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?$", value)
    if m:
        h = m.group(1)
        a = int(m.group(2), 16) / 255 if m.group(2) else 1.0
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
    m = re.match(r"^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)(?:[\s,/]+([\d.]+))?\s*\)$", value)
    if m:
        return int(float(m.group(1))), int(float(m.group(2))), int(float(m.group(3))), float(m.group(4) or 1)
    raise ValueError(f"Unsupported colour: {value}")


def argb_hex(value: str) -> str:
    r, g, b, a = rgba(value)
    return f"0x{round(a * 255):02X}{r:02X}{g:02X}{b:02X}"


def css_hex(value: str) -> str:
    r, g, b, a = rgba(value)
    return f"#{r:02X}{g:02X}{b:02X}" + (f"{round(a * 255):02X}" if a < 1 else "")


def px(value: str) -> float:
    m = re.match(r"^(-?\d+(?:\.\d+)?)px$", value.strip())
    return float(m.group(1)) if m else 0.0


def type_spec(spec: str) -> dict:
    """`clamp(32px, 4.5vw, 56px) / 1.06 / -0.03em` -> size 56, height 1.06, tracking -1.68px."""
    parts = [p.strip() for p in spec.split("/")]
    size = px(max_size(parts[0]) or "16px") or 16.0
    height = 1.4
    tracking = 0.0
    tabular = "tabular" in spec
    if len(parts) > 1:
        try:
            height = float(parts[1])
        except ValueError:
            pass
    if len(parts) > 2:
        m = re.match(r"^\+?(-?\d+(?:\.\d+)?)em$", parts[2])
        if m:
            tracking = round(float(m.group(1)) * size, 2)
    return {"size": size, "height": height, "tracking": tracking, "tabular": tabular}


def gather(system: dict) -> dict:
    t, eng = system["tokens"], system["engineering"]
    return {
        "id": system["id"],
        "name": system["name_en"],
        "mode": system["mode"],
        "colors": {name: t[var] for var, name in COLOR_KEYS},
        "font_display": first_family(t["--font-display"]),
        "font_body": first_family(t["--font-body"]),
        "type": {lvl: {**type_spec(eng["type_scale"][lvl]), "weight": WEIGHTS[lvl]}
                 for lvl in TYPE_LEVELS if lvl in eng["type_scale"]},
        "radius_card": px(t["--radius-card"]) or float(eng["outer_radius_px"]),
        "radius_btn": min(px(t["--radius-btn"]) or float(eng["inner_radius_px"]), 999.0),
        "radius_inner": float(eng["inner_radius_px"]),
        "grid": int(eng["base_grid_px"]),
        "tap": int(eng["min_tap_target_px"]),
        "ease": eng["motion"]["curve"],
        "ms_fast": int(eng["motion"]["hover_ms"]),
        "ms_base": int(eng["motion"]["transition_ms"]),
    }


def with_brand(d: dict, brand: str, mode: str | None = None) -> dict:
    """The same style with colours built from one brand colour (scripts/palette.py) for one mode."""
    from palette import build, hexa  # noqa: E402  (imported here so the catalog path needs nothing extra)
    mode = mode or d["mode"]
    tokens = build(brand)[mode]
    return {**d, "mode": mode, "id": f"{d['id']}, brand {brand}, {mode}",
            "name": f"{d['name']} {mode.title()}",
            "colors": {name: hexa(tokens[var[2:]]) for var, name in COLOR_KEYS}}


def with_heritage(d: dict, palette_id: str, mode: str | None = None) -> dict:
    """The same style with colours from a heritage palette (scripts/heritage_palette.py) for one mode."""
    from heritage_palette import build as build_heritage, find  # noqa: E402
    from palette import hexa  # noqa: E402
    mode = mode or d["mode"]
    source = find(palette_id)
    tokens = build_heritage(palette_id)[0][mode]
    return {**d, "mode": mode, "id": f"{d['id']}, {palette_id}, {mode}",
            "name": f"{d['name']} {source['name_en']} {mode.title()}",
            "colors": {name: hexa(tokens[var[2:]]) for var, name in COLOR_KEYS}}


def with_image(d: dict, path: str, mode: str | None = None, k: int = 6, seed: int = 1) -> dict:
    """The same style with colours traced from a photo or painting (scripts/image_palette.py) for one mode."""
    from image_palette import build as build_image  # noqa: E402
    from palette import hexa  # noqa: E402
    mode = mode or d["mode"]
    sets, _, source, _ = build_image(path, k, seed)
    tokens = sets[mode]
    return {**d, "mode": mode, "id": f"{d['id']}, {source['id']}, {mode}",
            "name": f"{d['name']} {source['name_en'].split(': ', 1)[-1]} {mode.title()}",
            "colors": {name: hexa(tokens[var[2:]]) for var, name in COLOR_KEYS}}


def bezier(curve: str) -> list[float]:
    m = re.match(r"cubic-bezier\(([^)]+)\)", curve)
    return [float(v) for v in m.group(1).split(",")] if m else [0.2, 0.0, 0.0, 1.0]


def ident(name: str) -> str:
    words = re.split(r"[^A-Za-z0-9]+", name)
    return "".join(w[:1].upper() + w[1:] for w in words if w)


def kebab(name: str) -> str:
    return re.sub(r"(?<!^)([A-Z])", r"-\1", name).lower()


def num(v: float) -> str:
    return f"{v:g}"


# ---------------------------------------------------------------------------------------------
# Writers
# ---------------------------------------------------------------------------------------------
def to_flutter(d: dict) -> str:
    c = d["colors"]
    cls = ident(d["name"]) + "Theme"
    dark = d["mode"] == "dark"
    styles = {"display": "displayMedium", "h1": "headlineMedium", "h2": "titleLarge",
              "body": "bodyLarge", "caption": "labelSmall", "mono": "labelMedium"}
    text_lines = []
    for lvl, slot in styles.items():
        s = d["type"].get(lvl)
        if not s:
            continue
        family = d["font_display"] if lvl in ("display", "h1", "h2") else d["font_body"]
        feats = ", fontFeatures: [FontFeature.tabularFigures()]" if s["tabular"] else ""
        text_lines.append(
            f"        {slot}: TextStyle(fontFamily: '{family}', fontSize: {num(s['size'])}, "
            f"height: {num(s['height'])}, letterSpacing: {num(s['tracking'])}, "
            f"fontWeight: FontWeight.w{s['weight']}, color: ink{feats}),")
    usage = f"MaterialApp(theme: {cls}.theme)"
    if "brand" in d["id"]:
        usage = f"MaterialApp({'darkTheme' if dark else 'theme'}: {cls}.theme), next to the other mode's export"
    return f"""// {d['name']} theme exported from design-craft ({d['id']}). Do not edit values by hand:
// re-export with scripts/export_tokens.py so the app and the design stay in step.
// Needs Flutter 3.27+ (CardThemeData). Fonts: add '{d['font_display']}' and '{d['font_body']}' to
// pubspec.yaml, or the platform fallback is used. Use it as {usage}.
import 'dart:ui' show FontFeature;
import 'package:flutter/material.dart';

class {cls} {{
  static const background = Color({argb_hex(c['background'])});
  static const surface = Color({argb_hex(c['surface'])});
  static const ink = Color({argb_hex(c['ink'])});
  static const muted = Color({argb_hex(c['muted'])});
  static const line = Color({argb_hex(c['line'])});
  static const accent = Color({argb_hex(c['accent'])});
  static const onAccent = Color({argb_hex(c['onAccent'])});

  static const grid = {d['grid']}.0;
  static const minTapTarget = {d['tap']}.0;
  static const double radiusCard = {num(d['radius_card'])};
  static const double radiusInner = {num(d['radius_inner'])};
  static const double radiusButton = {num(d['radius_btn'])};
  static const fast = Duration(milliseconds: {d['ms_fast']});
  static const base = Duration(milliseconds: {d['ms_base']});
  // The style's own curve: brand moments only (references/03 §1, web table).
  static const ease = Cubic({', '.join(num(v) for v in bezier(d['ease']))});
  // Material 3 easing for screen and component transitions on Android and TV.
  static const standard = Cubic(0.2, 0.0, 0.0, 1.0);
  static const emphasizedDecelerate = Cubic(0.05, 0.7, 0.1, 1.0);
  static const emphasizedAccelerate = Cubic(0.3, 0.0, 0.8, 0.15);

  static ThemeData get theme {{
    final scheme = ColorScheme(
      brightness: Brightness.{'dark' if dark else 'light'},
      primary: accent,
      onPrimary: onAccent,
      secondary: accent,
      onSecondary: onAccent,
      error: const Color(0xFFB3261E),
      onError: const Color(0xFFFFFFFF),
      surface: surface,
      onSurface: ink,
      onSurfaceVariant: muted,
      outline: line,
      outlineVariant: line,
    );
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: background,
      fontFamily: '{d['font_body']}',
      materialTapTargetSize: MaterialTapTargetSize.padded,
      dividerTheme: const DividerThemeData(color: line, thickness: 1, space: 1),
      textTheme: const TextTheme(
{chr(10).join(text_lines)}
      ),
      cardTheme: CardThemeData(
        color: surface,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(radiusCard),
          side: const BorderSide(color: line),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: accent,
          foregroundColor: onAccent,
          minimumSize: const Size(minTapTarget, minTapTarget),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(radiusButton)),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: ink,
          side: const BorderSide(color: line),
          minimumSize: const Size(minTapTarget, minTapTarget),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(radiusButton)),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: surface,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusInner),
          borderSide: const BorderSide(color: line),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusInner),
          borderSide: const BorderSide(color: line),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(radiusInner),
          borderSide: const BorderSide(color: accent, width: 2),
        ),
      ),
    );
  }}
}}
"""


def to_qss(d: dict) -> str:
    c = {k: css_hex(v) for k, v in d["colors"].items()}
    body = d["type"].get("body", {"size": 15})
    h1 = d["type"].get("h1", {"size": 24})
    r_btn = min(d["radius_btn"], d["tap"] / 2)
    return f"""/* {d['name']} theme exported from design-craft ({d['id']}).
   Apply with: app.setStyleSheet(Path("theme.qss").read_text(encoding="utf-8"))
   For right-to-left: app.setLayoutDirection(Qt.RightToLeft); QSS has no logical properties, so
   paddings here are symmetric on purpose.
   Qt style sheets take px for font sizes and have no line-height; set QFont families in code if the
   fonts '{d['font_body']}' / '{d['font_display']}' are bundled with the app. */

QWidget {{
    background-color: {c['background']};
    color: {c['ink']};
    font-family: "{d['font_body']}";
    font-size: {num(body['size'])}px;
    selection-background-color: {c['accent']};
    selection-color: {c['onAccent']};
}}

QLabel[role="muted"], QLabel:disabled {{ color: {c['muted']}; }}
QLabel[role="title"] {{ font-family: "{d['font_display']}"; font-size: {num(h1['size'])}px; font-weight: 700; }}

QFrame[role="card"], QGroupBox {{
    background-color: {c['surface']};
    border: 1px solid {c['line']};
    border-radius: {num(d['radius_card'])}px;
    padding: {d['grid'] * 2}px;
}}

QPushButton {{
    min-height: {d['tap']}px;
    padding: 0 {d['grid'] * 2}px;
    border: 1px solid {c['line']};
    border-radius: {num(r_btn)}px;
    background-color: {c['surface']};
    color: {c['ink']};
    font-weight: 600;
}}
QPushButton:hover {{ border-color: {c['accent']}; }}
QPushButton:focus {{ border: 2px solid {c['accent']}; }}
QPushButton:pressed {{ background-color: {c['line']}; }}
QPushButton:disabled {{ color: {c['muted']}; border-style: dashed; }}
QPushButton[primary="true"] {{
    background-color: {c['accent']};
    border-color: {c['accent']};
    color: {c['onAccent']};
}}

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox {{
    min-height: {d['tap'] - 8}px;
    padding: 0 {d['grid'] + 4}px;
    border: 1px solid {c['line']};
    border-radius: {num(d['radius_inner'])}px;
    background-color: {c['surface']};
    color: {c['ink']};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 2px solid {c['accent']};
}}

QListView, QTreeView, QTableView {{
    background-color: {c['surface']};
    border: 1px solid {c['line']};
    border-radius: {num(d['radius_inner'])}px;
    gridline-color: {c['line']};
}}
QListView::item, QTreeView::item {{ min-height: 32px; padding: 0 {d['grid']}px; }}
QListView::item:selected, QTreeView::item:selected, QTableView::item:selected {{
    background-color: {c['accent']};
    color: {c['onAccent']};
}}
QHeaderView::section {{
    background-color: {c['background']};
    color: {c['muted']};
    border: 0;
    border-bottom: 1px solid {c['line']};
    padding: {d['grid']}px;
    font-weight: 600;
}}

QTabBar::tab {{
    min-height: 36px;
    padding: 0 {d['grid'] * 2}px;
    color: {c['muted']};
    border-bottom: 2px solid transparent;
}}
QTabBar::tab:selected {{ color: {c['ink']}; border-bottom-color: {c['accent']}; }}

QMenu {{
    background-color: {c['surface']};
    border: 1px solid {c['line']};
    border-radius: {num(d['radius_inner'])}px;
    padding: 4px;
}}
QMenu::item {{ min-height: 28px; padding: 0 {d['grid'] * 2}px; border-radius: 6px; }}
QMenu::item:selected {{ background-color: {c['accent']}; color: {c['onAccent']}; }}
QMenu::separator {{ height: 1px; background: {c['line']}; margin: 4px 8px; }}

QStatusBar {{ background-color: {c['surface']}; color: {c['muted']}; border-top: 1px solid {c['line']}; }}
QToolTip {{ background-color: {c['ink']}; color: {c['background']}; border: 0; padding: 6px 8px; }}

QScrollBar:vertical {{ width: 10px; background: transparent; }}
QScrollBar::handle:vertical {{ background: {c['line']}; border-radius: 5px; min-height: 32px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
"""


def to_compose(d: dict) -> str:
    c = d["colors"]
    pkg_line = f"package {d['kotlin_package']}\n\n" if d.get("kotlin_package") else ""
    pkg_obj = ident(d["name"])
    dark = d["mode"] == "dark"
    slots = {"display": "displayMedium", "h1": "headlineMedium", "h2": "titleLarge",
             "body": "bodyLarge", "caption": "labelSmall", "mono": "labelMedium"}
    lines = []
    for lvl, slot in slots.items():
        s = d["type"].get(lvl)
        if not s:
            continue
        lines.append(f"    {slot} = TextStyle(fontSize = {num(s['size'])}.sp, lineHeight = {num(round(s['size'] * s['height'], 1))}.sp, "
                     f"letterSpacing = {num(s['tracking'])}.sp, fontWeight = FontWeight.W{s['weight']}"
                     + (', fontFeatureSettings = "tnum"' if s["tabular"] else "") + "),")
    return f"""// {d['name']} theme exported from design-craft ({d['id']}). Re-export instead of editing values.
// Fonts '{d['font_display']}' / '{d['font_body']}': add them as res/font resources or downloadable fonts.
{pkg_line}import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

object {pkg_obj}Tokens {{
    val Background = Color({argb_hex(c['background'])})
    val Surface = Color({argb_hex(c['surface'])})
    val Ink = Color({argb_hex(c['ink'])})
    val Muted = Color({argb_hex(c['muted'])})
    val Line = Color({argb_hex(c['line'])})
    val Accent = Color({argb_hex(c['accent'])})
    val OnAccent = Color({argb_hex(c['onAccent'])})
    val Grid = {d['grid']}.dp
    val MinTapTarget = {max(d['tap'], 48)}.dp
    // The style's own curve: brand moments only (references/03 §1, web table).
    val Ease = CubicBezierEasing({', '.join(num(v) + 'f' for v in bezier(d['ease']))})
    // Material 3 easing and springs for transitions on Android and TV.
    val Standard = CubicBezierEasing(0.2f, 0f, 0f, 1f)
    val EmphasizedDecelerate = CubicBezierEasing(0.05f, 0.7f, 0.1f, 1f)
    val EmphasizedAccelerate = CubicBezierEasing(0.3f, 0f, 0.8f, 0.15f)
    const val SpringDampingSpatial = 0.9f
    const val SpringStiffnessDefaultSpatial = 700f
    const val FastMs = {d['ms_fast']}
    const val BaseMs = {d['ms_base']}
}}

private val Scheme = {'darkColorScheme' if dark else 'lightColorScheme'}(
    primary = {pkg_obj}Tokens.Accent,
    onPrimary = {pkg_obj}Tokens.OnAccent,
    background = {pkg_obj}Tokens.Background,
    onBackground = {pkg_obj}Tokens.Ink,
    surface = {pkg_obj}Tokens.Surface,
    onSurface = {pkg_obj}Tokens.Ink,
    onSurfaceVariant = {pkg_obj}Tokens.Muted,
    outline = {pkg_obj}Tokens.Line,
    outlineVariant = {pkg_obj}Tokens.Line,
)

private val AppTypography = Typography(
{chr(10).join(lines)}
)

private val AppShapes = Shapes(
    small = RoundedCornerShape({num(d['radius_inner'])}.dp),
    medium = RoundedCornerShape({num(d['radius_card'])}.dp),
    large = RoundedCornerShape({num(d['radius_card'])}.dp),
)

@Composable
fun {pkg_obj}Theme(content: @Composable () -> Unit) {{
    MaterialTheme(colorScheme = Scheme, typography = AppTypography, shapes = AppShapes, content = content)
}}
"""


def to_swiftui(d: dict) -> str:
    c = d["colors"]
    name = ident(d["name"])

    def color(v: str) -> str:
        r, g, b, a = rgba(v)
        return f"Color(.sRGB, red: {r / 255:.3f}, green: {g / 255:.3f}, blue: {b / 255:.3f}, opacity: {a:g})"

    styles = {"display": ".largeTitle", "h1": ".title", "h2": ".title2", "body": ".body", "caption": ".caption", "mono": ".caption"}
    fonts = []
    for lvl, rel in styles.items():
        s = d["type"].get(lvl)
        if not s:
            continue
        family = d["font_display"] if lvl in ("display", "h1", "h2") else d["font_body"]
        fonts.append(f'    static let {lvl} = Font.custom("{family}", size: {num(s["size"])}, relativeTo: {rel})'
                     + (".monospacedDigit()" if s["tabular"] else ""))
    return f"""// {d['name']} theme exported from design-craft ({d['id']}). Re-export instead of editing values.
// Font.custom(..., relativeTo:) keeps Dynamic Type; bundle '{d['font_display']}' / '{d['font_body']}' or the system font is used.
// Motion uses Animation.smooth / .snappy: needs iOS 17, macOS 14, tvOS 17 (on older targets use .spring(response:dampingFraction:)).
import SwiftUI

enum {name}Palette {{
    static let background = {color(c['background'])}
    static let surface = {color(c['surface'])}
    static let ink = {color(c['ink'])}
    static let muted = {color(c['muted'])}
    static let line = {color(c['line'])}
    static let accent = {color(c['accent'])}
    static let onAccent = {color(c['onAccent'])}
}}

enum {name}Type {{
{chr(10).join(fonts)}
}}

enum {name}Metrics {{
    static let grid: CGFloat = {d['grid']}
    static let minTapTarget: CGFloat = {d['tap']}
    static let radiusCard: CGFloat = {num(d['radius_card'])}
    static let radiusInner: CGFloat = {num(d['radius_inner'])}
    static let radiusButton: CGFloat = {num(min(d['radius_btn'], d['tap'] / 2))}
    // iOS motion is springs (references/03 §1, Apple table): no bounce for UI changes.
    static let fast = Animation.smooth(duration: {d['ms_fast'] / 1000:g})
    static let base = Animation.smooth(duration: {d['ms_base'] / 1000:g})
    static let snappy = Animation.snappy(duration: {d['ms_base'] / 1000:g})
    // The style's own curve: brand moments only.
    static let brand = Animation.timingCurve({', '.join(num(v) for v in bezier(d['ease']))}, duration: {d['ms_base'] / 1000:g})
}}
"""


def to_tailwind4(d: dict) -> str:
    c = d["colors"]
    lines = [f"  --color-{kebab(k)}: {css_hex(v)};" for k, v in c.items()]
    lines += [f"  --font-display: \"{d['font_display']}\", system-ui, sans-serif;",
              f"  --font-sans: \"{d['font_body']}\", system-ui, sans-serif;"]
    for lvl, s in d["type"].items():
        lines.append(f"  --text-{lvl}: {num(s['size'])}px;")
        lines.append(f"  --text-{lvl}--line-height: {num(s['height'])};")
        if s["tracking"]:
            lines.append(f"  --text-{lvl}--letter-spacing: {num(round(s['tracking'] / s['size'], 3))}em;")
    lines += [f"  --spacing: {d['grid'] / 2:g}px;",
              f"  --radius-card: {num(d['radius_card'])}px;",
              f"  --radius-inner: {num(d['radius_inner'])}px;",
              f"  --radius-button: {num(d['radius_btn'])}px;",
              f"  --ease-brand: {d['ease']};"]
    return (f"/* {d['name']} theme exported from design-craft ({d['id']}) for Tailwind CSS v4.\n"
            "   Use it in place of tailwind.config.js: @import \"tailwindcss\"; then this block.\n"
            "   Classes follow: bg-background, text-ink, text-muted, border-line, bg-accent text-on-accent,\n"
            "   rounded-card, font-display, text-h1, ease-brand. */\n"
            "@theme {\n" + "\n".join(lines) + "\n}\n")


def to_dtcg(d: dict) -> str:
    def color(v: str) -> dict:
        r, g, b, a = rgba(v)
        return {"$type": "color", "$value": {"colorSpace": "srgb", "components": [round(r / 255, 4), round(g / 255, 4), round(b / 255, 4)],
                                             "alpha": a, "hex": f"#{r:02x}{g:02x}{b:02x}"}}

    def dim(v: float) -> dict:
        return {"$type": "dimension", "$value": {"value": v, "unit": "px"}}

    tokens = {
        "$description": f"{d['name']} from design-craft ({d['id']}), {d['mode']} mode",
        "color": {k: color(v) for k, v in d["colors"].items()},
        "font": {
            "display": {"$type": "fontFamily", "$value": [d["font_display"], "system-ui", "sans-serif"]},
            "body": {"$type": "fontFamily", "$value": [d["font_body"], "system-ui", "sans-serif"]},
        },
        "typography": {lvl: {"$type": "typography", "$value": {
            "fontFamily": "{font.display}" if lvl in ("display", "h1", "h2") else "{font.body}",
            "fontSize": {"value": s["size"], "unit": "px"}, "fontWeight": s["weight"],
            "lineHeight": s["height"], "letterSpacing": {"value": s["tracking"], "unit": "px"}}}
            for lvl, s in d["type"].items()},
        "radius": {"card": dim(d["radius_card"]), "inner": dim(d["radius_inner"]), "button": dim(d["radius_btn"])},
        "space": {"grid": dim(d["grid"]), "tap-target": dim(d["tap"])},
        "motion": {
            "ease": {"$type": "cubicBezier", "$value": bezier(d["ease"])},
            "fast": {"$type": "duration", "$value": {"value": d["ms_fast"], "unit": "ms"}},
            "base": {"$type": "duration", "$value": {"value": d["ms_base"], "unit": "ms"}},
        },
    }
    return json.dumps(tokens, indent=2, ensure_ascii=False) + "\n"


def to_css(d: dict) -> str:
    c = d["colors"]
    names = {"background": "bg", "surface": "surface", "ink": "ink", "muted": "muted", "line": "line",
             "accent": "accent", "onAccent": "accent-ink"}
    lines = [f"  --{names[k]}: {v};" for k, v in c.items()]
    lines += [f"  --font-display: \"{d['font_display']}\", system-ui, sans-serif;",
              f"  --font-body: \"{d['font_body']}\", system-ui, sans-serif;",
              f"  --radius-card: {num(d['radius_card'])}px;", f"  --radius-inner: {num(d['radius_inner'])}px;",
              f"  --radius-btn: {num(d['radius_btn'])}px;", f"  --space: {d['grid']}px;",
              f"  --ease: {d['ease']};", f"  --dur-fast: {d['ms_fast']}ms;", f"  --dur-base: {d['ms_base']}ms;"]
    return f"/* {d['name']} from design-craft ({d['id']}) */\n:root {{\n" + "\n".join(lines) + "\n}\n"


WRITERS = {"flutter": to_flutter, "qss": to_qss, "compose": to_compose, "swiftui": to_swiftui,
           "tailwind4": to_tailwind4, "dtcg": to_dtcg, "css": to_css}


def main() -> int:
    ap = argparse.ArgumentParser(description="Export a design-craft style system to a platform theme")
    ap.add_argument("--style", help="Style system id (see --list)")
    ap.add_argument("--format", choices=FORMATS, default="css")
    ap.add_argument("--out", help="Output path (default: stdout)")
    ap.add_argument("--list", action="store_true", help="List style ids")
    ap.add_argument("--brand", help='Use your brand colour ("#1F7A6D", "oklch(...)") instead of the style\'s colours')
    ap.add_argument("--heritage", help="Use a heritage palette (nature, era, region), e.g. ottoman-iznik; "
                    "list them with scripts/heritage_palette.py --list")
    ap.add_argument("--image", help="Use a palette traced from a photo, painting or scene (PNG; other formats "
                    "with Pillow), see scripts/image_palette.py")
    ap.add_argument("--k", type=int, help="With --image: number of colour clusters, 5-8 (default 6)")
    ap.add_argument("--seed", type=int, help="With --image: k-means seed (default 1)")
    ap.add_argument("--package", help="With --format compose: the Kotlin package line for the file, "
                    "e.g. com.example.app.ui.theme (default: none)")
    ap.add_argument("--mode", choices=["light", "dark"],
                    help="With --brand, --heritage or --image: which mode to write (default: the style's own)")
    args = ap.parse_args()
    if sum(bool(v) for v in (args.brand, args.heritage, args.image)) > 1:
        print("Use only one of --brand, --heritage and --image.", file=sys.stderr)
        return 2
    if args.mode and not (args.brand or args.heritage or args.image):
        print("--mode needs --brand, --heritage or --image: a catalog style ships one mode.", file=sys.stderr)
        return 2
    if args.package and args.format != "compose":
        print("--package needs --format compose.", file=sys.stderr)
        return 2
    if args.package and not KOTLIN_PACKAGE_RE.match(args.package):
        print(f"'{args.package}' is not a Kotlin package name (lowercase words joined by dots).", file=sys.stderr)
        return 2
    if (args.k is not None or args.seed is not None) and not args.image:
        print("--k and --seed need --image.", file=sys.stderr)
        return 2

    systems = load_systems()
    if args.list or not args.style:
        for s in systems:
            print(f"{s['id']:24s} {s['mode']:5s} {s['name_en']}")
        return 0 if args.list else 2
    match = [s for s in systems if s["id"] == args.style]
    if not match:
        print(f"Unknown style '{args.style}'. Run --list.", file=sys.stderr)
        return 2
    data = gather(match[0])
    if args.heritage:
        try:
            data = with_heritage(data, args.heritage, args.mode)
        except KeyError:
            print(f"Unknown heritage palette '{args.heritage}'. Run scripts/heritage_palette.py --list.", file=sys.stderr)
            return 2
    if args.image:
        try:
            data = with_image(data, args.image, args.mode, 6 if args.k is None else args.k,
                              1 if args.seed is None else args.seed)
        except (ValueError, OSError) as e:
            print(f"Can't use {args.image}: {e}", file=sys.stderr)
            return 2
    if args.brand:
        try:
            data = with_brand(data, args.brand, args.mode)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
    if args.package:
        data["kotlin_package"] = args.package
    text = WRITERS[args.format](data)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.format} theme for {args.style} to {args.out}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
