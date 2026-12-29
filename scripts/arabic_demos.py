#!/usr/bin/env python3
"""
Writes the Arabic-first demos to `showcase/arabic/`: four products designed in Arabic from the start
(not translated from English), each applying `references/07-arabic-rtl.md`, plus an index page.

  - saas-dashboard.html   analytics dashboard: KPIs, chart, table with isolated IDs, empty state
  - gov-service.html      e-government ID renewal: stepper, LTR fields, Hijri date, error message
  - store.html            store: product grid, prices and currency, ratings, cart summary
  - prayer-adhkar.html    mobile prayer times and adhkar: Arabic-Indic digits, tashkeel, counter

Icons come from the bundled Lucide subset (`icons/`), inlined with `icons.py`. Digits: Western in the
first three (one system per product), Arabic-Indic in the prayer app. Every page has light and dark
tokens, logical properties only, and passes `validate_ui.py`.

Usage:
  python3 arabic_demos.py          # also run by build_showcase.py
"""

import html
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from font_links import font_link_tags  # noqa: E402
from icons import inline_svg  # noqa: E402
from showcase_shell import bi, render_shell, render_stat_chips, render_sub_nav  # noqa: E402

OUT_DIR = SCRIPT_DIR.parent / "showcase" / "arabic"


def ic(name: str, size: int = 20, label: str = "") -> str:
    return inline_svg(name, size, label)


def bdi(value: str) -> str:
    return f"<bdi>{html.escape(value)}</bdi>"


# ---------------------------------------------------------------------------------------------
# Tokens: one light and one dark set per product. Only :root and [data-theme] hold raw colours.
# ---------------------------------------------------------------------------------------------
TOKENS = {
    "saas": {
        "light": dict(bg="#F4F4F6", surface="#FCFCFD", surface_2="#ECECF1", ink="#17171C", muted="#575A66",
                      line="#E0E0E7", accent="#4B3FB5", accent_ink="#F6F5FF", accent_text="#4334A8",
                      accent_soft="#E9E7FA", success="#17663E", danger="#A3261B", warn="#8A5A00"),
        "dark": dict(bg="#0F0F13", surface="#16161C", surface_2="#1E1E26", ink="#ECECF2", muted="#B7B9C8",
                     line="#2A2A34", accent="#A9A1FF", accent_ink="#15123A", accent_text="#B7B0FF",
                     accent_soft="#25223F", success="#6FD39C", danger="#FF8A7E", warn="#E7B65C"),
        "font_ui": '"IBM Plex Sans Arabic", "IBM Plex Sans", system-ui, "Segoe UI", Tahoma, sans-serif',
        "font_display": '"IBM Plex Sans Arabic", "IBM Plex Sans", system-ui, sans-serif',
        "font_latin": '"IBM Plex Sans", system-ui, sans-serif',
    },
    "gov": {
        "light": dict(bg="#F6F4EF", surface="#FDFCF9", surface_2="#EEEAE1", ink="#1B1A17", muted="#59554D",
                      line="#E2DDD2", accent="#1F5D3A", accent_ink="#F5FAF6", accent_text="#1F5D3A",
                      accent_soft="#E3EEE6", success="#1F5D3A", danger="#A3261B", warn="#7D5200"),
        "dark": dict(bg="#12110E", surface="#1A1915", surface_2="#23211C", ink="#EEEAE1", muted="#C0BAAC",
                     line="#302D26", accent="#6CC08E", accent_ink="#0B2415", accent_text="#7FCB9D",
                     accent_soft="#1C2B21", success="#7FCB9D", danger="#FF8A7E", warn="#E2B65E"),
        "font_ui": '"Noto Sans Arabic", "Noto Sans", system-ui, "Segoe UI", Tahoma, sans-serif',
        "font_display": '"Noto Kufi Arabic", "Noto Sans Arabic", system-ui, sans-serif',
        "font_latin": '"Noto Sans Arabic", system-ui, sans-serif',
    },
    "store": {
        "light": dict(bg="#F3F5F8", surface="#FDFDFE", surface_2="#E8EBF1", ink="#14171F", muted="#535A6A",
                      line="#DCE0E8", accent="#1E4FD8", accent_ink="#F5F8FF", accent_text="#1A45C0",
                      accent_soft="#E4EBFC", success="#17663E", danger="#B0241A", warn="#8A5A00"),
        "dark": dict(bg="#0D0F14", surface="#151821", surface_2="#1C202B", ink="#E9ECF3", muted="#B3BBCD",
                     line="#272C39", accent="#7FA2FF", accent_ink="#0A1433", accent_text="#93B1FF",
                     accent_soft="#1B2340", success="#6FD39C", danger="#FF8A7E", warn="#E7B65C"),
        "font_ui": '"Readex Pro", system-ui, "Segoe UI", Tahoma, sans-serif',
        "font_display": '"Readex Pro", system-ui, sans-serif',
        "font_latin": '"Readex Pro", system-ui, sans-serif',
    },
    "prayer": {
        "light": dict(bg="#EDF2F0", surface="#FAFCFB", surface_2="#E0E9E5", ink="#132320", muted="#4A5C58",
                      line="#D2DDD9", accent="#0E6B5F", accent_ink="#F1FBF8", accent_text="#0D6359",
                      accent_soft="#D9EBE6", success="#0E6B5F", danger="#A3261B", warn="#7A5A12"),
        "dark": dict(bg="#0B1211", surface="#121C1A", surface_2="#192523", ink="#E4EFEC", muted="#AAC0BB",
                     line="#23312E", accent="#5CC7B4", accent_ink="#05211C", accent_text="#6CD3C0",
                     accent_soft="#15302B", success="#6CD3C0", danger="#FF8A7E", warn="#E2C27A"),
        "font_ui": '"Almarai", system-ui, "Segoe UI", Tahoma, sans-serif',
        "font_display": '"Almarai", system-ui, sans-serif',
        "font_latin": '"Almarai", system-ui, sans-serif',
        "font_quote": '"Amiri", "Noto Naskh Arabic", serif',
    },
}


def _token_css(t: dict) -> str:
    def block(vals: dict) -> str:
        return "".join(f"  --{k.replace('_', '-')}: {v};\n" for k, v in vals.items())

    fonts = "".join(f"  --{k.replace('_', '-')}: {v};\n" for k, v in t.items() if k.startswith("font_"))
    return (
        ":root {\n" + block(t["light"]) + fonts
        + "  --focus-ring: var(--accent-text);\n  --r-sm: 8px; --r-md: 12px; --r-lg: 18px;\n"
        + "  --ease: cubic-bezier(.16,1,.3,1);\n  --dir: -1;\n}\n"
        + '[data-theme="dark"] {\n' + block(t["dark"]) + "  --focus-ring: var(--accent);\n}\n"
    )


