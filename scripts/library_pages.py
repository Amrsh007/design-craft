#!/usr/bin/env python3
"""
Generate the pattern library in `showcase/library/`: the icon gallery, screen states, common
screens, landing-page shapes, device frames, a store-screenshot template, charts and desktop patterns.

Every page is bilingual (Arabic first, one button switches to English and flips the direction),
has a light and a dark theme, and must pass `validate_ui.py`. Called by `build_showcase.py`;
run on its own with `python3 scripts/library_pages.py`.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from font_links import font_link_tags  # noqa: E402
from icons import ICON_ROOT, inline_svg, load_manifest  # noqa: E402

OUT_DIR = SCRIPT_DIR.parent / "showcase" / "library"

FONT_UI = '"IBM Plex Sans Arabic", "IBM Plex Sans", system-ui, "Segoe UI", Tahoma, sans-serif'
FONT_MONO = '"IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace'

TOKENS_LIGHT = dict(bg="#F5F4F0", surface="#FDFCFA", surface_2="#ECEAE4", ink="#181713", muted="#5A574F",
                    line="#E0DDD5", accent="#2F5B8F", accent_ink="#F6F9FD", accent_text="#2B5585",
                    accent_soft="#E4ECF5", success="#1E6A43", danger="#A8281D", warn="#835700")
TOKENS_DARK = dict(bg="#101112", surface="#17181A", surface_2="#202225", ink="#ECEBE7", muted="#BCBBB5",
                   line="#2C2E32", accent="#8DB6E8", accent_ink="#0C1A2B", accent_text="#9CC0EC",
                   accent_soft="#1B2735", success="#74CF9C", danger="#FF8D80", warn="#E5B964")


def ic(name: str, size: int = 20, label: str = "") -> str:
    return inline_svg(name, size, label)


def t(ar: str, en: str, tag: str = "span", cls: str = "", extra: str = "") -> str:
    """Bilingual text: Arabic is rendered, English waits in data-en until the language button."""
    c = f' class="{cls}"' if cls else ""
    x = f" {extra}" if extra else ""
    return (f'<{tag}{c}{x} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">'
            f"{html.escape(ar)}</{tag}>")


def _vars(vals: dict) -> str:
    return "".join(f"  --{k.replace('_', '-')}: {v};\n" for k, v in vals.items())


BASE_CSS = """
*, *::before, *::after { box-sizing: border-box; }
html { color-scheme: light dark; }
body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font-ui); font-size: 16px;
  line-height: 1.65; -webkit-font-smoothing: antialiased; }
h1, h2, h3 { line-height: 1.3; margin: 0; font-weight: 700; }
h1 { font-size: clamp(24px, 3vw, 32px); } h2 { font-size: 20px; } h3 { font-size: 16px; }
p { margin: 0; }
bdi { unicode-bidi: isolate; }
code, .mono { font-family: var(--font-mono); font-size: 13px; }
.num { font-variant-numeric: tabular-nums; }
.muted { color: var(--muted); }
.icon { flex: none; vertical-align: -0.2em; }
[dir="rtl"] .icon--mirror { transform: scaleX(-1); }
a { color: var(--accent-text); text-underline-offset: 3px; }
:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; border-radius: var(--r-sm); }
.wrap { max-width: 1180px; margin-inline: auto; padding-inline: 24px; }
.topbar { position: sticky; inset-block-start: 0; z-index: 5; background: var(--surface);
  border-block-end: 1px solid var(--line); }
.topbar-inner { display: flex; align-items: center; gap: 10px; min-height: 64px; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: 10px; font-weight: 700; color: var(--ink); text-decoration: none; }
.brand-mark { display: grid; place-items: center; inline-size: 34px; block-size: 34px; border-radius: 9px;
  background: var(--accent); color: var(--accent-ink); }
.spacer { flex: 1; }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px;
  padding-inline: 16px; border-radius: var(--r-md); border: 1px solid var(--line); background: var(--surface);
  color: var(--ink); font: inherit; font-weight: 600; font-size: 15px; cursor: pointer; text-decoration: none;
  transition: transform .15s var(--ease), background-color .2s var(--ease); }
