#!/usr/bin/env python3
"""
Builds the design-craft showcase:
  - 35 original multi-page interactive designs (5 navigable pages each = 175 pages) in `showcase/demos/`
  - 8 category pages (overview + 7 categories), every design rendered live from its own tokens
  - Multi-Page Design Generator & Exporter (`generator.html`: HTML, CSS, Tailwind config, design-token JSON)
  - Arabic / English switching across all pages, controls, options and demos
  - 4 Arabic-first demos in `showcase/arabic/` (written by `arabic_demos.py`)
  - the pattern library and icon gallery in `showcase/library/` (written by `library_pages.py`)
  - the design-intelligence pages in `showcase/intelligence/` (written by `intelligence_pages.py`)

Everything is generated from `references/catalog-data.json`; no external images or media are used.
The open-licensed fonts each system names load from the Google Fonts CDN (`display=swap`, see
`font_links.py`); offline, pages fall back to the system fonts in each stack.

Usage:
  python build_showcase.py
"""

import html
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import arabic_demos  # noqa: E402
import intelligence_pages  # noqa: E402
import library_pages  # noqa: E402
import full_demos  # noqa: E402
from font_links import font_href, font_link_tags  # noqa: E402

SKILL_ROOT = SCRIPT_DIR.parent
REFS = SKILL_ROOT / "references"
SHOWCASE = SKILL_ROOT / "showcase"
SHOWCASE.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    {
        "slug": "index",
        "ar": "نظرة عامة",
        "en": "Overview",
        "desc_ar": "35 نظام تصميم أصلي متعدد الصفحات (175 صفحة حيّة) مع رموز وقياسات لكل نظام ومولّد تصاميم.",
        "desc_en": "35 original multi-page design systems (175 live pages) with tokens, specs and a design generator.",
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

SHARED_CSS = """
:root {
  --bg: #F6F6F4;
  --surface: #FDFDFC;
  --surface-2: #EFEFE9;
  --ink: #18181A;
  --muted: #5C5D62;
  --faint: #696B72;
  --line: #E4E4DE;
  --line-strong: #CECEC6;
  --accent: #1F7A6D;
  --accent-text: #17675B;
  --accent-ink: #FFFFFF;
  --cta-bg: #1E1F22;
  --cta-bg-hover: #2E3035;
  --cta-ink: #FDFDFC;
  --code-bg: #121316;
  --code-ink: #ECEEE9;
  --lb-ink: #F4F4F1;
  --modal-bg: rgba(14, 14, 16, 0.86);
  --radius-outer: 12px;
  --radius-inner: 8px;
  --radius-btn: 8px;
  --shadow-float: 0 24px 64px -16px rgba(14, 14, 16, 0.34);
  --ease: cubic-bezier(0.16, 1, 0.3, 1);
  --font-ui: 'Inter', 'IBM Plex Sans Arabic', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-serif: 'Georgia', 'Times New Roman', serif;
  --font-mono: 'JetBrains Mono', 'Cascadia Code', ui-monospace, monospace;
}
[data-theme="dark"] {
  --bg: #0E0E10;
  --surface: #141417;
  --surface-2: #1C1C20;
  --ink: #EFEFEB;
  --muted: #B9B9BF;
  --faint: #8A8B92;
  --line: #25252A;
  --line-strong: #37373F;
  --accent: #4FC3B0;
  --accent-text: #6FD3C2;
  --accent-ink: #0B0D10;
  --cta-bg: #EFEFEB;
  --cta-bg-hover: #FFFFFF;
  --cta-ink: #0E0E10;
  --shadow-float: 0 28px 80px rgba(0, 0, 0, 0.72);
}
*, *::before, *::after { box-sizing: border-box; }
html { color-scheme: light dark; }
body {
  margin: 0;
  font-family: var(--font-ui);
  background: var(--bg);
  color: var(--ink);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.num { font-variant-numeric: tabular-nums; }
.mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
.ico { width: 15px; height: 15px; flex: none; stroke: currentColor; fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }

.wrap {
  max-width: 1280px;
  margin-inline: auto;
  padding-inline: clamp(18px, 3vw, 40px);
}
main.wrap {
  border-inline: 1px dashed var(--line);
  min-height: calc(100vh - 112px);
  min-height: calc(100dvh - 112px);
  padding-bottom: 56px;
}
@media (max-width: 720px) { main.wrap { border-inline: 0; } }

header.topbar {
  position: sticky; top: 0; z-index: 40;
  background: color-mix(in srgb, var(--bg) 92%, transparent);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--line);
}
.topbar-inner {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; min-height: 58px; flex-wrap: wrap; padding-block: 6px;
}
.brand {
  display: inline-flex; align-items: center; gap: 10px;
  text-decoration: none; color: var(--ink);
  font-weight: 600; font-size: 14px; letter-spacing: -0.015em;
}
.brand-mark {
  width: 24px; height: 24px; border-radius: 6px;
  background: var(--cta-bg); color: var(--cta-ink);
  display: grid; place-items: center;
  font-family: var(--font-mono); font-size: 10.5px; font-weight: 600;
}
.brand-sub {
  font-family: var(--font-mono); font-size: 11px; color: var(--faint);
  font-weight: 500; padding-inline-start: 8px; border-inline-start: 1px solid var(--line);
}
@media (max-width: 640px) { .brand-sub { display: none; } }
.controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  min-height: 44px; padding: 0 14px; border-radius: var(--radius-btn);
  border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font: 500 13px/1 var(--font-ui); cursor: pointer; text-decoration: none;
  transition: transform 140ms var(--ease), background 150ms var(--ease), border-color 150ms var(--ease), color 150ms var(--ease);
}
.btn:active { transform: scale(0.97); }
.btn-primary {
  background: var(--cta-bg); color: var(--cta-ink); border-color: var(--cta-bg);
  font-weight: 500;
}
.btn-ghost {
  background: transparent; border-color: transparent; color: var(--muted);
  padding-inline: 10px;
}

nav.cat-bar {
  display: flex; gap: 2px; overflow-x: auto; scrollbar-width: none;
  border-top: 1px solid var(--line); margin-top: 2px;
}
nav.cat-bar::-webkit-scrollbar { display: none; }
.cat-pill {
  position: relative; flex: none; display: inline-flex; align-items: center; gap: 6px;
  min-height: 44px; padding: 0 13px;
  color: var(--muted); text-decoration: none;
  font-size: 13px; font-weight: 500; letter-spacing: -0.01em;
  border-bottom: 2px solid transparent;
  transition: color 150ms var(--ease), border-color 150ms var(--ease);
}
.cat-pill.active { color: var(--ink); border-bottom-color: var(--ink); font-weight: 600; }
.nav-sep { width: 1px; align-self: center; height: 16px; background: var(--line); margin-inline: 6px; flex: none; }

.hero {
  padding-block: 36px 28px;
  border-bottom: 1px solid var(--line);
  display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(280px, 1fr);
  gap: 28px; align-items: end;
}
@media (max-width: 900px) { .hero { grid-template-columns: 1fr; padding-block: 24px 20px; } }
.eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.04em;
  color: var(--muted); margin-bottom: 12px;
}
.eyebrow-dot { width: 6px; height: 6px; border-radius: 999px; background: var(--accent); }
.hero h1 {
  margin: 0 0 12px;
  font-size: clamp(28px, 3.8vw, 46px);
  font-weight: 500; line-height: 1.1; letter-spacing: -0.038em;
}
.sel-frame {
  position: relative; display: inline-block; padding: 0 6px;
  border: 1px solid var(--accent);
  background: color-mix(in srgb, var(--accent) 7%, transparent);
}
.sel-frame::before, .sel-frame::after {
  content: ""; position: absolute; width: 6px; height: 6px;
  background: var(--surface); border: 1.5px solid var(--accent);
}
.sel-frame::before { top: -4px; inset-inline-start: -4px; }
.sel-frame::after { bottom: -4px; inset-inline-end: -4px; }
.hero p { margin: 0; color: var(--muted); max-width: 60ch; font-size: 15px; line-height: 1.65; }
.hero-actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 20px; }

.stat-strip {
  display: flex; flex-direction: column;
  border: 1px solid var(--line); border-radius: var(--radius-outer);
  background: var(--surface); overflow: hidden;
}
.stat-chip {
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px;
  padding: 11px 16px; border-bottom: 1px solid var(--line);
  font-size: 12.5px; color: var(--muted);
}
.stat-chip:last-child { border-bottom: 0; }
.stat-chip strong {
  font-family: var(--font-mono); font-size: 14px; font-weight: 600;
  color: var(--ink); font-variant-numeric: tabular-nums;
}

.filter-row {
  display: flex; gap: 10px; flex-wrap: wrap; align-items: center;
  margin-block: 24px 14px;
}
.search-input {
  flex: 1 1 280px; min-height: 44px; padding: 0 14px; border-radius: var(--radius-inner);
  border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font: 400 14px/1 var(--font-ui);
}

.section-title {
  margin: 36px 0 18px; padding-top: 20px; border-top: 1px solid var(--line);
  font-size: 18px; font-weight: 500; letter-spacing: -0.02em;
  display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}
.section-title span.count {
  font-family: var(--font-mono); font-size: 12px; color: var(--muted);
}

.systems-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 20px; }
@media (max-width: 520px) { .systems-grid { grid-template-columns: 1fr; } }
.sys-card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer);
  overflow: hidden; display: flex; flex-direction: column;
  transition: border-color 160ms var(--ease);
}
.live-frame-wrap {
  position: relative; width: 100%; aspect-ratio: 16 / 10;
  overflow: hidden; background: var(--surface-2); border-bottom: 1px solid var(--line);
  cursor: pointer;
}
.live-frame-wrap iframe {
  position: absolute; top: 0; left: 0;
  width: 1200px; height: 750px; border: 0;
  transform-origin: top left; transform: scale(0.36);
  pointer-events: none;
}
.frame-overlay-badge {
  position: absolute; inset-block-end: 10px; inset-inline-end: 10px; z-index: 3;
  background: var(--surface); color: var(--ink); border: 1px solid var(--line-strong);
  padding: 5px 10px; border-radius: 6px; font-family: var(--font-mono); font-size: 11px; font-weight: 500;
  opacity: 0; transition: opacity 160ms var(--ease);
}
.sys-body { padding: 16px; display: flex; flex-direction: column; gap: 10px; flex: 1; }
.sys-head { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; }
.sys-meta h3 { margin: 0 0 4px; font-size: 15.5px; font-weight: 600; line-height: 1.3; letter-spacing: -0.015em; }
.sys-meta p { margin: 0; font-size: 13px; color: var(--muted); line-height: 1.5; }
.sys-pages-tag { font-family: var(--font-mono); font-size: 11px; color: var(--faint); flex: none; }
.eng-line {
  font-family: var(--font-mono); font-size: 11px; color: var(--muted);
  padding-block: 7px; border-block: 1px solid var(--line);
}
.swatches { display: flex; gap: 6px; flex-wrap: wrap; }
.swatch {
  display: inline-flex; align-items: center; gap: 5px; padding: 3px 7px; border-radius: 5px;
  border: 1px solid var(--line); background: var(--bg); font-family: var(--font-mono);
  font-size: 11px; color: var(--ink); cursor: pointer;
}
.swatch i { width: 10px; height: 10px; border-radius: 2px; border: 1px solid rgba(128,128,128,0.3); display: inline-block; }
.card-actions { display: flex; gap: 6px; flex-wrap: wrap; margin-top: auto; padding-top: 4px; align-items: center; }
.card-actions .btn-primary { flex: 1 1 130px; min-height: 44px; font-size: 12.5px; }
.card-actions .btn:not(.btn-primary) { min-height: 44px; padding: 0 10px; font-size: 12px; color: var(--muted); }

.gal-title {
  font-size: 13.5px; font-weight: 500; line-height: 1.35; margin: 0;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.gal-sub {
  font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; gap: 8px;
}
.tag { font-family: var(--font-mono); font-size: 11px; color: var(--faint); flex: none; background: transparent; padding: 0; }
.pager { display: flex; gap: 8px; align-items: center; justify-content: center; margin-top: 28px; flex-wrap: wrap; }

/* Native <dialog> opened with showModal(): the page behind is inert, Escape closes it and
   focus returns to the button that opened it, with no focus-trap script. */
.demo-modal {
  width: min(97vw, 1400px); height: min(94vh, 960px); max-width: none; max-height: none;
  padding: 0; color: var(--ink);
  background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
  overflow: hidden; box-shadow: var(--shadow-float);
}
.demo-modal[open] { display: flex; flex-direction: column; }
.demo-modal::backdrop { background: var(--modal-bg); backdrop-filter: blur(8px); }
.demo-modal-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 10px 16px; border-bottom: 1px solid var(--line); background: var(--surface); flex-wrap: wrap;
}
.demo-modal-frame { flex: 1; width: 100%; border: 0; background: var(--bg); }
.toast {
  position: fixed; inset-block-end: 20px; inset-inline-end: 20px; z-index: 110;
  background: var(--cta-bg); color: var(--cta-ink); padding: 10px 16px; border-radius: 8px;
  font-size: 13px; font-weight: 500; box-shadow: var(--shadow-float);
  opacity: 0; transform: translateY(8px);
  pointer-events: none; transition: opacity 160ms var(--ease), transform 160ms var(--ease);
}
.toast.show { opacity: 1; transform: translateY(0); }
footer.foot {
  padding-block: 24px; border-top: 1px solid var(--line);
  color: var(--muted); font-size: 12.5px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;
}
@media (hover: hover) and (pointer: fine) {
  .btn:hover { border-color: var(--line-strong); color: var(--ink); }
  .btn-primary:hover { background: var(--cta-bg-hover); border-color: var(--cta-bg-hover); color: var(--cta-ink); }
  .btn-ghost:hover { background: var(--surface-2); color: var(--ink); }
  .cat-pill:hover { color: var(--ink); }
  .ledger-row:hover { background: var(--surface-2); }
  .sys-card:hover { border-color: var(--line-strong); }
  .sys-card:hover .frame-overlay-badge { opacity: 1; }
  .swatch:hover { border-color: var(--line-strong); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
"""

SHARED_JS = """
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
  navigator.clipboard?.writeText(txt).then(() => showToast(msg));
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
    sp.set('lang', lang);
    sp.set('theme', theme);
    a.setAttribute('href', pq[0] + '?' + sp.toString() + (parts[1] ? '#' + parts[1] : ''));
  });
}
function _savePrefs(lang, theme) {
  try { localStorage.setItem('dc-lang', lang); localStorage.setItem('dc-theme', theme); } catch (e) {}
  try { window.name = 'DC_PREFS:' + JSON.stringify({ lang, theme }); } catch (e) {}
  try {
    const u = new URL(window.location.href);
    u.searchParams.set('lang', lang);
    u.searchParams.set('theme', theme);
    history.replaceState(null, '', u.toString());
  } catch (e) {}
  syncNavLinks(lang, theme);
}
function applyLang(lang) {
  const isAr = lang === 'ar';
  window.DC_LANG = isAr ? 'ar' : 'en';
  document.documentElement.setAttribute('dir', isAr ? 'rtl' : 'ltr');
  document.documentElement.setAttribute('lang', isAr ? 'ar' : 'en');
  document.querySelectorAll('[data-ar][data-en]').forEach(el => {
    el.textContent = el.getAttribute(isAr ? 'data-ar' : 'data-en');
  });
  document.querySelectorAll('[data-ph-ar][data-ph-en]').forEach(el => {
    el.setAttribute('placeholder', el.getAttribute(isAr ? 'data-ph-ar' : 'data-ph-en'));
    // A field named only by its placeholder keeps the same words as its accessible name.
    if (el.hasAttribute('aria-label')) el.setAttribute('aria-label', el.getAttribute(isAr ? 'data-ph-ar' : 'data-ph-en'));
  });
  document.querySelectorAll('[data-title-ar][data-title-en]').forEach(el => {
    el.setAttribute('title', el.getAttribute(isAr ? 'data-title-ar' : 'data-title-en'));
  });
  const titleEl = document.querySelector('title[data-ar][data-en]');
  if (titleEl) document.title = titleEl.getAttribute(isAr ? 'data-ar' : 'data-en');
  if (typeof window.onDcLangChange === 'function') window.onDcLangChange(window.DC_LANG);
}
function toggleTheme() {
  const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  const lang = document.documentElement.getAttribute('lang') === 'ar' ? 'ar' : 'en';
  document.documentElement.setAttribute('data-theme', theme);
  _savePrefs(lang, theme);
}
function toggleLang() {
  const next = document.documentElement.getAttribute('lang') === 'ar' ? 'en' : 'ar';
  const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  applyLang(next);
  _savePrefs(next, theme);
}
(function initPrefs() {
  const sp = new URLSearchParams(window.location.search);
  const wp = _readWinPrefs();
  let lsLang = null, lsTheme = null;
  try { lsLang = localStorage.getItem('dc-lang'); lsTheme = localStorage.getItem('dc-theme'); } catch (e) {}
  const defLang = document.documentElement.getAttribute('lang') === 'ar' ? 'ar' : 'en';
  const defTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  const lang = sp.get('lang') || wp.lang || lsLang || defLang;
  const theme = sp.get('theme') || wp.theme || lsTheme || defTheme;
  document.documentElement.setAttribute('data-theme', theme);
  applyLang(lang);
  _savePrefs(lang, theme);
  document.querySelectorAll('[data-swatch-bg]').forEach(el => {
    el.style.background = el.getAttribute('data-swatch-bg');
  });
})();

function rescaleIframes() {
  document.querySelectorAll('.live-frame-wrap').forEach(wrap => {
    const iframe = wrap.querySelector('iframe');
    if (iframe && wrap.clientWidth > 0) {
      iframe.style.transform = `scale(${wrap.clientWidth / 1200})`;
    }
  });
}
window.addEventListener('resize', rescaleIframes);
window.addEventListener('load', rescaleIframes);

const demoModal = document.getElementById('demoModal');
const demoFrame = document.getElementById('demoFrame');
const demoTitle = document.getElementById('demoTitle');
const demoOpenTab = document.getElementById('demoOpenTab');
function openFullDemo(url, titleAr, titleEn) {
  if (!demoModal) return;
  const lang = isArLang() ? 'ar' : 'en';
  const sep = url.includes('?') ? '&' : '?';
  const fullUrl = `${url}${sep}lang=${lang}`;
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
  // Escape is handled by the dialog itself; the close event also covers it.
  demoModal.addEventListener('close', () => { demoFrame.src = 'about:blank'; });
  // A click on the backdrop lands on the dialog element itself.
  demoModal.addEventListener('click', (e) => { if (e.target === demoModal) closeFullDemo(); });
}
"""


SVG_SUN = '<svg class="ico" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32 1.41-1.41"/></svg>'


def render_nav(active_slug: str, meta: dict) -> str:
    links = []
    for c in CATEGORIES:
        cls = "cat-pill active" if c["slug"] == active_slug else "cat-pill"
        links.append(
            f'<a class="{cls}" href="{c["slug"]}.html" data-ar="{html.escape(c["ar"])}" data-en="{html.escape(c["en"])}">{html.escape(c["en"])}</a>'
        )
    gen_cls = "cat-pill active" if active_slug == "generator" else "cat-pill"
    links.append('<span class="nav-sep" aria-hidden="true"></span>')
    links.append(f'<a class="{gen_cls}" href="generator.html" data-ar="المولّد" data-en="Generator">Generator</a>')
    links.append('<a class="cat-pill" href="arabic/index.html" data-ar="نماذج عربية أولاً" data-en="Arabic-first demos">Arabic-first demos</a>')
    links.append('<a class="cat-pill" href="library/index.html" data-ar="مكتبة الأنماط" data-en="Pattern library">Pattern library</a>')
    links.append('<a class="cat-pill" href="intelligence/index.html" data-ar="ذكاء التصميم" data-en="Design intelligence">Design intelligence</a>')
    return "\n".join(links)


def tokens_to_css(sys_obj: dict) -> str:
    lines = [f"/* {sys_obj['name_en']} — design-craft tokens */", ":root {"]
    for k, v in sys_obj["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append("}")
    return "\n".join(lines)


def render_system_card(sys_obj: dict) -> str:
    t = sys_obj["tokens"]
    eng = sys_obj["engineering"]
    demo_url = f"demos/{sys_obj['id']}.html"
    embed_url = f"demos/{sys_obj['id']}.html?embed=1"
    css_js = json.dumps(tokens_to_css(sys_obj))
    title_ar_js = json.dumps(sys_obj["name_ar"], ensure_ascii=False)
    title_en_js = json.dumps(sys_obj["name_en"], ensure_ascii=False)
    url_js = json.dumps(demo_url)
    w3c_js = json.dumps({
        "system": sys_obj["id"],
        "tokens": t,
        "engineering": eng,
    }, ensure_ascii=False)
    fname_js = json.dumps(f"{sys_obj['id']}.tokens.json")

    mode_ar = "داكن" if sys_obj["mode"] == "dark" else "فاتح"
    mode_en = "dark" if sys_obj["mode"] == "dark" else "light"

    swatches = []
    for k in ("--bg", "--surface", "--ink", "--accent"):
        val = t[k]
        if val.startswith("#"):
            sw_call = html.escape(f"copyText({json.dumps(val)}, {json.dumps('تم نسخ اللون ' + val, ensure_ascii=False)}, {json.dumps('Copied ' + val)})", quote=True)
            swatches.append(
                f'<button type="button" class="swatch" onclick="{sw_call}"><i data-swatch-bg="{html.escape(val)}"></i>{html.escape(val)}</button>'
            )

    search_blob = f"{sys_obj['name_en']} {sys_obj['name_ar']} {' '.join(sys_obj['tags'])} {sys_obj['mode']} {' '.join(sys_obj['categories'])}"
    eng_ar = f"الشبكة {eng['base_grid_px']} بكسل · الزوايا {eng['outer_radius_px']}←{eng['inner_radius_px']} بكسل · اللمس ≥{eng['min_tap_target_px']} بكسل · {eng['motion']['hover_ms']} م.ث"
    eng_en = f"Grid {eng['base_grid_px']}px · R {eng['outer_radius_px']}→{eng['inner_radius_px']}px · Tap ≥{eng['min_tap_target_px']}px · {eng['motion']['hover_ms']}ms"
    open_call = html.escape(f"openFullDemo({url_js}, {title_ar_js}, {title_en_js})", quote=True)
    css_call = html.escape(f"copyText({css_js}, {json.dumps('تم نسخ رموز الأنماط!', ensure_ascii=False)}, {json.dumps('CSS Tokens copied!')})", quote=True)
    json_call = html.escape(f"downloadJsonObj({w3c_js}, {fname_js})", quote=True)

    return f"""
    <article class="sys-card" data-sys-search="{html.escape(search_blob)}" data-sys-mode="{sys_obj['mode']}">
      <div class="live-frame-wrap" onclick="{open_call}" data-title-ar="فتح التصميم التفاعلي من 5 صفحات" data-title-en="Open 5-page interactive design" title="Open 5-page interactive design">
        <iframe src="{html.escape(embed_url)}" loading="lazy" tabindex="-1" title="{html.escape(sys_obj['name_en'])}"></iframe>
        <span class="frame-overlay-badge" data-ar="معاينة 5 صفحات" data-en="Inspect 5 Pages">Inspect 5 Pages</span>
      </div>
      <div class="sys-body">
        <div class="sys-meta">
          <div class="sys-head">
            <h3 data-ar="{html.escape(sys_obj['name_ar'])}" data-en="{html.escape(sys_obj['name_en'])}">{html.escape(sys_obj['name_en'])}</h3>
            <span class="sys-pages-tag" data-ar="5 صفحات · {mode_ar}" data-en="5P · {mode_en}">5P · {mode_en}</span>
          </div>
          <p data-ar="{html.escape(sys_obj['summary_ar'])}" data-en="{html.escape(sys_obj['summary_en'])}">{html.escape(sys_obj['summary_en'])}</p>
        </div>
        <div class="eng-line" data-ar="{html.escape(eng_ar)}" data-en="{html.escape(eng_en)}">{html.escape(eng_en)}</div>
        <div class="swatches">{"".join(swatches)}</div>
        <div class="card-actions">
          <button type="button" class="btn btn-primary" onclick="{open_call}" data-ar="فتح الـ 5 صفحات" data-en="Open 5 Pages">Open 5 Pages</button>
          <a class="btn btn-ghost" href="{html.escape(demo_url)}" target="_blank" rel="noopener" data-ar="تبويب" data-en="Tab">Tab</a>
          <button type="button" class="btn btn-ghost" onclick="{css_call}" data-ar="الأنماط" data-en="CSS">CSS</button>
          <button type="button" class="btn btn-ghost" onclick="{json_call}" data-ar="الرموز" data-en="JSON">JSON</button>
        </div>
      </div>
    </article>"""


# The hub chrome's --font-ui (Latin + Arabic faces) and --font-mono.
HUB_FONT_LINKS = font_link_tags("'Inter'", "'IBM Plex Sans Arabic'", "'JetBrains Mono'")


def page_shell(title_ar: str, title_en: str, desc_ar: str, desc_en: str, active_slug: str, stats_html: str, body_html: str, meta: dict, extra_head: str = "", extra_js: str = "") -> str:
    hero_h1 = (
        '<span data-ar="مكتبة " data-en="The ">The </span><span class="sel-frame" data-ar="هندسة التصميم" data-en="design-craft">design-craft</span><span data-ar=" للأنماط الأصلية" data-en=" Style Library"> Style Library</span>'
        if active_slug == "index"
        else f'<span data-ar="{html.escape(title_ar)}" data-en="{html.escape(title_en)}">{html.escape(title_en)}</span>'
    )
    hero_cta = (
        '<div class="hero-actions">'
        '<a class="btn btn-primary" href="generator.html" data-ar="تشغيل مولّد التصاميم" data-en="Launch Design Generator">Launch Design Generator</a>'
        '<a class="btn" href="apps.html" data-ar="تصفّح تطبيقات الجوال" data-en="Browse Mobile Apps">Browse Mobile Apps</a>'
        '</div>'
        if active_slug == "index"
        else ""
    )
    eyebrow_ar = f"مهارة هندسة التصميم · {meta['sys_count']} نظاماً · {meta['sys_count']*5} صفحة تفاعلية"
    eyebrow_en = f"DESIGN ENGINEERING AGENT SKILL · {meta['sys_count']} SYSTEMS · {meta['sys_count']*5} LIVE PAGES"
    return f"""<!DOCTYPE html>
<html lang="en" dir="ltr" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title data-ar="{html.escape(title_ar)} — هندسة التصميم" data-en="{html.escape(title_en)} — Design Craft">{html.escape(title_en)} — Design Craft</title>
{HUB_FONT_LINKS}  <style>{SHARED_CSS}{extra_head}</style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html">
        <span class="brand-mark">DC</span>
        <span data-ar="هندسة التصميم" data-en="Design Craft">Design Craft</span>
        <span class="brand-sub" data-ar="{meta['sys_count']} نظاماً · مفتوح المصدر" data-en="{meta['sys_count']} SYSTEMS · OPEN SOURCE">{meta['sys_count']} SYSTEMS · OPEN SOURCE</span>
      </a>
      <div class="controls">
        <button type="button" class="btn btn-ghost" onclick="toggleLang()" data-ar="English" data-en="العربية">العربية</button>
        <button type="button" class="btn" onclick="toggleTheme()" aria-label="Toggle theme">{SVG_SUN}</button>
        <a class="btn btn-primary" href="generator.html" data-ar="المولّد" data-en="Generator">Generator</a>
      </div>
    </div>
    <div class="wrap">
      <nav class="cat-bar" aria-label="Design categories">{render_nav(active_slug, meta)}</nav>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <div>
        <div class="eyebrow"><span class="eyebrow-dot"></span><span data-ar="{html.escape(eyebrow_ar)}" data-en="{html.escape(eyebrow_en)}">{html.escape(eyebrow_en)}</span></div>
        <h1>{hero_h1}</h1>
        <p data-ar="{html.escape(desc_ar)}" data-en="{html.escape(desc_en)}">{html.escape(desc_en)}</p>
        {hero_cta}
      </div>
      <div class="stat-strip">{stats_html}</div>
    </section>
    {body_html}
  </main>

  <dialog class="demo-modal" id="demoModal" aria-labelledby="demoTitle">
      <div class="demo-modal-bar">
        <strong id="demoTitle" style="font-size:14px;font-weight:600" data-ar="معاينة التصميم متعدد الصفحات" data-en="Live Multi-Page Design">Live Multi-Page Design</strong>
        <div style="display:flex;gap:8px">
          <a class="btn btn-primary" id="demoOpenTab" href="#" target="_blank" rel="noopener" data-ar="فتح بملء الشاشة" data-en="Open Full Tab">Open Full Tab</a>
          <button type="button" class="btn" autofocus onclick="closeFullDemo()" data-ar="إغلاق" data-en="Close">Close</button>
        </div>
      </div>
      <iframe class="demo-modal-frame" id="demoFrame" src="about:blank" title="Full screen live design"></iframe>
  </dialog>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <footer class="wrap foot">
    <span data-ar="design-craft — {meta['sys_count']} نظام تصميم أصلي ({meta['sys_count']*5} صفحة تفاعلية) · رخصة MIT." data-en="design-craft — {meta['sys_count']} original multi-page systems ({meta['sys_count']*5} interactive pages) · MIT License.">design-craft — {meta['sys_count']} original multi-page systems ({meta['sys_count']*5} interactive pages) · MIT License.</span>
    <span class="mono" data-ar="النسخة المفتوحة" data-en="design-craft">design-craft</span>
  </footer>
  <script>{SHARED_JS}{extra_js}</script>
</body>
</html>"""


def build_category_pages(systems: list, meta: dict):
    for c in CATEGORIES:
        slug = c["slug"]
        matched_sys = systems if slug == "index" else [s for s in systems if slug in s["categories"]]
        sys_cards = "\n".join(render_system_card(s) for s in matched_sys)
        ph_ar = f"ابحث في {len(matched_sys)} نظام تصميم متعدد الصفحات (مثلاً: جوال، داكن، لوحة، تحريري، زجاجي)..."
        ph_en = f"Search {len(matched_sys)} multi-page design systems (e.g., mobile, SaaS, terminal, editorial, glass, dark)..."

        body = f"""
        <div class="filter-row">
          <input id="searchBox" class="search-input" type="search" placeholder="{html.escape(ph_en)}" aria-label="{html.escape(ph_en)}" data-ph-ar="{html.escape(ph_ar)}" data-ph-en="{html.escape(ph_en)}" oninput="filterSystems()">
          <select id="modeFilter" class="btn" onchange="filterSystems()" aria-label="Filter by theme mode">
            <option value="all" data-ar="كل الأنماط" data-en="All Modes">All Modes</option>
            <option value="light" data-ar="النمط الفاتح" data-en="Light Mode">Light Mode</option>
            <option value="dark" data-ar="النمط الداكن" data-en="Dark Mode">Dark Mode</option>
          </select>
        </div>

        <h2 class="section-title">
          <span data-ar="أنظمة التصميم الكاملة متعددة الصفحات (5 صفحات لكل نظام + درج القياسات + تصدير)" data-en="Complete Multi-Page Interactive Design Systems (5 Pages Each + Spec Drawer + Export)">Complete Multi-Page Interactive Design Systems (5 Pages Each + Spec Drawer + Export)</span>
          <span class="count" id="sysCountLbl">{len(matched_sys)} systems · {len(matched_sys) * 5} live pages</span>
        </h2>
        <section class="systems-grid">{sys_cards}</section>
        """

        filter_js = f"""
        let lastSysShown = {len(matched_sys)};
        function updateSysCountLabel() {{
          const lbl = document.getElementById('sysCountLbl');
          if (!lbl) return;
          lbl.textContent = isArLang()
            ? `${{lastSysShown}} نظاماً · ${{lastSysShown * 5}} صفحة حيّة`
            : `${{lastSysShown}} systems · ${{lastSysShown * 5}} live pages`;
        }}
        function filterSystems() {{
          const q = (document.getElementById('searchBox')?.value || '').toLowerCase().trim();
          const mode = document.getElementById('modeFilter')?.value || 'all';
          let shown = 0;
          document.querySelectorAll('[data-sys-search]').forEach(card => {{
            const hay = card.getAttribute('data-sys-search').toLowerCase();
            const cm = card.getAttribute('data-sys-mode') || 'all';
            const ok = (!q || hay.includes(q)) && (mode === 'all' || cm === mode);
            card.style.display = ok ? '' : 'none';
            if (ok) shown++;
          }});
          lastSysShown = shown;
          updateSysCountLabel();
        }}
        window.onDcLangChange = () => updateSysCountLabel();
        updateSysCountLabel();
        """

        stats = f"""
        <div class="stat-chip"><span data-ar="تصاميم متعددة الصفحات" data-en="Multi-Page Systems">Multi-Page Systems</span><strong data-ar="{len(matched_sys)} × 5 ({len(matched_sys)*5} صفحة)" data-en="{len(matched_sys)} × 5 = {len(matched_sys)*5}p">{len(matched_sys)} × 5 = {len(matched_sys)*5}p</strong></div>
        <div class="stat-chip"><span data-ar="فاتح · داكن" data-en="Light · Dark">Light · Dark</span><strong>{sum(1 for s in matched_sys if s['mode'] != 'dark')} · {sum(1 for s in matched_sys if s['mode'] == 'dark')}</strong></div>
        <div class="stat-chip"><span data-ar="تباين النصوص" data-en="Text Contrast">Text Contrast</span><strong>WCAG AA</strong></div>
        """

        desc_ar = c["desc_ar"]
        desc_en = c["desc_en"]
        if slug == "index":
            desc_ar = f"{meta['sys_count']} نظام تصميم أصلي متعدد الصفحات ({meta['sys_count']*5} صفحة حيّة)، لكل نظام رموزه وقياساته، مع مولّد يصدّر صفحات جاهزة وأنماط CSS وإعدادات تايلويند ورموز JSON."
            desc_en = f"{meta['sys_count']} original multi-page design systems ({meta['sys_count']*5} live pages), each with its own tokens and specs, plus a generator that exports HTML starters, CSS, Tailwind and design-token JSON."

        out_html = page_shell(c["ar"], c["en"], desc_ar, desc_en, slug, stats, body, meta, extra_js=filter_js)
        (SHOWCASE / f"{slug}.html").write_text(out_html, encoding="utf-8")


def build_generator_page(systems: list, meta: dict):
    extra_css = """
    .gen-layout { display: grid; grid-template-columns: minmax(290px, 360px) 1fr; gap: 20px; align-items: start; margin-top: 24px; }
    @media (max-width: 920px) { .gen-layout { grid-template-columns: 1fr; } }
    .panel { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer); padding: 18px; display: flex; flex-direction: column; gap: 12px; }
    .field { display: flex; flex-direction: column; gap: 5px; }
    .field label { font-size: 12px; font-weight: 500; color: var(--muted); }
    .field input, .field select { min-height: 44px; padding: 0 12px; border-radius: var(--radius-inner); border: 1px solid var(--line); background: var(--bg); color: var(--ink); font-size: 16px; }
    @media (min-width: 768px) { .field input, .field select { font-size: 13.5px; } }
    .field input[type="color"] { padding: 4px; cursor: pointer; }
    .preview-iframe-shell { border-radius: var(--radius-outer); border: 1px solid var(--line); overflow: hidden; background: var(--surface); }
    .preview-iframe-shell iframe { width: 100%; height: 680px; border: 0; display: block; }
    .code-box { background: var(--code-bg); color: var(--code-ink); padding: 16px; border-radius: var(--radius-inner); font-family: var(--font-mono); font-size: 12px; overflow-x: auto; white-space: pre; line-height: 1.55; max-height: 280px; }
    .export-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    """

    sys_options = "\n".join(
        f'<option value="{html.escape(s["id"])}" data-ar="{html.escape(s["name_ar"])} ({"داكن" if s["mode"]=="dark" else "فاتح"})" data-en="{html.escape(s["name_en"])} ({s["mode"]})">{html.escape(s["name_en"])} ({s["mode"]})</option>'
        for s in systems
    )

    body = f"""
    <div class="gen-layout">
      <aside class="panel">
        <div class="field">
          <label for="gTitle" data-ar="اسم التطبيق أو المشروع" data-en="Project / App Name">Project / App Name</label>
          <input id="gTitle" type="text" value="Sample Wallet" data-ph-ar="أدخل اسم المشروع..." data-ph-en="Enter project name..." oninput="userEditedTitle=true;renderGen()">
        </div>
        <div class="field">
          <label for="gDomain" data-ar="بنية التصميم متعدد الصفحات (4 صفحات قابلة للتنقل)" data-en="Multi-Page Architecture (4 Live Pages)">Multi-Page Architecture (4 Live Pages)</label>
          <select id="gDomain" onchange="renderGen()">
            <option value="apps" data-ar="تطبيق جوال (الرئيسية + الاستكشاف + التحليلات + الدفع)" data-en="Mobile App (Home + Explore + Analytics + Checkout)">Mobile App (Home + Explore + Analytics + Checkout)</option>
            <option value="dashboards" data-ar="لوحة تحكم سحابية (النظرة العامة + التحليلات + الفوترة + المواصفات)" data-en="SaaS Dashboard (Overview + Analytics + Billing + Specs)">SaaS Dashboard (Overview + Analytics + Billing + Specs)</option>
            <option value="websites" data-ar="موقع متعدد الصفحات (الرئيسية + المميزات + الأسعار + المواصفات)" data-en="Multi-Page Website (Home + Features + Pricing + Specs)">Multi-Page Website (Home + Features + Pricing + Specs)</option>
            <option value="desktop" data-ar="برنامج سطح مكتب (مساحة العمل + المهام + الأوامر + المواصفات)" data-en="Desktop Software (Workspace + Issues + Command Bar + Specs)">Desktop Software (Workspace + Issues + Command Bar + Specs)</option>
            <option value="branding-icons" data-ar="نظام الهوية والأيقونات (الهوية + شبكة الأيقونات + الخطوط + المواصفات)" data-en="Brand &amp; Icon System (Brand + 1024px Grid + Type + Specs)">Brand &amp; Icon System (Brand + 1024px Grid + Type + Specs)</option>
          </select>
        </div>
        <div class="field">
          <label for="gStyle" data-ar="النظام الأساسي ({len(systems)} نظاماً)" data-en="Base Style System ({len(systems)} Systems)">Base Style System ({len(systems)} Systems)</label>
          <select id="gStyle" onchange="syncFromStyle()">{sys_options}</select>
        </div>
        <div class="field">
          <label for="gDir" data-ar="اتجاه الواجهة واللغة" data-en="Layout Direction &amp; Language">Layout Direction &amp; Language</label>
          <select id="gDir" onchange="renderGen()">
            <option value="ltr" data-ar="من اليسار لليمين (إنجليزي)" data-en="Left-to-Right (English)">Left-to-Right (English)</option>
            <option value="rtl" data-ar="من اليمين لليسار (عربي)" data-en="Right-to-Left (Arabic)">Right-to-Left (Arabic)</option>
          </select>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <div class="field">
            <label for="gAccent" data-ar="لون التمييز (10%)" data-en="Accent Color (10%)">Accent Color (10%)</label>
            <input id="gAccent" type="color" value="#F26440" oninput="renderGen()">
          </div>
          <div class="field">
            <label for="gRadius" id="gRadLbl" data-ar="نصف القطر: 18 بكسل" data-en="Radius: 18px">Radius: 18px</label>
            <input id="gRadius" type="range" min="4" max="32" value="18" oninput="renderGen()">
          </div>
        </div>
        <div class="eng-line" id="gMathSpec"></div>
        <button type="button" class="btn btn-primary" onclick="downloadFullHtml()" data-ar="تحميل التصميم متعدد الصفحات" data-en="Download Multi-Page HTML">Download Multi-Page HTML</button>
        <div class="export-row">
          <button type="button" class="btn" onclick="downloadW3CTokens()" data-ar="تصدير رموز التصميم" data-en="Export Tokens JSON">Export Tokens JSON</button>
          <button type="button" class="btn" onclick="copyTailwind()" data-ar="نسخ إعدادات تايلويند" data-en="Copy Tailwind">Copy Tailwind</button>
        </div>
        <div class="export-row">
          <button type="button" class="btn" onclick="openCurrentDemo()" data-ar="معاينة 5 صفحات" data-en="Preview 5 Pages">Preview 5 Pages</button>
          <button type="button" class="btn" onclick="copyPrompt()" data-ar="نسخ برومبت الوكيل" data-en="Copy Agent Prompt">Copy Agent Prompt</button>
        </div>
      </aside>

      <section style="display:flex;flex-direction:column;gap:18px">
        <div class="preview-iframe-shell">
          <iframe id="genIframe" title="Live Multi-Page Generated Design"></iframe>
        </div>
        <div class="panel">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
            <strong data-ar="رموز التصميم الهندسية الجاهزة للاستيراد" data-en="Import-Ready Engineering Tokens (CSS :root)">Import-Ready Engineering Tokens (CSS :root)</strong>
            <button type="button" class="btn" onclick="copyText(document.getElementById('tokenOut').textContent, 'تم نسخ رموز الأنماط!', 'CSS Tokens Copied!')" data-ar="نسخ الأنماط" data-en="Copy CSS">Copy CSS</button>
          </div>
          <pre class="code-box" id="tokenOut"></pre>
        </div>
      </section>
    </div>
    """

    gen_js = f"""
    const SYSTEMS = {json.dumps([dict(s, font_href=font_href(s['tokens']['--font-display'], s['tokens']['--font-body'])) for s in systems], ensure_ascii=False)};
    let userEditedTitle = false;
    function getSys(id) {{ return SYSTEMS.find(s => s.id === id) || SYSTEMS[0]; }}
    function syncFromStyle() {{
      const s = getSys(document.getElementById('gStyle').value);
      const acc = s.tokens['--accent'];
      if (acc && acc.startsWith('#')) document.getElementById('gAccent').value = acc;
      const rad = parseInt(s.tokens['--radius-card']) || 16;
      document.getElementById('gRadius').value = Math.min(32, Math.max(4, rad));
      renderGen();
    }}
    function buildTokensObj(s, accent, radius) {{
      const inner = Math.max(4, radius - (radius >= 16 ? 8 : 4));
      return {{ ...s.tokens, '--accent': accent, '--radius-card': radius + 'px', '--radius-inner': inner + 'px' }};
    }}
    function buildTokensCss(s, accent, radius) {{
      const tk = buildTokensObj(s, accent, radius);
      return `/* Generated by design-craft (${{s.name_en}}) */\\n:root {{\\n` +
        Object.entries(tk).map(([k, v]) => `  ${{k}}: ${{v}};`).join('\\n') + `\\n}}`;
    }}
    function buildFullGeneratedDoc() {{
      const dir = document.getElementById('gDir').value;
      const isAr = dir === 'rtl';
      const title = document.getElementById('gTitle').value.trim() || (isAr ? 'مشروع التصميم' : 'Design Project');
      const domain = document.getElementById('gDomain').value;
      const domNamesAr = {{ apps: 'تطبيق جوال', dashboards: 'لوحة تحكم', websites: 'موقع متعدد الصفحات', desktop: 'برنامج سطح مكتب', 'branding-icons': 'هوية وأيقونات' }};
      const domNamesEn = {{ apps: 'MOBILE APP', dashboards: 'SAAS DASHBOARD', websites: 'WEBSITE', desktop: 'DESKTOP', 'branding-icons': 'BRAND & ICONS' }};
      const s = getSys(document.getElementById('gStyle').value);
      const accent = document.getElementById('gAccent').value;
      const radius = parseInt(document.getElementById('gRadius').value);
      const inner = Math.max(4, radius - (radius >= 16 ? 8 : 4));
      const css = buildTokensCss(s, accent, radius);
      const pLabels = isAr
        ? ['الصفحة 1 · الرئيسية', 'الصفحة 2 · الوحدات والتفاصيل', 'الصفحة 3 · التحليلات والأسعار', 'الصفحة 4 · المواصفات الهندسية']
        : ['Page 1 · Home', 'Page 2 · Catalog & Features', 'Page 3 · Analytics & Pricing', 'Page 4 · Engineering Specs'];
      const navBtns = pLabels.map((l, i) => `<button type="button" class="ptab${{i===0?' on':''}}" onclick="gp(${{i}})">${{l}}</button>`).join('');
      const badgeTxt = isAr ? `${{s.name_ar}} · ${{domNamesAr[domain] || domain}}` : `${{s.name_en}} · ${{domNamesEn[domain] || domain.toUpperCase()}}`;
      const p1 = `<section class="pv on" id="p0"><div class="wrap">
        <div class="hero-card">
          <span class="pill">${{badgeTxt}}</span>
          <h1>${{title}}</h1>
          <p class="mut">${{isAr ? s.summary_ar : s.summary_en}}</p>
          <div class="row"><button class="bmain" onclick="gp(1)">${{isAr ? 'استكشاف الصفحة الثانية' : 'Explore Page 2'}}</button><button class="bghost" onclick="gp(3)">${{isAr ? 'عرض القياسات الهندسية' : 'Inspect Specs'}}</button></div>
        </div>
        <div class="g3">
          <div class="card"><div class="mut sm">${{isAr ? 'المؤشر الرئيسي' : 'Primary KPI'}}</div><div class="big num">$184,920</div><div class="acc sm">${{isAr ? '+18.4% نمو شهري' : '+18.4% MoM'}}</div></div>
          <div class="card"><div class="mut sm">${{isAr ? 'انحناء الزوايا المتداخل' : 'Outer → Inner Radius'}}</div><div class="big num">${{radius}} → ${{inner}} ${{isAr ? 'بكسل' : 'px'}}</div><div class="mut sm">${{isAr ? 'تداخل بصري متمركز' : 'Concentric Math'}}</div></div>
          <div class="card"><div class="mut sm">${{isAr ? 'الحد الأدنى للمس' : 'Min Tap Target'}}</div><div class="big num">44 × 44 ${{isAr ? 'بكسل' : 'px'}}</div><div class="mut sm">${{isAr ? 'تباين قراءة معتمد' : 'WCAG AA Contrast'}}</div></div>
        </div>
      </div></section>`;
      const p2 = `<section class="pv" id="p1"><div class="wrap">
        <h2>${{isAr ? 'الصفحة الثانية · الشاشات والمكوّنات التفاعلية' : 'Page 2 · Interactive Modules & Catalog'}}</h2>
        <div class="g3">
          <div class="card"><span class="pill">01</span><h3>${{isAr ? 'الوحدة الأساسية' : 'Core Module'}}</h3><p class="mut">${{isAr ? `مبني على شبكة مكانية بمضاعفات ${{s.engineering.base_grid_px}} بكسل مع رموز ألوان معيارية.` : `Built on ${{s.engineering.base_grid_px}}px spatial grid with zero raw colors outside :root.`}}</p><button class="bmain" onclick="gp(2)">${{isAr ? 'التالي' : 'Next'}}</button></div>
          <div class="card"><span class="pill">02</span><h3>${{isAr ? 'تخطيط متجاوب بالكامل' : 'Responsive Layout'}}</h3><p class="mut">${{isAr ? 'خصائص منطقية تدعم التبديل الفوري بين العربية والإنجليزية.' : 'Logical CSS properties ready for instant RTL and LTR switching.'}}</p><button class="bghost" onclick="gp(2)">${{isAr ? 'استعراض' : 'Inspect'}}</button></div>
          <div class="card"><span class="pill">03</span><h3>${{isAr ? 'حركة تفاعلية مضبوطة' : 'Tactile Motion'}}</h3><p class="mut">${{isAr ? 'منحنيات حركة ناعمة مع احترام تفضيل تقليل الحركة.' : `Curve: ${{s.tokens['--ease']}} with prefers-reduced-motion guard.`}}</p><button class="bghost" onclick="gp(3)">${{isAr ? 'المواصفات' : 'Specs'}}</button></div>
        </div>
      </div></section>`;
      const p3 = `<section class="pv" id="p2"><div class="wrap">
        <h2>${{isAr ? 'الصفحة الثالثة · التحليلات وخطط الأسعار' : 'Page 3 · Analytics & Plans'}}</h2>
        <div class="g3">
          <div class="card"><div class="mut">${{isAr ? 'الباقة الأساسية' : 'Starter'}}</div><div class="big num">$0</div><button class="bghost" style="width:100%">${{isAr ? 'اختيار' : 'Select'}}</button></div>
          <div class="card" style="border:2px solid var(--accent)"><span class="pill">${{isAr ? 'موصى بها' : 'Recommended'}}</span><div class="big num acc">${{isAr ? '$49 شهرياً' : '$49/mo'}}</div><button class="bmain" style="width:100%">${{isAr ? 'ابدأ الباقة الاحترافية' : 'Launch Pro'}}</button></div>
          <div class="card"><div class="mut">${{isAr ? 'باقة المؤسسات' : 'Enterprise'}}</div><div class="big num">${{isAr ? '$199 شهرياً' : '$199/mo'}}</div><button class="bghost" style="width:100%">${{isAr ? 'تواصل معنا' : 'Contact'}}</button></div>
        </div>
      </div></section>`;
      const specSummary = isAr
        ? `الشبكة: ${{s.engineering.base_grid_px}} بكسل | الزاوية الخارجية: ${{radius}} بكسل | الزاوية الداخلية: ${{inner}} بكسل | نقاط التوقف: ${{s.engineering.breakpoints_px.join('، ')}} بكسل`
        : `Grid: ${{s.engineering.base_grid_px}}px | Outer: ${{radius}}px | Inner: ${{inner}}px | Breakpoints: ${{s.engineering.breakpoints_px.join(', ')}}px`;
      const p4 = `<section class="pv" id="p3"><div class="wrap">
        <h2>${{isAr ? 'الصفحة الرابعة · دليل القياسات والمواصفات الهندسية' : 'Page 4 · Complete Engineering Spec Sheet'}}</h2>
        <div class="card mono sm" style="white-space:pre-wrap" dir="ltr">${{css}}</div>
        <div class="card sm" style="margin-top:14px">${{specSummary}}</div>
      </div></section>`;
      return `<!DOCTYPE html><html lang="${{isAr?'ar':'en'}}" dir="${{dir}}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${{title}}</title>${{s.font_href ? `<link rel="stylesheet" href="${{s.font_href}}">` : ''}}<style>${{css}}\\n*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font-body);line-height:1.55}}.bar{{position:sticky;top:0;display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between;padding:12px 20px;background:var(--surface);border-bottom:1px solid var(--line)}}.ptab{{min-height:44px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--muted);font-weight:600;cursor:pointer}}.ptab.on{{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}}.wrap{{max-width:1080px;margin:0 auto;padding:28px 20px}}.pv{{display:none}}.pv.on{{display:block}}.hero-card,.card{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-card);padding:24px;box-shadow:var(--shadow)}}.hero-card{{margin-bottom:18px}}.g3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}}.row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}.bmain{{min-height:44px;padding:0 20px;border-radius:var(--radius-btn);border:0;background:var(--accent);color:var(--accent-ink);font-weight:700;cursor:pointer}}.bghost{{min-height:44px;padding:0 18px;border-radius:var(--radius-btn);border:1px solid var(--line);background:var(--surface);color:var(--ink);font-weight:600;cursor:pointer}}.pill{{display:inline-block;padding:4px 10px;border-radius:999px;background:color-mix(in srgb,var(--accent) 14%,transparent);font-size:12px;font-weight:700}}.big{{font-size:32px;font-weight:800;margin:8px 0}}.mut{{color:var(--muted)}}.acc{{color:var(--accent)}}.sm{{font-size:12.5px}}.num{{font-variant-numeric:tabular-nums}}.mono{{font-family:ui-monospace,monospace}}:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}@media(hover:hover) and (pointer:fine){{.bmain:hover{{filter:brightness(1.06)}}.bghost:hover{{border-color:var(--accent)}}}}@media(prefers-reduced-motion:reduce){{*{{transition:none!important;animation:none!important}}}}</style></head><body><header class="bar"><strong>${{title}}</strong><div style="display:flex;gap:6px;flex-wrap:wrap">${{navBtns}}</div></header>${{p1}}${{p2}}${{p3}}${{p4}}<script>function gp(i){{document.querySelectorAll('.pv').forEach((e,k)=>e.classList.toggle('on',k===i));document.querySelectorAll('.ptab').forEach((e,k)=>e.classList.toggle('on',k===i));}}<\\/script></body></html>`;
    }}
    function renderGen() {{
      const s = getSys(document.getElementById('gStyle').value);
      const accent = document.getElementById('gAccent').value;
      const radius = parseInt(document.getElementById('gRadius').value);
      const inner = Math.max(4, radius - (radius >= 16 ? 8 : 4));
      document.getElementById('gRadLbl').textContent = isArLang()
        ? `نصف القطر: ${{radius}} بكسل`
        : `Radius: ${{radius}}px`;
      document.getElementById('gMathSpec').textContent = isArLang()
        ? `الخارجي: ${{radius}} بكسل · الداخلي: ${{inner}} بكسل · الشبكة: ${{s.engineering.base_grid_px}} بكسل · اللمس ≥ 44 بكسل`
        : `Outer: ${{radius}}px · Inner: ${{inner}}px · Grid: ${{s.engineering.base_grid_px}}px · Tap ≥ 44px`;
      document.getElementById('tokenOut').textContent = buildTokensCss(s, accent, radius);
      document.getElementById('genIframe').srcdoc = buildFullGeneratedDoc();
    }}
    function openCurrentDemo() {{
      const s = getSys(document.getElementById('gStyle').value);
      openFullDemo('demos/' + s.id + '.html', s.name_ar, s.name_en);
    }}
    function downloadW3CTokens() {{
      const s = getSys(document.getElementById('gStyle').value);
      const accent = document.getElementById('gAccent').value;
      const radius = parseInt(document.getElementById('gRadius').value);
      const obj = {{ system: s.id, tokens: buildTokensObj(s, accent, radius), engineering: s.engineering }};
      downloadJsonObj(obj, s.id + '-custom.tokens.json');
    }}
    function copyTailwind() {{
      const s = getSys(document.getElementById('gStyle').value);
      const accent = document.getElementById('gAccent').value;
      const radius = parseInt(document.getElementById('gRadius').value);
      const tw = JSON.stringify({{ theme: {{ extend: {{ colors: {{ bg: s.tokens['--bg'], surface: s.tokens['--surface'], ink: s.tokens['--ink'], muted: s.tokens['--muted'], accent }}, borderRadius: {{ card: radius + 'px', btn: s.tokens['--radius-btn'] }} }} }} }}, null, 2);
      copyText(tw, 'تم نسخ إعدادات تايلويند!', 'Tailwind config copied!');
    }}
    function copyPrompt() {{
      const title = document.getElementById('gTitle').value.trim() || 'Project';
      const domain = document.getElementById('gDomain').value;
      const s = getSys(document.getElementById('gStyle').value);
      const css = document.getElementById('tokenOut').textContent;
      const prompt = `/design-craft Redesign "${{title}}" (${{domain}}) using the ${{s.name_en}} multi-page architecture. Include all pages, engineering specs, RTL/LTR, dark/light states, and these exact tokens:\\n\\n${{css}}`;
      copyText(prompt, 'تم نسخ برومبت الوكيل!', 'Design Prompt Copied!');
    }}
    function downloadFullHtml() {{
      const title = document.getElementById('gTitle').value.trim() || 'design-starter';
      const blob = new Blob([buildFullGeneratedDoc()], {{type: 'text/html'}});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = (title.toLowerCase().replace(/[^a-z0-9]+/g, '-') || 'design-starter') + '-multipage-design.html';
      a.click();
      showToast(tBi('تم تحميل التصميم متعدد الصفحات!', 'Multi-Page HTML Design Downloaded!'));
    }}
    window.onDcLangChange = (lang) => {{
      const isAr = lang === 'ar';
      document.getElementById('gDir').value = isAr ? 'rtl' : 'ltr';
      if (!userEditedTitle) document.getElementById('gTitle').value = isAr ? 'محفظة تجريبية' : 'Sample Wallet';
      renderGen();
    }};
    const urlStyle = new URLSearchParams(location.search).get('style');
    if (urlStyle && SYSTEMS.some(x => x.id === urlStyle)) document.getElementById('gStyle').value = urlStyle;
    window.onDcLangChange(isArLang() ? 'ar' : 'en');
    syncFromStyle();
    """

    stats = f'<div class="stat-chip"><span data-ar="نظام متعدد الصفحات" data-en="Multi-Page Systems">Multi-Page Systems</span><strong>{len(systems)}</strong></div><div class="stat-chip"><span data-ar="صفحة ويب · رموز · تايلويند · أنماط" data-en="HTML · JSON · Tailwind · CSS">HTML · JSON · Tailwind · CSS</span><strong data-ar="4 صيغ" data-en="4 Exports">4 Exports</strong></div>'
    out = page_shell(
        "مولّد التصاميم متعدد الصفحات والتصدير الفوري",
        "Multi-Page Design Generator & Token Exporter",
        f"ولّد تصميماً كاملاً متعدد الصفحات (4 صفحات قابلة للتنقل) من أي نظام من الـ {len(systems)} نظاماً، وصدّره فوراً كصفحة ويب أو رموز تصميم JSON أو إعدادات تايلويند أو أنماط جاهزة.",
        f"Generate complete 4-page navigable designs from any of the {len(systems)} systems and export immediately as HTML, design-token JSON, Tailwind, or CSS.",
        "generator",
        stats,
        body,
        meta,
        extra_head=extra_css,
        extra_js=gen_js,
    )
    (SHOWCASE / "generator.html").write_text(out, encoding="utf-8")


def main():
    systems = json.loads((REFS / "catalog-data.json").read_text(encoding="utf-8"))
    demo_count = full_demos.generate_all_demos(systems, SHOWCASE / "demos")
    arabic_count = arabic_demos.generate_all()
    library_count = library_pages.generate_all()
    intelligence_count = intelligence_pages.generate_all()
    meta = {"sys_count": len(systems)}
    build_category_pages(systems, meta)
    build_generator_page(systems, meta)
    print(
        f"design-craft showcase built:\n"
        f"  - {demo_count} multi-page interactive demos ({demo_count * 5} live pages) in {SHOWCASE / 'demos'}\n"
        f"  - {len(CATEGORIES) + 1} showcase pages (category pages + generator)\n"
        f"  - {arabic_count} Arabic-first demos in {SHOWCASE / 'arabic'}\n"
        f"  - {library_count} pattern-library pages in {SHOWCASE / 'library'}\n"
        f"  - {intelligence_count} design-intelligence pages in {SHOWCASE / 'intelligence'}"
    )


if __name__ == "__main__":
    main()
