#!/usr/bin/env python3
"""Build the design-intelligence pages in `showcase/intelligence/` from the site database.

    python3 scripts/intelligence_pages.py        # also run by build_showcase.py

Every page is static HTML generated from `data/` (no network, no third-party images or fonts).
Filters run in the browser on server-rendered rows, so the content is readable without scripts.
Figures keep their confidence label; sample UI in the galleries is original design-craft work,
drawn with palettes from `sector_brief.py`, never copied from a reference site.
"""
from __future__ import annotations

import html
import json
import re
import statistics
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import sector_brief  # noqa: E402
from dbkit import db  # noqa: E402
from icons import load_manifest  # noqa: E402
from library_pages import ic, page, t  # noqa: E402

OUT_DIR = SCRIPT_DIR.parent / "showcase" / "intelligence"
E = html.escape

BRAND = ("ذكاء التصميم", "Design intelligence")
FOOT = ("جزء من design-craft. الأرقام من قاعدة بيانات المواقع (data/) مع درجة الثقة لكل قيمة. "
        "النماذج في المعارض تصميم أصلي، وليست مأخوذة من أي موقع. الأيقونات من Lucide (ISC).",
        "Part of design-craft. Figures come from the site database (data/) with a confidence label each. "
        "Gallery samples are original design work, not taken from any site. Icons from Lucide (ISC).")

CONF = {
    "Verified": ("موثّق", "Verified"), "Measured": ("مقيس", "Measured"),
    "Inferred": ("مستنتج", "Inferred"), "Unavailable": ("غير متاح", "Unavailable"),
}
DEPTH = {"measured": ("مقيس", "Measured"), "page-structure": ("بنية الصفحة", "Page structure"),
         "registry": ("سجل فقط", "Registry only")}
GROUPS = {"design": ("التصميم", "Design"), "ux": ("تجربة الاستخدام", "UX"), "technical": ("التقنية", "Technical"),
          "accessibility": ("إمكانية الوصول", "Accessibility")}
GEOM_LABELS = {"sharp": ("حادة", "sharp"), "soft": ("ناعمة", "soft"), "rounded": ("مستديرة", "rounded"), "very-rounded": ("مستديرة جداً", "very-rounded")}
DENS_LABELS = {"compact": ("مضغوطة", "compact"), "regular": ("متوسطة", "regular"), "airy": ("واسعة", "airy")}

INTEL_SUB_TABS = [
    ("index.html", "نظرة عامة", "Overview"),
    ("directory.html", "دليل المواقع", "Site directory"),
    ("industries.html", "القطاعات", "Industries"),
    ("systems.html", "أنظمة التصميم", "Design systems"),
    ("colors.html", "الألوان", "Colours"),
    ("type.html", "الخطوط", "Typography"),
    ("geometry.html", "الهندسة والشبكة", "Geometry & grid"),
    ("components.html", "المكونات", "Components"),
    ("motion.html", "الحركة", "Motion"),
    ("galleries.html", "معارض القطاعات", "Sector galleries"),
    ("compare.html", "المقارنة", "Compare"),
    ("reports.html", "التقارير", "Reports"),
]

def _src_kind(m: dict | None) -> str:
    if not m:
        return "none"
    return "npm" if any(s.get("kind", "npm") == "npm" for s in m.get("sources", [])) else "live-css"


def _intel_stats() -> list[tuple[str, str, str, str | None]]:
    recs = db.full_records()
    total = len(recs)
    sectors = len({r["site"]["sector"] for r in recs})
    npm_n = sum(1 for r in recs if _src_kind(r["measurement"]) == "npm")
    live_n = sum(1 for r in recs if _src_kind(r["measurement"]) == "live-css")
    meas = npm_n + live_n
    return [
        ("المواقع المرجعية", "Reference Sites", f"{total} · {sectors} Sectors", f"{total} موقعاً · {sectors} قطاعاً"),
        ("مواقع مقيسة (حزم + CSS حي)", "Measured Sites", f"{meas} ({npm_n} npm + {live_n} live)", f"{meas} ({npm_n} حزمة + {live_n} حي)"),
        ("درجات الثقة", "Confidence Labels", "Zero Guessed", "بلا تخمين"),
    ]

CSS = """
.filters { display: flex; flex-wrap: wrap; gap: 10px; align-items: end; margin-block: 0 16px; }
.filters label { display: grid; gap: 5px; min-inline-size: 165px; flex: 1 1 165px; max-inline-size: 280px; }
.filters .field { min-inline-size: 150px; }
.filters input[type="color"].field { padding: 4px; cursor: pointer; block-size: 44px; }
.count { color: var(--muted); font-family: var(--font-mono); font-size: 12.5px; margin-block-end: 12px; }
table { border-collapse: collapse; inline-size: 100%; font-size: 13.5px; }
th, td { text-align: start; padding: 11px 12px; border-block-end: 1px solid var(--line); vertical-align: top; }
tbody tr:last-child th, tbody tr:last-child td { border-block-end: 0; }
thead th { background: var(--surface-2); font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--muted); white-space: nowrap; }
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius-outer); background: var(--surface); }
.sw { display: inline-block; inline-size: 22px; block-size: 22px; border-radius: 6px; border: 1px solid var(--line);
  vertical-align: middle; }
.sw-lg { inline-size: 36px; block-size: 36px; }
.strip { display: flex; flex-wrap: wrap; gap: 4px; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 0; margin: 0; list-style: none; }
.chips li { padding: 2px 10px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--line); font-size: 12.5px; }
.section { display: grid; gap: 14px; margin-block: 26px; }
.section:first-child { margin-block-start: 0; }
.kv { display: grid; grid-template-columns: max-content 1fr; gap: 6px 16px; font-size: 13.5px; margin: 0; }
.kv dt { color: var(--muted); font-weight: 500; }
.kv dd { margin: 0; }
.bar { block-size: 10px; border-radius: 5px; background: var(--accent); min-inline-size: 2px; }
.bars { display: grid; gap: 8px; padding: 16px; border: 1px solid var(--line); border-radius: var(--radius-outer); background: var(--surface); }
.bars div { display: grid; grid-template-columns: 7.5rem 1fr 3rem; gap: 10px; align-items: center; font-size: 13px; }
.report { display: grid; gap: 10px; scroll-margin-block-start: 140px; }
.reports-grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); }
@media (max-width: 520px) { .reports-grid { grid-template-columns: 1fr; } }
.report table { font-size: 12.5px; }
.report th, .report td { padding: 8px 9px; }
.report thead th { font-size: 11px; white-space: normal; }
.report h2 { font-size: 17px; }
.report details summary { cursor: pointer; font-weight: 500; color: var(--accent-text); min-height: 44px; display: inline-flex; align-items: center; }
.legend { display: grid; gap: 8px; padding: 16px; margin: 0; list-style: none; border: 1px solid var(--line); border-radius: var(--radius-outer); background: var(--surface); }
.conf { font-family: var(--font-mono); font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 999px; background: var(--surface-2);
  color: var(--muted); white-space: nowrap; }
.conf-Measured, .conf-Verified { background: var(--accent-soft); color: var(--accent-text); }
.sample { border: 1px solid var(--line); border-radius: var(--radius-outer); padding: 18px; background: var(--s-bg);
  color: var(--s-ink); display: grid; gap: 12px;
  /* a light sample keeps its own tokens in the dark theme too, so page parts inside it stay readable */
  --ink: var(--s-ink); --muted: var(--s-muted); --line: var(--s-line); --surface: var(--s-surface);
  --surface-2: var(--s-soft); --accent-text: var(--s-accent-text); --accent-soft: var(--s-soft); }
.sample .s-surface { background: var(--s-surface); border: 1px solid var(--s-line); border-radius: var(--s-r); padding: 14px; }
.sample .s-muted { color: var(--s-muted); }
.sample .s-btn { display: inline-flex; align-items: center; gap: 8px; min-block-size: 44px; padding-inline: 16px;
  border: 0; border-radius: var(--s-r); background: var(--s-accent); color: var(--s-accent-ink); font: inherit; font-weight: 600; cursor: pointer; }
.sample .s-chip { display: inline-flex; align-items: center; gap: 6px; padding: 2px 10px; border-radius: 999px;
  background: var(--s-soft); color: var(--s-ink); font-size: 13px; font-weight: 600; }
.sample .s-ok { color: var(--s-success); } .sample .s-bad { color: var(--s-danger); } .sample .s-warn { color: var(--s-warn); }
.sample .kpis { display: grid; gap: 10px; grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); }
.sample .kpi strong { display: block; font-size: 24px; font-variant-numeric: tabular-nums; }
.sample svg text { fill: var(--s-muted); font-size: 11px; }
.sample table { font-size: 13px; }
.sample th, .sample td { border-color: var(--s-line); }
.note { font-size: 13px; color: var(--muted); }
.curve { inline-size: 64px; block-size: 64px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface-2); }
.curve path { fill: none; stroke: var(--accent-text); stroke-width: 2; }
@media (hover: hover) and (pointer: fine) {
  tbody tr[data-item]:hover { background: color-mix(in srgb, var(--surface-2) 60%, transparent); }
}
"""