BASE_CSS = """
*, *::before, *::after { box-sizing: border-box; }
html { color-scheme: light dark; }
body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font-ui);
  font-size: 16px; line-height: 1.7; -webkit-font-smoothing: antialiased; }
h1, h2, h3 { font-family: var(--font-display); line-height: 1.35; margin: 0; font-weight: 700; }
h1 { font-size: 26px; } h2 { font-size: 19px; } h3 { font-size: 16px; }
p { margin: 0; }
:lang(en) { font-family: var(--font-latin); }
bdi { unicode-bidi: isolate; }
.num { font-variant-numeric: tabular-nums; }
.muted { color: var(--muted); }
.icon { flex: none; vertical-align: -0.2em; }
[dir="rtl"] .icon--mirror { transform: scaleX(-1); }
a { color: var(--accent-text); text-underline-offset: 3px; }
:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; border-radius: var(--r-sm); }
.wrap { max-width: 1180px; margin-inline: auto; padding-inline: 24px; }
.dc-hud { background: var(--surface-2); border-block-end: 1px solid var(--line); font-size: 13px; }
.dc-hud-inner { display: flex; align-items: center; gap: 10px; min-height: 46px; }
.dc-hud-brand { display: inline-flex; align-items: center; gap: 7px; text-decoration: none; color: var(--ink); font-weight: 700; min-height: 44px; flex: none; }
.dc-hud-mark { display: grid; place-items: center; inline-size: 24px; block-size: 24px; border-radius: 6px; background: var(--ink); color: var(--surface); font-size: 10.5px; font-weight: 700; }
.dc-hud-tabs { display: flex; align-items: center; gap: 4px; overflow-x: auto; scrollbar-width: thin; flex: 1 1 auto; min-inline-size: 0; }
.dc-hud-pill { flex: none; white-space: nowrap; display: inline-flex; align-items: center; min-height: 44px; padding-inline: 11px; border-radius: 8px; color: var(--muted); text-decoration: none; font-weight: 600; }
.dc-hud-pill[aria-current="page"] { color: var(--accent-text); background: var(--accent-soft); }
html.embed-mode, body.embed-mode { overflow: hidden; }
html.embed-mode .dc-hud, body.embed-mode .dc-hud { display: none; }
.topbar { position: sticky; inset-block-start: 0; z-index: 5; background: var(--surface);
  border-block-end: 1px solid var(--line); }
.topbar-inner { display: flex; align-items: center; gap: 16px; min-height: 64px; }
.brand { display: flex; align-items: center; gap: 10px; font-family: var(--font-display); font-weight: 700;
  font-size: 18px; color: var(--ink); text-decoration: none; }
.brand-mark { display: grid; place-items: center; inline-size: 36px; block-size: 36px; border-radius: 10px;
  background: var(--accent); color: var(--accent-ink); }
.spacer { flex: 1; }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px;
  padding-inline: 18px; border-radius: var(--r-md); border: 1px solid var(--line); background: var(--surface);
  color: var(--ink); font: inherit; font-weight: 600; font-size: 15px; cursor: pointer; text-decoration: none;
  transition: transform .15s var(--ease), background-color .2s var(--ease); }
.btn:active { transform: scale(.97); }
.btn-primary { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
.btn-quiet { background: transparent; border-color: transparent; }
.icon-btn { inline-size: 44px; min-height: 44px; padding: 0; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-lg); padding: 20px; }
.badge { display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px; border-radius: 999px;
  font-size: 13px; font-weight: 600; background: var(--surface-2); color: var(--muted); }
.badge-ok { background: var(--accent-soft); color: var(--accent-text); }
.badge-warn { color: var(--warn); }
.badge-bad { color: var(--danger); }
.section-head { display: flex; align-items: center; gap: 12px; margin-block-end: 14px; }
.foot { padding-block: 32px; color: var(--muted); font-size: 14px; }
@media (hover: hover) and (pointer: fine) {
  .btn:hover { background: var(--surface-2); }
  .btn-primary:hover { background: var(--accent); filter: brightness(1.08); }
  .row-link:hover { background: var(--surface-2); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; }
}
"""

THEME_JS = """
(function () {
  var root = document.documentElement;
  var sp = new URLSearchParams(location.search);
  if (sp.get('embed') === '1') document.body.classList.add('embed-mode');
  var wp = {};
  try { if (window.name && window.name.indexOf('DC_PREFS:') === 0) wp = JSON.parse(window.name.slice(9)); } catch (e) {}
  var saved = null;
  try { saved = sp.get('theme') || wp.theme || localStorage.getItem('dc-theme') || localStorage.getItem('dc-ar-theme'); } catch (e) {}
  var dark = saved ? saved === 'dark' : (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
  function syncLinks(theme) {
    document.querySelectorAll('a[href$=".html"], a[href*=".html?"]').forEach(function (a) {
      var raw = a.getAttribute('href');
      if (!raw || raw.indexOf('http') === 0) return;
      var pq = raw.split('?');
      var q = new URLSearchParams(pq[1] || '');
      q.set('theme', theme);
      a.setAttribute('href', pq[0] + '?' + q.toString());
    });
  }
  syncLinks(dark ? 'dark' : 'light');
  window.toggleTheme = function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    if (next === 'dark') root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    try { localStorage.setItem('dc-theme', next); localStorage.setItem('dc-ar-theme', next); } catch (e) {}
    try { window.name = 'DC_PREFS:' + JSON.stringify({ lang: wp.lang || 'ar', theme: next }); } catch (e) {}
    syncLinks(next);
  };
  window.addEventListener('message', function (ev) {
    if (ev.data && ev.data.type === 'dc-sync' && (ev.data.theme === 'dark' || ev.data.theme === 'light')) {
      if (ev.data.theme === 'dark') root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    }
  });
  document.querySelectorAll('.dc-hud-tabs').forEach(function (bar) {
    var active = bar.querySelector('[aria-current="page"]');
    if (active && bar.scrollWidth > bar.clientWidth + 2) {
      var br = bar.getBoundingClientRect(), ar = active.getBoundingClientRect();
      bar.scrollLeft += (ar.left + ar.width / 2) - (br.left + br.width / 2);
    }
    bar.addEventListener('wheel', function (e) {
      if (bar.scrollWidth > bar.clientWidth + 2 && Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
        e.preventDefault();
        bar.scrollLeft += -e.deltaY;
      }
    }, { passive: false });
  });
  document.querySelectorAll('[data-hijri]').forEach(function (el) {
    try {
      var s = new Intl.DateTimeFormat(el.getAttribute('data-hijri'), { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date());
      el.textContent = /هـ/.test(s) ? s : (s + ' هـ');
    } catch (e) {}
  });
  document.querySelectorAll('[data-greg]').forEach(function (el) {
    try {
      el.textContent = new Intl.DateTimeFormat(el.getAttribute('data-greg'), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date());
    } catch (e) {}
  });
})();
"""


ARABIC_DEMO_LINKS = [
    ("index.html", "كل النماذج العربية"),
    ("saas-dashboard.html", "لوحة الاشتراكات"),
    ("gov-service.html", "تجديد الهوية"),
    ("store.html", "متجر الضيافة"),
    ("prayer-adhkar.html", "مواقيت الصلاة"),
]


def page(key: str, title: str, brand: str, brand_icon: str, css: str, body: str, js: str = "", self_href: str = "") -> str:
    t = TOKENS[key]
    stacks = [t["font_ui"], t["font_display"]] + ([t["font_quote"]] if "font_quote" in t else [])
    cur_attr = ' aria-current="page"'
    hud_pills = "".join(
        f'<a class="dc-hud-pill" href="{href}"{cur_attr if href == self_href else ""}>{label}</a>'
        for href, label in ARABIC_DEMO_LINKS
    )
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} — design-craft</title>
  <script>(function(){{try{{var s=new URLSearchParams(location.search),r=document.documentElement;if(s.get('embed')==='1')r.classList.add('embed-mode');var t=s.get('theme');if(t==='dark')r.setAttribute('data-theme','dark');}}catch(e){{}}}})();</script>
{font_link_tags(*stacks)}  <style>
{_token_css(t)}{BASE_CSS}{css}
  </style>
