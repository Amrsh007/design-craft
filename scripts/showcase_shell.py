#!/usr/bin/env python3
"""
Unified Design Craft Showcase Shell (`showcase_shell.py`).

Provides one consistent architectural theme, sticky frosted header, global primary navigation tabs,
optional scrollable section sub-tabs, 2-column editorial hero + stat ledger, bilingual AR/EN
switching (`dc-lang` / `?lang=`), light/dark theme switching (`dc-theme` / `?theme=`), and
multi-input horizontal tab scrolling (mouse wheel, click-and-drag, chevron step buttons, keyboard,
touch, and thin scrollbar) across:
  - `showcase/*.html` (main Style Library & Generator)
  - `showcase/arabic/index.html` (Arabic-first product demos hub)
  - `showcase/library/*.html` (11 Pattern Library pages & Icon Gallery)
  - `showcase/intelligence/*.html` (12 Design Intelligence pages)
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from font_links import font_link_tags
from icons import inline_svg

_ROOT = Path(__file__).resolve().parent.parent
_SITES_DIR = _ROOT / "data" / "sites"
_MEAS_DIR = _ROOT / "data" / "measurements"
_ICONS_MANIFEST = _ROOT / "icons" / "manifest.json"


def live_counts() -> dict[str, int]:
    """Read real counts directly from data/ and icons/ so no page ever shows stale numbers."""
    sites = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(_SITES_DIR.rglob("*.json"))] if _SITES_DIR.exists() else []
    measured = [s for s in sites if s.get("analysis", {}).get("depth") == "measured"]
    npm_n = 0
    live_n = 0
    for s in measured:
        mp = _MEAS_DIR / f"{s['id']}.json"
        if mp.exists():
            md = json.loads(mp.read_text(encoding="utf-8"))
            if any(src.get("kind", "npm") == "npm" for src in md.get("sources", [])):
                npm_n += 1
            else:
                live_n += 1
    icon_n = json.loads(_ICONS_MANIFEST.read_text(encoding="utf-8")).get("count", 277) if _ICONS_MANIFEST.exists() else 277
    pal_path = _SITES_DIR.parent / "heritage-palettes.json"
    pal_n = len(json.loads(pal_path.read_text(encoding="utf-8"))["palettes"]) if pal_path.exists() else 36
    return {
        "sites": len(sites) or 118,
        "sectors": len({s["sector"] for s in sites}) or 14,
        "measured": len(measured),
        "npm_measured": npm_n,
        "live_measured": live_n,
        "page_only": sum(1 for s in sites if s.get("analysis", {}).get("depth") == "page-structure"),
        "registry": sum(1 for s in sites if s.get("analysis", {}).get("depth") == "registry"),
        "icons": icon_n,
        "palettes": pal_n,
    }


SITE_COUNT = live_counts()["sites"]

STYLE_SUB_TABS = [
    ("systems.html", "الكل (35)", "All Systems (35)"),
    ("apps.html", "تطبيقات الجوال", "Mobile Apps"),
    ("websites.html", "المواقع", "Websites"),
    ("dashboards.html", "لوحات التحكم", "Dashboards & SaaS"),
    ("desktop.html", "سطح المكتب", "Desktop Software"),
    ("components.html", "المكوّنات", "UI Components"),
    ("branding-icons.html", "الهوية والأيقونات", "Icons & Brand"),
    ("motion-shaders.html", "الموشن والحركة", "Motion & Shaders"),
]

CATEGORIES = [
    {
        "slug": "systems",
        "ar": "أنظمة التصميم (35)",
        "en": "All Style Systems",
        "desc_ar": "35 نظام تصميم أصلي متعدد الصفحات (175 صفحة حيّة) موزّعة على 7 مجالات، لكل نظام رموزه وقياساته ومعاينة حيّة وتصدير CSS وJSON.",
        "desc_en": "35 original multi-page design systems (175 live pages) across 7 domains, each with tokens, optical specs, live previews, and CSS/JSON export.",
    },
    {
        "slug": "apps",
        "ar": "تطبيقات الجوال",
        "en": "Mobile Apps",
        "desc_ar": "تطبيقات جوال كاملة متعددة الصفحات (الرئيسية، الاستكشاف، التحليلات، الدفع، المواصفات) بأهداف لمس معايرة وجاهزة للاستيراد.",
        "desc_en": "Multi-page interactive mobile app design systems (Home, Explore, Analytics, Checkout, Specs) with calibrated tap targets.",
    },
    {
        "slug": "websites",
        "ar": "المواقع وصفحات الهبوط",
        "en": "Websites",
        "desc_ar": "مواقع كاملة متعددة الصفحات بهياكل أصلية مع تصدير فوري لمتغيرات الأنماط ورموز التصميم وإعدادات تايلويند.",
        "desc_en": "Full multi-page website architectures with original layouts and instant CSS, design-token JSON and Tailwind export.",
    },
    {
        "slug": "dashboards",
        "ar": "لوحات التحكم والأنظمة السحابية",
        "en": "Dashboards & SaaS",
        "desc_ar": "لوحات تحكم سحابية ومؤسسية كاملة متعددة الصفحات بأرقام مجدولة وتباين قراءة معتمد.",
        "desc_en": "Multi-page SaaS/ERP dashboard systems with tabular numerals, semantic status palettes, and WCAG AA contrast.",
    },
    {
        "slug": "desktop",
        "ar": "برامج سطح المكتب",
        "en": "Desktop Software",
        "desc_ar": "واجهات برامج سطح مكتب كثيفة وهياكل تطبيقات متعددة الصفحات لأدوات المطورين والإنتاجية.",
        "desc_en": "Dense multi-page desktop software shells, keyboard-first workflows, and monospace terminal workspaces.",
    },
    {
        "slug": "components",
        "ar": "مكوّنات الواجهة",
        "en": "UI Components",
        "desc_ar": "أنظمة مكوّنات تفاعلية كاملة بجميع حالاتها مع زوايا متداخلة ودعم كامل للوحة المفاتيح والاتجاهين.",
        "desc_en": "Interactive component architectures with complete state matrices, concentric radii, and accessible keyboard navigation.",
    },
    {
        "slug": "branding-icons",
        "ar": "الهوية والأيقونات",
        "en": "Icons & Brand",
        "desc_ar": "أنظمة هوية وشبكات أيقونات عالية الدقة وأساليب طباعية وتحريرية متعددة الصفحات.",
        "desc_en": "Brand identity books, 1024px app icon squircle grids, and pure editorial typography systems.",
    },
    {
        "slug": "motion-shaders",
        "ar": "الموشن والحركة",
        "en": "Motion & Shaders",
        "desc_ar": "أنظمة حركة مقاسة بمنحنيات تسارع وفيزياء نوابض مع حماية تفضيل تقليل الحركة.",
        "desc_en": "Calibrated motion systems, WebGL/dark editorial palettes, spring physics, and prefers-reduced-motion guards.",
    },
]

# Signature (showcase/DESIGN.md): Umayyad Damascus. Amiri (naskh, Latin and Arabic) for display,
# IBM Plex Sans Arabic for the interface, ablaq bands, an 8-point star tile, a 2:3 proportion.
HUB_FONT_LINKS = font_link_tags("'Amiri'", "'IBM Plex Sans Arabic'", "'JetBrains Mono'")

SVG_SUN = '<svg class="ico ico-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32 1.41-1.41"/></svg>'
SVG_MOON = '<svg class="ico ico-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'

SHELL_CSS = """
:root {
  --bg: #F2F1EE;
  --surface: #FAF9F7;
  --surface-2: #E8E7E4;
  --ink: #1E1C1A;
  --muted: #4E4A44;
  --faint: #5E5A54;
  --line: #D9D8D5;
  --line-strong: #C3C2BF;
  --accent: #2F6B4F;
  --accent-text: #2F6B4F;
  --accent-ink: #FFFFFF;
  --accent-soft: #D8EDE1;
  --accent-2: #23477A;
  --ornament: #C9A23F;
  --success: #157337;
  --danger: #AA413A;
  --warn: #875B0D;
  --cta-bg: #1E1C1A;
  --cta-bg-hover: #34312D;
  --cta-ink: #FAF9F7;
  --code-bg: #1C1B19;
  --code-ink: #ECEBE8;
  --lb-ink: #F4F4F1;
  --modal-bg: rgba(28, 27, 25, 0.86);
  --focus-ring: var(--accent-text);
  /* 2:3 proportion: radius and rhythm steps 4 · 6 · 9 · 12 · 18 · 27 */
  --radius-outer: 9px;
  --radius-inner: 6px;
  --radius-btn: 6px;
  --r-lg: 9px;
  --r-md: 6px;
  --r-sm: 4px;
  --ablaq-dark: 18px;
  --ablaq-light: 12px;
  --star-tile: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='72' height='72' viewBox='0 0 72 72'%3E%3Cg fill='none' stroke='%231E1C1A' stroke-width='1' stroke-linecap='round' stroke-linejoin='round' opacity='0.07'%3E%3Cpath d='M0 36 L-18 28.544 M0 36 L-18 43.456 M36 0 L43.456 -18 M36 0 L28.544 -18 M61.456 61.456 L43.456 54 M36 72 L43.456 54 M36 72 L28.544 54 M10.544 61.456 L28.544 54 M10.544 61.456 L18 43.456 M0 36 L18 43.456 M0 36 L18 28.544 M10.544 10.544 L18 28.544 M10.544 10.544 L28.544 18 M36 0 L28.544 18 M36 0 L43.456 18 M61.456 10.544 L43.456 18 M61.456 10.544 L54 28.544 M72 36 L54 28.544 M72 36 L54 43.456 M61.456 61.456 L54 43.456 M10.544 10.544 L0 6.177 M-10.544 10.544 L0 6.177 M10.544 -10.544 L6.177 0 M10.544 10.544 L6.177 0 M36 72 L28.544 90 M36 72 L43.456 90 M-10.544 61.456 L0 65.823 M10.544 61.456 L0 65.823 M10.544 61.456 L6.177 72 M10.544 82.544 L6.177 72 M72 36 L90 43.456 M72 36 L90 28.544 M82.544 10.544 L72 6.177 M61.456 10.544 L72 6.177 M61.456 10.544 L65.823 0 M61.456 -10.544 L65.823 0 M61.456 82.544 L65.823 72 M61.456 61.456 L65.823 72 M61.456 61.456 L72 65.823 M82.544 61.456 L72 65.823'/%3E%3C/g%3E%3C/svg%3E");
  --shadow-float: 0 24px 64px -16px rgba(28, 27, 25, 0.34);
  --ease: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-draw: cubic-bezier(0.05, 0.7, 0.1, 1);
  --font-display: 'Amiri', 'IBM Plex Sans Arabic', Georgia, serif;
  --font-ui: 'IBM Plex Sans Arabic', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-serif: 'Amiri', Georgia, serif;
  --font-mono: 'JetBrains Mono', 'Cascadia Code', ui-monospace, monospace;
}
[data-theme="dark"] {
  --bg: #1C1B19;
  --surface: #252422;
  --surface-2: #2F2E2C;
  --ink: #ECEBE8;
  --muted: #C0BFBB;
  --faint: #A9A8A4;
  --line: #3D3C3A;
  --line-strong: #504F4D;
  --accent: #89B99F;
  --accent-text: #8EC1A6;
  --accent-ink: #0C0E12;
  --accent-soft: #293A31;
  --accent-2: #95B8EA;
  --success: #76C789;
  --danger: #FE9C91;
  --warn: #E5AC59;
  --cta-bg: #ECEBE8;
  --cta-bg-hover: #FFFFFF;
  --cta-ink: #1C1B19;
  --focus-ring: var(--accent);
  --star-tile: none;
  --shadow-float: 0 28px 80px rgba(0, 0, 0, 0.72);
}
html[dir="ltr"] { --dir: 1; }
html[dir="rtl"] { --dir: -1; }
*, *::before, *::after { box-sizing: border-box; }
html { color-scheme: light dark; }
body {
  margin: 0;
  font-family: var(--font-ui);
  font-size: 15px;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.62;
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3 { margin: 0; line-height: 1.28; font-weight: 700; font-family: var(--font-display); }
p { margin: 0; }
bdi { unicode-bidi: isolate; }
a { color: var(--accent-text); text-underline-offset: 3px; }
code, .mono { font-family: var(--font-mono); font-size: 12.5px; font-variant-numeric: tabular-nums; }
.num { font-variant-numeric: tabular-nums; }
.muted { color: var(--muted); }
:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }
.ico { width: 16px; height: 16px; flex: none; stroke: currentColor; fill: none; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.icon { flex: none; vertical-align: -0.2em; }
[dir="rtl"] .icon--mirror { transform: scaleX(-1); }
.ico-sun { display: none; }
[data-theme="dark"] .ico-moon { display: none; }
[data-theme="dark"] .ico-sun { display: inline-block; }

.wrap {
  max-width: 1280px;
  margin-inline: auto;
  padding-inline: clamp(18px, 3vw, 40px);
}
main.wrap {
  border-inline: 1px dashed var(--line);
  min-height: calc(100vh - 118px);
  min-height: calc(100dvh - 118px);
  padding-block-end: 56px;
}
@media (max-width: 720px) { main.wrap { border-inline: 0; } }

header.topbar {
  position: sticky; inset-block-start: 0; z-index: 40;
  background: color-mix(in srgb, var(--bg) 92%, transparent);
  backdrop-filter: blur(14px);
  border-block-end: 1px solid var(--line);
}
.topbar-inner {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; min-height: 58px; flex-wrap: wrap; padding-block: 6px;
}
.brand {
  display: inline-flex; align-items: center; gap: 10px;
  text-decoration: none; color: var(--ink);
  font-weight: 600; font-size: 14px;
}
:lang(en) .brand { letter-spacing: -0.015em; }
.brand-mark {
  inline-size: 26px; block-size: 26px; border-radius: 6px;
  background: var(--cta-bg); color: var(--cta-ink);
  display: grid; place-items: center;
  font-family: var(--font-mono); font-size: 10.5px; font-weight: 600;
}
.brand-sub {
  font-family: var(--font-mono); font-size: 11px; color: var(--faint);
  font-weight: 500; padding-inline-start: 8px; border-inline-start: 1px solid var(--line);
}
@media (max-width: 680px) { .brand-sub { display: none; } }
.controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.spacer { flex: 1; }

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  min-height: 44px; padding-inline: 14px; border-radius: var(--radius-btn);
  border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font: 500 13.5px/1 var(--font-ui); cursor: pointer; text-decoration: none;
  transition: transform 140ms var(--ease), background-color 150ms var(--ease), border-color 150ms var(--ease), color 150ms var(--ease);
}
.btn:active { transform: scale(0.97); }
.btn-primary {
  background: var(--cta-bg); color: var(--cta-ink); border-color: var(--cta-bg);
  font-weight: 500;
}
.btn-accent {
  background: var(--accent); color: var(--accent-ink); border-color: var(--accent);
  font-weight: 500;
}
.btn-ghost, .btn-quiet {
  background: transparent; border-color: transparent; color: var(--muted);
  padding-inline: 10px;
}
.btn-danger { color: var(--danger); border-color: color-mix(in srgb, var(--danger) 30%, var(--line)); }
.icon-btn { inline-size: 44px; min-inline-size: 44px; min-height: 44px; padding: 0; }

