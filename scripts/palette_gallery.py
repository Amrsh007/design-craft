#!/usr/bin/env python3
"""Write showcase/palettes.html: every palette in data/heritage-palettes.json, computed at build time.

Each palette is completed by scripts/heritage_palette.py (build), so the swatches, hex values and
contrast ratios on the page are always the ones the solver produces today. One card per palette:
names in Arabic and English, kind, the rule line, a sample screen painted in the palette's own
colours (it follows the page's light/dark toggle), the main contrast pairs with an AA/AAA label,
and both full token sets with their CSS.

The palette colours live in per-card custom properties set in the card's style attribute
(--l-* for light, --d-* for dark); the stylesheet only maps them to --p-* by theme. So the page's
own :root tokens, which validate_ui.py measures, stay the shell's, and no raw hex reaches a
<style> block.

    python3 scripts/palette_gallery.py            # writes showcase/palettes.html
    python3 scripts/build_showcase.py             # also writes it, with every other page

Standard library only.
"""
from __future__ import annotations

import html
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_svg  # noqa: E402
import heritage_palette  # noqa: E402
from palette import hexa  # noqa: E402
from showcase_shell import bi, render_shell, render_stat_chips  # noqa: E402
from validate_ui import apca_lc, check_contrast, contrast_ratio  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "showcase" / "palettes.html"
E = html.escape

KINDS = [  # (data value, Arabic, English), in filter order
    ("era", "عصور وأماكن", "Eras & places"),
    ("nature", "طبيعة", "Nature"),
    ("season", "فصول", "Seasons"),
    ("psychology", "نفسية اللون", "Psychology"),
]
KIND_ONE = {
    "era": ("عصر ومكان", "Era & place"),
    "nature": ("طبيعة", "Nature"),
    "season": ("فصل", "Season"),
    "psychology": ("نفسية اللون", "Psychology"),
}
MAIN_TOKENS = ["bg", "surface", "ink", "muted", "accent", "accent-ink", "accent-text", "accent-2", "ornament"]
MORE_TOKENS = [k for k in heritage_palette.ORDER if k not in MAIN_TOKENS]
PAIRS = [  # (foreground, background) shown in the contrast table
    ("ink", "bg"), ("muted", "surface"), ("accent-ink", "accent"), ("accent-2", "bg"), ("ornament-ink", "ornament"),
]



# Each palette's sample is drawn in the layout its source teaches (references/18 §2) and, for the
# Islamic and Persianate sources, with one constructed geometric tile (scripts/geometry_svg.py),
# so the gallery shows character, not one card in 36 colour schemes.
LAYOUTS = {
    "bands": ["mesopotamia-levant", "ancient-egypt", "greco-roman-byzantine", "damascus-umayyad", "mamluk-cairo",
              "sanaa-yemen", "savanna", "desert", "sand-sky", "mediterranean"],
    "field": ["ottoman-iznik", "maghreb-zellige", "andalusia-alhambra", "ottoman-istanbul", "rainforest", "autumn"],
    "quadrants": ["safavid-persia", "mesoamerica-andes", "gulf-modern"],
    "strips": ["sub-saharan-africa", "najd-asir", "spring", "summer", "reef"],
    "medallion": ["india", "prehistoric-caves"],
    "point": ["europe-medieval-baroque", "volcanic"],
    "blocks": ["bauhaus-modern", "contemporary-digital"],
    "ma": ["japan-korea", "china", "alpine", "arctic", "winter", "trust-calm"],
}
LAYOUT_OF = {pid: name for name, ids in LAYOUTS.items() for pid in ids}
LAYOUT_NAMES = {
    "bands": ("أشرطة أفقية", "Horizontal bands"), "field": ("حقل وإطار", "Field and border"),
    "quadrants": ("أربعة أرباع حول مركز", "Four quadrants around a centre"), "strips": ("شرائط ضيقة", "Narrow strips"),
    "medallion": ("ميدالية مركزية", "Central medallion"), "point": ("نقطة تلاشٍ واحدة", "One vanishing point"),
    "blocks": ("كتل على شبكة", "Blocks on a grid"), "ma": ("فراغ مقصود (ما)", "Deliberate empty space (ma)"),
}
MOTIFS = {  # palette id -> (points, lattice) of its geometric tile
    "ottoman-iznik": (12, "hex"), "maghreb-zellige": (8, "square"), "andalusia-alhambra": (12, "square"),
    "ottoman-istanbul": (6, "hex"), "damascus-umayyad": (8, "square"), "mamluk-cairo": (10, "square"),
    "safavid-persia": (6, "hex"), "sanaa-yemen": (8, "square"),
}