FILTER_JS = """
(function () {
  document.querySelectorAll('[data-filter-scope]').forEach(function (scope) {
    var controls = scope.querySelectorAll('[data-filter]');
    var items = scope.querySelectorAll('[data-item]');
    var count = scope.querySelector('[data-count]');
    function apply() {
      var n = 0;
      items.forEach(function (it) {
        var ok = true;
        controls.forEach(function (c) {
          var key = c.getAttribute('data-filter');
          var v = (c.type === 'checkbox' ? (c.checked ? c.value : '') : c.value).trim().toLowerCase();
          if (!v) return;
          var have = (it.getAttribute('data-' + key) || '').toLowerCase();
          if (key === 'q' ? have.indexOf(v) === -1 : (' ' + have + ' ').indexOf(' ' + v + ' ') === -1) ok = false;
        });
        it.hidden = !ok;
        if (ok) n++;
      });
      if (count) count.textContent = n;
    }
    controls.forEach(function (c) { c.addEventListener('input', apply); c.addEventListener('change', apply); });
    apply();
  });
})();
"""


# --- helpers ----------------------------------------------------------------------------------
def conf(label: str) -> str:
    ar, en = CONF[label]
    return t(ar, en, "span", f"conf conf-{label}")


def sw(hex_value: str, big: bool = False, label: str = "") -> str:
    title = E(f"{label} {hex_value}".strip())
    return f'<span class="sw{" sw-lg" if big else ""}" style="background:{E(hex_value)}" title="{title}"></span>'


def sector_names() -> dict:
    return sector_brief.sector_names()


def select(key: str, label: tuple, options: list[tuple]) -> str:
    opts = t("الكل", "All", "option", extra='value=""') + "".join(
        t(ar, en, "option", extra=f'value="{E(v)}"') for v, ar, en in options)
    return (f'<label>{t(*label, "span", "label")}<select class="field" data-filter="{key}" '
            f'data-ar-label="{E(label[0])}" data-en-label="{E(label[1])}" aria-label="{E(label[0])}">{opts}</select></label>')


def search_box(label: tuple = ("بحث", "Search")) -> str:
    return (f'<label>{t(*label, "span", "label")}<input class="field" type="search" data-filter="q" '
            f'data-ar-label="{E(label[0])}" data-en-label="{E(label[1])}" aria-label="{E(label[0])}" '
            f'data-ar-ph="اسم أو قطاع أو نطاق" data-en-ph="Name, sector or domain" placeholder="اسم أو قطاع أو نطاق"></label>')


def count_line(total: int) -> str:
    return (f'<p class="count" aria-live="polite"><span data-count class="num">{total}</span> '
            f'{t("ظاهر من", "shown of")} <span class="num">{total}</span></p>')


def sector_options(records: list[dict]) -> list[tuple]:
    names = sector_names()
    used = sorted({r["site"]["sector"] for r in records}, key=lambda s: names[s]["en"])
    return [(s, names[s]["ar"], names[s]["en"]) for s in used]


def site_link(s: dict) -> str:
    return f'<a href="{E(s["url"])}" rel="noopener">{E(s["name"])}</a>'


def report_link(s: dict) -> str:
    return f'<a href="reports.html#{E(s["id"])}">{t("التقرير", "Report")}</a>'


def build(name: str, title: tuple, lead: tuple, body: str, back: bool = True, js: str = "") -> str:
    sites = db.load_sites()
    total, sectors = len(sites), len({s["sector"] for s in sites})
    return page(
        title[0],
        title[1],
        lead[0],
        lead[1],
        body,
        CSS,
        FILTER_JS + js,
        back=back,
        brand=BRAND,
        back_label=("ذكاء التصميم", "Design intelligence"),
        foot=FOOT,
        suffix="design-craft intelligence",
        active_slug="intelligence",
        sub_tabs=INTEL_SUB_TABS,
        active_sub=f"{name}.html",
        stats_chips=_intel_stats(),
        eyebrow=(
            f"ذكاء التصميم · {total} موقعاً مرجعياً في {sectors} قطاعاً",
            f"DESIGN INTELLIGENCE · {total} MEASURED SITES IN {sectors} SECTORS",
        ),
    )


# --- pages ------------------------------------------------------------------------------------
SECTIONS = [
    ("directory.html", "globe", "دليل المواقع العالمي", "Global website directory", "{sites} موقعاً في {sectors} قطاعاً مع فلاتر.", "{sites} sites in {sectors} sectors, with filters."),
    ("industries.html", "factory", "مكتبة تصميم القطاعات", "Industry design library", "إرشادات كل قطاع وما تقيسه مراجعه.", "Guidance per sector and what its references measure."),
    ("systems.html", "layers", "مستكشف الأنظمة والقياسات", "Measured systems explorer", "{measured} موقعاً مقيساً (حزم npm و CSS حي).", "{measured} measured sites (npm packages + live CSS)."),
    ("colors.html", "droplets", "مستكشف الألوان", "Colour palette explorer", "ألوان مقيسة، عائلات، وبحث بأقرب لون.", "Measured colours, families and nearest-colour search."),
    ("type.html", "type", "مستكشف الخطوط", "Typography explorer", "العائلات والمقاسات ونسبة السلم والعربية.", "Families, sizes, scale ratio and Arabic support."),
    ("geometry.html", "ruler", "مستكشف الهندسة والشبكة", "Geometry and grid explorer", "الزوايا والمسافات ونقاط التوقف.", "Radius, spacing and breakpoints."),
    ("components.html", "layout-grid", "مكتبة المكونات", "Component library", "المكونات المطلوبة لكل قطاع والأنماط المرصودة.", "Components each sector needs and patterns seen."),
    ("../library/icons.html", "star", "مكتبة الأيقونات", "Icon library", "277 أيقونة في 18 مجالاً، بحث عربي وإنجليزي.", "277 icons in 18 subject areas, Arabic and English search."),
    ("motion.html", "activity", "مكتبة الحركة", "Motion library", "المدد ومنحنيات التسارع المقيسة.", "Measured durations and easing curves."),
    ("galleries.html#dashboards", "chart-column", "معرض لوحات التحكم", "Dashboard gallery", "نماذج أصلية للوحات البيانات.", "Original dashboard samples."),
    ("galleries.html#science", "chart-scatter", "معرض التصوير العلمي", "Scientific visualization gallery", "مخططات بألوان آمنة لعمى الألوان.", "Charts with colour-blind-safe palettes."),
    ("galleries.html#medical", "stethoscope", "معرض واجهات طبية", "Medical UI gallery", "حجز مواعيد وتنبيهات واضحة.", "Appointments and clear alerts."),
    ("galleries.html#industrial", "hard-hat", "معرض واجهات صناعية", "Industrial UI gallery", "حالة المعدات بأيقونة ونص.", "Equipment status with icon and text."),
    ("galleries.html#sports", "trophy", "معرض واجهات رياضية", "Sports UI gallery", "نتائج مباشرة وجداول مباريات.", "Live scores and fixtures."),
    ("galleries.html#rtl", "languages", "معرض الواجهات العربية", "Arabic RTL gallery", "مواقع عربية ونماذج من اليمين لليسار.", "Arabic sites and right-to-left samples."),
    ("compare.html", "arrow-left-right", "أداة المقارنة", "Design comparison tool", "قارن موقعين جنباً إلى جنب.", "Compare two sites side by side."),
    ("reports.html", "file-text", "تقارير تحليل المواقع", "Website analysis reports", "تقرير لكل موقع: الدرجات والمصادر وما لم يُقَس.", "One report per site: scores, sources and what was not measured."),
]