/* Scrollable Tab Strip (wheel, drag, step buttons, keyboard, touch, thin scrollbar) */
.tab-strip-shell {
  display: flex; align-items: center; gap: 2px;
  border-block-start: 1px solid var(--line);
  margin-block-start: 2px;
  position: relative;
}
.sub-strip-shell {
  border-block-start: 0;
  border-block-end: 1px solid var(--line);
  margin-block: 0 22px;
  padding-block: 2px;
}
.tab-step {
  flex: none; inline-size: 44px; min-inline-size: 44px; min-height: 44px; padding: 0;
  border: 0; border-radius: 6px; background: transparent; color: var(--muted);
  display: inline-grid; place-items: center; cursor: pointer;
  transition: background-color 150ms var(--ease), color 150ms var(--ease);
}
.tab-step[hidden] { display: none !important; }
.tab-step[aria-disabled="true"] {
  color: var(--line-strong);
  cursor: default;
  pointer-events: none;
}
nav.cat-bar, nav.sub-bar {
  flex: 1 1 auto; min-inline-size: 0;
  display: flex; align-items: center; gap: 2px;
  padding-inline: 2px;
  overflow-x: auto; overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior-x: contain;
  scrollbar-width: none;
}
nav.cat-bar::-webkit-scrollbar, nav.sub-bar::-webkit-scrollbar { display: none; }
nav.cat-bar.is-dragging, nav.sub-bar.is-dragging { cursor: grabbing; user-select: none; }
nav.cat-bar.fade-left, nav.sub-bar.fade-left {
  -webkit-mask-image: linear-gradient(90deg, transparent 0, black 16px, black 100%);
  mask-image: linear-gradient(90deg, transparent 0, black 16px, black 100%);
}
nav.cat-bar.fade-right, nav.sub-bar.fade-right {
  -webkit-mask-image: linear-gradient(90deg, black 0, black calc(100% - 16px), transparent 100%);
  mask-image: linear-gradient(90deg, black 0, black calc(100% - 16px), transparent 100%);
}
nav.cat-bar.fade-left.fade-right, nav.sub-bar.fade-left.fade-right {
  -webkit-mask-image: linear-gradient(90deg, transparent 0, black 16px, black calc(100% - 16px), transparent 100%);
  mask-image: linear-gradient(90deg, transparent 0, black 16px, black calc(100% - 16px), transparent 100%);
}
.cat-pill, .sub-pill {
  position: relative; flex: none; display: inline-flex; align-items: center; gap: 6px;
  min-height: 44px; padding-inline: 12px;
  color: var(--muted); text-decoration: none; white-space: nowrap;
  font-size: 13px; font-weight: 500;
  border-block-end: 2px solid transparent;
  transition: color 150ms var(--ease), border-color 150ms var(--ease), background-color 150ms var(--ease);
}
:lang(en) .cat-pill, :lang(en) .sub-pill { letter-spacing: -0.01em; }
.cat-pill.active { color: var(--ink); border-block-end-color: var(--ink); font-weight: 600; }
.sub-pill { font-size: 12.5px; border-radius: 6px 6px 0 0; }
.sub-pill.active { color: var(--accent-text); border-block-end-color: var(--accent); font-weight: 600; }
.nav-sep { inline-size: 1px; align-self: center; block-size: 16px; background: var(--line); margin-inline: 6px; flex: none; }