</head>
<body>
  <div class="dc-hud">
    <div class="wrap dc-hud-inner">
      <a class="dc-hud-brand" href="../index.html"><span class="dc-hud-mark" lang="en">DC</span><span>المعرض الرئيسي</span></a>
      <nav class="dc-hud-tabs" aria-label="النماذج العربية">{hud_pills}</nav>
    </div>
  </div>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">{ic(brand_icon, 20)}</span>{html.escape(brand)}</a>
      <span class="spacer"></span>
      <a class="btn btn-quiet" href="index.html">{ic("arrow-left", 18)}كل النماذج العربية</a>
      <button type="button" class="btn icon-btn" onclick="toggleTheme()" aria-label="تبديل الوضع الداكن">{ic("moon", 20)}</button>
    </div>
  </header>
{body}
  <footer class="wrap foot">
    <p>نموذج من design-craft · بيانات تجريبية للعرض فقط · الأيقونات من <span lang="en">Lucide</span> (<span lang="en">ISC</span>).</p>
  </footer>
  <script>{THEME_JS}{js}</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------------------------
# 1. SaaS dashboard
# ---------------------------------------------------------------------------------------------
def saas_dashboard() -> str:
    css = """
.layout { display: grid; grid-template-columns: 240px 1fr; gap: 24px; padding-block: 24px; }
.side { display: flex; flex-direction: column; gap: 4px; position: sticky; inset-block-start: 88px; align-self: start; }
.side a { display: flex; align-items: center; gap: 10px; min-height: 44px; padding-inline: 12px; border-radius: var(--r-md);
  color: var(--muted); text-decoration: none; font-weight: 600; }
.side a[aria-current="page"] { background: var(--accent-soft); color: var(--accent-text); }
.page-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-block-end: 20px; }
.kpis { display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 16px; margin-block-end: 16px; }
.kpi-label { color: var(--muted); font-size: 14px; display: flex; align-items: center; gap: 8px; }
.kpi-value { font-size: 30px; font-weight: 700; line-height: 1.3; font-variant-numeric: tabular-nums; }
.kpi-hero .kpi-value { font-size: 40px; }
.delta { font-size: 14px; font-weight: 600; display: inline-flex; align-items: center; gap: 4px; }
.delta-up { color: var(--success); } .delta-down { color: var(--danger); }
.grid-2 { display: grid; grid-template-columns: 3fr 2fr; gap: 16px; margin-block-end: 16px; }
.chart { display: flex; align-items: flex-end; gap: 10px; block-size: 200px; padding-block-start: 12px;
  border-block-end: 1px solid var(--line); }
.bar { flex: 1; background: var(--accent-soft); border-radius: 6px 6px 0 0; position: relative; }
.bar.is-now { background: var(--accent); }
.axis { display: flex; gap: 10px; font-size: 13px; color: var(--muted); padding-block-start: 6px; }
.axis span { flex: 1; text-align: center; }
.legend { font-size: 13px; color: var(--muted); margin-block-start: 10px; display: flex; align-items: center; gap: 6px; }
.plans li { display: flex; align-items: center; gap: 10px; padding-block: 10px; border-block-end: 1px solid var(--line); }
.plans li:last-child { border-block-end: 0; }
.plans ul { list-style: none; margin: 0; padding: 0; }
.meter { flex: 1; block-size: 8px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }
.meter i { display: block; block-size: 100%; background: var(--accent); border-start-end-radius: 999px; border-end-end-radius: 999px; }
.tbl-wrap { overflow-x: auto; }
table { inline-size: 100%; border-collapse: collapse; font-size: 15px; }
th, td { padding: 12px 10px; border-block-end: 1px solid var(--line); text-align: start; white-space: nowrap; }
th { color: var(--muted); font-size: 13px; font-weight: 600; }
td.num, th.num { text-align: end; }
.row-link { cursor: pointer; }
.toolbar { display: flex; gap: 8px; flex-wrap: wrap; margin-inline-start: auto; }
.search { display: flex; align-items: center; gap: 8px; min-height: 44px; padding-inline: 12px; border: 1px solid var(--line);
  border-radius: var(--r-md); background: var(--surface); color: var(--muted); }
.search input { border: 0; background: transparent; color: var(--ink); font: inherit; min-height: 44px; inline-size: 180px; outline: none; }
.empty { display: grid; justify-items: center; text-align: center; gap: 8px; padding: 28px; border: 1px dashed var(--line);
  border-radius: var(--r-lg); color: var(--muted); }
@media (max-width: 900px) {
  .layout { grid-template-columns: 1fr; }
  .side { position: static; flex-direction: row; overflow-x: auto; }
  .kpis, .grid-2 { grid-template-columns: 1fr; }
}
"""
    months = [("يوليو", 38), ("أغسطس", 46), ("سبتمبر", 44), ("أكتوبر", 58), ("نوفمبر", 66), ("ديسمبر", 81)]
    bars = "".join(
        f'<div class="bar{" is-now" if i == len(months) - 1 else ""}" style="block-size:{h}%" title="{m}"></div>'
        for i, (m, h) in enumerate(months)
    )
    axis = "".join(f"<span>{m}</span>" for m, _ in months)
    rows = [
        ("INV-2026/0142", "مؤسسة الرواد للتجارة", "الاحترافية", "4,800.00", "ok", "مدفوعة"),
        ("INV-2026/0141", "عبدالرحمن بن محمد الحربي", "الأساسية", "1,250.00", "warn", "بانتظار الدفع"),
        ("INV-2026/0139", "Nadia Studio", "الاحترافية", "4,800.00", "ok", "مدفوعة"),
        ("INV-2026/0136", "شركة مدار لحلول الأعمال المحدودة", "المؤسسات", "18,400.00", "bad", "متأخرة 12 يوماً"),
    ]
    trs = "".join(
        f'<tr class="row-link"><td>{bdi(i)}</td><td dir="auto">{html.escape(c)}</td><td>{p}</td>'
        f'<td class="num">{bdi(a)} ر.س</td><td><span class="badge badge-{s}">{st}</span></td></tr>'
        for i, c, p, a, s, st in rows
    )
    body = f"""
  <div class="wrap layout">
    <nav class="side" aria-label="أقسام اللوحة">
      <a href="#" aria-current="page">{ic("layout-dashboard")}نظرة عامة</a>
      <a href="#">{ic("users")}العملاء</a>
      <a href="#">{ic("receipt")}الفواتير</a>
      <a href="#">{ic("chart-line")}التقارير</a>
      <a href="#">{ic("settings")}الإعدادات</a>
    </nav>
    <main>
      <div class="page-head">
        <div>
          <h1>نظرة عامة</h1>
          <p class="muted">آخر تحديث قبل 5 دقائق · الأرقام بالريال السعودي</p>
        </div>
        <div class="toolbar">
          <label class="search">{ic("search", 18)}<input type="search" placeholder="ابحث عن عميل أو فاتورة" aria-label="بحث"></label>
          <button type="button" class="btn">{ic("calendar-days", 18)}آخر 6 أشهر</button>
          <button type="button" class="btn btn-primary">{ic("plus", 18)}فاتورة جديدة</button>
        </div>
      </div>

      <section class="kpis" aria-label="المؤشرات الرئيسية">
        <div class="card kpi-hero">
          <p class="kpi-label">{ic("wallet", 18)}الإيراد المتكرر الشهري</p>
          <p class="kpi-value">{bdi("148,320")} <span style="font-size:18px">ر.س</span></p>
          <p class="delta delta-up">{ic("trending-up", 16)}<bdi>+12.4%</bdi> عن نوفمبر</p>
        </div>
        <div class="card">
          <p class="kpi-label">{ic("users", 18)}العملاء النشطون</p>
          <p class="kpi-value">{bdi("1,284")}</p>
          <p class="delta delta-up">{ic("trending-up", 16)}<bdi>+38</bdi> هذا الشهر</p>
        </div>
        <div class="card">
          <p class="kpi-label">{ic("activity", 18)}نسبة الإلغاء</p>
          <p class="kpi-value">{bdi("2.1%")}</p>
          <p class="delta delta-down">{ic("trending-down", 16)}<bdi>+0.3</bdi> نقطة</p>
        </div>
      </section>

      <section class="grid-2">
        <div class="card">
          <div class="section-head"><h2>الإيراد الشهري</h2></div>
          <div class="chart" role="img" aria-label="الإيراد يرتفع من يوليو إلى ديسمبر، وديسمبر الأعلى">{bars}</div>
          <div class="axis" aria-hidden="true">{axis}</div>
          <p class="legend">{ic("info", 14)}الزمن يسير مع اتجاه القراءة: الأقدم يميناً والأحدث يساراً.</p>
        </div>
        <div class="card plans">
          <div class="section-head"><h2>توزيع الباقات</h2></div>
          <ul>
            <li><span style="inline-size:92px">الأساسية</span><span class="meter"><i style="inline-size:54%"></i></span><span class="num">{bdi("54%")}</span></li>
            <li><span style="inline-size:92px">الاحترافية</span><span class="meter"><i style="inline-size:33%"></i></span><span class="num">{bdi("33%")}</span></li>
            <li><span style="inline-size:92px">المؤسسات</span><span class="meter"><i style="inline-size:13%"></i></span><span class="num">{bdi("13%")}</span></li>
          </ul>
        </div>
      </section>

      <section class="card" style="margin-block-end:16px">
        <div class="section-head">
          <h2>أحدث الفواتير</h2>
          <a class="btn btn-quiet" href="#" style="margin-inline-start:auto">عرض الكل{ic("chevron-right", 18)}</a>
        </div>
        <div class="tbl-wrap">
          <table>
            <thead><tr><th>رقم الفاتورة</th><th>العميل</th><th>الباقة</th><th class="num">المبلغ</th><th>الحالة</th></tr></thead>
            <tbody>{trs}</tbody>
          </table>
        </div>
      </section>

      <section class="card">
        <div class="section-head"><h2>التنبيهات</h2></div>
        <div class="empty">
          {ic("bell-off", 32)}
          <h3>لا توجد تنبيهات جديدة</h3>
          <p>نرسل لك تنبيهاً عند تأخر فاتورة أو اقتراب تجديد اشتراك.</p>
          <button type="button" class="btn">{ic("sliders-horizontal", 18)}ضبط التنبيهات</button>
        </div>
      </section>
    </main>
  </div>
"""
    return page("saas", "لوحة تحكم الاشتراكات", "مِرصاد", "chart-column", css, body, self_href="saas-dashboard.html")


