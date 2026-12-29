#!/usr/bin/env python3
"""
Generate the pattern library in `showcase/library/`: the icon gallery, screen states, common
screens, landing-page shapes, device frames, a store-screenshot template, charts, desktop,
native overlays and TV patterns.

Every page uses the unified Design Craft Showcase Shell (`showcase_shell.py`), with global
navigation tabs, scrollable section sub-tabs, bilingual AR/EN switching, light and dark themes,
and full `validate_ui.py` compliance.
"""

from __future__ import annotations

import html
import json
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from icons import ICON_ROOT, inline_svg, load_manifest  # noqa: E402
from showcase_shell import render_shell, render_stat_chips, render_sub_nav  # noqa: E402

OUT_DIR = SCRIPT_DIR.parent / "showcase" / "library"

# Track which sub-page is currently being built so the secondary sub-tab bar marks it active.
_CURRENT_SUB_HREF = "index.html"


def ic(name: str, size: int = 20, label: str = "") -> str:
    return inline_svg(name, size, label)


def t(ar: str, en: str, tag: str = "span", cls: str = "", extra: str = "") -> str:
    """Bilingual text: Arabic is rendered first, English swaps in via data-en."""
    c = f' class="{cls}"' if cls else ""
    x = f" {extra}" if extra else ""
    return (
        f'<{tag}{c}{x} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">'
        f"{html.escape(ar)}</{tag}>"
    )


def _library_sub_tabs() -> list[tuple[str, str, str]]:
    tabs = [("index.html", "نظرة عامة", "Overview")]
    for href, _icon, ar, en, *_rest in all_pages():
        tabs.append((href, ar, en))
    return tabs


def page(
    title_ar: str,
    title_en: str,
    lead_ar: str,
    lead_en: str,
    body: str,
    css: str = "",
    js: str = "",
    back: bool = True,
    brand: tuple = ("مكتبة الأنماط", "Pattern Library"),
    back_label: tuple = ("المكتبة", "Library"),
    foot: tuple = (
        "design-craft — مكتبة الأنماط والمكوّنات الأصلية · الأيقونات من Lucide (ISC) · رخصة MIT.",
        "design-craft — Original Pattern & Component Library · Icons from Lucide (ISC) · MIT License.",
    ),
    suffix: str = "design-craft library",
    active_slug: str = "library",
    sub_tabs: list[tuple[str, str, str]] | None = None,
    active_sub: str | None = None,
    stats_chips: list[tuple[str, str, str, str | None]] | None = None,
    eyebrow: tuple[str, str] | None = None,
) -> str:
    tabs = sub_tabs if sub_tabs is not None else _library_sub_tabs()
    cur_sub = active_sub if active_sub is not None else _CURRENT_SUB_HREF
    sub_nav = render_sub_nav(
        tabs,
        cur_sub,
        aria_en=f"{brand[1]} sections",
        aria_ar=f"أقسام {brand[0]}",
        default_lang="ar",
    )
    chips = stats_chips or [
        ("صفحات الأنماط", "Pattern Pages", "11", "11 صفحة"),
        ("الأيقونات المضمّنة", "Bundled Icons", "277 Lucide", "277 أيقونة"),
        ("فحص الواجهة", "UI Audit", "100 / 100", None),
    ]
    eb_ar, eb_en = eyebrow or (
        f"{brand[0]} · حالات الشاشات والمكوّنات الأصلية",
        f"{brand[1].upper()} · NATIVE STATES, SCREENS & FRAMES",
    )
    return render_shell(
        title_ar=title_ar,
        title_en=title_en,
        desc_ar=lead_ar,
        desc_en=lead_en,
        active_slug=active_slug,
        body_html=body,
        root_prefix="../",
        default_lang="ar",
        eyebrow_ar=eb_ar,
        eyebrow_en=eb_en,
        stats_html=render_stat_chips(chips, default_lang="ar"),
        sub_nav_html=sub_nav,
        extra_css=css,
        extra_js=js,
        include_modal=False,
        foot_ar=foot[0],
        foot_en=foot[1],
    )