/* Editorial Hero + Stat Strip */
.hero {
  /* Ablaq band: alternating dark and light stone courses in a 3:2 rhythm, drawn once from the reading side */
  position: relative; isolation: isolate;
  padding-block: 36px 42px;
  background: repeating-linear-gradient(calc(90deg * var(--dir, 1)), var(--ink) 0 var(--ablaq-dark),
              transparent var(--ablaq-dark) calc(var(--ablaq-dark) + var(--ablaq-light)))
              0 100% / 100% 6px no-repeat;
}
.hero::before {
  /* One geometric motif per screen: the 8-point star tile behind the title, on a 2:3 field */
  content: ""; position: absolute; z-index: -1; inset-block: 0 12px; inset-inline-end: 0;
  inline-size: min(40%, 360px); aspect-ratio: 2 / 3; max-block-size: calc(100% - 12px);
  background-image: var(--star-tile);
  -webkit-mask-image: linear-gradient(calc(-90deg * var(--dir, 1)), #000 30%, transparent);
  mask-image: linear-gradient(calc(-90deg * var(--dir, 1)), #000 30%, transparent);
}
@media (prefers-reduced-motion: no-preference) {
  .hero { animation: ablaq-draw 640ms var(--ease-draw) both; }
}
@keyframes ablaq-draw { from { background-size: 0 6px; } }
@media (max-width: 900px) { .hero { padding-block: 24px 30px; } .hero::before { inline-size: 46%; } }
.eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  font-family: var(--font-ui); font-size: 12px;
  color: var(--muted); margin-block-end: 12px;
}
.eyebrow-dot { inline-size: 6px; block-size: 6px; border-radius: 999px; background: var(--accent); flex: none; }
.hero h1 {
  margin-block-end: 12px;
  font-size: clamp(30px, 4.2vw, 54px);
  font-weight: 700; line-height: 1.18;
}
:lang(ar) .hero h1 { line-height: 1.28; font-weight: 600; }
.sel-frame {
  position: relative; display: inline-block; padding-inline: 6px;
  border: 1px solid var(--accent);
  background: color-mix(in srgb, var(--accent) 7%, transparent);
}
:lang(ar) .sel-frame { padding-block: 4px 6px; padding-inline: 10px; }
.sel-frame::before, .sel-frame::after {
  content: ""; position: absolute; inline-size: 6px; block-size: 6px;
  background: var(--surface); border: 1.5px solid var(--accent);
}
.sel-frame::before { inset-block-start: -4px; inset-inline-start: -4px; }
.sel-frame::after { inset-block-end: -4px; inset-inline-end: -4px; }
.hero p { color: var(--muted); max-inline-size: 62ch; font-size: 15px; line-height: 1.65; }
.hero-actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-block-start: 20px; }

.stat-strip {
  display: flex; flex-direction: column;
  border: 1px solid var(--line); border-radius: var(--radius-outer);
  background: var(--surface); overflow: hidden;
}
.stat-chip {
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px;
  padding: 11px 16px; border-block-end: 1px solid var(--line);
  font-size: 12.5px; color: var(--muted);
}
.stat-chip:last-child { border-block-end: 0; }
.stat-chip strong {
  font-family: var(--font-mono); font-size: 13.5px; font-weight: 600;
  color: var(--ink); font-variant-numeric: tabular-nums;
}