# ---------------------------------------------------------------------------------------------
# 2. E-government service
# ---------------------------------------------------------------------------------------------
def gov_service() -> str:
    css = """
.hero { padding-block: 28px 8px; display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: end; }
.crumbs { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 14px; color: var(--muted); margin-block-end: 8px; }
.crumbs a { color: var(--muted); }
.date-box { margin-inline-start: auto; font-size: 14px; color: var(--muted); text-align: end; }
.date-box strong { color: var(--ink); font-weight: 600; }
.steps { display: flex; gap: 8px; list-style: none; padding: 0; margin: 20px 0; counter-reset: step; }
.steps li { flex: 1; display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: var(--r-md);
  background: var(--surface); border: 1px solid var(--line); font-weight: 600; font-size: 15px; }
.steps li::before { counter-increment: step; content: counter(step); display: grid; place-items: center; inline-size: 28px; block-size: 28px;
  border-radius: 50%; background: var(--surface-2); color: var(--muted); font-size: 14px; flex: none; }
.steps li.done::before { content: "✓"; background: var(--accent-soft); color: var(--accent-text); }
.steps li.now { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
.steps li.now::before { background: var(--accent); color: var(--accent-ink); }
.layout { display: grid; grid-template-columns: 1fr 340px; gap: 20px; padding-block-end: 24px; }
form .card + .card { margin-block-start: 16px; }
.field { display: grid; gap: 6px; margin-block-end: 18px; }
.field label { font-weight: 600; font-size: 15px; }
.req { color: var(--danger); margin-inline-start: 4px; }
.hint { font-size: 14px; color: var(--muted); }
.input { min-height: 48px; padding-inline: 14px; border: 1px solid var(--line); border-radius: var(--r-md); background: var(--surface);
  color: var(--ink); font: inherit; inline-size: 100%; }
[dir="rtl"] .input[dir="ltr"] { text-align: right; }
.input:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 1px; }
.field.has-error .input { border-color: var(--danger); }
.err { display: flex; align-items: center; gap: 6px; color: var(--danger); font-size: 14px; font-weight: 600; }
.phone { display: flex; gap: 8px; }
.phone .cc { flex: none; inline-size: 96px; text-align: center; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0 16px; }
.choice { display: flex; align-items: center; gap: 12px; min-height: 56px; padding-inline: 14px; border: 1px solid var(--line);
  border-radius: var(--r-md); margin-block-end: 10px; cursor: pointer; }
.choice:has(input:checked) { border-color: var(--accent); background: var(--accent-soft); }
.choice input { inline-size: 20px; block-size: 20px; accent-color: var(--accent); }
.actions { display: flex; gap: 10px; justify-content: flex-start; margin-block-start: 8px; }
.docs { list-style: none; margin: 0; padding: 0; }
.docs li { display: flex; gap: 10px; align-items: flex-start; padding-block: 10px; border-block-end: 1px solid var(--line); }
.docs li:last-child { border-block-end: 0; }
.fee { display: flex; justify-content: space-between; padding-block: 8px; }
.fee.total { border-block-start: 1px solid var(--line); margin-block-start: 6px; padding-block-start: 12px; font-weight: 700; }
@media (max-width: 900px) {
  .layout, .grid-2 { grid-template-columns: 1fr; }
  .steps { flex-direction: column; }
}
"""
    body = f"""
  <main class="wrap">
    <section class="hero">
      <div>
        <nav class="crumbs" aria-label="مسار التنقل"><a href="#">الخدمات</a>{ic("chevron-right", 14)}<a href="#">الأحوال المدنية</a>{ic("chevron-right", 14)}<span aria-current="page">تجديد الهوية الوطنية</span></nav>
        <h1>تجديد الهوية الوطنية</h1>
        <p class="muted">تستغرق الخدمة نحو 5 دقائق، ويصلك إشعار عند جاهزية الهوية للاستلام.</p>
      </div>
      <p class="date-box"><strong data-greg="ar-SA-u-ca-gregory-nu-latn">الأحد 14 ديسمبر 2026 م</strong><br><span data-hijri="ar-SA-u-ca-islamic-umalqura-nu-latn">التاريخ الهجري هـ</span></p>
    </section>

    <ol class="steps" aria-label="مراحل الطلب">
      <li class="done">التحقق من الهوية</li>
      <li class="now" aria-current="step">بيانات التواصل</li>
      <li>طريقة الاستلام</li>
      <li>المراجعة والدفع</li>
    </ol>

    <div class="layout">
      <form onsubmit="return false" novalidate>
        <section class="card">
          <div class="section-head"><h2>بيانات التواصل</h2></div>
          <div class="grid-2">
            <div class="field">
              <label for="nid">رقم الهوية الوطنية</label>
              <input class="input num" id="nid" dir="ltr" inputmode="numeric" value="1034567890" readonly aria-describedby="nid-hint">
              <span class="hint" id="nid-hint">تم التحقق منه في الخطوة السابقة.</span>
            </div>
            <div class="field">
              <label for="name">الاسم الكامل</label>
              <input class="input" id="name" dir="auto" value="عبدالرحمن بن محمد بن عبدالعزيز الحربي" readonly>
            </div>
          </div>
          <div class="field has-error">
            <label for="mobile">رقم الجوال<span class="req" aria-hidden="true">*</span></label>
            <div class="phone">
              <input class="input cc num" dir="ltr" value="+966" readonly aria-label="رمز الدولة">
              <input class="input num" id="mobile" dir="ltr" inputmode="tel" value="05512345" aria-invalid="true" aria-describedby="mobile-err" placeholder="5X XXX XXXX">
            </div>
            <span class="err" id="mobile-err">{ic("circle-exclamation-point", 16)}أدخل رقم جوال من 9 أرقام يبدأ بـ 5، بدون الصفر في أوله.</span>
          </div>
          <div class="field">
            <label for="email">البريد الإلكتروني <span class="muted">(اختياري)</span></label>
            <input class="input" id="email" type="email" dir="ltr" placeholder="name@example.com">
          </div>
        </section>

        <section class="card">
          <div class="section-head"><h2>طريقة الاستلام</h2></div>
          <label class="choice"><input type="radio" name="pick" checked>{ic("building-complex")}<span><strong>من مكتب الأحوال المدنية</strong><br><span class="hint">اختر المكتب والموعد في الخطوة التالية.</span></span></label>
          <label class="choice"><input type="radio" name="pick">{ic("truck")}<span><strong>التوصيل إلى العنوان الوطني</strong><br><span class="hint">خلال 3 إلى 5 أيام عمل، برسوم توصيل.</span></span></label>
        </section>

        <div class="actions">
          <button type="submit" class="btn btn-primary">متابعة{ic("arrow-right", 18)}</button>
          <button type="button" class="btn">{ic("bookmark", 18)}حفظ والمتابعة لاحقاً</button>
        </div>
      </form>

      <aside>
        <section class="card">
          <div class="section-head"><h2>المستندات المطلوبة</h2></div>
          <ul class="docs">
            <li>{ic("circle-check", 18)}<span>صورة شخصية حديثة بخلفية بيضاء</span></li>
            <li>{ic("circle-check", 18)}<span>الهوية الحالية أو بلاغ فقدان</span></li>
            <li>{ic("info", 18)}<span class="muted">لا يلزم حضور شخصي إذا اخترت التوصيل.</span></li>
          </ul>
        </section>
        <section class="card" style="margin-block-start:16px">
          <div class="section-head"><h2>الرسوم</h2></div>
          <div class="fee"><span>رسوم التجديد</span><span class="num">{bdi("100.00")} ر.س</span></div>
          <div class="fee"><span>التوصيل</span><span class="muted">يحدد لاحقاً</span></div>
          <div class="fee total"><span>الإجمالي الآن</span><span class="num">{bdi("100.00")} ر.س</span></div>
        </section>
        <p class="hint" style="margin-block-start:12px">{ic("phone", 16)} للمساعدة اتصل على <bdi>+966 11 000 0000</bdi></p>
      </aside>
    </div>
  </main>
"""
    return page("gov", "تجديد الهوية الوطنية", "بوابة الخدمات", "landmark", css, body, self_href="gov-service.html")