# ---------------------------------------------------------------------------------------------
# Icon gallery
# ---------------------------------------------------------------------------------------------
ICON_CSS = """
.toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-block-end: 18px; }
.toolbar .field { max-inline-size: 320px; flex: 1 1 240px; }
.size-group { display: inline-flex; border: 1px solid var(--line); border-radius: var(--r-md); overflow: hidden; }
.size-group button { min-height: 44px; min-inline-size: 48px; border: 0; background: var(--surface); color: var(--muted);
  font: inherit; font-weight: 600; cursor: pointer; }
.size-group button[aria-pressed="true"] { background: var(--accent-soft); color: var(--accent-text); }
.icon-grid { display: grid; gap: 8px; grid-template-columns: repeat(auto-fill, minmax(122px, 1fr)); }
.icon-tile { display: grid; justify-items: center; gap: 8px; padding: 16px 8px 12px; min-height: 106px;
  border-radius: var(--r-md); border: 1px solid var(--line); background: var(--surface); color: var(--ink);
  font: inherit; font-size: 12px; cursor: pointer; transition: border-color 150ms var(--ease); }
.icon-tile .name { color: var(--muted); font-family: var(--font-mono); font-size: 11px; overflow-wrap: anywhere; }
.icon-tile .flag { font-size: 11px; color: var(--accent-text); font-weight: 600; }
.status { min-block-size: 24px; color: var(--success); font-weight: 600; margin-block-end: 8px; }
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
    domains = {
        d["id"]: d
        for d in json.loads((SCRIPT_DIR.parent / "data" / "taxonomy.json").read_text(encoding="utf-8"))["icon_domains"]
    }
    data = []
    for entry in manifest["icons"]:
        doms = entry.get("domains", [])
        dom_words = [w for d in doms for w in (domains[d]["en"], domains[d]["ar"])]
        svg = (ICON_ROOT / entry["file"]).read_text(encoding="utf-8").strip()
        cls = "icon icon--mirror" if entry["rtl"] == "mirror" else "icon"
        svg = svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1)
        data.append(
            {
                "n": entry["name"],
                "c": entry["category"],
                "m": entry["rtl"] == "mirror",
                "k": " ".join(entry["keywords_en"] + entry["keywords_ar"] + dom_words),
                "d": doms,
                "svg": svg,
            }
        )
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    sizes = "".join(
        f'<button type="button" data-size="{s}" aria-pressed="{"true" if s == 24 else "false"}">{s}</button>'
        for s in (16, 20, 24, 32)
    )
    domain_options = t("كل المجالات", "All subject areas", "option", extra='value=""') + "".join(
        t(d["ar"], d["en"], "option", extra=f'value="{d["id"]}"') for d in domains.values()
    )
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
    return page(
        "معرض الأيقونات",
        "Icon gallery",
        f"{manifest['count']} أيقونة من Lucide {manifest['version']}. اضغط أي أيقونة لنسخ كود SVG. بدّل اللغة لترى الأيقونات التي تنعكس في الاتجاه من اليمين لليسار.",
        f"{manifest['count']} icons from Lucide {manifest['version']}. Click any icon to copy its SVG. Switch the language to see which icons flip in right-to-left.",
        body,
        ICON_CSS,
        ICON_JS,
    )


PAGES = [
    ("icons.html", "star", "معرض الأيقونات", "Icon gallery", "بحث، نسخ SVG، ومعاينة الانعكاس.", "Search, copy SVG and preview RTL flips.", icons_page),
]


def all_pages() -> list:
    """Icon gallery plus the pattern pages, which live in library_patterns.py."""
    from library_patterns import PATTERN_PAGES

    return PATTERN_PAGES + PAGES


def index_page() -> str:
    tiles = "".join(
        f'<a class="tile" href="{href}">{ic(icon, 22)}{t(ar, en, "strong")}{t(dar, den, "span", "muted")}</a>'
        for href, icon, ar, en, dar, den, _ in all_pages()
    )
    return page(
        "مكتبة الأنماط",
        "Pattern library",
        "حالات الشاشات الست، 9 شاشات شائعة، 12 شكلاً لصفحات الهبوط، إطارات الأجهزة، لقطات المتجر، المخططات، سطح المكتب، النوافذ الأصلية، التلفاز، ومعرض الأيقونات.",
        "The 6 screen states, 9 common screens, 12 landing-page shapes, CSS device frames, store screenshots, accessible charts, desktop density, native overlays, TV D-pad focus and the icon gallery.",
        f'    <div class="tiles">{tiles}</div>\n',
        back=False,
        active_sub="index.html",
    )


def generate_all() -> int:
    global _CURRENT_SUB_HREF
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _CURRENT_SUB_HREF = "index.html"
    (OUT_DIR / "index.html").write_text(index_page(), encoding="utf-8", newline="\n")
    pages = all_pages()
    for href, *_rest, fn in pages:
        _CURRENT_SUB_HREF = href
        (OUT_DIR / href).write_text(fn(), encoding="utf-8", newline="\n")
    _CURRENT_SUB_HREF = "index.html"
    return len(pages) + 1


if __name__ == "__main__":
    n = generate_all()
    print(f"Wrote {n} library pages to {OUT_DIR}")