.btn:active { transform: scale(.97); }
.btn-primary { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
.btn-quiet { background: transparent; border-color: transparent; }
.btn-danger { color: var(--danger); }
.icon-btn { inline-size: 44px; min-height: 44px; padding: 0; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-lg); padding: 20px; }
.page-head { padding-block: 36px 20px; display: grid; gap: 8px; }
.page-head p { color: var(--muted); max-width: 68ch; }
.grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
.label { font-size: 13px; font-weight: 600; color: var(--muted); }
.field { display: block; inline-size: 100%; min-height: 44px; padding-inline: 12px; border-radius: var(--r-sm);
  border: 1px solid var(--line); background: var(--bg); color: var(--ink); font: inherit; }
.field[aria-invalid="true"] { border-color: var(--danger); }
.hint { font-size: 13px; color: var(--muted); }
.err { font-size: 13px; color: var(--danger); display: flex; gap: 6px; align-items: center; }
.badge { display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px; border-radius: 999px;
  font-size: 13px; font-weight: 600; background: var(--surface-2); color: var(--muted); }
.badge-ok { background: var(--accent-soft); color: var(--accent-text); }
.foot { padding-block: 32px; color: var(--muted); font-size: 14px; }
.tiles { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); }
.tile { display: grid; gap: 6px; padding: 18px; border-radius: var(--r-lg); border: 1px solid var(--line);
  background: var(--surface); color: var(--ink); text-decoration: none; }
.tile .icon { color: var(--accent-text); }
@media (hover: hover) and (pointer: fine) {
  .btn:hover { background: var(--surface-2); }
  .btn-primary:hover { background: var(--accent); filter: brightness(1.08); }
  .tile:hover { border-color: var(--accent); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; }
}
"""

SHELL_JS = """
(function () {
  var root = document.documentElement;
  var theme = null, lang = null;
  try { theme = localStorage.getItem('dc-lib-theme'); lang = localStorage.getItem('dc-lib-lang'); } catch (e) {}
  if (theme ? theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches) root.setAttribute('data-theme', 'dark');
  function applyLang(l) {
    root.lang = l; root.dir = l === 'ar' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-ar][data-en]').forEach(function (el) { el.textContent = el.getAttribute('data-' + l); });
    document.querySelectorAll('[data-ar-label]').forEach(function (el) { el.setAttribute('aria-label', el.getAttribute('data-' + l + '-label')); });
    document.querySelectorAll('[data-ar-ph]').forEach(function (el) { el.setAttribute('placeholder', el.getAttribute('data-' + l + '-ph')); });
    document.dispatchEvent(new CustomEvent('dc-lang', { detail: l }));
  }
  if (lang === 'en') applyLang('en');
  window.toggleTheme = function () {
    var dark = root.getAttribute('data-theme') !== 'dark';
    if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    try { localStorage.setItem('dc-lib-theme', dark ? 'dark' : 'light'); } catch (e) {}
  };
  window.toggleLang = function () {
    var next = root.lang === 'ar' ? 'en' : 'ar';
    applyLang(next);
    try { localStorage.setItem('dc-lib-lang', next); } catch (e) {}
  };
})();
"""


def page(title_ar: str, title_en: str, lead_ar: str, lead_en: str, body: str, css: str = "", js: str = "",
         back: bool = True, brand: tuple = ("مكتبة design-craft", "design-craft library"),
         back_label: tuple = ("المكتبة", "Library"), foot: tuple = (
             "جزء من design-craft. نصوص وبيانات تجريبية للعرض فقط. الأيقونات من Lucide (ISC).",
             "Part of design-craft. Sample copy and data only. Icons from Lucide (ISC)."),
         suffix: str = "design-craft library") -> str:
    back_link = (f'<a class="btn btn-quiet" href="index.html">{ic("arrow-left", 18)}'
                 f'{t(*back_label)}</a>') if back else (
        f'<a class="btn btn-quiet" href="../index.html">{ic("arrow-left", 18)}{t("المعرض", "Showcase")}</a>')
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title_en)} — {html.escape(suffix)}</title>
{font_link_tags(FONT_UI, FONT_MONO)}  <style>
:root {{
{_vars(TOKENS_LIGHT)}  --font-ui: {FONT_UI};
  --font-mono: {FONT_MONO};
  --focus-ring: var(--accent-text);
  --r-sm: 8px; --r-md: 12px; --r-lg: 16px;
  --ease: cubic-bezier(.16,1,.3,1);
}}
[data-theme="dark"] {{
{_vars(TOKENS_DARK)}  --focus-ring: var(--accent);
}}
{BASE_CSS}{css}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">{ic("layout-grid", 18)}</span>{t(*brand)}</a>
      <span class="spacer"></span>
      {back_link}
      <button type="button" class="btn" onclick="toggleLang()">{ic("languages", 18)}<span data-ar="English" data-en="العربية">English</span></button>
      <button type="button" class="btn icon-btn" onclick="toggleTheme()" aria-label="Toggle dark mode">{ic("moon", 20)}</button>
    </div>
  </header>
  <main class="wrap">
    <div class="page-head">
      {t(title_ar, title_en, "h1")}
      {t(lead_ar, lead_en, "p")}
    </div>
{body}
  </main>
  <footer class="wrap foot">
    {t(*foot, "p")}
  </footer>
  <script>{SHELL_JS}{js}</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------------------------
# Icon gallery
# ---------------------------------------------------------------------------------------------
ICON_CSS = """
.toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-block-end: 18px; }
.toolbar .field { max-inline-size: 360px; }
.size-group { display: inline-flex; border: 1px solid var(--line); border-radius: var(--r-md); overflow: hidden; }
.size-group button { min-height: 44px; min-inline-size: 48px; border: 0; background: var(--surface); color: var(--muted);
  font: inherit; font-weight: 600; cursor: pointer; }