# ---------------------------------------------------------------------------------------------
# 3. Store
# ---------------------------------------------------------------------------------------------
def store() -> str:
    css = """
.layout { display: grid; grid-template-columns: 1fr 320px; gap: 24px; padding-block: 24px; }
.head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-block-end: 16px; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin-block-end: 18px; }
.chip { min-height: 44px; padding-inline: 16px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface);
  color: var(--ink); font: inherit; font-weight: 600; font-size: 14px; cursor: pointer; }
.chip[aria-pressed="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
.products { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
.product { display: flex; flex-direction: column; gap: 8px; padding: 14px; }
.thumb { aspect-ratio: 4 / 3; border-radius: var(--r-md); border: 1px solid var(--line); background-color: var(--accent-soft); }
/* Product photos stand in as Najdi and Sadu weave patterns, each item its own (no stock icon per card) */
.thumb--0 { background-image: repeating-linear-gradient(45deg, var(--accent) 0 6px, transparent 6px 18px), repeating-linear-gradient(-45deg, var(--warn) 0 6px, transparent 6px 18px); }
.thumb--1 { background-image: repeating-linear-gradient(90deg, var(--ink) 0 18px, var(--surface) 18px 30px); }
.thumb--2 { background-image: radial-gradient(circle, var(--accent) 0 3px, transparent 4px); background-size: 16px 16px; }
.thumb--3 { background-image: linear-gradient(135deg, var(--danger) 25%, transparent 25%), linear-gradient(225deg, var(--danger) 25%, transparent 25%); background-size: 24px 24px; }
@media (min-width: 720px) { .products > .product:first-child { grid-column: span 2; } .products > .product:first-child .thumb { aspect-ratio: 2 / 1; } }
.name { font-size: 16px; font-weight: 600; line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 3em; }
.rating { display: flex; align-items: center; gap: 2px; color: var(--warn); font-size: 14px; }
.rating span { color: var(--muted); margin-inline-start: 6px; }
.price { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
.price strong { font-size: 19px; font-variant-numeric: tabular-nums; }
.price s { color: var(--muted); font-size: 14px; }
.sale { color: var(--danger); font-weight: 700; font-size: 13px; }
.ship { font-size: 13px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
.add { margin-block-start: auto; }
.cart { position: sticky; inset-block-start: 88px; align-self: start; }
.cart-line { display: flex; gap: 10px; align-items: center; padding-block: 10px; border-block-end: 1px solid var(--line); }
.cart-line .grow { flex: 1; min-width: 0; }
.cart-line .grow p { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.qty { display: flex; align-items: center; border: 1px solid var(--line); border-radius: var(--r-md); }
.qty .btn { min-height: 44px; inline-size: 44px; padding: 0; border: 0; background: transparent; }
.sum { display: flex; justify-content: space-between; padding-block: 6px; }
.sum.total { font-weight: 700; font-size: 18px; border-block-start: 1px solid var(--line); margin-block-start: 6px; padding-block-start: 12px; }
.coupon { display: flex; gap: 8px; margin-block: 12px; }
.coupon input[dir="ltr"] { flex: 1; min-height: 44px; padding-inline: 12px; border: 1px solid var(--line); border-radius: var(--r-md);
  background: var(--surface); color: var(--ink); font: inherit; text-transform: uppercase; text-align: right; }
.full { inline-size: 100%; }
@media (max-width: 900px) { .layout { grid-template-columns: 1fr; } .cart { position: static; } }
"""
    stars = lambda full, half: ic("star", 16) * full + (ic("star-half", 16) if half else "")  # noqa: E731
    items = [
        ("دلة قهوة عربية من النحاس المطلي، سعة لتر واحد", "shopping-bag", "189.00", "245.00", "-23%", 4, True, "128", "توصيل غداً"),
        ("طقم فناجين بورسلين 12 قطعة بنقش هندسي", "package", "149.00", "", "", 5, False, "64", "توصيل خلال 2–3 أيام"),
        ("مبخرة كهربائية قابلة للشحن USB-C", "zap", "99.00", "129.00", "-23%", 4, False, "311", "توصيل غداً"),
        ("سجادة صلاة مبطنة مع حقيبة حمل", "book-open", "75.00", "", "", 4, True, "42", "توصيل خلال 2–3 أيام"),
    ]
    cards = []
    for n, (name, icon_name, price, old, sale, full, half, reviews, ship) in enumerate(items):
        old_html = f'<s>{bdi(old)} ر.س</s><span class="sale">{bdi(sale)}</span>' if old else ""
        cards.append(f"""
        <article class="card product">
          <div class="thumb thumb--{n % 4}" role="img" aria-label="صورة {html.escape(name)}"></div>
          <h2 class="name">{html.escape(name)}</h2>
          <p class="rating" aria-label="التقييم {full}{' ونصف' if half else ''} من 5">{stars(full, half)}<span>({bdi(reviews)})</span></p>
          <p class="price"><strong>{bdi(price)} ر.س</strong>{old_html}</p>
          <p class="ship">{ic("truck", 16)}{ship}</p>
          <button type="button" class="btn btn-primary add">{ic("shopping-cart", 18)}أضف إلى السلة</button>
        </article>""")
    body = f"""
  <div class="wrap layout">
    <main>
      <div class="head">
        <div>
          <h1>أدوات الضيافة</h1>
          <p class="muted">{bdi("86")} منتجاً · الأسعار شاملة ضريبة القيمة المضافة</p>
        </div>
        <button type="button" class="btn" style="margin-inline-start:auto">{ic("arrow-up-down", 18)}الأكثر مبيعاً</button>
        <button type="button" class="btn">{ic("funnel", 18)}تصفية</button>
      </div>
      <div class="chips" role="group" aria-label="الفئات">
        <button type="button" class="chip" aria-pressed="true">الكل</button>
        <button type="button" class="chip" aria-pressed="false">القهوة والشاي</button>
        <button type="button" class="chip" aria-pressed="false">البخور والعطور</button>
        <button type="button" class="chip" aria-pressed="false">رمضان والعيد</button>
      </div>
      <section class="products" aria-label="المنتجات">{"".join(cards)}</section>
    </main>
    <aside class="card cart" aria-label="السلة">
      <div class="section-head"><h2>السلة</h2><span class="badge">{bdi("2")} منتج</span></div>
      <div class="cart-line">
        <div class="grow"><p>دلة قهوة عربية من النحاس المطلي، سعة لتر واحد</p><p class="muted num">{bdi("189.00")} ر.س</p></div>
        <div class="qty"><button type="button" class="btn" aria-label="إنقاص الكمية">{ic("minus", 16)}</button><span class="num">1</span><button type="button" class="btn" aria-label="زيادة الكمية">{ic("plus", 16)}</button></div>
      </div>
      <div class="cart-line">
        <div class="grow"><p>مبخرة كهربائية قابلة للشحن <span lang="en">USB-C</span></p><p class="muted num">{bdi("99.00")} ر.س</p></div>
        <div class="qty"><button type="button" class="btn" aria-label="إنقاص الكمية">{ic("minus", 16)}</button><span class="num">1</span><button type="button" class="btn" aria-label="زيادة الكمية">{ic("plus", 16)}</button></div>
      </div>
      <div class="coupon"><input dir="ltr" placeholder="RAMADAN" aria-label="رمز الخصم"><button type="button" class="btn">تطبيق</button></div>
      <div class="sum"><span>المجموع</span><span class="num">{bdi("288.00")} ر.س</span></div>
      <div class="sum"><span>التوصيل</span><span>مجاني فوق {bdi("200")} ر.س</span></div>
      <div class="sum total"><span>الإجمالي</span><span class="num">{bdi("288.00")} ر.س</span></div>
      <button type="button" class="btn btn-primary full" style="margin-block-start:12px">إتمام الطلب{ic("arrow-right", 18)}</button>
      <p class="hint muted" style="font-size:13px;margin-block-start:8px">{ic("lock", 14)} الدفع عبر مدى أو <span lang="en">Apple Pay</span> أو البطاقات الائتمانية.</p>
    </aside>
  </div>
"""
    return page("store", "متجر أدوات الضيافة", "دكّان", "store", css, body, self_href="store.html")