/* Shared Content Primitives (Cards, Tiles, Inputs, Badges, Tables, Modals) */
.content-body { padding-block-start: 24px; }
.filter-row {
  display: flex; gap: 10px; flex-wrap: wrap; align-items: center;
  margin-block: 0 16px;
}
.search-input, .field {
  min-height: 44px; padding-inline: 12px; border-radius: var(--radius-inner);
  border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font-family: var(--font-ui); font-size: 16px; line-height: 1.4;
}
select.field { padding-block: 8px; }
.search-input { flex: 1 1 280px; padding-inline: 14px; }
.field { inline-size: 100%; }
input.field, textarea.field { display: block; }
@media (min-width: 768px) {
  .search-input, .field { font-size: 13.5px; }
}
.field[aria-invalid="true"] { border-color: var(--danger); }
.label { font-size: 12.5px; font-weight: 500; color: var(--muted); }
.hint { font-size: 12.5px; color: var(--muted); }
.err { font-size: 12.5px; color: var(--danger); display: flex; gap: 6px; align-items: center; }

.card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius-outer); padding: 20px;
}
.grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
.tiles { display: grid; gap: 14px; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); }
.tile {
  display: flex; flex-direction: column; gap: 8px; padding: 18px;
  border-radius: var(--radius-outer); border: 1px solid var(--line);
  background: var(--surface); color: var(--ink); text-decoration: none;
  transition: border-color 150ms var(--ease), transform 150ms var(--ease);
}
.tile .icon { color: var(--accent-text); }
.tile strong { font-size: 15px; font-weight: 600; color: var(--ink); }
.tile .muted { font-size: 13.5px; line-height: 1.55; }

/* Directory & Catalog Map (non-nested boxes, clean visual hierarchy) */
/* Directory as horizontal registers (bands), numbered like a manuscript's table of contents, not a card grid */
.dir-grid { display: grid; grid-template-columns: 1fr; counter-reset: dir; border-block-end: 1px solid var(--line); }
.dir-box {
  display: grid; grid-template-columns: 3.5rem minmax(0, 2fr) minmax(0, 3fr);
  column-gap: 27px; row-gap: 6px; padding-block: 18px;
  border-block-start: 1px solid var(--line);
}
.dir-box::before {
  counter-increment: dir; content: counter(dir, decimal-leading-zero);
  grid-row: 1 / span 2; font-family: var(--font-display); font-size: 36px; line-height: 1;
  color: var(--ornament-text, var(--accent-text));
}
:lang(ar) .dir-box::before { content: counter(dir, arabic-indic); }
.dir-head { grid-column: 2; display: flex; align-items: baseline; flex-wrap: wrap; gap: 6px 12px; }
.dir-title { display: flex; align-items: center; gap: 10px; }
.dir-box h3 { font-size: 22px; font-weight: 700; color: var(--ink); }
.dir-box p { grid-column: 2; font-size: 14px; color: var(--muted); line-height: 1.6; }
.dir-box .dir-links { grid-column: 3; grid-row: 1 / span 2; align-content: center; margin: 0; padding: 0; }
@media (max-width: 760px) {
  .dir-box { grid-template-columns: 2.5rem minmax(0, 1fr); }
  .dir-box .dir-links { grid-column: 2; grid-row: auto; }
}
.dir-links { display: flex; flex-wrap: wrap; gap: 6px; margin-block-start: auto; padding-block-start: 4px; }
.dir-link {
  display: inline-flex; align-items: center; gap: 5px;
  min-height: 44px; padding-inline: 11px; border-radius: 7px;
  border: 1px solid var(--line); background: var(--bg); color: var(--ink);
  font-size: 12.5px; font-weight: 500; text-decoration: none;
  transition: border-color 140ms var(--ease), background-color 140ms var(--ease), color 140ms var(--ease);
}
.dir-link-main {
  border-color: var(--accent); background: var(--accent-soft); color: var(--accent-text); font-weight: 600;
}
.chip-row { display: flex; flex-wrap: wrap; gap: 8px; margin-block: 0 16px; }
.filter-chip {
  display: inline-flex; align-items: center; gap: 6px;
  min-height: 44px; padding-inline: 14px; border-radius: 999px;
  border: 1px solid var(--line); background: var(--surface); color: var(--muted);
  font: 500 13px/1 var(--font-ui); cursor: pointer;
  transition: border-color 140ms var(--ease), background-color 140ms var(--ease), color 140ms var(--ease);
}
.filter-chip[aria-pressed="true"], .filter-chip.is-active {
  background: var(--cta-bg); border-color: var(--cta-bg); color: var(--cta-ink); font-weight: 600;
}
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius-outer); background: var(--surface); }
.index-table { inline-size: 100%; border-collapse: collapse; font-size: 13.5px; }
.index-table th, .index-table td { text-align: start; padding: 11px 14px; border-block-end: 1px solid var(--line); vertical-align: top; }
.index-table tbody tr:last-child td { border-block-end: 0; }
.index-table thead th { background: var(--surface-2); font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--muted); white-space: nowrap; }
/* The mono face has no Arabic: Arabic headers fall back glyph by glyph and look spaced out. */
:lang(ar) .index-table thead th { font-family: var(--font-ui); font-size: 12.5px; }
select.mode-select { min-inline-size: 176px; flex: 0 0 auto; inline-size: auto; cursor: pointer; padding-inline: 12px; }

.badge {
  display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px;
  border-radius: 999px; font-size: 12px; font-weight: 600;
  background: var(--surface-2); color: var(--muted);
}
.badge-ok { background: var(--accent-soft); color: var(--accent-text); }

.section-title {
  margin-block: 32px 18px; padding-block-start: 20px; border-block-start: 1px solid var(--line);
  font-size: 18px; font-weight: 500;
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
:lang(en) .section-title { letter-spacing: -0.02em; }
.section-title span.count { font-family: var(--font-mono); font-size: 12px; color: var(--muted); }

.systems-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 20px; }
@media (max-width: 520px) { .systems-grid { grid-template-columns: 1fr; } }
.sys-card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer);
  overflow: hidden; display: flex; flex-direction: column;
  transition: border-color 160ms var(--ease);
}
.live-frame-wrap {
  position: relative; inline-size: 100%; aspect-ratio: 16 / 10;
  overflow: hidden; background: var(--surface-2); border-block-end: 1px solid var(--line);
  cursor: pointer;
}
.live-frame-wrap iframe {
  position: absolute; inset-block-start: 0; inset-inline-start: 0;
  inline-size: 1200px; block-size: 750px; border: 0;
  transform: scale(0.36); pointer-events: none;
}
html[dir="ltr"] .live-frame-wrap iframe { transform-origin: top left; }
html[dir="rtl"] .live-frame-wrap iframe { transform-origin: top right; }
.frame-overlay-badge {
  position: absolute; inset-block-end: 10px; inset-inline-end: 10px; z-index: 3;
  background: var(--surface); color: var(--ink); border: 1px solid var(--line-strong);
  padding: 5px 10px; border-radius: 6px; font-family: var(--font-mono); font-size: 11px; font-weight: 500;
  opacity: 0; transition: opacity 160ms var(--ease);
}
.sys-body { padding: 16px; display: flex; flex-direction: column; gap: 10px; flex: 1; }
.sys-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; }
.sys-meta h3 { margin-block-end: 4px; font-size: 15.5px; font-weight: 600; line-height: 1.3; }
:lang(en) .sys-meta h3 { letter-spacing: -0.015em; }
.sys-meta p { font-size: 13px; color: var(--muted); line-height: 1.55; }
.sys-pages-tag { font-family: var(--font-mono); font-size: 11px; color: var(--faint); flex: none; }
.eng-line {
  font-family: var(--font-mono); font-size: 11px; color: var(--muted);
  padding-block: 7px; border-block: 1px solid var(--line);
}
.swatches { display: flex; gap: 6px; flex-wrap: wrap; }
.swatch {
  display: inline-flex; align-items: center; gap: 5px; min-height: 44px; padding-inline: 9px; border-radius: 6px;
  border: 1px solid var(--line); background: var(--bg); font-family: var(--font-mono);
  font-size: 11px; color: var(--ink); cursor: pointer;
}
.swatch i { inline-size: 11px; block-size: 11px; border-radius: 3px; border: 1px solid rgba(128,128,128,0.3); display: inline-block; }
.card-actions { display: flex; gap: 6px; flex-wrap: wrap; margin-block-start: auto; padding-block-start: 4px; align-items: center; }
.card-actions .btn-primary { flex: 1 1 130px; min-height: 44px; font-size: 12.5px; }
.card-actions .btn:not(.btn-primary) { min-height: 44px; padding-inline: 10px; font-size: 12px; color: var(--muted); }