def index_page(records: list[dict]) -> str:
    depth = Counter(r["site"]["analysis"]["depth"] for r in records)
    npm_n = sum(1 for r in records if _src_kind(r["measurement"]) == "npm")
    live_n = sum(1 for r in records if _src_kind(r["measurement"]) == "live-css")
    icons = load_manifest()["count"]
    counts = {"sites": len(records), "sectors": len({r["site"]["sector"] for r in records}), "measured": depth["measured"]}
    stats = [(str(counts["sites"]), "موقع", "sites"), (str(counts["sectors"]), "قطاعاً", "sectors"),
             (str(npm_n), "مقيس من حزمة npm", "measured from npm"),
             (str(live_n), "مقيس من CSS حي بالمتصفح", "measured from live CSS"),
             (str(depth["page-structure"]), "بنية صفحة فقط", "page structure only"),
             (str(depth["registry"]), "محجوب / غير متاح", "blocked / unavailable"), (str(icons), "أيقونة", "icons")]
    stat_html = "".join(f'<div class="tile"><strong class="num" style="font-size:24px">{val}</strong>{t(ar, en, "span", "muted")}</div>'
                        for val, ar, en in stats)
    tiles = "".join(
        f'<a class="tile" href="{href}">{ic(icon, 22)}{t(ar, en, "strong")}{t(lar.format(**counts), len_.format(**counts), "span", "muted")}</a>'
        for href, icon, ar, en, lar, len_ in SECTIONS)
    legend = "".join(f"<li>{conf(k)} {t(ar, en)}</li>" for k, (ar, en) in {
        "Verified": ("قرأناه من مصدر عام وذكرنا رابطه.", "Read from a public source, with its link."),
        "Measured": ("حُسب فعلاً من حزمة npm مقفلة أو من ملفات CSS الحية للموقع.", "Computed from a locked npm package or live browser stylesheets."),
        "Inferred": ("حكم تصميمي مبني على المقيس، وليس قياساً.", "A design judgement built on measured values, not a measurement."),
        "Unavailable": ("لم نصل إليه، فلم نخمّنه.", "Not reached, so not guessed."),
    }.items())
    body = f"""
    <div class="tiles">{stat_html}</div>
    <div class="section">
      {t("الأقسام", "Sections", "h2")}
      <div class="tiles">{tiles}</div>
    </div>
    <div class="section">
      {t("درجات الثقة", "Confidence labels", "h2")}
      <ul class="legend">{legend}</ul>
      {t("الجودة البصرية وتجربة التنقل والأداء تحتاج مراجعة حية للصفحة، لذلك تبقى غير متاحة في الدرجات بدلاً من تخمينها.",
         "Visual quality, UX and navigation, and performance need a live review of the page, so they stay Unavailable in the scores instead of being guessed.", "p", "note")}
    </div>"""
    return build("index", (f"ذكاء التصميم من {counts['sites']} موقعاً", f"Design intelligence from {counts['sites']} websites"),
                 ("قاعدة بيانات مواقع حقيقية من 14 قطاعاً: ما قِسناه من أنظمة تصميمها، وما قرأناه من صفحاتها، وما لم نصل إليه.",
                  "A database of real websites from 14 sectors: what we measured from their design systems, what we read from their pages, and what we could not reach."),
                 body, back=False)


def directory_page(records: list[dict]) -> str:
    names = sector_names()
    rows = []
    for r in records:
        s = r["site"]
        ds = (s.get("design_system") or {}).get("name") or "—"
        rtl = "rtl" if "ar" in s["languages"] else "ltr"
        rows.append(
            f'<tr data-item data-sector="{E(s["sector"])}" data-depth="{E(s["analysis"]["depth"])}" data-dir="{rtl}" '
            f'data-q="{E(" ".join([s["name"], s["domain"], s["sector"], s["subsector"], names[s["sector"]]["ar"], ds]))}">'
            f"<td>{site_link(s)}<div class=\"note\"><bdi>{E(s['domain'])}</bdi></div></td>"
            f"<td>{t(names[s['sector']]['ar'], names[s['sector']]['en'])}<div class=\"note\">{E(s['subsector'])}</div></td>"
            f"<td>{E(s['country'])}</td><td>{E(', '.join(s['languages']))}</td>"
            f"<td>{t(*DEPTH[s['analysis']['depth']])}</td><td>{E(ds)}</td><td>{report_link(s)}</td></tr>")
    body = f"""
    <div data-filter-scope>
      <div class="filters">
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options(records))}
        {select("depth", ("عمق التحليل", "Analysis depth"), [(k, *v) for k, v in DEPTH.items()])}
        {select("dir", ("اتجاه اللغة", "Script direction"), [("rtl", "يشمل العربية", "Has Arabic"), ("ltr", "بدون العربية", "No Arabic")])}
      </div>
      {count_line(len(records))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("الموقع", "Site")}</th><th scope="col">{t("القطاع", "Sector")}</th>
        <th scope="col">{t("البلد", "Country")}</th><th scope="col">{t("اللغات", "Languages")}</th>
        <th scope="col">{t("العمق", "Depth")}</th><th scope="col">{t("نظام التصميم", "Design system")}</th>
        <th scope="col">{t("تقرير", "Report")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
    </div>"""
    return build("directory", ("دليل المواقع العالمي", "Global website directory"),
                 ("كل موقع اختير لسبب مذكور في سجله. الروابط تفتح الموقع نفسه.",
                  "Each site was picked for a reason stated in its record. Links open the site itself."), body)


def industries_page(records: list[dict]) -> str:
    names = sector_names()
    rules = db.sector_rules()
    blocks = []
    for sector, rule in rules.items():
        recs = sector_brief.sector_records(sector, records)
        traits = sector_brief.shared_traits(sector_brief.references(sector, 100), rule)
        refs = ", ".join(f'<a href="reports.html#{E(r["site"]["id"])}">{E(r["site"]["name"])}</a>' for r in recs)
        comps = "".join(f"<li>{E(c)}</li>" for c in rule["components"])
        avoid = "".join(f"<li>{E(c)}</li>" for c in rule["avoid"])
        goals = "".join(t(a, b, "li") for a, b in zip(rule["goals_ar"], rule["goals_en"]))
        measured = (f'{t("المقيس من", "Measured from")} <span class="num">{traits["measured_references"]}</span> '
                    f'{t("نظام", "systems")} {conf("Measured")}: '
                    f'{E(traits["geometry"])}, {E(traits["density"])}, {t("الزاوية الوسيطة", "median radius")} '
                    f'{traits["median_radius_px"]}px, {t("خط المتن", "body")} {traits["body_px"]}px, '
                    f'{t("نسبة السلم", "scale ratio")} {traits["type_scale_ratio"]}') if traits["measured_references"] else (
            f'{t("لا يوجد نظام مقيس في هذا القطاع؛ القيم أدناه إرشاد مستنتج.", "No measured system in this sector; the values below are Inferred guidance.")} {conf("Unavailable")}')
        blocks.append(f"""
      <article class="card section" id="{sector}" data-item data-sector="{sector}" data-q="{E(names[sector]['en'] + ' ' + names[sector]['ar'])}">
        <h2>{t(names[sector]['ar'], names[sector]['en'])} <span class="num muted">({len(recs)})</span></h2>
        <ul>{goals}</ul>
        <p>{measured}</p>
        <dl class="kv">
          <dt>{t("الألوان", "Colour")}</dt><dd>{E(rule["color"])} {conf("Inferred")}</dd>
          <dt>{t("الخط", "Type")}</dt><dd>{E(rule["type"])}</dd>
          <dt>{t("الكثافة والهندسة", "Density and geometry")}</dt><dd>{E(rule["density"])}, {E(rule["geometry"])}</dd>
          <dt>{t("الحركة", "Motion")}</dt><dd>{E(rule["motion"])}</dd>
          <dt>{t("مجالات الأيقونات", "Icon areas")}</dt><dd><a href="../library/icons.html">{E(", ".join(rule["icon_domains"]))}</a></dd>
        </dl>
        {t("المكونات", "Components", "h3")}<ul class="chips">{comps}</ul>
        {t("تجنّب", "Avoid", "h3")}<ul>{avoid}</ul>
        <p class="note">{t("المراجع", "References")}: {refs}</p>
        <p class="note">{t("للبدء:", "To start:")} <code>python3 scripts/sector_brief.py "…" --sector {sector}</code></p>
      </article>""")
    body = f"""
    <div data-filter-scope>
      <div class="filters">{search_box()}{select("sector", ("القطاع", "Sector"), sector_options(records))}</div>
      {count_line(len(rules))}
      {"".join(blocks)}
    </div>"""
    return build("industries", ("مكتبة تصميم القطاعات", "Industry design library"),
                 ("الإرشاد مستنتج من الأنماط والممارسة، والأرقام مقيسة من أنظمة المراجع.",
                  "Guidance is Inferred from patterns and practice; figures are Measured from the references' systems."), body)