# ---------------------------------------------------------------------------------------------
# 4. Prayer times & adhkar (mobile, Arabic-Indic digits)
# ---------------------------------------------------------------------------------------------
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ar(n: str) -> str:
    return n.translate(AR_DIGITS)


def prayer_adhkar() -> str:
    css = """
.stage { display: grid; place-items: center; padding-block: 28px; }
.phone { inline-size: min(390px, 100%); background: var(--surface); border: 1px solid var(--line); border-radius: 32px;
  padding: 20px 18px 12px; box-shadow: 0 1px 2px rgba(10,20,18,.06), 0 18px 40px -18px rgba(10,20,18,.25); }
.app-head { display: flex; align-items: center; gap: 10px; margin-block-end: 14px; }
.app-head p { font-size: 14px; }
.next { background: var(--accent); color: var(--accent-ink); border-radius: 22px; padding: 18px; margin-block-end: 14px; }
.next p { opacity: .92; font-size: 14px; }
.next .time { font-size: 38px; font-weight: 800; line-height: 1.3; font-variant-numeric: tabular-nums; }
.next .left { display: inline-flex; align-items: center; gap: 6px; font-weight: 700; }
.times { list-style: none; margin: 0 0 14px; padding: 0; }
.times li { display: flex; align-items: center; gap: 12px; min-height: 52px; padding-inline: 12px; border-radius: 14px; }
.times li.now { background: var(--accent-soft); color: var(--accent-text); font-weight: 700; }
.times .t { margin-inline-start: auto; font-variant-numeric: tabular-nums; font-size: 17px; }
.dhikr { background: var(--surface-2); border-radius: 22px; padding: 18px; text-align: center; margin-block-end: 14px; }
.dhikr q { display: block; font-family: var(--font-quote); font-size: 26px; line-height: 2; quotes: none; }
.dhikr .src { font-size: 13px; color: var(--muted); }
.counter { display: grid; place-items: center; inline-size: 96px; block-size: 96px; margin: 12px auto 0; border-radius: 50%;
  border: 0; background: var(--accent); color: var(--accent-ink); font: inherit; font-size: 28px; font-weight: 800; cursor: pointer;
  transition: transform .12s var(--ease); font-variant-numeric: tabular-nums; }
.counter:active { transform: scale(.94); }
.progress { block-size: 6px; background: var(--line); border-radius: 999px; overflow: hidden; margin-block-start: 12px; }
.progress i { display: block; block-size: 100%; inline-size: 0; background: var(--accent); transition: inline-size .2s var(--ease); }
.tabs { display: flex; border-block-start: 1px solid var(--line); margin-inline: -18px; padding-inline: 8px; padding-block-start: 6px; }
.tabs a { flex: 1; display: grid; justify-items: center; gap: 2px; min-height: 56px; padding-block: 6px; font-size: 12px;
  color: var(--muted); text-decoration: none; border-radius: 12px; }
.tabs a[aria-current="page"] { color: var(--accent-text); font-weight: 700; }
.note { max-inline-size: 390px; text-align: center; font-size: 14px; }
"""
    CURRENT = ' aria-current="time"'
    times = [("الفجر", "sunrise", "5:12", False), ("الشروق", "sun", "6:35", False), ("الظهر", "sun", "11:58", False),
             ("العصر", "sun", "2:58", True), ("المغرب", "sunset", "5:20", False), ("العشاء", "moon", "6:50", False)]
    lis = "".join(
        f'<li class="{"now" if now else ""}"{CURRENT if now else ""}>{ic(icon, 20)}<span>{name}</span>'
        f'<span class="t">{ar(t)}</span></li>'
        for name, icon, t, now in times
    )
    body = f"""
  <main class="wrap stage">
    <div class="phone">
      <div class="app-head">
        <div>
          <h1 style="font-size:20px">الرياض</h1>
          <p class="muted"><span data-hijri="ar-SA-u-ca-islamic-umalqura">التاريخ الهجري هـ</span></p>
        </div>
        <button type="button" class="btn icon-btn" style="margin-inline-start:auto" aria-label="اتجاه القبلة">{ic("compass", 20)}</button>
      </div>

      <section class="next" aria-label="الصلاة القادمة">
        <p>الصلاة القادمة · العصر</p>
        <p class="time">{ar("2:58")} م</p>
        <p class="left">{ic("timer", 18)}بعد {ar("1")} ساعة و{ar("24")} دقيقة</p>
      </section>

      <ul class="times" aria-label="مواقيت اليوم">{lis}</ul>

      <section class="dhikr" aria-label="ذكر">
        <q>سُبْحَانَ اللَّهِ وَبِحَمْدِهِ</q>
        <p class="src">مئة مرة في اليوم</p>
        <button type="button" class="counter" id="counter" aria-live="polite" aria-label="عدّاد التسبيح">{ar("0")}</button>
        <div class="progress" aria-hidden="true"><i id="bar"></i></div>
      </section>

      <nav class="tabs" aria-label="أقسام التطبيق">
        <a href="#" aria-current="page">{ic("clock", 22)}المواقيت</a>
        <a href="#">{ic("book-open", 22)}الأذكار</a>
        <a href="#">{ic("compass", 22)}القبلة</a>
        <a href="#">{ic("settings", 22)}الإعدادات</a>
      </nav>
    </div>
    <p class="note muted" style="margin-block-start:16px">مواقيت تجريبية للعرض. هذا النموذج يستخدم الأرقام الهندية (٠–٩) في كل الشاشات، والنماذج الثلاثة الأخرى تستخدم الأرقام الغربية: نظام أرقام واحد لكل منتج.</p>
  </main>
"""
    js = """
(function () {
  var n = 0, target = 100;
  var fmt = new Intl.NumberFormat('ar-SA');
  var btn = document.getElementById('counter'), bar = document.getElementById('bar');
  btn.addEventListener('click', function () {
    n = n >= target ? 0 : n + 1;
    btn.textContent = fmt.format(n);
    bar.style.inlineSize = (n / target * 100) + '%';
  });
})();
"""
    return page("prayer", "مواقيت الصلاة والأذكار", "سكينة", "moon", css, body, js, self_href="prayer-adhkar.html")