def motif_style(p: dict, sets: dict) -> str:
    if p["id"] not in MOTIFS:
        return ""
    points, lattice = MOTIFS[p["id"]]
    svg = geometry_svg.tile_svg(points, lattice, 48, hexa(sets["light"]["ornament-ink"]), 0.35, 1.0, quote_char="'")
    uri = "data:image/svg+xml," + quote(svg, safe=" '/:=.,-")
    h = 48 * (3 ** 0.5) if lattice == "hex" else 48
    return f"--motif:url(&quot;{uri}&quot;);--motif-h:{h:.2f}px"


def t(ar: str, en: str, tag: str = "span", cls: str = "", extra: str = "") -> str:
    return bi(ar, en, tag, cls, extra, default_lang="en")


def ratio(sets: dict, theme: str, fg: str, bg: str) -> float:
    return contrast_ratio((*sets[theme][fg], 1.0), (*sets[theme][bg], 1.0))


def grade(r: float) -> tuple[str, str, str]:
    """(level class, Arabic label, English label) for a WCAG 2 ratio."""
    if r >= 7.0:
        return "aaa", "AAA", "AAA"
    if r >= 4.5:
        return "aa", "AA", "AA"
    if r >= 3.0:
        return "large", "AA للنص الكبير", "AA large text"
    return "deco", "زخرفة فقط", "decoration only"


def card_style(sets: dict) -> str:
    decls = [f"--{p}-{k}:{hexa(sets[theme][k])}" for p, theme in (("l", "light"), ("d", "dark"))
             for k in heritage_palette.ORDER]
    return ";".join(decls)


def token_list(sets: dict, theme: str, names: list[str]) -> str:
    pre = "l" if theme == "light" else "d"
    items = "".join(
        f'<li class="tok"><span class="tok-chip" style="background:var(--{pre}-{k})"></span>'
        f'<code dir="ltr">--{k}</code><bdi dir="ltr" class="mono tok-hex">{hexa(sets[theme][k])}</bdi></li>'
        for k in names)
    return f'<ul class="tok-list">{items}</ul>'