def systems_page(records: list[dict]) -> str:
    names = sector_names()
    rows = []
    for r in records:
        m, s, d = r["measurement"], r["site"], r["descriptors"]
        if not m:
            continue
        skind = _src_kind(m)
        roles = "".join(sw(v["hex"], label=k) for k, v in m["color"]["roles"].items())
        pkgs = "<br>".join(
            (f"<bdi>{E(x['package'])}@{E(x['version'])}</bdi> <span class=\"note\">{E(x.get('license') or '')}</span>")
            if x.get("kind", "npm") == "npm"
            else (f'{t("CSS حي بالمتصفح", "Live browser CSS", "span", "conf conf-Measured")} <span class="note"><bdi>{E(s["domain"])}</bdi> · {len(x["files"])} CSS</span>')
            for x in m["sources"]
        )
        c = m["counts"]
        rows.append(
            f'<tr data-item data-sector="{s["sector"]}" data-source="{skind}" data-geometry="{E(d["geometry"])}" '
            f'data-dark="{"yes" if d["has_dark_theme"] else "no"}" data-q="{E(s["name"] + " " + s["domain"] + " " + (s["design_system"] or {}).get("name", ""))}">'
            f'<td>{site_link(s)}<div class="note">{E((s["design_system"] or {}).get("name", "Live stylesheet tokens"))}</div></td>'
            f"<td>{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</td><td>{pkgs}</td>"
            f'<td class="num">{c.get("colors", m["color"]["unique"])} / {c.get("tokens", 0)}</td><td><span class="strip">{roles}</span></td>'
            f"<td>{E(d['ui_family'] or '—')}</td><td>{E(d['geometry'])} · {E(d['density'])}</td>"
            f'<td>{t("نعم", "Yes") if d["has_dark_theme"] else t("لا", "No")}</td><td>{report_link(s)}</td></tr>')
    body = f"""
    <div data-filter-scope>
      <div class="filters">
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options([r for r in records if r["measurement"]]))}
        {select("source", ("مصدر القياس", "Measurement source"), [("npm", "حزمة npm مقفلة", "Locked npm package"), ("live-css", "CSS حي بالمتصفح", "Live browser CSS")])}
        {select("geometry", ("الهندسة", "Geometry"), [(g, *GEOM_LABELS.get(g, (g, g))) for g in sector_brief.GEOMETRY_ORDER])}
        {select("dark", ("ثيم داكن", "Dark theme"), [("yes", "موجود", "Present"), ("no", "غير موجود", "Absent")])}
      </div>
      {count_line(len(rows))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("الموقع", "Site")}</th><th scope="col">{t("القطاع", "Sector")}</th>
        <th scope="col">{t("المصدر المقيس", "Measured source")}</th><th scope="col">{t("ألوان / رموز", "Colours / tokens")}</th>
        <th scope="col">{t("أدوار الألوان", "Colour roles")}</th><th scope="col">{t("خط الواجهة", "UI family")}</th>
        <th scope="col">{t("الشكل", "Shape")}</th><th scope="col">{t("داكن", "Dark")}</th><th scope="col">{t("تقرير", "Report")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
      {t("الأرقام مقيسة من حزم npm المقفلة أو من ملفات CSS الحية للمواقع عبر المتصفح؛ أدوار الألوان وخط الواجهة والشكل مستنتجة منها.",
         "Numbers are Measured from locked npm packages or live browser stylesheets; colour roles, UI family and shape are Inferred from them.", "p", "note")}
    </div>"""
    return build("systems", ("مستكشف الأنظمة والقياسات", "Measured systems explorer"),
                 ("جميع المواقع المقيسة: أنظمة التصميم المنشورة على npm والمواقع المقيسة من ملفات CSS الحية عبر المتصفح.",
                  "Every measured site: published npm design systems and live browser-inspected stylesheets, filterable by source."), body)


OKLAB_JS = """
(function () {
  var input = document.getElementById('near-colour');
  if (!input) return;
  function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  function lab(hex) {
    var n = parseInt(hex.slice(1), 16), r = lin(n >> 16 & 255), g = lin(n >> 8 & 255), b = lin(n & 255);
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s];
  }
  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  var list = document.getElementById('colour-list');
  function sort() {
    var target = lab(input.value);
    var items = Array.prototype.slice.call(list.querySelectorAll('[data-item]'));
    items.forEach(function (it) {
      var best = Infinity, bestHex = '';
      it.getAttribute('data-hexes').split(' ').forEach(function (h) { var d = dist(lab(h), target); if (d < best) { best = d; bestHex = h; } });
      it.setAttribute('data-dist', best);
      var out = it.querySelector('[data-nearest]');
      if (out) out.textContent = bestHex + ' · ΔE ' + (best * 100).toFixed(1);
    });
    items.sort(function (a, b) { return a.getAttribute('data-dist') - b.getAttribute('data-dist'); });
    items.forEach(function (it) { list.appendChild(it); });
  }
  input.addEventListener('input', sort);
  sort();
})();
"""


def colors_page(records: list[dict]) -> str:
    names = sector_names()
    fams = Counter()
    items = []
    for r in records:
        m, s = r["measurement"], r["site"]
        if not m:
            continue
        pal = m["color"]["palette"]
        families = sorted({p["family"] for p in pal})
        fams.update(families)
        strip = "".join(sw(p["hex"], label=p["family"]) for p in pal[:32])
        hexes = " ".join(p["hex"] for p in pal)
        con = m["color"]["contrast"].get("text_on_background")
        items.append(f"""
        <div class="card" data-item data-sector="{s['sector']}" data-family="{' '.join(families)}"
             data-temp="{E(r['descriptors']['temperature'])}" data-hexes="{E(hexes)}" data-q="{E(s['name'])}">
          <h2 style="font-size:16px">{site_link(s)} <span class="note">{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</span></h2>
          <div class="strip">{strip}</div>
          <p class="note"><span class="num">{m['color']['unique']}</span> {t("لوناً مقيساً", "measured colours")} ·
            {t("الانسجام", "harmony")} {E(m['color']['harmony'])} {conf("Inferred")} ·
            {t("تباين النص", "text contrast")} <span class="num">{con['ratio'] if con else '—'}</span>{(' ' + E(con['wcag'])) if con else ''} ·
            {t("الأقرب", "nearest")}: <bdi data-nearest>—</bdi></p>
        </div>""")
    fam_opts = [(f, f, f) for f, _ in fams.most_common()]
    body = f"""
    <div data-filter-scope>
      <div class="filters">
        <label>{t("أقرب لون إلى", "Nearest to colour", "span", "label")}
          <input id="near-colour" class="field" type="color" value="#1f7a6d" data-ar-label="اختر لوناً" data-en-label="Pick a colour" aria-label="اختر لوناً"></label>
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options([r for r in records if r["measurement"]]))}
        {select("family", ("عائلة اللون", "Colour family"), fam_opts)}
        {select("temp", ("الحرارة", "Temperature"), [("warm", "دافئ", "Warm"), ("cool", "بارد", "Cool"), ("neutral", "محايد", "Neutral")])}
      </div>
      {count_line(len(items))}
      <div class="grid" id="colour-list">{"".join(items)}</div>
      {t("الألوان مقيسة من الحزم. الأدوار والانسجام والحرارة أوصاف مستنتجة. لا تنسخ لوحة موقع؛ ابنِ لوحتك بـ palette.py.",
         "Colours are Measured from the packages. Roles, harmony and temperature are Inferred labels. Don't copy a site's palette; build your own with palette.py.", "p", "note")}
    </div>"""
    return build("colors", ("مستكشف الألوان", "Colour palette explorer"),
                 ("رتّب المواقع حسب أقرب لون لما تختاره (فرق OKLab)، أو صفِّ حسب العائلة والحرارة.",
                  "Sort the sites by the colour nearest to yours (OKLab difference), or filter by family and temperature."),
                 body, js=OKLAB_JS)