# ---------------------------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------------------------
DEMOS = [
    (
        "saas",
        "saas-dashboard.html",
        "chart-column",
        "لوحة تحكم اشتراكات (مِرصاد)",
        "Subscriptions SaaS Dashboard (Mirsad)",
        "مؤشرات بالأرقام الجدولية، رسم بياني يسير مع اتجاه القراءة، جدول بأرقام فواتير معزولة بـ bdi، وحالة فارغة مفيدة.",
        "Tabular KPIs, RTL reading-order chart, invoice table with isolated <bdi> IDs, and an actionable empty state.",
        "IBM Plex Sans Arabic · Western Digits",
    ),
    (
        "gov",
        "gov-service.html",
        "landmark",
        "خدمة حكومية: تجديد الهوية",
        "E-Government: National ID Renewal",
        "خطوات معكوسة الاتجاه، حقول جوال وبريد من اليسار لليمين داخل نموذج عربي، رسالة خطأ تشرح الحل، وتاريخ هجري وميلادي.",
        "Mirrored stepper, LTR phone and email inputs inside an Arabic form, constructive validation error, and Hijri + Gregorian dates.",
        "Noto Kufi Arabic + Noto Sans Arabic",
    ),
    (
        "store",
        "store.html",
        "store",
        "متجر أدوات الضيافة (دكّان)",
        "Hospitality Store (Dukkan)",
        "أسعار مع العملة والخصم، نجمة نصفية معكوسة، أيقونة سلة وشاحنة معكوستان، وأسماء منتجات طويلة تُقص بأمان.",
        "Prices with currency and discount, RTL-mirrored half-star, cart and delivery truck icons, and safe long-name clamping.",
        "Readex Pro · Western Digits",
    ),
    (
        "prayer",
        "prayer-adhkar.html",
        "moon",
        "مواقيت الصلاة والأذكار (سكينة)",
        "Prayer Times & Adhkar App (Sakina)",
        "تطبيق جوال بالأرقام الهندية، ذكر مشكول بخط أميري، عدّاد تسبيح، وتاريخ هجري يُحسب من المتصفح.",
        "Mobile app using Arabic-Indic numerals, vocalised tashkeel adhkar in Amiri Naskh, live tasbih counter, and runtime Hijri date.",
        "Almarai + Amiri · Arabic-Indic Digits",
    ),
]


def _arabic_tokens_css(key: str, title_en: str) -> str:
    return f"/* {title_en} — design-craft Arabic-first tokens (Light + Dark) */\n" + _token_css(TOKENS[key])


def render_arabic_cards(href_prefix: str = "", default_lang: str = "ar") -> str:
    """Render the 4 Arabic-first products using the exact same `.sys-card` layout as every other tab."""
    import json as _json

    cards = []
    for key, href, _icon, title_ar, title_en, desc_ar, desc_en, font_spec in DEMOS:
        tk_light = TOKENS[key]["light"]
        full_href = f"{href_prefix}{href}"
        embed_url = f"{full_href}?embed=1"
        css_str = _arabic_tokens_css(key, title_en)
        w3c_obj = {
            "system": f"arabic-{key}",
            "direction": "rtl",
            "language": "ar",
            "tokens": {"light": TOKENS[key]["light"], "dark": TOKENS[key]["dark"]},
            "fonts": {k: v for k, v in TOKENS[key].items() if k.startswith("font_")},
            "engineering": {"base_grid_px": 8, "outer_radius_px": 18, "inner_radius_px": 12, "min_tap_target_px": 44},
        }
        swatches = []
        for col_key in ("bg", "surface", "ink", "accent"):
            val = tk_light[col_key]
            sw_call = html.escape(
                f"copyText({_json.dumps(val)}, {_json.dumps('تم نسخ اللون ' + val, ensure_ascii=False)}, {_json.dumps('Copied ' + val)})",
                quote=True,
            )
            swatches.append(
                f'<button type="button" class="swatch" onclick="{sw_call}"><i data-swatch-bg="{html.escape(val)}"></i><bdi dir="ltr">{html.escape(val)}</bdi></button>'
            )
        open_call = html.escape(
            f"openFullDemo({_json.dumps(full_href)}, {_json.dumps(title_ar, ensure_ascii=False)}, {_json.dumps(title_en, ensure_ascii=False)})",
            quote=True,
        )
        css_call = html.escape(
            f"copyText({_json.dumps(css_str, ensure_ascii=False)}, {_json.dumps('تم نسخ رموز الأنماط!', ensure_ascii=False)}, {_json.dumps('CSS Tokens copied!')})",
            quote=True,
        )
        json_call = html.escape(
            f"downloadJsonObj({_json.dumps(w3c_obj, ensure_ascii=False)}, {_json.dumps(f'arabic-{key}.tokens.json')})",
            quote=True,
        )
        search_blob = f"{title_en} {title_ar} {desc_en} {desc_ar} {font_spec} arabic rtl light dark {key}"
        eng_ar = f"الشبكة 8 بكسل · الزوايا 18←12 بكسل · اللمس ≥44 بكسل · {font_spec}"
        eng_en = f"Grid 8px · R 18→12px · Tap ≥44px · {font_spec}"
        init_eng = eng_ar if default_lang == "ar" else eng_en
        init_tag = "RTL · فاتح + داكن" if default_lang == "ar" else "RTL · Light + Dark"
        init_badge = "معاينة حيّة" if default_lang == "ar" else "Live Preview"
        init_open = "معاينة النموذج" if default_lang == "ar" else "Open Live Demo"
        init_tab = "تبويب" if default_lang == "ar" else "Tab"
        init_css = "الأنماط" if default_lang == "ar" else "CSS"
        init_json = "الرموز" if default_lang == "ar" else "JSON"
        cards.append(
            f"""
      <article class="sys-card" data-sys-search="{html.escape(search_blob)}" data-sys-mode="both">
        <div class="live-frame-wrap" onclick="{open_call}" data-title-ar="فتح النموذج العربي الحي" data-title-en="Open live Arabic-first demo" title="{html.escape('فتح النموذج العربي الحي' if default_lang == 'ar' else 'Open live Arabic-first demo')}">
          <iframe src="{html.escape(embed_url)}" loading="eager" tabindex="-1" title="{html.escape(title_en)}"></iframe>
          <span class="frame-overlay-badge" data-ar="معاينة حيّة" data-en="Live Preview">{init_badge}</span>
        </div>
        <div class="sys-body">
          <div class="sys-meta">
            <div class="sys-head">
              {bi(title_ar, title_en, "h3", default_lang=default_lang)}
              <span class="sys-pages-tag" data-ar="RTL · فاتح + داكن" data-en="RTL · Light + Dark">{init_tag}</span>
            </div>
            {bi(desc_ar, desc_en, "p", default_lang=default_lang)}
          </div>
          <div class="eng-line" data-ar="{html.escape(eng_ar)}" data-en="{html.escape(eng_en)}">{html.escape(init_eng)}</div>
          <div class="swatches">{"".join(swatches)}</div>
          <div class="card-actions">
            <button type="button" class="btn btn-primary" onclick="{open_call}" data-ar="معاينة النموذج" data-en="Open Live Demo">{init_open}</button>
            <a class="btn btn-ghost" href="{html.escape(full_href)}" target="_blank" rel="noopener" data-ar="تبويب" data-en="Tab">{init_tab}</a>
            <button type="button" class="btn btn-ghost" onclick="{css_call}" data-ar="الأنماط" data-en="CSS">{init_css}</button>
            <button type="button" class="btn btn-ghost" onclick="{json_call}" data-ar="الرموز" data-en="JSON">{init_json}</button>
          </div>
        </div>
      </article>"""
        )
    return "\n".join(cards)