.demo-modal {
  inline-size: min(97vw, 1400px); block-size: min(94vh, 960px); block-size: min(94dvh, 960px);
  max-inline-size: none; max-block-size: none;
  padding: 0; color: var(--ink);
  background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
  overflow: hidden; box-shadow: var(--shadow-float);
}
.demo-modal[open] { display: flex; flex-direction: column; }
.demo-modal::backdrop { background: var(--modal-bg); backdrop-filter: blur(8px); }
.demo-modal-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 10px 16px; border-block-end: 1px solid var(--line); background: var(--surface); flex-wrap: wrap;
}
.demo-modal-frame { flex: 1; inline-size: 100%; border: 0; background: var(--bg); }
.toast {
  position: fixed; inset-block-end: 20px; inset-inline-end: 20px; z-index: 110;
  background: var(--cta-bg); color: var(--cta-ink); padding: 10px 16px; border-radius: 8px;
  font-size: 13px; font-weight: 500; box-shadow: var(--shadow-float);
  opacity: 0; transform: translateY(8px);
  pointer-events: none; transition: opacity 160ms var(--ease), transform 160ms var(--ease);
}
.toast.show { opacity: 1; transform: translateY(0); }

footer.foot {
  padding-block: 24px; border-block-start: 1px solid var(--line);
  color: var(--muted); font-size: 12.5px;
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
}