def type_page(records: list[dict]) -> str:
    names = sector_names()
    fam_count = Counter()
    rows = []
    for r in records:
        m, s = r["measurement"], r["site"]
        if not m:
            continue
        ty = m["typography"]
        fams = [f["primary"] for f in ty["families"] if f.get("primary")]
        fam_count.update(set(fams))
        sizes = ty["sizes_px"]
        top = max(sizes) if sizes else 1
        bars = "".join(f'<span class="bar" style="inline-size:{max(4, 100 * v / top):.0f}%;display:block;margin-block:2px" title="{v}px"></span>'
                       for v in sizes[:10])
        arabic = "yes" if ty["arabic_family"] else "no"
        rows.append(
            f'<tr data-item data-sector="{s["sector"]}" data-arabic="{arabic}" data-q="{E(s["name"] + " " + " ".join(fams))}">'
            f"<td>{site_link(s)}<div class=\"note\">{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</div></td>"
            f"<td>{E(ty.get('ui_family') or '—')}<div class=\"note\">{E(', '.join(fams[:4]))}</div></td>"
            f"<td>{E(ty['arabic_family'] or '—')}</td>"
            f'<td class="num">{ty["body_px_nearest_16"] or "—"}</td><td class="num">{ty["scale_ratio"] or "—"}</td>'
            f'<td class="num">{ty["size_count"]}</td><td style="min-inline-size:8rem">{bars}</td>'
            f'<td class="num">{E(", ".join(str(w) for w in ty["weights"][:6]))}</td></tr>')
    common = "".join(f'<div><span>{E(f)}</span><span class="bar" style="inline-size:{100 * n / max(fam_count.values()):.0f}%"></span><span class="num">{n}</span></div>'
                     for f, n in fam_count.most_common(10))
    body = f"""
    <div class="section">
      {t("أكثر العائلات استخداماً بين الأنظمة المقيسة", "Most used families across the measured systems", "h2")}
      <div class="bars">{common}</div>
    </div>
    <div data-filter-scope>
      <div class="filters">
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options([r for r in records if r["measurement"]]))}
        {select("arabic", ("خط عربي", "Arabic font"), [("yes", "موجود", "Present"), ("no", "غير موجود", "Absent")])}
      </div>
      {count_line(len(rows))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("الموقع", "Site")}</th><th scope="col">{t("خط الواجهة", "UI family")}</th>
        <th scope="col">{t("الخط العربي", "Arabic family")}</th><th scope="col">{t("المتن px", "Body px")}</th>
        <th scope="col">{t("نسبة السلم", "Scale ratio")}</th><th scope="col">{t("عدد المقاسات", "Sizes")}</th>
        <th scope="col">{t("سلم المقاسات", "Size ladder")}</th><th scope="col">{t("الأوزان", "Weights")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
      {t("لا نحمّل خطوط المواقع هنا؛ الأسماء والمقاسات مقيسة من الحزم. خط الواجهة مستنتج.",
         "Site fonts are not loaded here; names and sizes are Measured from the packages. The UI family is Inferred.", "p", "note")}
    </div>"""
    return build("type", ("مستكشف الخطوط", "Typography explorer"),
                 ("العائلات والمقاسات والأوزان كما تعلنها أنظمة التصميم، مع دعم العربية.",
                  "Families, sizes and weights as the design systems declare them, with Arabic support."), body)


def geometry_page(records: list[dict]) -> str:
    names = sector_names()
    bps = Counter()
    rows = []
    for r in records:
        m, s, d = r["measurement"], r["site"], r["descriptors"]
        if not m:
            continue
        for b in m["breakpoints_px"]:
            bps[int(round(b / 100.0) * 100)] += 1
        radius = "".join(f"<li>{v:g}</li>" for v in m["radius"]["values_px"][:8])
        rows.append(
            f'<tr data-item data-sector="{s["sector"]}" data-geometry="{E(d["geometry"])}" data-density="{E(d["density"])}" data-q="{E(s["name"])}">'
            f"<td>{site_link(s)}<div class=\"note\">{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</div></td>"
            f"<td>{E(d['geometry'])}{' · pill' if d['pill'] else ''}<ul class=\"chips\">{radius}</ul></td>"
            f'<td class="num">{m["spacing"]["base_px"] or "—"}</td><td class="num">{m["spacing"]["on_4px_grid_pct"] if m["spacing"]["on_4px_grid_pct"] is not None else "—"}%</td>'
            f"<td>{E(d['density'])}</td><td class=\"num\">{E(', '.join(f'{b:g}' for b in m['breakpoints_px'][:8]) or '—')}</td></tr>")
    top = max(bps.values()) if bps else 1
    hist = "".join(f'<div><span class="num">~{b}px</span><span class="bar" style="inline-size:{100 * n / top:.0f}%"></span><span class="num">{n}</span></div>'
                   for b, n in sorted(bps.items()) if n > 1)
    body = f"""
    <div class="section">
      {t("نقاط التوقف الشائعة (مقرّبة إلى 100px، تظهر في أكثر من نظام)", "Common breakpoints (rounded to 100px, seen in more than one system)", "h2")}
      <div class="bars">{hist}</div>
    </div>
    <div data-filter-scope>
      <div class="filters">
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options([r for r in records if r["measurement"]]))}
        {select("geometry", ("الهندسة", "Geometry"), [(g, *GEOM_LABELS.get(g, (g, g))) for g in sector_brief.GEOMETRY_ORDER])}
        {select("density", ("الكثافة", "Density"), [(g, *DENS_LABELS.get(g, (g, g))) for g in sector_brief.DENSITY_ORDER])}
      </div>
      {count_line(len(rows))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("الموقع", "Site")}</th><th scope="col">{t("الزوايا px", "Radius px")}</th>
        <th scope="col">{t("أساس المسافات", "Spacing base")}</th><th scope="col">{t("على شبكة 4px", "On a 4px grid")}</th>
        <th scope="col">{t("الكثافة", "Density")}</th><th scope="col">{t("نقاط التوقف", "Breakpoints")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
      {t("القيم مقيسة. الهندسة (حادة، ناعمة، مستديرة) والكثافة مستنتجة بقواعد مكتوبة في data/taxonomy.json.",
         "Values are Measured. Geometry (sharp, soft, rounded) and density are Inferred by rules written in data/taxonomy.json.", "p", "note")}
    </div>"""
    return build("geometry", ("مستكشف الهندسة والشبكة", "Geometry and grid explorer"),
                 ("الزوايا والمسافات ونقاط التوقف في الأنظمة المقيسة.", "Radius, spacing and breakpoints in the measured systems."), body)


def components_page(records: list[dict]) -> str:
    names = sector_names()
    rules = db.sector_rules()
    pat = Counter(p for r in records for p in r["site"]["patterns"])
    rows = []
    for p, n in pat.most_common():
        sites = [r["site"] for r in records if p in r["site"]["patterns"]]
        sectors = sorted({s["sector"] for s in sites})
        links = ", ".join(f'<a href="reports.html#{E(s["id"])}">{E(s["name"])}</a>' for s in sites[:8])
        rows.append(f'<tr data-item data-sector="{" ".join(sectors)}" data-q="{E(p)}"><td><code>{E(p)}</code></td>'
                    f'<td class="num">{n}</td><td>{links}{" …" if len(sites) > 8 else ""}</td></tr>')
    need = "".join(
        f'<tr><th scope="row">{t(names[k]["ar"], names[k]["en"])}</th><td><ul class="chips">{"".join(f"<li>{E(c)}</li>" for c in v["components"])}</ul></td></tr>'
        for k, v in rules.items())
    body = f"""
    <div class="section">
      {t("ما يحتاجه كل قطاع", "What each sector needs", "h2")}
      <div class="table-wrap"><table><tbody>{need}</tbody></table></div>
      <p class="note">{t("إرشاد مستنتج. النماذج الجاهزة للنسخ في", "Inferred guidance. Copy-ready patterns live in")} <a href="../library/index.html">{t("مكتبة الأنماط", "the pattern library")}</a>.</p>
    </div>
    <div class="section" data-filter-scope>
      {t("الأنماط المرصودة في المواقع", "Patterns recorded on the sites", "h2")}
      <div class="filters">{search_box()}{select("sector", ("القطاع", "Sector"), sector_options(records))}</div>
      {count_line(len(rows))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("النمط", "Pattern")}</th><th scope="col">{t("المواقع", "Sites")}</th><th scope="col">{t("أمثلة", "Examples")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
      {t("الأنماط موسومة عند اختيار الموقع ومصدرها صفحاته أو نظام تصميمه.", "Patterns were tagged when each site was picked, from its pages or its design system.", "p", "note")}
    </div>"""
    return build("components", ("مكتبة المكونات", "Component library"),
                 ("المكونات التي يطلبها كل قطاع، والأنماط التي سجلناها في كل المواقع.",
                  "The components each sector calls for, and the patterns recorded across every site."), body)


BEZIER_RE = re.compile(r"cubic-bezier\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)")
NAMED_EASE = {"ease": (0.25, 0.1, 0.25, 1), "ease-in": (0.42, 0, 1, 1), "ease-out": (0, 0, 0.58, 1),
              "ease-in-out": (0.42, 0, 0.58, 1), "linear": (0, 0, 1, 1)}


def curve_svg(easing: str) -> str:
    m = BEZIER_RE.search(easing)
    pts = tuple(float(x) for x in m.groups()) if m else NAMED_EASE.get(easing.strip())
    if not pts:
        return ""
    x1, y1, x2, y2 = pts

    def P(x, y):
        return f"{6 + 52 * x:.1f} {58 - 52 * y:.1f}"
    return (f'<svg class="curve" viewBox="0 0 64 64" role="img" aria-label="{E(easing)}">'
            f'<path d="M{P(0, 0)} C{P(x1, y1)} {P(x2, y2)} {P(1, 1)}"/></svg>')