def contrast_table(sets: dict) -> str:
    rows = []
    for fg, bg in PAIRS:
        cells = []
        for theme in ("light", "dark"):
            r = ratio(sets, theme, fg, bg)
            cls, ar, en = grade(r)
            lc = abs(apca_lc((*sets[theme][fg], 1.0), (*sets[theme][bg], 1.0)))
            apca = (t("للنص الكبير فقط", "large text only", "span", "grade grade-large") if lc < 60 else "")
            cells.append(f'<td><bdi dir="ltr" class="num">{r:.2f}:1</bdi> '
                         f'{t(ar, en, "span", f"grade grade-{cls}")}'
                         f'<br><bdi dir="ltr" class="num apca">Lc {lc:.0f}</bdi> {apca}</td>')
        rows.append(f'<tr><th scope="row"><code dir="ltr">{fg} / {bg}</code></th>{"".join(cells)}</tr>')
    head = (f'<tr><th scope="col">{t("الزوج", "Pair")}</th><th scope="col">{t("فاتح", "Light")}</th>'
            f'<th scope="col">{t("داكن", "Dark")}</th></tr>')
    return (f'<div class="table-wrap"><table class="index-table pal-table"><thead>{head}</thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def sample(p: dict) -> str:
    name_en = p["name_en"]
    # A palette with no precious colour borrows the accent for --ornament; showing that as
    # "Ornament" would mislabel it, so the strip appears only when the source names one.
    orn = (f'<p class="demo-orn">{t("زخرفة", "Ornament")}</p>' if p["light"].get("ornament") else "")
    layout = LAYOUT_OF.get(p["id"], "ma")
    lay_ar, lay_en = LAYOUT_NAMES[layout]
    return f"""<div class="pal-demo lay-{layout}{' has-motif' if p['id'] in MOTIFS else ''}" role="group" aria-label="Sample screen in {E(name_en)}" data-ar-label="{E('واجهة تجريبية بلوحة ' + p['name_ar'])}" data-en-label="Sample screen in {E(name_en)}">
          <span class="demo-frame" aria-hidden="true"></span>
          <p class="demo-status"><span class="demo-dot" aria-hidden="true"></span>{t(lay_ar, lay_en)}</p>
          <h4 class="demo-title">{t("مثال واجهة", "Sample screen")}</h4>
          <p class="demo-body">{t("نص أساسي على أرضية اللوحة، بالحبر المحسوب لهذه السمة.", "Body text on the palette ground, in the ink solved for this theme.")}</p>
          <p class="demo-muted">{t("نص ثانوي هادئ", "Quiet secondary text")} · <span class="demo-second" data-ar="اللون الثاني" data-en="Second colour">Second colour</span></p>
          <div class="demo-row">
            <button type="button" class="demo-btn" data-ar="متابعة" data-en="Continue">Continue</button>
            <a class="demo-link" href="#pal-{E(p['id'])}" data-ar="التفاصيل" data-en="Details">Details</a>
          </div>
          {orn}
        </div>"""


def palette_card(p: dict, sets: dict) -> str:
    ar_kind, en_kind = KIND_ONE.get(p["kind"], (p["kind"], p["kind"]))
    breaks = ""
    if p.get("breaks_60_30_10"):
        breaks = (f'<p class="pal-note">{t("تكسر 60/30/10 عن قصد:", "Breaks 60/30/10 on purpose:", "strong")} '
                  f'{t(p.get("breaks_60_30_10_ar", p["breaks_60_30_10"]), p["breaks_60_30_10"])}</p>')
    css = heritage_palette.to_css(sets, p["id"])
    return f"""      <article class="pal-card" id="pal-{E(p['id'])}" data-kind="{E(p['kind'])}" style="{card_style(sets)};{motif_style(p, sets)}">
        <header class="pal-head">
          <h3>{t(p['name_ar'], p['name_en'])}</h3>
          <span class="badge">{t(ar_kind, en_kind)}</span>
          <code dir="ltr" class="pal-id">{E(p['id'])}</code>
        </header>
        {t(p.get('rule_ar', p['rule']), p['rule'], 'p', 'pal-rule')}
        {breaks}
        <div class="pal-split">
        {sample(p)}
        {contrast_table(sets)}
        </div>
        <div class="pal-sets">
          <div><h4 class="set-title">{t("الرموز الفاتحة", "Light tokens")}</h4>{token_list(sets, "light", MAIN_TOKENS)}</div>
          <div><h4 class="set-title">{t("الرموز الداكنة", "Dark tokens")}</h4>{token_list(sets, "dark", MAIN_TOKENS)}</div>
        </div>
        <details class="pal-more">
          <summary>{t("بقية الرموز وملف CSS", "More tokens and CSS")}</summary>
          <div class="pal-sets">
            <div><p class="set-title">{t("فاتح", "Light")}</p>{token_list(sets, "light", MORE_TOKENS)}</div>
            <div><p class="set-title">{t("داكن", "Dark")}</p>{token_list(sets, "dark", MORE_TOKENS)}</div>
          </div>
          <pre class="pal-css"><code dir="ltr">{E(css)}</code></pre>
        </details>
      </article>"""


def _token_map(prefix: str) -> str:
    return " ".join(f"--p-{k}: var(--{prefix}-{k});" for k in heritage_palette.ORDER)


CSS = """
.pal-intro { max-inline-size: 72ch; color: var(--muted); margin-block-end: 8px; }
.pal-count { color: var(--muted); margin-block: 0 16px; }
.pal-grid { display: grid; gap: 18px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 560px), 1fr)); }
.pal-card {
  __LIGHT__
  display: flex; flex-direction: column; gap: 14px; padding: 20px;
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer);
}
[data-theme="dark"] .pal-card { __DARK__ }
.pal-card[hidden] { display: none; }
.pal-head { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; }
.pal-head h3 { font-size: 18px; margin-inline-end: auto; }
.pal-id { color: var(--muted); }
.pal-rule { color: var(--ink); text-align: start; }
.pal-note { color: var(--muted); font-size: 13.5px; }
.pal-split { display: grid; gap: 14px; grid-template-columns: minmax(0, 1fr); align-items: start; }
.pal-demo {
  display: grid; gap: 8px; padding: 18px; border-radius: var(--radius-outer);
  background: var(--p-bg); color: var(--p-ink); border: 1px solid var(--p-line);
}
.demo-status {
  display: inline-flex; align-items: center; gap: 6px; justify-self: start; padding: 2px 10px;
  border-radius: 999px; border: 1px solid var(--p-success); background: var(--p-surface);
  color: var(--p-success); font-size: 12.5px; font-weight: 600;
}
.demo-dot { inline-size: 8px; block-size: 8px; border-radius: 50%; background: var(--p-success); }
.demo-title { font-size: 17px; font-weight: 600; color: var(--p-ink); margin: 0; }
.demo-body { color: var(--p-ink); font-size: 14.5px; }
.demo-muted { color: var(--p-muted); font-size: 13.5px; }
.demo-second { color: var(--p-accent-2); font-weight: 600; }
.demo-row { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; margin-block-start: 4px; }
.demo-btn {
  min-height: 44px; padding-inline: 18px; border: 0; border-radius: var(--radius-btn);
  background: var(--p-accent); color: var(--p-accent-ink); font: 600 14px/1 var(--font-ui); cursor: pointer;
}
.demo-link {
  display: inline-flex; align-items: center; min-height: 44px; color: var(--p-accent-text);
  font-weight: 600; text-underline-offset: 3px;
}
.pal-demo :focus-visible { outline-color: var(--p-accent-text); }
.demo-orn {
  margin-block-start: 6px; padding: 6px 10px; border-radius: var(--radius-inner);
  background: var(--p-ornament); color: var(--p-ornament-ink); font-size: 12.5px; font-weight: 600;
}
.pal-table .apca { color: var(--muted); font-size: 12px; }
/* Heritage layouts for the sample screen (references/18 §2) */
.pal-demo { position: relative; isolation: isolate; overflow: hidden; }
.demo-frame { position: absolute; inset: 0; z-index: -1; pointer-events: none; }
.lay-bands { padding-block: 30px; }
.lay-bands .demo-frame {
  background: repeating-linear-gradient(90deg, var(--p-ink) 0 18px, var(--p-bg) 18px 30px) 0 0 / 100% 8px no-repeat,
              repeating-linear-gradient(90deg, var(--p-ink) 0 18px, var(--p-bg) 18px 30px) 0 100% / 100% 8px no-repeat;
}
.lay-field { padding: 34px; }
.lay-field .demo-frame {
  border: 16px solid var(--p-ornament); border-radius: inherit;
  background: var(--motif, none) 0 0 / auto var(--motif-h, 48px) border-box, var(--p-ornament) border-box;
  -webkit-mask: linear-gradient(black 0 0) border-box, linear-gradient(black 0 0) padding-box;
  -webkit-mask-composite: xor;
  mask: linear-gradient(black 0 0) border-box exclude, linear-gradient(black 0 0) padding-box;
}
.lay-quadrants { grid-template-columns: 1fr 1fr; column-gap: 24px; padding: 22px; }
.lay-quadrants .demo-title, .lay-quadrants .demo-row, .lay-quadrants .demo-status { grid-column: 1 / -1; }
.lay-quadrants .demo-frame {
  background: radial-gradient(circle at 50% 50%, var(--p-ornament) 0 12px, transparent 13px),
              linear-gradient(var(--p-line), var(--p-line)) 50% 0 / 1px 100% no-repeat,
              linear-gradient(var(--p-line), var(--p-line)) 0 50% / 100% 1px no-repeat;
}
.lay-strips { padding-inline-start: 58px; }
.lay-strips .demo-frame {
  inline-size: 40px;
  background: linear-gradient(90deg, var(--p-accent) 0 10px, var(--p-ornament) 10px 20px, var(--p-accent-2) 20px 30px, var(--p-ink) 30px 40px);
}
.lay-medallion { justify-items: center; text-align: center; padding-block: 26px; }
.lay-medallion .demo-frame {
  background: radial-gradient(circle at 50% 42%, transparent 0 70px, var(--p-ornament) 71px 74px, transparent 75px);
}
.lay-point { justify-items: center; text-align: center; padding-block: 28px; }
.lay-point .demo-frame {
  background: conic-gradient(from 150deg at 50% 100%, color-mix(in srgb, var(--p-ornament) 22%, transparent) 0 60deg, transparent 60deg);
}
.lay-point .demo-btn { min-inline-size: 60%; }
.lay-blocks { grid-template-columns: 2fr 1fr; }
.lay-blocks > :not(.demo-frame) { grid-column: 1; }
.lay-blocks .demo-frame {
  inset-inline-start: auto; inline-size: 33.33%;
  background: linear-gradient(var(--p-accent) 0 50%, var(--p-ornament) 50% 75%, var(--p-accent-2) 75%);
  border-inline-start: 3px solid var(--p-ink);
}
.lay-ma { padding: 48px 22px 18px; gap: 6px; }
.lay-ma .demo-frame { background: linear-gradient(var(--p-line), var(--p-line)) 22px 28px / 40% 1px no-repeat; }
.lay-ma .demo-body { max-inline-size: 30ch; }
.pal-table { inline-size: 100%; }
.pal-table th { white-space: nowrap; }
.pal-table .num { white-space: nowrap; }
@media (max-width: 560px) {
  .pal-table th, .pal-table td { padding: 9px 10px; }
  .pal-table .grade { display: block; margin-inline-start: 0; }
}
.grade { display: inline-block; margin-inline-start: 4px; font-size: 11.5px; font-weight: 600; color: var(--muted); }
.grade-aaa, .grade-aa { color: var(--success); }
.grade-large { color: var(--warn); }
.pal-sets { display: grid; gap: 12px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
.set-title { font-size: 13px; font-weight: 600; color: var(--muted); margin-block: 0 6px; }
.tok-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 4px; }
.tok { display: grid; grid-template-columns: 18px 1fr auto; align-items: center; gap: 8px; font-size: 12.5px; }
.tok-chip { inline-size: 18px; block-size: 18px; border-radius: 4px; border: 1px solid var(--line-strong); }
.tok code { color: var(--ink); }
.tok-hex { color: var(--muted); }
.pal-more summary {
  display: flex; align-items: center; min-height: 44px; cursor: pointer; color: var(--accent-text); font-weight: 600;
}
.pal-more[open] summary { margin-block-end: 8px; }
.pal-css {
  margin: 12px 0 0; padding: 12px 14px; overflow-x: auto; border-radius: var(--radius-inner);
  background: var(--code-bg); color: var(--code-ink); font-size: 12px; line-height: 1.5;
}
.pal-css code { color: var(--code-ink); }
.pal-how { max-inline-size: 72ch; display: grid; gap: 10px; color: var(--muted); }
.pal-how code { color: var(--ink); }
""".replace("__LIGHT__", _token_map("l")).replace("__DARK__", _token_map("d"))

JS = """
(function () {
  var chips = document.querySelectorAll('[data-pal-filter]');
  var cards = document.querySelectorAll('.pal-card');
  var out = document.querySelector('[data-pal-count]');
  function apply(kind) {
    var shown = 0;
    chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-pal-filter') === kind ? 'true' : 'false'); });
    cards.forEach(function (card) {
      var show = kind === 'all' || card.getAttribute('data-kind') === kind;
      card.hidden = !show;
      if (show) shown += 1;
    });
    if (out) out.textContent = String(shown);
  }
  chips.forEach(function (c) { c.addEventListener('click', function () { apply(c.getAttribute('data-pal-filter')); }); });
})();
"""


def render() -> str:
    palettes = heritage_palette.load()
    built = []
    passing = 0
    pairs_checked = 0
    for p in palettes:
        sets, notes = heritage_palette.build(p["id"])
        verdict = check_contrast(heritage_palette.to_css(sets, p["id"]))[0]
        if verdict["level"] == "PASS":
            passing += 1
        detail = verdict["detail"].split(" ", 1)[0]
        pairs_checked += int(detail) if detail.isdigit() else 0
        built.append((p, sets))
    n = len(palettes)
    counts = {k: sum(1 for p in palettes if p["kind"] == k) for k, _, _ in KINDS}

    chips = [f'<button type="button" class="filter-chip" data-pal-filter="all" aria-pressed="true">'
             f'{t("الكل", "All")} <bdi dir="ltr" class="num">{n}</bdi></button>']
    for k, ar, en in KINDS:
        if counts[k]:
            chips.append(f'<button type="button" class="filter-chip" data-pal-filter="{k}" aria-pressed="false">'
                         f'{t(ar, en)} <bdi dir="ltr" class="num">{counts[k]}</bdi></button>')

    cards = "\n".join(palette_card(p, sets) for p, sets in built)
    body = f"""
    <section aria-labelledby="pal-list-h">
      <h2 class="section-title" id="pal-list-h">{t("اللوحات", "Palettes")}<span class="count"><bdi dir="ltr">{n}</bdi></span></h2>
      <p class="pal-intro">{t("كل لوحة مكتملة إلى رموز design-craft عند البناء: إن فشل لون في التباين يُغمَّق (أو يُفتَّح في الداكن) مع الحفاظ على صبغته. الواجهة التجريبية تتبع زر السمة.", "Each palette is completed into design-craft tokens at build time: a colour that fails contrast is darkened (lightened in dark mode) with its hue kept. The sample screen follows the theme toggle.")}</p>
      <div class="chip-row" role="group" aria-label="Filter by kind" data-ar-label="تصفية حسب النوع" data-en-label="Filter by kind">
        {"".join(chips)}
      </div>
      <p class="pal-count" aria-live="polite"><bdi dir="ltr" class="num" data-pal-count>{n}</bdi> {t("لوحة ظاهرة", "palettes shown")}</p>
      <div class="pal-grid">
{cards}
      </div>
    </section>
    <section aria-labelledby="pal-how-h">
      <h2 class="section-title" id="pal-how-h">{t("كيف تُحسب الأرقام", "How the numbers are made")}</h2>
      <div class="pal-how">
        <p>{t("الألوان المصدرية في data/heritage-palettes.json، والسكربت heritage_palette.py يكملها إلى رموز الفاتح والداكن ويحل كل زوج نصي وفق WCAG 2 وAPCA.", "The source colours live in data/heritage-palettes.json; heritage_palette.py completes them into light and dark tokens and solves every text pair for WCAG 2 and APCA.")}</p>
        <p>{t("ألوان المواد التاريخية تقريبية: الطحن والرابط والعمر والإضاءة تغيّرها.", "Historical pigment colours are approximations: grinding, binder, age and light change them.")}</p>
        <p><code dir="ltr">python3 scripts/heritage_palette.py &lt;id&gt; --format report</code></p>
      </div>
    </section>"""

    stats = render_stat_chips([
        ("لوحة", "Palettes", str(n), None),
        ("أنواع", "Kinds", str(sum(1 for v in counts.values() if v)), None),
        ("أزواج تباين مفحوصة", "Contrast pairs checked", str(pairs_checked), None),
        ("تجتاز في السمتين", "Pass in both themes", f"{passing}/{n}", None),
    ], default_lang="en")
    return render_shell(
        title_ar="معرض اللوحات اللونية",
        title_en="Palette gallery",
        desc_ar="لوحات مستمدة من الطبيعة والفصول والعصور والأماكن، مكتملة إلى رموز تصميم ومفحوصة التباين في الفاتح والداكن، مع واجهة تجريبية بألوان كل لوحة.",
        desc_en="Palettes traced to nature, seasons, eras and places, completed into design tokens and contrast-checked in light and dark, each with a sample screen in its own colours.",
        active_slug="palettes",
        body_html=body,
        default_lang="en",
        eyebrow_ar=f"لوحات الألوان · {n} لوحة · محسوبة عند البناء",
        eyebrow_en=f"COLOUR PALETTES · {n} PALETTES · COMPUTED AT BUILD TIME",
        stats_html=stats,
        extra_css=CSS,
        extra_js=JS,
    )


def generate(path: Path = OUT) -> int:
    """Write the gallery and return the number of palettes on it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(), encoding="utf-8", newline="\n")
    return len(heritage_palette.load())


def main() -> int:
    n = generate()
    print(f"{n} palettes in {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