.size-group button[aria-pressed="true"] { background: var(--accent-soft); color: var(--accent-text); }
.icon-grid { display: grid; gap: 8px; grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); }
.icon-tile { display: grid; justify-items: center; gap: 8px; padding: 16px 8px 12px; min-height: 104px;
  border-radius: var(--r-md); border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font: inherit; font-size: 12px; cursor: pointer; }
.icon-tile .name { color: var(--muted); font-family: var(--font-mono); overflow-wrap: anywhere; }
.icon-tile .flag { font-size: 11px; color: var(--accent-text); font-weight: 600; }
.status { min-block-size: 24px; color: var(--success); font-weight: 600; }
@media (hover: hover) and (pointer: fine) { .icon-tile:hover { border-color: var(--accent); } }
"""

ICON_JS = """
(function () {
  var data = JSON.parse(document.getElementById('icon-data').textContent);
  var grid = document.getElementById('icon-grid');
  var q = document.getElementById('icon-q');
  var count = document.getElementById('icon-count');
  var status = document.getElementById('copy-status');
  var domain = document.getElementById('icon-domain');
  var size = 24;
  function lang() { return document.documentElement.lang === 'en' ? 'en' : 'ar'; }
  function render() {
    var term = q.value.trim().toLowerCase();
    grid.textContent = '';
    var shown = 0;
    data.forEach(function (it) {
      var hay = (it.n + ' ' + it.c + ' ' + it.k).toLowerCase();
      if (term && hay.indexOf(term) === -1) return;
      if (domain.value && it.d.indexOf(domain.value) === -1) return;
      shown++;
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'icon-tile';
      b.innerHTML = it.svg.replace('width="24" height="24"', 'width="' + size + '" height="' + size + '"') +
        '<span class="name">' + it.n + '</span>' +
        (it.m ? '<span class="flag">' + (lang() === 'ar' ? 'ينعكس في RTL' : 'Flips in RTL') + '</span>' : '');
      b.addEventListener('click', function () {
        var svg = it.svg.replace('width="24" height="24"', 'width="' + size + '" height="' + size + '"');
        var done = function () { status.textContent = (lang() === 'ar' ? 'تم نسخ ' : 'Copied ') + it.n; };
        if (navigator.clipboard) navigator.clipboard.writeText(svg).then(done, done); else done();
      });
      grid.appendChild(b);
    });
    count.textContent = shown;
  }
  q.addEventListener('input', render);
  domain.addEventListener('change', render);
  document.querySelectorAll('[data-size]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      size = +btn.getAttribute('data-size');
      document.querySelectorAll('[data-size]').forEach(function (o) { o.setAttribute('aria-pressed', o === btn ? 'true' : 'false'); });
      render();
    });
  });
  document.addEventListener('dc-lang', render);
  render();
})();
"""


def icons_page() -> str:
    manifest = load_manifest()
    domains = {d["id"]: d for d in json.loads((SCRIPT_DIR.parent / "data" / "taxonomy.json").read_text(encoding="utf-8"))["icon_domains"]}
    data = []
    for entry in manifest["icons"]:
        doms = entry.get("domains", [])
        dom_words = [w for d in doms for w in (domains[d]["en"], domains[d]["ar"])]
        svg = (ICON_ROOT / entry["file"]).read_text(encoding="utf-8").strip()
        cls = "icon icon--mirror" if entry["rtl"] == "mirror" else "icon"
        svg = svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1)
        data.append({"n": entry["name"], "c": entry["category"], "m": entry["rtl"] == "mirror",
                     "k": " ".join(entry["keywords_en"] + entry["keywords_ar"] + dom_words), "d": doms, "svg": svg})
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    sizes = "".join(
        f'<button type="button" data-size="{s}" aria-pressed="{"true" if s == 24 else "false"}">{s}</button>'
        for s in (16, 20, 24, 32))
    domain_options = t("كل المجالات", "All subject areas", "option", extra='value=""') + "".join(
        t(d["ar"], d["en"], "option", extra=f'value="{d["id"]}"') for d in domains.values())
    body = f"""
    <div class="toolbar">
      <input id="icon-q" class="field" type="search" data-ar-ph="ابحث بالعربية أو الإنجليزية: سلة، cart" data-en-ph="Search in Arabic or English: cart, سلة" placeholder="ابحث بالعربية أو الإنجليزية: سلة، cart" data-ar-label="بحث في الأيقونات" data-en-label="Search icons" aria-label="بحث في الأيقونات">
      <select id="icon-domain" class="field" data-ar-label="المجال" data-en-label="Subject area" aria-label="المجال">{domain_options}</select>
      <div class="size-group" role="group" aria-label="Icon size">{sizes}</div>
      <span class="muted"><span id="icon-count" class="num">{len(data)}</span> {t("أيقونة", "icons")}</span>
    </div>
    <p id="copy-status" class="status" role="status" aria-live="polite"></p>
    <div id="icon-grid" class="icon-grid"></div>
    <script type="application/json" id="icon-data">{payload}</script>