def motion_page(records: list[dict]) -> str:
    names = sector_names()
    durs, eases = Counter(), Counter()
    rows = []
    for r in records:
        m, s = r["measurement"], r["site"]
        if not m or not (m["motion"]["durations_ms"] or m["motion"]["easings"]):
            continue
        durs.update(int(d) for d in m["motion"]["durations_ms"])
        eases.update(m["motion"]["easings"])
        curves = "".join(f'<span title="{E(e)}">{curve_svg(e)}</span>' for e in m["motion"]["easings"][:6])
        rows.append(f'<tr data-item data-sector="{s["sector"]}" data-q="{E(s["name"])}">'
                    f"<td>{site_link(s)}<div class=\"note\">{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</div></td>"
                    f'<td class="num">{E(", ".join(f"{d:g}" for d in m["motion"]["durations_ms"][:10]) or "—")}</td>'
                    f'<td><span class="strip">{curves}</span><div class="note"><bdi>{E("; ".join(m["motion"]["easings"][:4]))}</bdi></div></td></tr>')
    top = max(durs.values()) if durs else 1
    hist = "".join(f'<div><span class="num">{d}ms</span><span class="bar" style="inline-size:{100 * n / top:.0f}%"></span><span class="num">{n}</span></div>'
                   for d, n in sorted(durs.items()) if n > 2)
    body = f"""
    <div class="section">
      {t("المدد الأكثر تكراراً (في أكثر من نظامين)", "Most repeated durations (in more than two systems)", "h2")}
      <div class="bars">{hist}</div>
    </div>
    <div data-filter-scope>
      <div class="filters">{search_box()}{select("sector", ("القطاع", "Sector"), sector_options([r for r in records if r["measurement"]]))}</div>
      {count_line(len(rows))}
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">{t("الموقع", "Site")}</th><th scope="col">{t("المدد ms", "Durations ms")}</th>
        <th scope="col">{t("منحنيات التسارع", "Easing curves")}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table></div>
      {t("المنحنيات مرسومة ثابتة من القيم المقيسة، بلا حركة، فتبقى آمنة لمن يقلل الحركة.",
         "Curves are drawn still from the measured values, with no animation, so they stay safe for reduced motion.", "p", "note")}
    </div>"""
    return build("motion", ("مكتبة الحركة", "Motion library"),
                 ("مدد الحركة ومنحنياتها كما تعلنها الأنظمة المقيسة التي فيها رموز حركة.",
                  "Motion durations and curves as declared by the measured systems that have motion tokens."), body)


# --- galleries: original samples --------------------------------------------------------------
def sample_vars(sector: str) -> str:
    d = sector_brief.make_brief(sector, sector=sector, refs=5)["directions"][0]
    tk = d["tokens"]["light"]
    pairs = {"bg": "--bg", "surface": "--surface", "ink": "--ink", "muted": "--muted", "line": "--line",
             "accent": "--accent", "accent-ink": "--accent-ink", "accent-text": "--accent-text", "soft": "--accent-soft",
             "success": "--success", "danger": "--danger", "warn": "--warn"}
    return " ".join(f"--s-{k}: {tk[v]};" for k, v in pairs.items()) + f" --s-r: {d['radius_px']}px;"


def refs_line(records: list[dict], sector: str) -> str:
    recs = [r["site"] for r in records if r["site"]["sector"] == sector]
    return (f'<p class="note">{t("مراجع للدراسة", "References to study")}: '
            + ", ".join(f'<a href="reports.html#{E(s["id"])}">{E(s["name"])}</a>' for s in recs) + "</p>")


def bars_svg(values: list[int], labels: list[str], label: str) -> str:
    w, h, top = 300, 120, max(values)
    bw = w / len(values)
    bars = "".join(f'<rect x="{i * bw + 6:.0f}" y="{h - 20 - (h - 30) * v / top:.0f}" width="{bw - 12:.0f}" '
                   f'height="{(h - 30) * v / top:.0f}" rx="3" fill="var(--s-accent)"/>'
                   f'<text x="{i * bw + bw / 2:.0f}" y="{h - 5}" text-anchor="middle">{E(lb)}</text>'
                   for i, (v, lb) in enumerate(zip(values, labels)))
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}" style="inline-size:100%;max-inline-size:420px">{bars}</svg>'


def line_svg(series: list[tuple[str, str, list[float]]], label: str) -> str:
    w, h = 320, 150
    allv = [v for _, _, vs in series for v in vs]
    lo, hi = min(allv), max(allv)
    paths = ""
    for _, colour, vs in series:
        pts = " ".join(f"{20 + i * (w - 30) / (len(vs) - 1):.0f},{h - 20 - (h - 35) * (v - lo) / (hi - lo):.0f}"
                       for i, v in enumerate(vs))
        paths += f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2.5"/>'
    axis = f'<line x1="20" y1="{h - 20}" x2="{w - 10}" y2="{h - 20}" stroke="var(--s-line)"/>'
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}" style="inline-size:100%;max-inline-size:440px">{axis}{paths}</svg>'