@media (hover: hover) and (pointer: fine) {
  .btn:hover { border-color: var(--line-strong); color: var(--ink); background: var(--surface-2); }
  .btn-primary:hover { background: var(--cta-bg-hover); border-color: var(--cta-bg-hover); color: var(--cta-ink); }
  .btn-accent:hover { background: var(--accent); filter: brightness(1.07); color: var(--accent-ink); }
  .btn-ghost:hover, .btn-quiet:hover { background: var(--surface-2); color: var(--ink); }
  .tab-step:hover { background: var(--surface-2); color: var(--ink); }
  .cat-pill:hover { color: var(--ink); }
  .sub-pill:hover { color: var(--ink); background: color-mix(in srgb, var(--surface-2) 65%, transparent); }
  .tile:hover { border-color: var(--accent); }
  .dir-box:hover { border-color: var(--line-strong); }
  .dir-link:hover { border-color: var(--accent); color: var(--accent-text); background: var(--surface); }
  .filter-chip:hover { border-color: var(--line-strong); color: var(--ink); }
  .filter-chip[aria-pressed="true"]:hover, .filter-chip.is-active:hover { background: var(--cta-bg-hover); border-color: var(--cta-bg-hover); color: var(--cta-ink); }
  .sys-card:hover { border-color: var(--line-strong); }
  .sys-card:hover .frame-overlay-badge { opacity: 1; }
  .swatch:hover { border-color: var(--line-strong); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
"""

PREPAINT_JS = """(function(){try{var s=new URLSearchParams(location.search),w=window.name&&window.name.indexOf('DC_PREFS:')===0?JSON.parse(window.name.slice(9)):{},l=s.get('lang')||w.lang||localStorage.getItem('dc-lang'),t=s.get('theme')||w.theme||localStorage.getItem('dc-theme'),r=document.documentElement;if(!t&&window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)t='dark';if(t==='dark'||t==='light'){r.setAttribute('data-theme',t);r.style.colorScheme=t;localStorage.setItem('dc-theme',t);localStorage.setItem('dc-ar-theme',t);}if(l==='ar'||l==='en'){r.setAttribute('lang',l);r.setAttribute('dir',l==='ar'?'rtl':'ltr');localStorage.setItem('dc-lang',l);}}catch(e){}})();"""

SHELL_JS = """
const toastEl = document.getElementById('toast');
let toastTimer;
function isArLang() {
  return document.documentElement.getAttribute('lang') === 'ar';
}
function tBi(ar, en) {
  return isArLang() ? ar : en;
}
function showToast(msg) {
  if (!toastEl) return;
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2400);
}
function copyText(txt, labelAr, labelEn) {
  const msg = labelEn !== undefined ? tBi(labelAr, labelEn) : (labelAr || tBi('تم النسخ!', 'Copied!'));
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => showToast(msg), () => showToast(msg));
  } else {
    showToast(msg);
  }
}
function downloadJsonObj(obj, filename) {
  const blob = new Blob([JSON.stringify(obj, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  showToast(tBi('تم تحميل ' + filename, 'Downloaded ' + filename));
}
function _readWinPrefs() {
  try {
    if (window.name && window.name.startsWith('DC_PREFS:')) return JSON.parse(window.name.slice(9));
  } catch (e) {}
  return {};
}
function syncNavLinks(lang, theme) {
  document.querySelectorAll('a[href]').forEach(a => {
    const raw = a.getAttribute('href');
    if (!raw || raw.startsWith('#') || raw.startsWith('http://') || raw.startsWith('https://') || raw.startsWith('mailto:') || a.hasAttribute('download')) return;
    if (!raw.split('?')[0].split('#')[0].endsWith('.html')) return;
    const parts = raw.split('#');
    const pq = parts[0].split('?');
    const sp = new URLSearchParams(pq[1] || '');
    if (sp.has('export')) return;
    sp.set('lang', lang);
    sp.set('theme', theme);
    a.setAttribute('href', pq[0] + '?' + sp.toString() + (parts[1] ? '#' + parts[1] : ''));
  });
}
function _savePrefs(lang, theme) {
  try {
    localStorage.setItem('dc-lang', lang);
    localStorage.setItem('dc-theme', theme);
    localStorage.setItem('dc-lib-lang', lang);
    localStorage.setItem('dc-lib-theme', theme);
    localStorage.setItem('dc-ar-theme', theme);
  } catch (e) {}
  try { window.name = 'DC_PREFS:' + JSON.stringify({ lang, theme }); } catch (e) {}
  try {
    const u = new URL(window.location.href);
    if (!u.searchParams.has('export')) {
      u.searchParams.set('lang', lang);
      u.searchParams.set('theme', theme);
      history.replaceState(null, '', u.toString());
    }
  } catch (e) {}
  syncNavLinks(lang, theme);
}
function applyLang(lang) {
  const isAr = lang === 'ar';
  const code = isAr ? 'ar' : 'en';
  window.DC_LANG = code;
  document.documentElement.setAttribute('dir', isAr ? 'rtl' : 'ltr');
  document.documentElement.setAttribute('lang', code);
  document.querySelectorAll('[data-ar][data-en]').forEach(el => {
    el.textContent = el.getAttribute(isAr ? 'data-ar' : 'data-en');
  });
  document.querySelectorAll('[data-ph-ar][data-ph-en]').forEach(el => {
    const val = el.getAttribute(isAr ? 'data-ph-ar' : 'data-ph-en');
    el.setAttribute('placeholder', val);
    if (el.hasAttribute('aria-label') && !el.hasAttribute('data-ar-label')) el.setAttribute('aria-label', val);
  });
  document.querySelectorAll('[data-ar-ph][data-en-ph]').forEach(el => {
    el.setAttribute('placeholder', el.getAttribute(isAr ? 'data-ar-ph' : 'data-en-ph'));
  });
  document.querySelectorAll('[data-ar-label][data-en-label]').forEach(el => {
    el.setAttribute('aria-label', el.getAttribute(isAr ? 'data-ar-label' : 'data-en-label'));
  });
  document.querySelectorAll('[data-title-ar][data-title-en]').forEach(el => {
    el.setAttribute('title', el.getAttribute(isAr ? 'data-title-ar' : 'data-title-en'));
  });
  const titleEl = document.querySelector('title[data-ar][data-en]');
  if (titleEl) document.title = titleEl.getAttribute(isAr ? 'data-ar' : 'data-en');
  if (typeof window.onDcLangChange === 'function') window.onDcLangChange(code);
  document.dispatchEvent(new CustomEvent('dc-lang', { detail: code }));
  syncPreviewIframes(code, document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  requestAnimationFrame(() => {
    if (typeof window.refreshAllTabStrips === 'function') window.refreshAllTabStrips(true);
    if (typeof window.rescaleIframes === 'function') window.rescaleIframes();
  });
}
function syncPreviewIframes(lang, theme) {
  document.querySelectorAll('.live-frame-wrap iframe').forEach(frame => {
    if (!frame.dataset.dcBound) {
      frame.dataset.dcBound = '1';
      frame.addEventListener('load', () => {
        const curLang = document.documentElement.getAttribute('lang') === 'ar' ? 'ar' : 'en';
        const curTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
        try {
          if (frame.contentWindow) frame.contentWindow.postMessage({ type: 'dc-sync', lang: curLang, theme: curTheme }, '*');
        } catch (e) {}
      });
    }
    try {
      if (frame.contentWindow) frame.contentWindow.postMessage({ type: 'dc-sync', lang, theme }, '*');
    } catch (e) {}
  });
}
function toggleTheme() {
  const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  const lang = document.documentElement.getAttribute('lang') === 'ar' ? 'ar' : 'en';
  document.documentElement.setAttribute('data-theme', theme);
  document.documentElement.style.colorScheme = theme;
  _savePrefs(lang, theme);
  syncPreviewIframes(lang, theme);
}
function toggleLang() {
  const next = document.documentElement.getAttribute('lang') === 'ar' ? 'en' : 'ar';
  const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  applyLang(next);
  _savePrefs(next, theme);
}

/* Horizontal Tab Strip Controller: wheel, pointer drag, chevron step buttons, keyboard & active centering */
(function initTabStrips() {
  const shells = document.querySelectorAll('[data-tab-shell]');
  const updaters = [];

  shells.forEach(shell => {
    const bar = shell.querySelector('[data-tab-bar]');
    const prevBtn = shell.querySelector('[data-tab-step="-1"]');
    const nextBtn = shell.querySelector('[data-tab-step="1"]');
    if (!bar) return;

    function getEdges() {
      const children = Array.from(bar.children).filter(el => el.offsetParent !== null);
      if (!children.length) return { overflow: false, canPrev: false, canNext: false, canLeft: false, canRight: false };
      const br = bar.getBoundingClientRect();
      const first = children[0].getBoundingClientRect();
      const last = children[children.length - 1].getBoundingClientRect();
      const isRtl = getComputedStyle(bar).direction === 'rtl';
      const overflow = bar.scrollWidth > bar.clientWidth + 4;
      const leftEdge = Math.min(first.left, last.left);
      const rightEdge = Math.max(first.right, last.right);
      const canLeft = overflow && leftEdge < br.left - 4;
      const canRight = overflow && rightEdge > br.right + 4;
      return {
        overflow,
        isRtl,
        canLeft,
        canRight,
        canPrev: isRtl ? canRight : canLeft,
        canNext: isRtl ? canLeft : canRight
      };
    }

    function updateState(centerActive) {
      const hasOverflow = bar.scrollWidth > bar.clientWidth + 4;
      if (prevBtn) prevBtn.hidden = !hasOverflow;
      if (nextBtn) nextBtn.hidden = !hasOverflow;
      if (centerActive && hasOverflow) {
        const active = bar.querySelector('.active, [aria-current="page"]');
        if (active) {
          const br = bar.getBoundingClientRect();
          const ar = active.getBoundingClientRect();
          if (ar.left < br.left + 8 || ar.right > br.right - 8) {
            const delta = (ar.left + ar.width / 2) - (br.left + br.width / 2);
            bar.scrollLeft += delta;
          }
        }
      }
      const st = getEdges();
      bar.classList.toggle('fade-left', st.canLeft);
      bar.classList.toggle('fade-right', st.canRight);
      if (prevBtn) {
        prevBtn.hidden = !st.overflow;
        prevBtn.setAttribute('aria-disabled', st.canPrev ? 'false' : 'true');
      }
      if (nextBtn) {
        nextBtn.hidden = !st.overflow;
        nextBtn.setAttribute('aria-disabled', st.canNext ? 'false' : 'true');
      }
    }

    function stepBy(dir) {
      const st = getEdges();
      if (!st.overflow) return;
      const screenDir = st.isRtl ? -dir : dir;
      const amount = Math.max(180, Math.round(bar.clientWidth * 0.62)) * screenDir;
      bar.scrollBy({ left: amount, behavior: 'smooth' });
    }

    if (prevBtn) prevBtn.addEventListener('click', () => stepBy(-1));
    if (nextBtn) nextBtn.addEventListener('click', () => stepBy(1));

    bar.addEventListener('wheel', (e) => {
      const st = getEdges();
      if (!st.overflow) return;
      const dy = e.deltaY;
      const dx = e.deltaX;
      if (Math.abs(dy) <= Math.abs(dx) || dy === 0) return;
      const wantNext = dy > 0;
      if ((wantNext && st.canNext) || (!wantNext && st.canPrev)) {
        e.preventDefault();
        const screenDelta = (st.isRtl ? -1 : 1) * dy;
        bar.scrollLeft += screenDelta;
        updateState(false);
      }
    }, { passive: false });

    let isDown = false, startX = 0, startScroll = 0, moved = false;
    bar.addEventListener('pointerdown', (e) => {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      if (bar.scrollWidth <= bar.clientWidth + 3) return;
      isDown = true;
      moved = false;
      startX = e.clientX;
      startScroll = bar.scrollLeft;
    });
    window.addEventListener('pointermove', (e) => {
      if (!isDown) return;
      const dx = e.clientX - startX;
      if (Math.abs(dx) > 6) {
        moved = true;
        bar.classList.add('is-dragging');
      }
      if (moved) {
        bar.scrollLeft = startScroll - dx;
        updateState(false);
      }
    });
    window.addEventListener('pointerup', () => {
      if (!isDown) return;
      isDown = false;
      bar.classList.remove('is-dragging');
      if (moved) setTimeout(() => { moved = false; }, 60);
    });
    bar.addEventListener('click', (e) => {
      if (moved) {
        e.preventDefault();
        e.stopPropagation();
        moved = false;
      }
    }, true);

    bar.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const pills = Array.from(bar.querySelectorAll('a, button'));
      const idx = pills.indexOf(document.activeElement);
      if (idx < 0) return;
      const isRtl = getComputedStyle(bar).direction === 'rtl';
      const step = (e.key === 'ArrowRight') ? (isRtl ? -1 : 1) : (isRtl ? 1 : -1);
      const next = pills[idx + step];
      if (next) {
        e.preventDefault();
        next.focus();
      }
    });

    bar.addEventListener('scroll', () => updateState(false), { passive: true });
    updaters.push(updateState);
  });

  window.refreshAllTabStrips = function (centerActive) {
    updaters.forEach(fn => fn(Boolean(centerActive)));
  };
  window.addEventListener('resize', () => window.refreshAllTabStrips(false));
  window.addEventListener('load', () => window.refreshAllTabStrips(true));
})();

(function initPrefs() {
  const sp = new URLSearchParams(window.location.search);
  const wp = _readWinPrefs();
  let lsLang = null, lsTheme = null;
  try {
    lsLang = localStorage.getItem('dc-lang') || localStorage.getItem('dc-lib-lang');
    lsTheme = localStorage.getItem('dc-theme') || localStorage.getItem('dc-lib-theme') || localStorage.getItem('dc-ar-theme');
  } catch (e) {}
  const defLang = document.documentElement.getAttribute('lang') === 'ar' ? 'ar' : 'en';
  const sysDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  const attrTheme = document.documentElement.getAttribute('data-theme');
  const defTheme = attrTheme ? (attrTheme === 'dark' ? 'dark' : 'light') : (sysDark ? 'dark' : 'light');
  const lang = sp.get('lang') || wp.lang || lsLang || defLang;
  const theme = sp.get('theme') || wp.theme || lsTheme || defTheme;
  document.documentElement.setAttribute('data-theme', theme);
  document.documentElement.style.colorScheme = theme;
  applyLang(lang);
  _savePrefs(lang, theme);
  document.querySelectorAll('[data-swatch-bg]').forEach(el => {
    el.style.background = el.getAttribute('data-swatch-bg');
  });
  if (typeof window.refreshAllTabStrips === 'function') window.refreshAllTabStrips(true);
})();

function rescaleIframes() {
  document.querySelectorAll('.live-frame-wrap').forEach(wrap => {
    const iframe = wrap.querySelector('iframe');
    if (iframe && wrap.clientWidth > 0) {
      iframe.style.transform = `scale(${wrap.clientWidth / 1200})`;
    }
  });
}
window.rescaleIframes = rescaleIframes;
window.addEventListener('resize', rescaleIframes);
window.addEventListener('load', rescaleIframes);

const demoModal = document.getElementById('demoModal');
const demoFrame = document.getElementById('demoFrame');
const demoTitle = document.getElementById('demoTitle');
const demoOpenTab = document.getElementById('demoOpenTab');
function openFullDemo(url, titleAr, titleEn) {
  if (!demoModal) return;
  const lang = isArLang() ? 'ar' : 'en';
  const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  const sep = url.includes('?') ? '&' : '?';
  const fullUrl = `${url}${sep}lang=${lang}&theme=${theme}`;
  const tAr = titleAr || titleEn || '';
  const tEn = titleEn || titleAr || '';
  demoTitle.setAttribute('data-ar', tAr);
  demoTitle.setAttribute('data-en', tEn);
  demoTitle.textContent = isArLang() ? tAr : tEn;
  demoFrame.src = fullUrl;
  demoOpenTab.href = fullUrl;
  if (demoModal.showModal) demoModal.showModal(); else demoModal.setAttribute('open', '');
}
function closeFullDemo() {
  if (!demoModal) return;
  if (demoModal.close) demoModal.close(); else demoModal.removeAttribute('open');
}
if (demoModal) {
  demoModal.addEventListener('close', () => { demoFrame.src = 'about:blank'; });
  demoModal.addEventListener('click', (e) => { if (e.target === demoModal) closeFullDemo(); });
}
"""


def bi(ar: str, en: str, tag: str = "span", cls: str = "", extra: str = "", default_lang: str = "ar") -> str:
    """Bilingual element with data-ar and data-en attributes."""
    c = f' class="{cls}"' if cls else ""
    x = f" {extra}" if extra else ""
    initial = ar if default_lang == "ar" else en
    return (f'<{tag}{c}{x} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">'
            f"{html.escape(initial)}</{tag}>")


def render_tab_strip(pills_html: str, nav_cls: str, aria_en: str, aria_ar: str, shell_cls: str = "", default_lang: str = "en") -> str:
    prev_icon = inline_svg("chevron-left", 16)
    next_icon = inline_svg("chevron-right", 16)
    aria_cur = aria_ar if default_lang == "ar" else aria_en
    prev_lbl = "تمرير التبويبات للخلف" if default_lang == "ar" else "Scroll tabs backward"
    next_lbl = "تمرير التبويبات للأمام" if default_lang == "ar" else "Scroll tabs forward"
    s_cls = f"tab-strip-shell {shell_cls}".strip()
    return f"""<div class="{s_cls}" data-tab-shell>
        <button type="button" class="tab-step" data-tab-step="-1" hidden aria-label="{prev_lbl}" data-ar-label="تمرير التبويبات للخلف" data-en-label="Scroll tabs backward">{prev_icon}</button>
        <nav class="{nav_cls}" data-tab-bar aria-label="{html.escape(aria_cur)}" data-ar-label="{html.escape(aria_ar)}" data-en-label="{html.escape(aria_en)}">
          {pills_html}
        </nav>
        <button type="button" class="tab-step" data-tab-step="1" hidden aria-label="{next_lbl}" data-ar-label="تمرير التبويبات للأمام" data-en-label="Scroll tabs forward">{next_icon}</button>
      </div>"""


def render_global_nav(active_slug: str, root_prefix: str = "", default_lang: str = "en") -> str:
    counts = live_counts()
    style_slugs = {"systems", "apps", "websites", "dashboards", "desktop", "components", "branding-icons", "motion-shaders"}
    top_items = [
        ("index", f"{root_prefix}index.html", "نظرة عامة والفهرس", "Overview & Catalog"),
        ("systems", f"{root_prefix}systems.html", "أنظمة التصميم (35)", "Style Systems (35)"),
        ("arabic", "index.html" if active_slug == "arabic" and root_prefix == "../" else f"{root_prefix}arabic/index.html", "نماذج عربية (4)", "Arabic-First (4)"),
        ("library", "index.html" if active_slug == "library" and root_prefix == "../" else f"{root_prefix}library/index.html", "مكتبة الأنماط (11)", "Pattern Library (11)"),
        ("palettes", f"{root_prefix}palettes.html", f"باليتات التراث ({counts['palettes']})", f"Heritage Palettes ({counts['palettes']})"),
        ("intelligence", "index.html" if active_slug == "intelligence" and root_prefix == "../" else f"{root_prefix}intelligence/index.html", f"ذكاء التصميم ({counts['sites']})", f"Design Intelligence ({counts['sites']})"),
        ("sites", f"{root_prefix}sites.html", f"المواقع الحقيقية ({counts['measured']})", f"Real Sites ({counts['measured']})"),
        ("generator", f"{root_prefix}generator.html", "المولّد والتصدير", "Generator"),
    ]
    links = []
    for slug, href, ar, en in top_items:
        is_act = (slug == active_slug) or (slug == "systems" and active_slug in style_slugs)
        cls = "cat-pill active" if is_act else "cat-pill"
        txt = ar if default_lang == "ar" else en
        aria = ' aria-current="page"' if is_act else ""
        links.append(f'<a class="{cls}" href="{href}"{aria} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">{html.escape(txt)}</a>')
    return render_tab_strip("\n          ".join(links), "cat-bar", "Primary showcase sections", "أقسام المعرض الرئيسية", default_lang=default_lang)


def render_sub_nav(sub_tabs: list[tuple[str, str, str]], active_href: str, aria_en: str, aria_ar: str, default_lang: str = "ar") -> str:
    """Render a scrollable secondary tab strip for multi-page sections (`library/`, `intelligence/`, `arabic/`)."""
    pills = []
    for href, ar, en in sub_tabs:
        is_act = href == active_href
        cls = "sub-pill active" if is_act else "sub-pill"
        aria = ' aria-current="page"' if is_act else ""
        txt = ar if default_lang == "ar" else en
        pills.append(f'<a class="{cls}" href="{html.escape(href)}"{aria} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">{html.escape(txt)}</a>')
    return render_tab_strip("\n          ".join(pills), "sub-bar", aria_en, aria_ar, shell_cls="sub-strip-shell", default_lang=default_lang)


def render_stat_chips(chips: list[tuple[str, str, str, str | None]], default_lang: str = "ar") -> str:
    """Render `.stat-chip` items: (label_ar, label_en, val_en, val_ar_optional)."""
    out = []
    for label_ar, label_en, val_en, val_ar in chips:
        lbl = bi(label_ar, label_en, default_lang=default_lang)
        if val_ar and val_ar != val_en:
            v_init = val_ar if default_lang == "ar" else val_en
            val = f'<strong data-ar="{html.escape(val_ar)}" data-en="{html.escape(val_en)}">{html.escape(v_init)}</strong>'
        else:
            val = f"<strong>{html.escape(val_en)}</strong>"
        out.append(f'<div class="stat-chip">{lbl}{val}</div>')
    return "\n        ".join(out)


def render_shell(
    *,
    title_ar: str,
    title_en: str,
    desc_ar: str,
    desc_en: str,
    active_slug: str,
    body_html: str,
    root_prefix: str = "",
    default_lang: str = "en",
    eyebrow_ar: str | None = None,
    eyebrow_en: str | None = None,
    hero_h1_html: str = "",
    hero_cta_html: str = "",
    stats_html: str = "",
    sub_nav_html: str = "",
    extra_fonts: str = "",
    extra_css: str = "",
    extra_js: str = "",
    include_modal: bool = False,
    foot_ar: str = "design-craft — مهارة هندسة التصميم الأصلي · رخصة MIT.",
    foot_en: str = "design-craft — UI/UX design engineering skill · MIT License.",
    sys_count: int = 35,
) -> str:
    counts = live_counts()
    eyebrow_ar = eyebrow_ar or f"مهارة هندسة التصميم · {sys_count} نظاماً · {counts['sites']} موقعاً ({counts['measured']} مقيساً)"
    eyebrow_en = eyebrow_en or f"DESIGN ENGINEERING SKILL · {sys_count} SYSTEMS · {counts['sites']} SITES ({counts['measured']} MEASURED)"
    is_ar = default_lang == "ar"
    dir_attr = "rtl" if is_ar else "ltr"
    lang_btn_txt = "English" if is_ar else "العربية"
    title_init = f"{title_ar} — هندسة التصميم" if is_ar else f"{title_en} — Design Craft"
    brand_init = "هندسة التصميم" if is_ar else "Design Craft"
    sub_ar = f"{sys_count} نظاماً · {counts['sites']} موقعاً · {counts['icons']} أيقونة"
    sub_en = f"{sys_count} SYSTEMS · {counts['sites']} SITES · {counts['icons']} ICONS"
    sub_init = sub_ar if is_ar else sub_en
    gen_init = "المولّد" if is_ar else "Generator"
    eyebrow_init = eyebrow_ar if is_ar else eyebrow_en
    desc_init = desc_ar if is_ar else desc_en
    foot_init = foot_ar if is_ar else foot_en
    theme_lbl = "تبديل الثيم" if is_ar else "Toggle theme"

    h1_inner = hero_h1_html or bi(title_ar, title_en, default_lang=default_lang)

    modal_block = ""
    if include_modal:
        m_title = "معاينة التصميم متعدد الصفحات" if is_ar else "Live Multi-Page Design"
        m_open = "فتح بملء الشاشة" if is_ar else "Open Full Tab"
        m_close = "إغلاق" if is_ar else "Close"
        modal_block = f"""
  <dialog class="demo-modal" id="demoModal" aria-labelledby="demoTitle">
    <div class="demo-modal-bar">
      <strong id="demoTitle" style="font-size:14px;font-weight:600" data-ar="معاينة التصميم متعدد الصفحات" data-en="Live Multi-Page Design">{m_title}</strong>
      <div style="display:flex;gap:8px">
        <a class="btn btn-primary" id="demoOpenTab" href="#" target="_blank" rel="noopener" data-ar="فتح بملء الشاشة" data-en="Open Full Tab">{m_open}</a>
        <button type="button" class="btn" autofocus onclick="closeFullDemo()" data-ar="إغلاق" data-en="Close">{m_close}</button>
      </div>
    </div>
    <iframe class="demo-modal-frame" id="demoFrame" src="about:blank" title="Full screen live design"></iframe>
  </dialog>"""

    return f"""<!DOCTYPE html>
<html lang="{default_lang}" dir="{dir_attr}" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title data-ar="{html.escape(title_ar)} — هندسة التصميم" data-en="{html.escape(title_en)} — Design Craft">{html.escape(title_init)}</title>
  <script>{PREPAINT_JS}</script>
{HUB_FONT_LINKS}{extra_fonts}  <style>{SHELL_CSS}{extra_css}</style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="{root_prefix}index.html">
        <span class="brand-mark">DC</span>
        <span data-ar="هندسة التصميم" data-en="Design Craft">{brand_init}</span>
        <span class="brand-sub" data-ar="{html.escape(sub_ar)}" data-en="{html.escape(sub_en)}">{html.escape(sub_init)}</span>
      </a>
      <div class="controls">
        <button type="button" class="btn btn-ghost" onclick="toggleLang()" data-ar="English" data-en="العربية">{lang_btn_txt}</button>
        <button type="button" class="btn icon-btn" onclick="toggleTheme()" aria-label="{theme_lbl}" data-ar-label="تبديل الثيم" data-en-label="Toggle theme">{SVG_SUN}{SVG_MOON}</button>
        <a class="btn btn-primary" href="{root_prefix}generator.html" data-ar="المولّد" data-en="Generator">{gen_init}</a>
      </div>
    </div>
    <div class="wrap">
      {render_global_nav(active_slug, root_prefix=root_prefix, default_lang=default_lang)}
    </div>
  </header>

  <main class="wrap">
    <section class="hero band band--ablaq" data-motif="star-8">
      <div>
        <h1>{h1_inner}</h1>
        <p data-ar="{html.escape(desc_ar)}" data-en="{html.escape(desc_en)}">{html.escape(desc_init)}</p>
        {hero_cta_html}
      </div>
    </section>
    {sub_nav_html}
    <div class="content-body">
{body_html}
    </div>
  </main>
{modal_block}
  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <footer class="wrap foot">
    <span data-ar="{html.escape(foot_ar)}" data-en="{html.escape(foot_en)}">{html.escape(foot_init)}</span>
    <span class="mono" data-ar="النسخة المفتوحة · MIT" data-en="design-craft · MIT">{"النسخة المفتوحة · MIT" if is_ar else "design-craft · MIT"}</span>
  </footer>
  <script>{SHELL_JS}{extra_js}</script>
</body>
</html>
"""