"""
    return page("معرض الأيقونات", "Icon gallery",
                f"{manifest['count']} أيقونة من Lucide {manifest['version']}. اضغط أي أيقونة لنسخ كود SVG. بدّل اللغة لترى الأيقونات التي تنعكس في الاتجاه من اليمين لليسار.",
                f"{manifest['count']} icons from Lucide {manifest['version']}. Click any icon to copy its SVG. Switch the language to see which icons flip in right-to-left.",
                body, ICON_CSS, ICON_JS)


# ---------------------------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------------------------
PAGES = [
    ("icons.html", "star", "معرض الأيقونات", "Icon gallery", "بحث، نسخ SVG، ومعاينة الانعكاس.", "Search, copy SVG and preview RTL flips.", icons_page),
]


def all_pages() -> list:
    """Icon gallery plus the pattern pages, which live in library_patterns.py (imported late to avoid a cycle)."""
    from library_patterns import PATTERN_PAGES
    return PATTERN_PAGES + PAGES


def index_page() -> str:
    tiles = "".join(
        f'<a class="tile" href="{href}">{ic(icon, 24)}{t(ar, en, "strong")}{t(dar, den, "span", "muted")}</a>'
        for href, icon, ar, en, dar, den, _ in all_pages())
    return page("مكتبة الأنماط", "Pattern library",
                "حالات الشاشات والشاشات الشائعة والأيقونات والإطارات، جاهزة للنسخ وتمر على المدقق.",
                "Screen states, common screens, icons and frames, ready to copy and passing the validator.",
                f'    <div class="tiles">{tiles}</div>\n', back=False)


def generate_all() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "index.html").write_text(index_page(), encoding="utf-8")
    pages = all_pages()
    for href, *_rest, fn in pages:
        (OUT_DIR / href).write_text(fn(), encoding="utf-8")
    return len(pages) + 1


if __name__ == "__main__":
    n = generate_all()
    print(f"Wrote {n} library pages to {OUT_DIR}")