def galleries_page(records: list[dict]) -> str:
    oi = ["#0072B2", "#E69F00", "#009E73"]  # Okabe-Ito: colour-blind-safe series colours
    blocks = {}
    blocks["dashboards"] = ("technology", ("معرض لوحات التحكم", "Dashboard gallery"), f"""
        <div class="kpis">
          <div class="s-surface kpi"><span class="s-muted">{t("طلبات اليوم", "Orders today")}</span><strong>1,284</strong><span class="s-ok">{ic("trending-up", 16)} {t("أعلى من أمس", "Up on yesterday")}</span></div>
          <div class="s-surface kpi"><span class="s-muted">{t("زمن الاستجابة", "Response time")}</span><strong>212 ms</strong><span class="s-muted">{t("الوسيط", "median")}</span></div>
          <div class="s-surface kpi"><span class="s-muted">{t("أخطاء مفتوحة", "Open errors")}</span><strong>3</strong><span class="s-bad">{ic("circle-exclamation-point", 16)} {t("تحتاج مراجعة", "Need review")}</span></div>
        </div>
        <div class="s-surface">{bars_svg([42, 55, 38, 61, 70, 52, 47], ["S", "M", "T", "W", "T", "F", "S"], "Weekly orders, sample data")}</div>""")
    blocks["science"] = ("science", ("معرض التصوير العلمي", "Scientific visualization gallery"), f"""
        <div class="s-surface">
          {line_svg([("A", oi[0], [2.1, 2.4, 2.2, 2.9, 3.3, 3.1, 3.8]), ("B", oi[1], [1.2, 1.5, 1.9, 1.7, 2.2, 2.6, 2.4]), ("C", oi[2], [0.8, 0.9, 1.4, 1.6, 1.5, 1.9, 2.3])], "Three measured series, sample data")}
          <ul class="chips">{"".join(f'<li><span class="sw" style="background:{c}"></span> {t("سلسلة", "Series")} {n}</li>' for n, c in zip("ABC", oi))}</ul>
          <p class="s-muted">{t("ألوان Okabe-Ito الآمنة لعمى الألوان، مع اسم لكل خط حتى لا يعتمد المعنى على اللون وحده.", "Okabe-Ito colours, safe for colour blindness, with a name for every line so meaning never rests on colour alone.")}</p>
        </div>""")
    blocks["medical"] = ("health", ("معرض واجهات طبية", "Medical UI gallery"), f"""
        <div class="s-surface">
          <strong>{t("موعدك القادم", "Your next appointment")}</strong>
          <p>{ic("calendar", 18)} {t("الثلاثاء 10:30 صباحاً · عيادة الأسرة، الطابق الثاني", "Tuesday 10:30 AM · Family clinic, second floor")}</p>
          <button type="button" class="s-btn">{ic("check", 18)} {t("تأكيد الحضور", "Confirm I will attend")}</button>
        </div>
        <div class="s-surface" role="alert"><span class="s-bad">{ic("shield-alert", 18)} <strong>{t("نتيجة تحتاج متابعة", "A result needs follow-up")}</strong></span>
          <p class="s-muted">{t("اتصل بالعيادة خلال يومين لترتيب زيارة. هذه رسالة نموذجية.", "Call the clinic within two days to arrange a visit. This is a sample message.")}</p></div>""")
    blocks["industrial"] = ("industry", ("معرض واجهات صناعية", "Industrial UI gallery"), f"""
        <div class="s-surface"><table>
          <thead><tr><th scope="col">{t("الخط", "Line")}</th><th scope="col">{t("الحالة", "Status")}</th><th scope="col">{t("الحرارة", "Temp.")}</th></tr></thead>
          <tbody>
            <tr><td>{t("خط التعبئة 1", "Filling line 1")}</td><td class="s-ok">{ic("circle-check", 16)} {t("يعمل", "Running")}</td><td class="num">64 °C</td></tr>
            <tr><td>{t("خط التعبئة 2", "Filling line 2")}</td><td class="s-warn">{ic("shield-alert", 16)} {t("صيانة قريبة", "Service due")}</td><td class="num">71 °C</td></tr>
            <tr><td>{t("الضاغط", "Compressor")}</td><td class="s-bad">{ic("circle-x", 16)} {t("متوقف", "Stopped")}</td><td class="num">—</td></tr>
          </tbody></table>
          <p class="s-muted">{t("كل حالة بأيقونة ونص، لا باللون وحده.", "Every state has an icon and a word, never colour alone.")}</p></div>""")
    blocks["sports"] = ("sports", ("معرض واجهات رياضية", "Sports UI gallery"), f"""
        <div class="s-surface" style="display:grid;grid-template-columns:1fr auto 1fr;align-items:center;text-align:center;gap:8px">
          <strong>{t("نادي الشمال", "North FC")}</strong><strong class="num" style="font-size:28px">2 – 1</strong><strong>{t("نادي الساحل", "Coast United")}</strong>
          <span class="s-chip" style="grid-column:2">{ic("timer", 14)} 78'</span>
        </div>
        <div class="s-surface"><table><tbody>
          <tr><td>{t("السبت 19:00", "Sat 19:00")}</td><td>{t("نادي الوادي ضد نادي الجبل", "Valley FC vs Mountain SC")}</td></tr>
          <tr><td>{t("الأحد 17:30", "Sun 17:30")}</td><td>{t("نادي المدينة ضد نادي الشمال", "City FC vs North FC")}</td></tr>
        </tbody></table><p class="s-muted">{t("أسماء أندية مخترعة للعرض.", "Made-up club names for the sample.")}</p></div>""")
    ar_sites = [r["site"] for r in records if "ar" in r["site"]["languages"]]
    rtl_links = ", ".join(f'<a href="reports.html#{E(s["id"])}">{E(s["name"])}</a>' for s in ar_sites)
    blocks["rtl"] = ("government", ("معرض الواجهات العربية", "Arabic RTL gallery"), f"""
        <div class="s-surface" dir="rtl" lang="ar">
          <strong>تجديد رخصة القيادة</strong>
          <p class="s-muted">الخطوة 2 من 3 · راجع بياناتك ثم ادفع الرسوم.</p>
          <p>{ic("arrow-left", 18)} الخطوة التالية: الدفع</p>
          <button type="button" class="s-btn">متابعة {ic("chevron-left", 18)}</button>
        </div>
        <p class="note">{t("نموذج أصلي من اليمين لليسار: أسهم الاتجاه فقط تنعكس، والأرقام غربية.", "Original right-to-left sample: only direction arrows mirror, digits stay Western.")}
          {t("مواقع عربية في القاعدة", "Arabic sites in the database")}: {rtl_links}</p>""")
    out = []
    for key, (sector, title, inner) in blocks.items():
        out.append(f"""
    <section class="section" id="{key}">
      {t(*title, "h2")}
      <div class="sample" style="{sample_vars(sector)}">{inner}</div>
      <p class="note">{t("نموذج أصلي بألوان أول اتجاه من", "Original sample in the first direction from")} <code>sector_brief.py --sector {sector}</code>. {conf("Inferred")}</p>
      {refs_line(records, sector) if key != "rtl" else ""}
    </section>""")
    body = "".join(out)
    return build("galleries", ("معارض القطاعات", "Sector galleries"),
                 ("نماذج أصلية لكل نوع واجهة، بألوان مولّدة ومفحوصة، مع روابط لمراجع القطاع للدراسة فقط.",
                  "Original samples for each kind of interface, in generated and checked colours, with links to the sector's references for study only."), body)


COMPARE_JS = """
(function () {
  var data = JSON.parse(document.getElementById('compare-data').textContent);
  var a = document.getElementById('cmp-a'), b = document.getElementById('cmp-b');
  var body = document.getElementById('cmp-body');
  function cell(v) { return v === null || v === undefined || v === '' ? '—' : v; }
  function render() {
    var x = data[a.value], y = data[b.value];
    var ar = document.documentElement.lang === 'ar';
    body.textContent = '';
    data._rows.forEach(function (row) {
      var tr = document.createElement('tr');
      var th = document.createElement('th'); th.scope = 'row'; th.textContent = ar ? row[1] : row[2]; tr.appendChild(th);
      [x, y].forEach(function (s) {
        var td = document.createElement('td');
        var v = s[row[0]];
        if (row[0] === 'swatches') {
          (v || []).forEach(function (h) { var sp = document.createElement('span'); sp.className = 'sw'; sp.style.background = h; sp.title = h; td.appendChild(sp); });
          if (!v || !v.length) td.textContent = '—';
        } else if (v && typeof v === 'object' && ('ar' in v)) {
          td.textContent = cell(ar ? v.ar : v.en);
        } else td.textContent = cell(v);
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
  }
  a.addEventListener('change', render); b.addEventListener('change', render);
  document.addEventListener('dc-lang', render);
  render();
})();
"""

COMPARE_ROWS = [("sector", "القطاع", "Sector"), ("depth", "العمق", "Depth"), ("system", "نظام التصميم", "Design system"),
                ("score", "النتيجة من المفحوص", "Score of checked"), ("swatches", "أدوار الألوان", "Colour roles"),
                ("ui_family", "خط الواجهة", "UI family"), ("arabic_family", "الخط العربي", "Arabic family"),
                ("body_px", "المتن px", "Body px"), ("scale_ratio", "نسبة السلم", "Scale ratio"),
                ("geometry", "الهندسة", "Geometry"), ("radius", "الزاوية الوسيطة", "Median radius"),
                ("density", "الكثافة", "Density"), ("spacing_base", "أساس المسافات", "Spacing base"),
                ("dark", "ثيم داكن", "Dark theme"), ("motion", "رموز حركة", "Motion tokens"),
                ("breakpoints", "نقاط التوقف", "Breakpoints"), ("nav", "عناصر التنقل", "Top navigation items")]


def compare_page(records: list[dict]) -> str:
    names = sector_names()
    data = {"_rows": COMPARE_ROWS}
    for r in records:
        s, m, d, sc = r["site"], r["measurement"], r["descriptors"], r["score"]
        depth_pair = DEPTH[s["analysis"]["depth"]]
        data[s["id"]] = {
            "sector": {"ar": names[s["sector"]]["ar"], "en": names[s["sector"]]["en"]},
            "depth": {"ar": depth_pair[0], "en": depth_pair[1]},
            "system": (s["design_system"] or {}).get("name"),
            "score": {"ar": f"{sc['percent_of_checked']}% من {sc['checked']}", "en": f"{sc['percent_of_checked']}% of {sc['checked']}"} if sc["checked"] else None,
            "swatches": [v["hex"] for v in m["color"]["roles"].values()] if m else [],
            "ui_family": d.get("ui_family"), "arabic_family": d.get("arabic_family"),
            "body_px": m["typography"]["body_px_nearest_16"] if m else None,
            "scale_ratio": m["typography"]["scale_ratio"] if m else None,
            "geometry": {"ar": GEOM_LABELS[d["geometry"]][0], "en": d["geometry"]} if d and d.get("geometry") in GEOM_LABELS else d.get("geometry"),
            "radius": f"{d['median_radius_px']:g}px" if d else None,
            "density": {"ar": DENS_LABELS[d["density"]][0], "en": d["density"]} if d and d.get("density") in DENS_LABELS else d.get("density"),
            "spacing_base": m["spacing"]["base_px"] if m else None,
            "dark": ({"ar": "نعم", "en": "yes"} if d["has_dark_theme"] else {"ar": "لا", "en": "no"}) if d else None,
            "motion": ({"ar": "نعم", "en": "yes"} if d["has_motion"] else {"ar": "لا", "en": "no"}) if d else None,
            "breakpoints": ", ".join(f"{b:g}" for b in m["breakpoints_px"][:6]) if m else None,
            "nav": len(r["page"]["top_nav"]) if r["page"] and r["page"]["status"] == "ok" else None,
        }
    ordered = sorted(records, key=lambda r: r["site"]["name"].lower())
    opts = "".join(f'<option value="{E(r["site"]["id"])}">{E(r["site"]["name"])}</option>' for r in ordered)
    first, second = "nhs", "va-gov"
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = f"""
    <div class="filters">
      <label>{t("الموقع الأول", "First site", "span", "label")}<select id="cmp-a" class="field" data-ar-label="الموقع الأول" data-en-label="First site" aria-label="الموقع الأول">{opts.replace(f'value="{first}"', f'value="{first}" selected')}</select></label>
      <label>{t("الموقع الثاني", "Second site", "span", "label")}<select id="cmp-b" class="field" data-ar-label="الموقع الثاني" data-en-label="Second site" aria-label="الموقع الثاني">{opts.replace(f'value="{second}"', f'value="{second}" selected')}</select></label>
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th scope="col">{t("البند", "Item")}</th><th scope="col">{t("الأول", "First")}</th><th scope="col">{t("الثاني", "Second")}</th></tr></thead>
      <tbody id="cmp-body"></tbody>
    </table></div>
    <p class="note">{t("للمقارنة من سطر الأوامر:", "From the command line:")} <code>python3 scripts/sitedb.py compare nhs va-gov</code></p>
    <script type="application/json" id="compare-data">{payload}</script>"""
    return build("compare", ("أداة المقارنة", "Design comparison tool"),
                 ("اختر موقعين لترى قيمهما جنباً إلى جنب. الشرطة تعني أن القيمة غير متاحة.",
                  "Pick two sites to see their values side by side. A dash means the value is Unavailable."),
                 body, js=COMPARE_JS)