def index_page() -> str:
    cards_html = render_arabic_cards(href_prefix="", default_lang="ar")
    ph_ar = f"ابحث في {len(DEMOS)} منتجات عربية أولاً (مثلاً: اشتراكات، هوية، متجر، صلاة، هجري)..."
    ph_en = f"Search {len(DEMOS)} Arabic-first product demos (e.g., SaaS, government, store, prayer, Hijri)..."

    body = f"""
    <div class="filter-row">
      <input id="searchBox" class="search-input" type="search" placeholder="{html.escape(ph_ar)}" aria-label="{html.escape(ph_ar)}" data-ph-ar="{html.escape(ph_ar)}" data-ph-en="{html.escape(ph_en)}" oninput="filterArabicDemos()">
      <select id="modeFilter" class="field mode-select" onchange="filterArabicDemos()" aria-label="تصفية ومعاينة نمط الإضاءة" data-ar-label="تصفية ومعاينة نمط الإضاءة" data-en-label="Preview light or dark mode">
        <option value="all" data-ar="فاتح وداكن" data-en="Light &amp; Dark">فاتح وداكن</option>
        <option value="light" data-ar="معاينة الفاتح" data-en="Preview Light">معاينة الفاتح</option>
        <option value="dark" data-ar="معاينة الداكن" data-en="Preview Dark">معاينة الداكن</option>
      </select>
    </div>

    <h2 class="section-title" style="margin-block-start:12px">
      {bi("المنتجات العربية الأربعة (مصممة بالعربية من الجذور · فاتح وداكن + تصدير CSS و JSON)", "Native Arabic-First Product Systems (RTL From Scratch · Light & Dark + CSS/JSON Export)", default_lang="ar")}
      <span class="count" id="sysCountLbl">{len(DEMOS)} منتجات حيّة · فاتح + داكن</span>
    </h2>
    <section class="systems-grid" aria-label="النماذج العربية" data-ar-label="النماذج العربية" data-en-label="Arabic-first product demos">{cards_html}
    </section>
"""
    filter_js = f"""
    let lastArShown = {len(DEMOS)};
    function updateArCountLabel() {{
      const lbl = document.getElementById('sysCountLbl');
      if (!lbl) return;
      lbl.textContent = isArLang()
        ? `${{lastArShown}} منتجات حيّة · فاتح + داكن`
        : `${{lastArShown}} live products · light + dark`;
    }}
    function filterArabicDemos() {{
      const q = (document.getElementById('searchBox')?.value || '').toLowerCase().trim();
      const mode = document.getElementById('modeFilter')?.value || 'all';
      let shown = 0;
      document.querySelectorAll('[data-sys-search]').forEach(card => {{
        const hay = card.getAttribute('data-sys-search').toLowerCase();
        const ok = !q || hay.includes(q);
        card.style.display = ok ? '' : 'none';
        if (ok) shown++;
      }});
      if (mode === 'light' || mode === 'dark') {{
        document.querySelectorAll('.live-frame-wrap iframe').forEach(frame => {{
          try {{ if (frame.contentWindow) frame.contentWindow.postMessage({{ type: 'dc-sync', theme: mode }}, '*'); }} catch (e) {{}}
        }});
      }} else {{
        const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
        document.querySelectorAll('.live-frame-wrap iframe').forEach(frame => {{
          try {{ if (frame.contentWindow) frame.contentWindow.postMessage({{ type: 'dc-sync', theme: cur }}, '*'); }} catch (e) {{}}
        }});
      }}
      lastArShown = shown;
      updateArCountLabel();
    }}
    window.onDcLangChange = () => updateArCountLabel();
    updateArCountLabel();
    """
    stats = render_stat_chips(
        [
            ("منتجات عربية أصيلة", "Native RTL Products", "4 Live Apps", "4 منتجات حيّة"),
            ("الوضع الفاتح · الداكن", "Light · Dark Modes", "4 · 4 (Both)", "4 · 4 (كلاهما)"),
            ("فحص RTL والتباين", "RTL & Contrast Audit", "DC-001 → DC-030", None),
        ],
        default_lang="ar",
    )
    return render_shell(
        title_ar="نماذج عربية أولاً",
        title_en="Arabic-First Product Demos",
        desc_ar="أربعة منتجات صُممت بالعربية من البداية بخصائص منطقية 100% وعزل <bdi> وتاريخ هجري وأرقام متسقة (غربية وهندية)، بنفس عرض أنظمة التصميم مع معاينة حيّة وتصدير فوري لرموز CSS و JSON.",
        desc_en="Four products designed natively in Arabic RTL from scratch with 100% logical CSS, <bdi> isolation, Hijri dates, and consistent numerals — presented in the exact same live-card format with instant CSS and JSON token export.",
        active_slug="arabic",
        body_html=body,
        root_prefix="../",
        default_lang="ar",
        eyebrow_ar="هندسة الواجهات العربية · RTL من الجذور · 4 منتجات حيّة",
        eyebrow_en="ARABIC RTL ENGINEERING · 4 NATIVE ARABIC-FIRST PRODUCTS",
        stats_html=stats,
        extra_js=filter_js,
        include_modal=True,
    )


def generate_all() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pages = {
        "index.html": index_page(),
        "saas-dashboard.html": saas_dashboard(),
        "gov-service.html": gov_service(),
        "store.html": store(),
        "prayer-adhkar.html": prayer_adhkar(),
    }
    for name, content in pages.items():
        (OUT_DIR / name).write_text(content, encoding="utf-8", newline="\n")
    return len(pages) - 1


if __name__ == "__main__":
    print(f"{generate_all()} Arabic-first demos written to {OUT_DIR}")