def reports_page(records: list[dict]) -> str:
    names = sector_names()
    arts = []
    for r in records:
        s, m, page_rec, sc = r["site"], r["measurement"], r["page"], r["score"]
        groups = "".join(
            f"<tr><th scope=\"row\">{t(*GROUPS[g])}</th><td class=\"num\">{v['score']:g} / {v['checked']:g}</td>"
            f"<td class=\"num\">{v['possible']:g}</td><td>{conf(v['confidence'])}</td></tr>" for g, v in sc["groups"].items())
        crit = "".join(f"<li><strong>{E(k)}</strong> ({c['weight']}): "
                       f"{('<span class=num>' + format(c['score'], 'g') + ' / ' + format(c['checked'], 'g') + '</span>') if c['score'] is not None else ''} "
                       f"{conf(c['confidence'])} <span class=\"note\">{E('; '.join(c['notes'][:3]))}</span></li>"
                       for k, c in sc["criteria"].items())
        ds = s.get("design_system")
        if ds:
            ds_line = f'<a href="{E(ds["docs_url"])}" rel="noopener">{E(ds["name"])}</a> {conf(ds["confidence"])}'
        elif m and _src_kind(m) == "live-css":
            ds_line = f'{t("CSS حي بالمتصفح", "Live browser CSS")} {conf("Measured")}'
        else:
            ds_line = "—"
        role_strip = f'<div class="strip">{"".join(sw(v["hex"], label=k) for k, v in m["color"]["roles"].items())}</div>' if m and m["color"]["roles"] else ""
        srcs = ""
        if m:
            srcs = "".join(f"<li><bdi>{E(x['package'])}@{E(x['version'])}</bdi> · {E(x.get('license') or '')} · "
                           f"<span class=\"num\">{len(x['files'])}</span> {t('ملفات', 'files')}</li>" for x in m["sources"])
        pg = ""
        if page_rec:
            if page_rec["status"] == "ok":
                pg = (f'<p>{t("التنقل العلوي", "Top navigation")}: {E(", ".join(page_rec["top_nav"][:10]))} {conf("Verified")}</p>'
                      f'<p class="note">{t("قُرئ في", "Read on")} {E(page_rec["retrieved_at"] or "—")}</p>')
            else:
                pg = f'<p>{conf("Unavailable")} {E(page_rec["note"])}</p>'
        unavailable = ", ".join(s["analysis"]["unavailable"]) or "—"
        arts.append(f"""
      <details class="report-row" id="{E(s['id'])}" data-item data-sector="{s['sector']}" data-depth="{s['analysis']['depth']}" data-q="{E(s['name'] + ' ' + s['domain'])}">
        <summary><strong class="r-name">{E(s['name'])}</strong><span class="r-sector">{t(names[s['sector']]['ar'], names[s['sector']]['en'])}</span>
          <span class="r-depth">{t(*DEPTH[s['analysis']['depth']])}</span>
          <span class="r-score"><bdi dir="ltr" class="num">{(format(sc['percent_of_checked'], '.0f') + '%') if sc['checked'] else '—'}</bdi><span class="r-bar"><span style="inline-size:{sc['percent_of_checked'] if sc['checked'] else 0:.0f}%"></span></span></span></summary>
        <div class="r-body">
        <h2>{site_link(s)}</h2>
        <p class="note">{t(names[s['sector']]['ar'], names[s['sector']]['en'])} · {E(s['subsector'])} · {t(*DEPTH[s['analysis']['depth']])} · {E(s['analysis']['date'])}</p>
        <p>{t(s['selection']['rationale_ar'], s['selection']['rationale_en'])} {conf(s['selection']['confidence'])}</p>
        {role_strip}
        <dl class="kv">
          <dt>{t("المصدر / النظام", "Source / system")}</dt><dd>{ds_line}</dd>
          <dt>{t("نتيجة المفحوص", "Score of checked")}</dt><dd>{f"<span class=num>{sc['earned']:g} / {sc['checked']:g}</span> ({sc['percent_of_checked']}%)" if sc['checked'] else '—'}</dd>
          <dt>{t("غير مقيس", "Not measured")}</dt><dd>{E(unavailable)}</dd>
        </dl>
        <div class="table-wrap"><table><thead><tr><th scope="col">{t("المجموعة", "Group")}</th><th scope="col">{t("النتيجة", "Score")}</th><th scope="col">{t("الممكن", "Max")}</th><th scope="col">{t("الثقة", "Confidence")}</th></tr></thead><tbody>{groups}</tbody></table></div>
        <h3>{t("المعايير والمصادر", "Criteria and sources")}</h3><ul>{crit}</ul>{f'<ul>{srcs}</ul>' if srcs else ''}{pg}
        </div>
      </details>""")
    body = f"""
    <div data-filter-scope>
      <div class="filters">
        {search_box()}
        {select("sector", ("القطاع", "Sector"), sector_options(records))}
        {select("depth", ("عمق التحليل", "Analysis depth"), [(k, *v) for k, v in DEPTH.items()])}
      </div>
      {count_line(len(arts))}
      <div class="reports-ledger" role="list">{"".join(arts)}</div>
    </div>"""
    js = """
    (function () {
      function openHash() { const id = decodeURIComponent(location.hash.slice(1)); const el = id && document.getElementById(id);
        if (el && el.tagName === 'DETAILS') { el.open = true; el.scrollIntoView({block: 'start'}); } }
      window.addEventListener('hashchange', openHash); openHash();
    })();
    """
    body += """<style>
    .reports-ledger { border-block-start: 2px solid var(--ink); }
    .report-row { border-block-end: 1px solid var(--line); }
    .report-row summary { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1.6fr) minmax(0, 1fr) 11em; gap: 14px; align-items: center;
      padding-block: 12px; cursor: pointer; list-style: none; }
    .report-row summary::-webkit-details-marker { display: none; }
    .report-row[open] summary { border-block-end: 1px dashed var(--line); }
    .r-sector, .r-depth { color: var(--muted); font-size: 13px; }
    .r-score { display: grid; grid-template-columns: 3em 1fr; gap: 8px; align-items: center; font-size: 13px; }
    .r-bar { block-size: 6px; border-radius: 3px; background: var(--line); overflow: hidden; }
    .r-bar span { display: block; block-size: 100%; background: var(--accent); }
    .r-body { padding: 14px 0 22px; max-inline-size: 860px; }
    @media (max-width: 760px) { .report-row summary { grid-template-columns: 1fr 9em; } .r-sector, .r-depth { display: none; } }
    </style>"""
    return build("reports", ("تقارير تحليل المواقع", "Website analysis reports"),
                 ("لكل موقع: لماذا اخترناه، ونتيجته من النقاط التي أمكن فحصها فقط، وما لم يُقَس ولماذا.",
                  "For each site: why it was picked, its score on the points that could be checked, and what was not measured and why."), body, js=js)


PAGES = {
    "index.html": index_page, "directory.html": directory_page, "industries.html": industries_page,
    "systems.html": systems_page, "colors.html": colors_page, "type.html": type_page,
    "geometry.html": geometry_page, "components.html": components_page, "motion.html": motion_page,
    "galleries.html": galleries_page, "compare.html": compare_page, "reports.html": reports_page,
}


def generate_all(out_dir: Path = OUT_DIR) -> int:
    records = sorted(db.full_records(), key=lambda r: r["site"]["name"].lower())
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in PAGES.items():
        (out_dir / name).write_text(fn(records), encoding="utf-8", newline="\n")
    return len(PAGES)


if __name__ == "__main__":
    print(f"{generate_all()} pages in {OUT_DIR}")
