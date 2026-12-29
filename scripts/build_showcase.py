#!/usr/bin/env python3
"""
Builds the complete design-craft showcase:
  - `showcase/index.html` — Master Overview & Complete Catalog Hub (visual directory of every pillar,
    embedded Multi-Page Design Generator & Token Exporter, 4 Arabic-first live previews, filterable
    35 multi-page systems with category chips, and complete skill/page index)
  - `showcase/systems.html` + 7 category pages (`apps.html`, `websites.html`, `dashboards.html`,
    `desktop.html`, `components.html`, `branding-icons.html`, `motion-shaders.html`) with a shared
    category sub-bar
  - `showcase/generator.html` — Dedicated Multi-Page Design Generator & Token Exporter workspace
  - `showcase/demos/*.html` — 35 original multi-page interactive designs (175 live pages)
  - `showcase/arabic/*.html` — Arabic-first hub (identical card/filter format) + 4 native RTL demos
  - `showcase/library/*.html` — 11 pattern-library pages + 277-icon gallery
  - `showcase/intelligence/*.html` — 12 design-intelligence pages covering 118 real sites in 14 sectors

Everything is generated from `references/catalog-data.json`, `icons/`, and `data/`; no external
images or third-party assets are committed.
Usage:
  python3 scripts/build_showcase.py
"""

from __future__ import annotations

import html
import json
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import arabic_demos  # noqa: E402
import full_demos  # noqa: E402
import intelligence_pages  # noqa: E402
import library_pages  # noqa: E402
import palette_gallery  # noqa: E402
import study_pages  # noqa: E402
import sites_page  # noqa: E402
import heritage_palette  # noqa: E402
from palette import hexa  # noqa: E402
from font_links import font_href  # noqa: E402
from icons import inline_svg  # noqa: E402
from showcase_shell import (  # noqa: E402
    CATEGORIES,
    STYLE_SUB_TABS,
    live_counts,
    render_shell,
    render_stat_chips,
    render_sub_nav,
)

SKILL_ROOT = SCRIPT_DIR.parent
# Counted, not typed: the rule and reference totals shown on the site come from the source.
RULE_COUNT = len(__import__("validate_ui").RULES)
REF_COUNT = len(list((Path(__file__).resolve().parent.parent / "references").glob("[0-9][0-9]-*.md")))
REFS = SKILL_ROOT / "references"
SHOWCASE = SKILL_ROOT / "showcase"
SHOWCASE.mkdir(parents=True, exist_ok=True)


def tokens_to_css(sys_obj: dict) -> str:
    lines = [f"/* {sys_obj['name_en']} — design-craft tokens */", ":root {"]
    for k, v in sys_obj["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append("}")
    return "\n".join(lines)


BRIEFS = json.loads((Path(__file__).resolve().parent.parent / "data" / "system-briefs.json").read_text(encoding="utf-8"))
KIND_NAMES = {
    "launch": ("مواقع إطلاق منتجات", "Product launch sites"), "commerce": ("متاجر", "Shops"),
    "editorial": ("مجلات ومواقع تحريرية", "Editorial and magazines"), "dashboard": ("لوحات تحكم", "Dashboards"),
    "desktop": ("برامج مكتبية", "Desktop software"), "component": ("مجموعات مكونات", "Component kits"),
    "brand": ("هويات وأيقونات", "Brand and icon kits"), "mobile": ("تطبيقات جوال", "Mobile apps"),
}
FRAME_OF_KIND = {"mobile": "phone", "launch": "browser", "commerce": "browser", "editorial": "browser",
                 "dashboard": "window", "desktop": "window", "component": "sheet", "brand": "sheet"}
HUB_FRAME = {"apps": "phone", "websites": "browser", "dashboards": "window", "desktop": "window",
             "components": "sheet", "branding-icons": "sheet", "motion-shaders": "sheet"}


def render_system_card(sys_obj: dict, eager: bool = False, frame: str = "") -> str:
    t = sys_obj["tokens"]
    eng = sys_obj["engineering"]
    demo_url = f"demos/{sys_obj['id']}.html"
    embed_url = f"demos/{sys_obj['id']}.html?embed=1"
    css_js = json.dumps(tokens_to_css(sys_obj))
    title_ar_js = json.dumps(sys_obj["name_ar"], ensure_ascii=False)
    title_en_js = json.dumps(sys_obj["name_en"], ensure_ascii=False)
    url_js = json.dumps(demo_url)
    w3c_js = json.dumps(
        {"system": sys_obj["id"], "tokens": t, "engineering": eng},
        ensure_ascii=False,
    )
    fname_js = json.dumps(f"{sys_obj['id']}.tokens.json")

    mode_ar = "داكن" if sys_obj["mode"] == "dark" else "فاتح"
    mode_en = "dark" if sys_obj["mode"] == "dark" else "light"

    swatches = []
    for k in ("--bg", "--surface", "--ink", "--accent"):
        val = t[k]
        if val.startswith("#"):
            sw_call = html.escape(
                f"copyText({json.dumps(val)}, {json.dumps('تم نسخ اللون ' + val, ensure_ascii=False)}, {json.dumps('Copied ' + val)})",
                quote=True,
            )
            swatches.append(
                f'<button type="button" class="swatch" onclick="{sw_call}"><i data-swatch-bg="{html.escape(val)}"></i><bdi dir="ltr">{html.escape(val)}</bdi></button>'
            )

    cats_str = " ".join(sys_obj["categories"])
    search_blob = f"{sys_obj['name_en']} {sys_obj['name_ar']} {' '.join(sys_obj['tags'])} {sys_obj['mode']} {cats_str}"
    eng_ar = f"الشبكة {eng['base_grid_px']} بكسل · الزوايا {eng['outer_radius_px']}←{eng['inner_radius_px']} بكسل · اللمس ≥{eng['min_tap_target_px']} بكسل · {eng['motion']['hover_ms']} م.ث"
    eng_en = f"Grid {eng['base_grid_px']}px · R {eng['outer_radius_px']}→{eng['inner_radius_px']}px · Tap ≥{eng['min_tap_target_px']}px · {eng['motion']['hover_ms']}ms"
    open_call = html.escape(f"openFullDemo({url_js}, {title_ar_js}, {title_en_js})", quote=True)
    css_call = html.escape(
        f"copyText({css_js}, {json.dumps('تم نسخ رموز الأنماط!', ensure_ascii=False)}, {json.dumps('CSS Tokens copied!')})",
        quote=True,
    )
    json_call = html.escape(f"downloadJsonObj({w3c_js}, {fname_js})", quote=True)
    load_attr = "eager" if eager else "lazy"
    brief = BRIEFS.get(sys_obj["id"])
    brief_line = ""
    if brief:
        pe, pa = brief["product"]
        he, ha = brief["headline"]
        brief_line = (f'<p class="sys-brief" data-ar="{html.escape(pa + " · " + ha)}" data-en="{html.escape(pe + " · " + he)}">'
                      f'{html.escape(pe + " · " + he)}</p>')
    chrome = ""
    if frame == "browser":
        chrome = f'<span class="frame-chrome" aria-hidden="true"><span class="dot"></span><span class="dot"></span><span class="dot"></span><b dir="ltr">{html.escape(demo_url)}</b></span>'
    elif frame == "window":
        chrome = f'<span class="frame-chrome" aria-hidden="true"><b>{html.escape(sys_obj["name_en"])}</b></span>'

    return f"""
    <article class="sys-card" data-sys-search="{html.escape(search_blob)}" data-sys-mode="{sys_obj['mode']}" data-sys-cats="{html.escape(cats_str)}">
      <div class="live-frame-wrap{(" frame-" + frame) if frame else ""}" onclick="{open_call}" data-title-ar="فتح التصميم التفاعلي من 5 صفحات" data-title-en="Open 5-page interactive design" title="Open 5-page interactive design">
        {chrome}<iframe src="{html.escape(embed_url)}" loading="{load_attr}" tabindex="-1" title="{html.escape(sys_obj['name_en'])}"></iframe>
        <span class="frame-overlay-badge" data-ar="معاينة 5 صفحات" data-en="Inspect 5 Pages">Inspect 5 Pages</span>
      </div>
      <div class="sys-body">
        <div class="sys-meta">
          <div class="sys-head">
            <h3 data-ar="{html.escape(sys_obj['name_ar'])}" data-en="{html.escape(sys_obj['name_en'])}">{html.escape(sys_obj['name_en'])}</h3>
            <span class="sys-pages-tag" data-ar="5 صفحات · {mode_ar}" data-en="5P · {mode_en}">5P · {mode_en}</span>
          </div>
          <p data-ar="{html.escape(sys_obj['summary_ar'])}" data-en="{html.escape(sys_obj['summary_en'])}">{html.escape(sys_obj['summary_en'])}</p>
          {brief_line}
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


# Plain JavaScript (not an f-string), inserted into the generator page below.
GEN_SOURCES_JS = r'''
    // Colour source (workflow step 3): the system's own colours, a heritage palette, or an image.
    let IMG_COLOURS = null;
    function hexToRgb(h) { h = h.replace('#', ''); if (h.length === 3) h = h.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); }
    function rgbToHex(c) { return '#' + c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('').toUpperCase(); }
    function lum(c) { const f = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); }
    function ratio(a, b) { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
    function mix(a, b, t) { return a.map((v, i) => v + (b[i] - v) * t); }
    function chroma(c) { return Math.max(...c) - Math.min(...c); }
    function pushApart(fg, bg, min) { let c = fg.slice(); const to = lum(bg) > 0.18 ? [0, 0, 0] : [255, 255, 255]; for (let i = 0; i < 40 && ratio(c, bg) < min; i++) c = mix(c, to, 0.08); return c; }
    function coloursFromImage(img, dark) {
      const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
      const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0, 64, 64);
      const px = cx.getImageData(0, 0, 64, 64).data, buckets = {};
      for (let i = 0; i < px.length; i += 4) {
        if (px[i + 3] < 128) continue;
        const k = (px[i] >> 4) + ',' + (px[i + 1] >> 4) + ',' + (px[i + 2] >> 4);
        const b = buckets[k] || (buckets[k] = { n: 0, s: [0, 0, 0] }); b.n++; b.s[0] += px[i]; b.s[1] += px[i + 1]; b.s[2] += px[i + 2];
      }
      const top = Object.values(buckets).sort((a, b) => b.n - a.n).slice(0, 10).map(b => b.s.map(v => v / b.n));
      if (!top.length) return null;
      const byL = top.slice().sort((a, b) => lum(a) - lum(b));
      let bg = dark ? mix(byL[0], [0, 0, 0], 0.55) : mix(byL[byL.length - 1], [255, 255, 255], 0.7);
      let ink = pushApart(dark ? mix(byL[byL.length - 1], [255, 255, 255], 0.6) : mix(byL[0], [0, 0, 0], 0.5), bg, 7);
      let accent = top.slice().sort((a, b) => chroma(b) - chroma(a))[0];
      const accentInk = lum(accent) > 0.4 ? [12, 14, 18] : [255, 255, 255];
      accent = pushApart(accent, accentInk, 4.5); accent = pushApart(accent, bg, 3);
      return { '--bg': rgbToHex(bg), '--surface': rgbToHex(mix(bg, dark ? [255, 255, 255] : [255, 255, 255], dark ? 0.05 : 0.5)),
               '--ink': rgbToHex(ink), '--muted': rgbToHex(pushApart(mix(ink, bg, 0.35), bg, 4.5)),
               '--line': rgbToHex(mix(ink, bg, 0.85)), '--accent': rgbToHex(accent), '--accent-ink': rgbToHex(accentInk) };
    }
    function sourceColours(s) {
      const src = document.getElementById('gSource').value, dark = s.mode === 'dark';
      if (src === 'image') return IMG_COLOURS;
      const p = HERITAGE.find(x => x.id === src);
      return p ? p[dark ? 'dark' : 'light'] : null;
    }
    function syncFromSource() {
      const src = document.getElementById('gSource').value;
      const pick = document.getElementById('gImageRow');
      pick.hidden = src !== 'image';
      const c = sourceColours(getSys(document.getElementById('gStyle').value));
      if (c && c['--accent']) document.getElementById('gAccent').value = c['--accent'];
      if (src === 'system') { syncFromStyle(); return; }
      renderGen();
    }
    function readSourceImage(input) {
      const f = input.files && input.files[0]; if (!f) return;
      const img = new Image(); img.onload = () => {
        IMG_COLOURS = coloursFromImage(img, getSys(document.getElementById('gStyle').value).mode === 'dark');
        URL.revokeObjectURL(img.src); syncFromSource();
      };
      img.src = URL.createObjectURL(f);
    }
'''


def generator_assets(systems: list) -> tuple[str, str, str]:
    """Return (css, html_fragment, js) for the Multi-Page Design Generator & Token Exporter."""
    gen_css = """
    .gen-layout { display: grid; grid-template-columns: minmax(290px, 360px) 1fr; gap: 20px; align-items: start; }
    @media (max-width: 920px) { .gen-layout { grid-template-columns: 1fr; } }
    .panel { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer); padding: 18px; display: flex; flex-direction: column; gap: 12px; }
    .form-field { display: flex; flex-direction: column; gap: 5px; }
    .form-field label { font-size: 12px; font-weight: 500; color: var(--muted); }
    .form-field input, .form-field select { min-height: 44px; padding-inline: 12px; border-radius: var(--radius-inner); border: 1px solid var(--line); background: var(--bg); color: var(--ink); font-size: 16px; font-family: var(--font-ui); }
    @media (min-width: 768px) { .form-field input, .form-field select { font-size: 13.5px; } }
    .form-field input[type="color"] { padding: 4px; cursor: pointer; inline-size: 100%; }
    .preview-iframe-shell { border-radius: var(--radius-outer); border: 1px solid var(--line); overflow: hidden; background: var(--surface); }
    .preview-iframe-shell iframe { inline-size: 100%; block-size: 640px; border: 0; display: block; }
    .code-box { background: var(--code-bg); color: var(--code-ink); padding: 16px; border-radius: var(--radius-inner); font-family: var(--font-mono); font-size: 12px; overflow-x: auto; white-space: pre; line-height: 1.55; max-block-size: 260px; }
    .export-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    """
    sys_options = "\n".join(
        f'<option value="{html.escape(s["id"])}" data-ar="{html.escape(s["name_ar"])} ({"داكن" if s["mode"]=="dark" else "فاتح"})" data-en="{html.escape(s["name_en"])} ({s["mode"]})">{html.escape(s["name_en"])} ({s["mode"]})</option>'
        for s in systems
    )
    heritage = []
    for p in heritage_palette.load():
        built = heritage_palette.build(p["id"])[0]
        pick = lambda m: {f"--{k}": hexa(built[m][k]) for k in ("bg", "surface", "ink", "muted", "line", "accent", "accent-ink")}  # noqa: E731
        heritage.append({"id": p["id"], "name_ar": p["name_ar"], "name_en": p["name_en"], "light": pick("light"), "dark": pick("dark")})
    src_options = "".join(
        f'<option value="{html.escape(p["id"])}" data-ar="{html.escape(p["name_ar"])}" data-en="{html.escape(p["name_en"])}">{html.escape(p["name_en"])}</option>'
        for p in heritage)
    gen_html = f"""
    <div class="gen-layout">
      <aside class="panel">
        <div class="form-field">
          <label for="gTitle" data-ar="اسم التطبيق أو المشروع" data-en="Project / App Name">Project / App Name</label>
          <input id="gTitle" type="text" value="Sample Wallet" data-ph-ar="أدخل اسم المشروع..." data-ph-en="Enter project name..." oninput="userEditedTitle=true;renderGen()">
        </div>
        <div class="form-field">
          <label for="gDomain" data-ar="بنية التصميم متعدد الصفحات (4 صفحات قابلة للتنقل)" data-en="Multi-Page Architecture (4 Live Pages)">Multi-Page Architecture (4 Live Pages)</label>
          <select id="gDomain" onchange="renderGen()">
            <option value="apps" data-ar="تطبيق جوال (الرئيسية + الاستكشاف + التحليلات + الدفع)" data-en="Mobile App (Home + Explore + Analytics + Checkout)">Mobile App (Home + Explore + Analytics + Checkout)</option>
            <option value="dashboards" data-ar="لوحة تحكم سحابية (النظرة العامة + التحليلات + الفوترة + المواصفات)" data-en="SaaS Dashboard (Overview + Analytics + Billing + Specs)">SaaS Dashboard (Overview + Analytics + Billing + Specs)</option>
            <option value="websites" data-ar="موقع متعدد الصفحات (الرئيسية + المميزات + الأسعار + المواصفات)" data-en="Multi-Page Website (Home + Features + Pricing + Specs)">Multi-Page Website (Home + Features + Pricing + Specs)</option>
            <option value="desktop" data-ar="برنامج سطح مكتب (مساحة العمل + المهام + الأوامر + المواصفات)" data-en="Desktop Software (Workspace + Issues + Command Bar + Specs)">Desktop Software (Workspace + Issues + Command Bar + Specs)</option>
            <option value="branding-icons" data-ar="نظام الهوية والأيقونات (الهوية + شبكة الأيقونات + الخطوط + المواصفات)" data-en="Brand &amp; Icon System (Brand + 1024px Grid + Type + Specs)">Brand &amp; Icon System (Brand + 1024px Grid + Type + Specs)</option>
          </select>
        </div>
        <div class="form-field">
          <label for="gStyle" data-ar="النظام الأساسي ({len(systems)} نظاماً)" data-en="Base Style System ({len(systems)} Systems)">Base Style System ({len(systems)} Systems)</label>
          <select id="gStyle" onchange="syncFromStyle()">{sys_options}</select>
        </div>
        <div class="form-field">
          <label for="gSource" data-ar="مصدر اللون" data-en="Colour source">Colour source</label>
          <select id="gSource" onchange="syncFromSource()">
            <option value="system" data-ar="ألوان النظام نفسه" data-en="The system's own colours">The system's own colours</option>
            <optgroup label="Heritage palettes · لوحات التراث والطبيعة">{src_options}</optgroup>
            <option value="image" data-ar="من صورة..." data-en="From an image...">From an image...</option>
          </select>
        </div>
        <div class="form-field" id="gImageRow" hidden>
          <label for="gImage" data-ar="الصورة (تبقى على جهازك)" data-en="Image (stays on your device)">Image (stays on your device)</label>
          <input id="gImage" type="file" accept="image/*" onchange="readSourceImage(this)">
        </div>
        <div class="form-field">
          <label for="gDir" data-ar="اتجاه الواجهة واللغة" data-en="Layout Direction &amp; Language">Layout Direction &amp; Language</label>
          <select id="gDir" onchange="renderGen()">
            <option value="ltr" data-ar="من اليسار لليمين (إنجليزي)" data-en="Left-to-Right (English)">Left-to-Right (English)</option>
            <option value="rtl" data-ar="من اليمين لليسار (عربي)" data-en="Right-to-Left (Arabic)">Right-to-Left (Arabic)</option>
          </select>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <div class="form-field">
            <label for="gAccent" data-ar="لون التمييز (10%)" data-en="Accent Color (10%)">Accent Color (10%)</label>
            <input id="gAccent" type="color" value="#F26440" oninput="renderGen()">
          </div>
          <div class="form-field">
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

      <div style="display:flex;flex-direction:column;gap:18px;min-inline-size:0">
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
      </div>
    </div>
    """
    gen_js = f"""
    const SYSTEMS = {json.dumps([dict(s, font_href=font_href(s['tokens']['--font-display'], s['tokens']['--font-body'])) for s in systems], ensure_ascii=False)};
    const HERITAGE = {json.dumps(heritage, ensure_ascii=False)};
    let userEditedTitle = false;
{GEN_SOURCES_JS}
    function getSys(id) {{ return SYSTEMS.find(s => s.id === id) || SYSTEMS[0]; }}
    function syncFromStyle() {{
      const s = getSys(document.getElementById('gStyle').value);
      const src = sourceColours(s);
      const acc = (src && src['--accent']) || s.tokens['--accent'];
      if (acc && acc.startsWith('#')) document.getElementById('gAccent').value = acc;
      const rad = parseInt(s.tokens['--radius-card']) || 16;
      document.getElementById('gRadius').value = Math.min(32, Math.max(4, rad));
      renderGen();
    }}
    function buildTokensObj(s, accent, radius) {{
      const inner = Math.max(4, radius - (radius >= 16 ? 8 : 4));
      return {{ ...s.tokens, ...(sourceColours(s) || {{}}), '--accent': accent, '--radius-card': radius + 'px', '--radius-inner': inner + 'px' }};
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
        ? ['1 · الرئيسية', '2 · الوحدات', '3 · الأسعار', '4 · المواصفات']
        : ['1 · Home', '2 · Modules', '3 · Pricing', '4 · Specs'];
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
      return `<!DOCTYPE html><html lang="${{isAr?'ar':'en'}}" dir="${{dir}}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${{title}}</title>${{s.font_href ? `<link rel="stylesheet" href="${{s.font_href}}">` : ''}}<style>${{css}}\\n*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font-body);line-height:1.55}}.bar{{position:sticky;top:0;display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:10px 18px;background:var(--surface);border-bottom:1px solid var(--line)}}.ptabs{{display:flex;gap:6px;flex-wrap:wrap;align-items:center}}.ptab{{flex:none;white-space:nowrap;min-height:44px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--muted);font-weight:600;font-size:12.5px;cursor:pointer}}.ptab.on{{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}}.wrap{{max-width:1080px;margin:0 auto;padding:24px 20px}}.pv{{display:none}}.pv.on{{display:block}}.hero-card,.card{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-card);padding:22px;box-shadow:var(--shadow)}}.hero-card{{margin-bottom:16px}}.g3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}}.row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}.bmain{{min-height:44px;padding:0 20px;border-radius:var(--radius-btn);border:0;background:var(--accent);color:var(--accent-ink);font-weight:700;cursor:pointer}}.bghost{{min-height:44px;padding:0 18px;border-radius:var(--radius-btn);border:1px solid var(--line);background:var(--surface);color:var(--ink);font-weight:600;cursor:pointer}}.pill{{display:inline-block;padding:4px 10px;border-radius:999px;background:color-mix(in srgb,var(--accent) 14%,transparent);font-size:12px;font-weight:700}}.big{{font-size:30px;font-weight:800;margin:8px 0}}.mut{{color:var(--muted)}}.acc{{color:var(--accent)}}.sm{{font-size:12.5px}}.num{{font-variant-numeric:tabular-nums}}.mono{{font-family:ui-monospace,monospace}}:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}@media(hover:hover) and (pointer:fine){{.bmain:hover{{filter:brightness(1.06)}}.bghost:hover{{border-color:var(--accent)}}}}@media(prefers-reduced-motion:reduce){{*{{transition:none!important;animation:none!important}}}}</style></head><body><header class="bar"><strong>${{title}}</strong><div class="ptabs" id="ptabs">${{navBtns}}</div></header>${{p1}}${{p2}}${{p3}}${{p4}}<script>function gp(i){{document.querySelectorAll('.pv').forEach((e,k)=>e.classList.toggle('on',k===i));document.querySelectorAll('.ptab').forEach((e,k)=>e.classList.toggle('on',k===i));}}<\\/script></body></html>`;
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
    function syncGenLang(lang) {{
      const isAr = lang === 'ar';
      const dirEl = document.getElementById('gDir');
      const titleEl = document.getElementById('gTitle');
      if (dirEl) dirEl.value = isAr ? 'rtl' : 'ltr';
      if (titleEl && !userEditedTitle) titleEl.value = isAr ? 'محفظة تجريبية' : 'Sample Wallet';
      renderGen();
    }}
    const urlStyle = new URLSearchParams(location.search).get('style');
    if (urlStyle && SYSTEMS.some(x => x.id === urlStyle)) document.getElementById('gStyle').value = urlStyle;
    syncFromStyle();
    syncGenLang(isArLang() ? 'ar' : 'en');
    """
    return gen_css, gen_html, gen_js


def _dir_link(href: str, ar: str, en: str, primary: bool = False) -> str:
    cls = "dir-link dir-link-main" if primary else "dir-link"
    return f'<a class="{cls}" href="{html.escape(href)}" data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">{html.escape(en)}</a>'


def _dir_box(icon: str, title_ar: str, title_en: str, count_ar: str, count_en: str, desc_ar: str, desc_en: str, links: list[tuple[str, str, str, bool]]) -> str:
    links_html = "".join(_dir_link(h, a, e, p) for h, a, e, p in links)
    return f"""
      <div class="dir-box">
        <div class="dir-head">
          <div class="dir-title">
            <h3 data-ar="{html.escape(title_ar)}" data-en="{html.escape(title_en)}">{html.escape(title_en)}</h3>
          </div>
          <span class="badge badge-ok" data-ar="{html.escape(count_ar)}" data-en="{html.escape(count_en)}">{html.escape(count_en)}</span>
        </div>
        <p data-ar="{html.escape(desc_ar)}" data-en="{html.escape(desc_en)}">{html.escape(desc_en)}</p>
        <div class="dir-links">{links_html}</div>
      </div>"""


def build_overview_page(systems: list, meta: dict) -> None:
    counts = live_counts()
    gen_css, gen_html, gen_js = generator_assets(systems)

    cat_counts = {c["slug"]: sum(1 for s in systems if c["slug"] in s["categories"]) for c in CATEGORIES if c["slug"] != "systems"}

    dir_boxes = "".join([
        _dir_box(
            "palette",
            "الألوان من الطبيعة والتراث",
            "Colour from nature and heritage",
            "36 لوحة · 8 أنماط تخطيط",
            "36 Palettes · 8 Layouts",
            "كل لون من مصدر واحد: مشهد طبيعي أو حقبة أو مدينة أو صورة. كل لوحة معروضة بتخطيطها التراثي (أشرطة، حقل وإطار، أربعة أرباع، ما) وبالنقش الهندسي حيث يخصّها، مع التباين وAPCA بالوضعين.",
            "Every colour from one source: a landscape, an era, a city or a photo. Each palette is shown in the layout its source teaches (bands, field and border, quadrants, ma) and with its geometric tile where it belongs, with WCAG and APCA in both themes.",
            [
                ("palettes.html", "كل اللوحات (36)", "All Palettes (36)", True),
                ("study/index.html", "دراسة اللون", "The colour study", False),
                ("intelligence/geometry.html", "الهندسة والنقش", "Geometry and Ornament", False),
            ],
        ),
        _dir_box(
            "layers",
            "أنظمة التصميم الأصلية",
            "Original Style Systems",
            f"{len(systems)} نظاماً · {len(systems)*5} صفحة",
            f"{len(systems)} Systems · {len(systems)*5} Pages",
            "35 نظام تصميم متعدد الصفحات (5 صفحات حيّة لكل نظام) بدرج قياسات وتصدير CSS و JSON وتايلويند وDESIGN.md ومنصات الجوال وسطح المكتب.",
            "35 original multi-page systems (5 navigable screens each) with a live Spec Drawer, optical math, and instant CSS, JSON, Tailwind, and DESIGN.md export.",
            [
                ("systems.html", f"كل الأنظمة ({len(systems)})", f"All Systems ({len(systems)})", True),
                ("apps.html", f"تطبيقات الجوال ({cat_counts['apps']})", f"Mobile Apps ({cat_counts['apps']})", False),
                ("websites.html", f"المواقع ({cat_counts['websites']})", f"Websites ({cat_counts['websites']})", False),
                ("dashboards.html", f"لوحات التحكم ({cat_counts['dashboards']})", f"Dashboards ({cat_counts['dashboards']})", False),
                ("desktop.html", f"سطح المكتب ({cat_counts['desktop']})", f"Desktop ({cat_counts['desktop']})", False),
                ("components.html", f"المكوّنات ({cat_counts['components']})", f"Components ({cat_counts['components']})", False),
                ("branding-icons.html", f"الهوية ({cat_counts['branding-icons']})", f"Brand & Icons ({cat_counts['branding-icons']})", False),
                ("motion-shaders.html", f"الحركة ({cat_counts['motion-shaders']})", f"Motion ({cat_counts['motion-shaders']})", False),
            ],
        ),
        _dir_box(
            "languages",
            "منتجات عربية أولاً (RTL أصيل)",
            "Arabic-First Native RTL Demos",
            "4 منتجات حيّة",
            "4 Live Products",
            "أربعة تطبيقات صُممت بالعربية من البداية بلا ترجمة فوق تخطيط إنجليزي: خصائص منطقية 100%، عزل <bdi>، تاريخ هجري، وأرقام غربية وهندية متسقة.",
            "Four complete products designed natively in Arabic RTL from scratch: 100% logical CSS, <bdi> bidi isolation, Hijri dates, and Western/Arabic-Indic numerals.",
            [
                ("arabic/index.html", "معرض النماذج العربية", "Open Arabic Hub", True),
                ("arabic/saas-dashboard.html", "لوحة اشتراكات (مِرصاد)", "SaaS (Mirsad)", False),
                ("arabic/gov-service.html", "تجديد الهوية الحكومي", "E-Gov ID Renewal", False),
                ("arabic/store.html", "متجر الضيافة (دكّان)", "Store (Dukkan)", False),
                ("arabic/prayer-adhkar.html", "مواقيت الصلاة (سكينة)", "Prayer (Sakina)", False),
            ],
        ),
        _dir_box(
            "layout-grid",
            "مكتبة الأنماط ومعرض الأيقونات",
            "Pattern Library & Icon Set",
            f"11 صفحة · {counts['icons']} أيقونة",
            f"11 Pages · {counts['icons']} Icons",
            "حالات الشاشة الست، 9 شاشات شائعة، 12 شكل صفحة هبوط، إطارات أجهزة، لقطات متجر 1320×2868، رسوم بيانية آمنة لعمى الألوان، نوافذ أصلية، وتلفاز.",
            "6 screen states, 9 common screens, 12 landing layouts, CSS device frames, 1320×2868 store shots, colour-blind-safe charts, native overlays, TV D-pad, and 277 Lucide icons.",
            [
                ("library/index.html", "كل صفحات المكتبة", "Open Library", True),
                ("library/states.html", "الحالات الست", "States", False),
                ("library/screens.html", "9 شاشات شائعة", "Screens", False),
                ("library/landing.html", "12 صفحة هبوط", "Landing", False),
                ("library/overlays.html", "نوافذ أصلية", "Overlays", False),
                ("library/charts.html", "المخططات", "Charts", False),
                ("library/tv.html", "شاشة التلفاز", "TV Focus", False),
                ("library/icons.html", f"{counts['icons']} أيقونة", f"{counts['icons']} Icons", False),
            ],
        ),
        _dir_box(
            "globe",
            "ذكاء التصميم وقاعدة المواقع",
            "Design Intelligence Database",
            f"{counts['sites']} موقعاً · {counts['measured']} مقيساً",
            f"{counts['sites']} Sites · {counts['measured']} Measured",
            f"{counts['sites']} موقعاً حقيقياً في {counts['sectors']} قطاعاً ({counts['npm_measured']} من حزم npm مقفلة + {counts['live_measured']} من قياسات CSS حيّة عبر المتصفح) مع درجات ثقة شفافة ومستكشفات ألوان وخطوط ومقارنة.",
            f"{counts['sites']} real websites across {counts['sectors']} sectors ({counts['npm_measured']} locked npm packages + {counts['live_measured']} live browser CSS measurements) with colour, type, geometry, motion, galleries, compare, and per-site reports.",
            [
                ("intelligence/index.html", "مركز ذكاء التصميم", "Intelligence Hub", True),
                ("intelligence/directory.html", f"الدليل ({counts['sites']})", f"Directory ({counts['sites']})", False),
                ("intelligence/industries.html", f"{counts['sectors']} قطاعاً", f"{counts['sectors']} Sectors", False),
                ("intelligence/systems.html", f"المقيسة ({counts['measured']})", f"Measured ({counts['measured']})", False),
                ("intelligence/colors.html", "الألوان", "Colours", False),
                ("intelligence/type.html", "الخطوط", "Typography", False),
                ("intelligence/geometry.html", "الهندسة", "Geometry", False),
                ("intelligence/galleries.html", "المعارض", "Galleries", False),
                ("intelligence/compare.html", "المقارنة", "Compare", False),
                ("intelligence/reports.html", "التقارير", "Reports", False),
            ],
        ),
        _dir_box(
            "sparkles",
            "مولّد التصاميم وتصدير الرموز",
            "Multi-Page Generator & Exporters",
            "4 صفحات · 8 صيغ تصدير",
            "4 Pages · 8 Export Formats",
            "خصص نظاماً حياً من 4 صفحات مباشرة هنا أو بملء الشاشة، وصدّر الرموز لـ HTML و CSS :root و W3C DTCG JSON و Tailwind 4 و Flutter و Qt QSS و Compose و SwiftUI و DESIGN.md.",
            "Customize a live 4-page starter right below or full-screen, and export tokens for HTML, CSS :root, W3C DTCG JSON, Tailwind 4, Flutter, Qt QSS, Jetpack Compose, SwiftUI, and DESIGN.md.",
            [
                ("#generator", "تشغيل المولّد هنا", "Use Generator Below", True),
                ("generator.html", "فتح بملء الشاشة", "Full-Screen Workspace", False),
            ],
        ),
        _dir_box(
            "shield-check",
            "أدوات الوكيل والأوامر والفاحص الحتمي",
            "CLI Toolkit, 12 Commands & Auditor",
            f"{RULE_COUNT} قاعدة · 12 أمراً · {REF_COUNT} مرجعاً",
            f"{RULE_COUNT} Rules · 12 Commands · {REF_COUNT} Refs",
            f"فاحص validate_ui.py بـ{RULE_COUNT} قاعدة (تباين WCAG و APCA، RTL، أهداف اللمس، zoom الجوال، a11y، 60/30/10، حجم العربي، التوقيع وضد التشابه)، مولّد الألوان palette.py وباليتات التراث heritage_palette.py، مستخرج CSS، وموجز القطاع sector_brief.py --remix، و12 أمر مراجعة.",
            f"Deterministic {RULE_COUNT}-rule auditor (DC-001..DC-{RULE_COUNT:03d}: WCAG/APCA, RTL, tap targets, iOS zoom, a11y, 60/30/10, Arabic size, signature and anti-sameness), OKLCH palette solver, CSS token extractor, sector brief + remix generator, and 12 review commands.",
            [
                ("#catalog-index", "جدول المكونات الكامل", "Full Component Index", True),
                ("library/icons.html", "بحث الأيقونات", "Icon Explorer", False),
                ("intelligence/reports.html", "تقارير الفحص", "Site Reports", False),
            ],
        ),
    ])

    arabic_cards = arabic_demos.render_arabic_cards(href_prefix="arabic/", default_lang="en")
    sys_cards = "\n".join(render_system_card(s, eager=(i < 6)) for i, s in enumerate(systems))

    cat_chips = [
        f'<button type="button" class="filter-chip is-active" data-cat-chip="all" aria-pressed="true" onclick="setOverviewCat(\'all\')" data-ar="الكل ({len(systems)})" data-en="All ({len(systems)})">All ({len(systems)})</button>'
    ]
    for c in CATEGORIES:
        if c["slug"] == "systems":
            continue
        cnt = cat_counts[c["slug"]]
        cat_chips.append(
            f'<button type="button" class="filter-chip" data-cat-chip="{c["slug"]}" aria-pressed="false" onclick="setOverviewCat(\'{c["slug"]}\')" data-ar="{html.escape(c["ar"])} ({cnt})" data-en="{html.escape(c["en"])} ({cnt})">{html.escape(c["en"])} ({cnt})</button>'
        )

    index_rows = [
        ("أنظمة التصميم متعددة الصفحات", "Multi-Page Style Systems", f"{len(systems)} systems · {len(systems)*5} pages", "systems.html", "apps, websites, dashboards, desktop, components, branding-icons, motion-shaders"),
        ("المنتجات العربية أولاً (RTL)", "Arabic-First Native Products", "4 apps · Light & Dark", "arabic/index.html", "saas-dashboard, gov-service, store, prayer-adhkar"),
        ("مولّد التصاميم وتصدير الرموز", "Design Generator & Token Exporter", "4 live pages · 8 formats", "generator.html", "HTML, CSS :root, DTCG JSON, Tailwind 4, Flutter, Qt QSS, Compose, SwiftUI, DESIGN.md"),
        ("مكتبة الأنماط ومعرض الأيقونات", "Pattern Library & Lucide Icons", f"11 pages · {counts['icons']} icons", "library/index.html", "states, screens, landing, frames, store-shot, charts, desktop, overlays, tv, icons"),
        ("ذكاء التصميم وقاعدة المواقع", "Design Intelligence Database", f"{counts['sites']} sites · {counts['measured']} measured · {counts['sectors']} sectors", "intelligence/index.html", "directory, industries, systems, colors, type, geometry, components, motion, galleries, compare, reports"),
        ("المراجع والأوامر والفاحص الحتمي", "References, Commands & Auditor", f"{REF_COUNT} refs · 12 commands · {RULE_COUNT} rules", "intelligence/reports.html", "validate_ui.py, sitedb.py, sector_brief.py, palette.py, heritage_palette.py, arabic_size.py, icon_colors.py, extract_tokens.py, export_tokens.py, export_design_md.py, generate_design_board.py"),
    ]
    rows_html = "".join(
        f'<tr><td><a href="{html.escape(href)}" data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">{html.escape(en)}</a></td>'
        f'<td class="mono">{html.escape(metric)}</td><td class="muted">{html.escape(contents)}</td></tr>'
        for ar, en, metric, href, contents in index_rows
    )

    ph_ar = f"ابحث في {len(systems)} نظام تصميم متعدد الصفحات (مثلاً: جوال، داكن، لوحة، تحريري، زجاجي)..."
    ph_en = f"Search {len(systems)} multi-page design systems (e.g., mobile, SaaS, terminal, editorial, glass, dark)..."

    body = f"""
    <section aria-labelledby="dirHeading">
      <h2 class="section-title" id="dirHeading" style="margin-block-start:0;padding-block-start:0;border-block-start:0">
        <span data-ar="الفهرس الشامل لكل ما تحتويه مهارة design-craft" data-en="Complete Visual Directory — Everything Inside design-craft">Complete Visual Directory — Everything Inside design-craft</span>
        <span class="count" data-ar="6 أقسام رئيسية · كل الصفحات والأدوات" data-en="6 pillars · every page &amp; tool">6 pillars · every page &amp; tool</span>
      </h2>
      <div class="dir-grid">{dir_boxes}</div>
    </section>
{sites_page.home_band(sites_page.load_specs())}

    <section id="generator" aria-labelledby="genHeading" style="scroll-margin-block-start:128px">
      <h2 class="section-title" id="genHeading">
        <span data-ar="مولّد التصاميم متعدد الصفحات وتصدير الرموز (مباشرة داخل النظرة العامة)" data-en="Multi-Page Design Generator &amp; Token Exporter">Multi-Page Design Generator &amp; Token Exporter</span>
        <a class="count" href="generator.html" data-ar="فتح بملء الشاشة ↗" data-en="Open Full Screen ↗">Open Full Screen ↗</a>
      </h2>
      {gen_html}
    </section>

    <section aria-labelledby="arabicHeading">
      <h2 class="section-title" id="arabicHeading">
        <span data-ar="المنتجات العربية أولاً (RTL أصيل من الجذور · نفس تنسيق البطاقات)" data-en="Arabic-First Native RTL Product Demos (4 Live Apps)">Arabic-First Native RTL Product Demos (4 Live Apps)</span>
        <a class="count" href="arabic/index.html" data-ar="فتح صفحة النماذج العربية ↗" data-en="Open Arabic-First Tab ↗">Open Arabic-First Tab ↗</a>
      </h2>
      <div class="systems-grid">{arabic_cards}</div>
    </section>

    <section id="systems-catalog" aria-labelledby="sysHeading" style="scroll-margin-block-start:128px">
      <h2 class="section-title" id="sysHeading">
        <span data-ar="أنظمة التصميم الكاملة متعددة الصفحات (35 نظاماً · 175 صفحة حيّة)" data-en="Complete Multi-Page Interactive Design Systems (35 Systems · 175 Live Pages)">Complete Multi-Page Interactive Design Systems (35 Systems · 175 Live Pages)</span>
        <span class="count" id="sysCountLbl">{len(systems)} systems · {len(systems) * 5} live pages</span>
      </h2>
      <div class="chip-row" role="group" aria-label="Filter by category" data-ar-label="تصفية حسب الفئة" data-en-label="Filter by category">
        {"".join(cat_chips)}
      </div>
      <div class="filter-row">
        <input id="searchBox" class="search-input" type="search" placeholder="{html.escape(ph_en)}" aria-label="{html.escape(ph_en)}" data-ph-ar="{html.escape(ph_ar)}" data-ph-en="{html.escape(ph_en)}" oninput="filterSystems()">
        <select id="modeFilter" class="field mode-select" onchange="filterSystems()" aria-label="Filter by theme mode" data-ar-label="تصفية حسب نمط الإضاءة" data-en-label="Filter by theme mode">
          <option value="all" data-ar="كل الأنماط" data-en="All Modes">All Modes</option>
          <option value="light" data-ar="النمط الفاتح" data-en="Light Mode">Light Mode</option>
          <option value="dark" data-ar="النمط الداكن" data-en="Dark Mode">Dark Mode</option>
        </select>
      </div>
      <div class="systems-grid">{sys_cards}</div>
    </section>

    <section id="catalog-index" aria-labelledby="idxHeading" style="scroll-margin-block-start:128px">
      <h2 class="section-title" id="idxHeading">
        <span data-ar="خريطة الصفحات والمكونات والأدوات الكاملة" data-en="Complete Pages, Components &amp; Tooling Map">Complete Pages, Components &amp; Tooling Map</span>
        <span class="count" data-ar="مرجع سريع" data-en="Quick Index">Quick Index</span>
      </h2>
      <div class="table-wrap">
        <table class="index-table">
          <thead>
            <tr>
              <th scope="col" data-ar="القسم" data-en="Section">Section</th>
              <th scope="col" data-ar="المحتوى والأرقام" data-en="Coverage">Coverage</th>
              <th scope="col" data-ar="الصفحات والأدوات المتضمنة" data-en="Included Pages &amp; Modules">Included Pages &amp; Modules</th>
            </tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
      </div>
    </section>
    """

    overview_js = gen_js + f"""
    let activeOverviewCat = 'all';
    let lastSysShown = {len(systems)};
    function setOverviewCat(cat) {{
      activeOverviewCat = cat;
      document.querySelectorAll('[data-cat-chip]').forEach(btn => {{
        const on = btn.getAttribute('data-cat-chip') === cat;
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        btn.classList.toggle('is-active', on);
      }});
      filterSystems();
    }}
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
      document.querySelectorAll('#systems-catalog [data-sys-search]').forEach(card => {{
        const hay = card.getAttribute('data-sys-search').toLowerCase();
        const cm = card.getAttribute('data-sys-mode') || 'all';
        const cats = (card.getAttribute('data-sys-cats') || '').split(' ');
        const ok = (!q || hay.includes(q)) && (mode === 'all' || cm === mode) && (activeOverviewCat === 'all' || cats.includes(activeOverviewCat));
        card.style.display = ok ? '' : 'none';
        if (ok) shown++;
      }});
      lastSysShown = shown;
      updateSysCountLabel();
    }}
    window.onDcLangChange = (lang) => {{
      syncGenLang(lang);
      updateSysCountLabel();
    }};
    updateSysCountLabel();
    """

    stats = render_stat_chips(
        [
            ("أنظمة التصميم الحيّة", "Multi-Page Systems", f"{len(systems)} × 5 = {len(systems)*5}p", f"{len(systems)} نظاماً ({len(systems)*5} صفحة)"),
            ("عربي · أنماط · أيقونات", "Arabic · Patterns · Icons", f"4 · 11 · {counts['icons']}", None),
            ("المواقع المرجعية المقيسة", "Reference Sites", f"{counts['sites']} ({counts['measured']} measured)", f"{counts['sites']} موقعاً ({counts['measured']} مقيساً)"),
            ("الأوامر والفاحص", "Commands & Auditor", f"12 cmds · {RULE_COUNT} rules", f"12 أمراً · {RULE_COUNT} قاعدة"),
        ],
        default_lang="en",
    )

    hero_h1 = '<span data-ar="منصة " data-en="The ">The </span><span class="sel-frame" data-ar="هندسة التصميم" data-en="design-craft">design-craft</span><span data-ar=" الكاملة للواجهات" data-en=" Design Engineering Hub"> Design Engineering Hub</span>'
    hero_cta = (
        '<div class="hero-actions">'
        '<a class="btn btn-primary" href="#generator" data-ar="تشغيل مولّد التصاميم" data-en="Launch Design Generator">Launch Design Generator</a>'
        f'<a class="btn" href="intelligence/index.html" data-ar="ذكاء التصميم ({counts["sites"]} موقعاً · {counts["measured"]} مقيساً)" data-en="Design Intelligence ({counts["sites"]} Sites · {counts["measured"]} Measured)">Design Intelligence ({counts["sites"]} Sites · {counts["measured"]} Measured)</a>'
        '<a class="btn" href="arabic/index.html" data-ar="النماذج العربية (4)" data-en="Arabic-First Demos (4)">Arabic-First Demos (4)</a>'
        f'<a class="btn" href="library/index.html" data-ar="مكتبة الأنماط و{counts["icons"]} أيقونة" data-en="Patterns &amp; {counts["icons"]} Icons">Patterns &amp; {counts["icons"]} Icons</a>'
        "</div>"
    )
    desc_ar = (
        f"الفهرس الكامل لمهارة design-craft: {len(systems)} نظام تصميم أصلي متعدد الصفحات ({len(systems)*5} صفحة حيّة)، "
        f"4 منتجات عربية أولاً، 11 صفحة أنماط و{counts['icons']} أيقونة Lucide، قاعدة بيانات {counts['sites']} موقعاً حقيقياً "
        f"({counts['measured']} مقيساً في {counts['sectors']} قطاعاً)، مولّد تصاميم وتصدير 8 صيغ، 12 أمر مراجعة، وفاحص حتمي من {RULE_COUNT} قاعدة."
    )
    desc_en = (
        f"Complete showcase & catalog for design-craft: {len(systems)} original multi-page design systems ({len(systems)*5} live pages), "
        f"4 native Arabic-first products, 11 pattern pages & {counts['icons']} RTL-aware Lucide icons, {counts['sites']} real reference sites "
        f"({counts['measured']} measured across {counts['sectors']} sectors), interactive 4-page generator, 8 export formats, 12 review commands, and a {RULE_COUNT}-rule auditor."
    )
    out_html = render_shell(
        title_ar="نظرة عامة والفهرس الشامل",
        title_en="Overview & Complete Catalog",
        desc_ar=desc_ar,
        desc_en=desc_en,
        active_slug="index",
        body_html=body,
        default_lang="en",
        eyebrow_ar=f"مهارة هندسة التصميم v1.7 · {len(systems)} نظاماً · {counts['sites']} موقعاً ({counts['measured']} مقيساً) · {counts['icons']} أيقونة",
        eyebrow_en=f"DESIGN ENGINEERING SKILL v1.7 · {len(systems)} SYSTEMS · {counts['sites']} SITES ({counts['measured']} MEASURED) · {counts['icons']} ICONS",
        hero_h1_html=hero_h1,
        hero_cta_html=hero_cta,
        stats_html=stats,
        extra_css=gen_css + sites_page.CSS,
        extra_js=overview_js,
        include_modal=True,
        foot_ar=f"design-craft v1.7 — {len(systems)} نظاماً ({len(systems)*5} صفحة) · 4 منتجات عربية · 11 صفحة أنماط · {counts['sites']} موقعاً · رخصة MIT.",
        foot_en=f"design-craft v1.7 — {len(systems)} systems ({len(systems)*5} pages) · 4 Arabic demos · 11 pattern pages · {counts['sites']} sites · MIT License.",
        sys_count=meta["sys_count"],
    )
    (SHOWCASE / "index.html").write_text(out_html, encoding="utf-8", newline="\n")


HUB_CSS = """
.sys-brief { color: var(--ink); font-size: 13.5px; margin: 6px 0 0; }
.kind-band { padding-block: 22px; border-block-start: 1px solid var(--line); }
.kind-title { font-family: var(--font-display); font-size: 20px; margin: 0 0 14px; display: flex; gap: 10px; align-items: baseline; }
.kind-title .num { color: var(--muted); font-size: 14px; font-family: var(--font-mono); }
/* Each hub frames its demos as what they are: phones, browser windows, app windows or specimen sheets */
.frames-phone { grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); }
.frames-phone .live-frame-wrap { aspect-ratio: 3 / 4; }
.frames-browser { grid-template-columns: 1fr; }
.frames-browser .sys-card { display: grid; grid-template-columns: 2fr 1fr; }
.frames-browser .live-frame-wrap { aspect-ratio: 16 / 9; border-block-end: 0; border-inline-end: 1px solid var(--line); padding-block-start: 30px; }
.frames-window { grid-template-columns: repeat(auto-fill, minmax(440px, 1fr)); }
.frames-window .live-frame-wrap { aspect-ratio: 16 / 10; padding-block-start: 26px; }
.frames-sheet { grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); }
.frames-sheet .live-frame-wrap { aspect-ratio: 1 / 1; }
.frame-chrome { position: absolute; inset-inline: 0; inset-block-start: 0; z-index: 2; display: flex; gap: 6px; align-items: center;
  block-size: 30px; padding-inline: 12px; background: var(--surface); border-block-end: 1px solid var(--line); font-size: 11px; color: var(--muted); }
.frames-window .frame-chrome { block-size: 26px; justify-content: center; }
.frame-chrome .dot { inline-size: 9px; block-size: 9px; border-radius: 50%; background: var(--line-strong); }
.frame-chrome b { font-weight: 500; font-family: var(--font-mono); margin-inline-start: 8px; }
.frames-browser .live-frame-wrap iframe, .frames-window .live-frame-wrap iframe { inset-block-start: var(--chrome, 30px); }
.frames-window .live-frame-wrap iframe { --chrome: 26px; }
@media (max-width: 860px) { .frames-browser .sys-card { grid-template-columns: 1fr; } .frames-window { grid-template-columns: 1fr; } }
"""

# Fit each preview to its frame: the demo renders at a desktop or phone width, scaled to the frame's width.
FRAME_FIT_JS = """
(function () {
  const widthOf = (wrap) => wrap.classList.contains('frame-phone') ? 820 : wrap.classList.contains('frame-sheet') ? 1000 :
    wrap.classList.contains('frame-browser') ? 1440 : 1280;
  function fit() {
    document.querySelectorAll('.live-frame-wrap[class*="frame-"]').forEach(wrap => {
      const f = wrap.querySelector('iframe');
      if (!f) return;
      const w = widthOf(wrap), s = wrap.clientWidth / w;
      const chrome = wrap.querySelector('.frame-chrome');
      const top = chrome ? chrome.offsetHeight : 0;
      f.style.inlineSize = w + 'px';
      f.style.blockSize = Math.ceil((wrap.clientHeight - top) / s) + 'px';
      f.style.transform = 'scale(' + s + ')';
    });
  }
  fit();
  window.addEventListener('resize', fit);
})();
"""


def build_category_pages(systems: list, meta: dict) -> None:
    counts = live_counts()
    for c in CATEGORIES:
        slug = c["slug"]
        matched_sys = systems if slug == "systems" else [s for s in systems if slug in s["categories"]]
        frame = HUB_FRAME.get(slug, "")
        if slug == "systems":
            bands = []
            for kind, (k_ar, k_en) in KIND_NAMES.items():
                group = [s for s in matched_sys if BRIEFS.get(s["id"], {}).get("kind") == kind]
                if not group:
                    continue
                kf = FRAME_OF_KIND[kind]
                cards_k = "\n".join(render_system_card(s, eager=False, frame=kf) for s in group)
                bands.append(f'<section class="kind-band" aria-labelledby="kind-{kind}"><h3 id="kind-{kind}" class="kind-title">'
                             f'<span data-ar="{html.escape(k_ar)}" data-en="{html.escape(k_en)}">{html.escape(k_en)}</span>'
                             f' <span class="num">{len(group)}</span></h3><div class="systems-grid frames-{kf}">{cards_k}</div></section>')
            sys_cards = "".join(bands)
        else:
            sys_cards = "\n".join(render_system_card(s, eager=(i < 6), frame=frame) for i, s in enumerate(matched_sys))
        ph_ar = f"ابحث في {len(matched_sys)} نظام تصميم متعدد الصفحات (مثلاً: جوال، داكن، لوحة، تحريري، زجاجي)..."
        ph_en = f"Search {len(matched_sys)} multi-page design systems (e.g., mobile, SaaS, terminal, editorial, glass, dark)..."

        body = f"""
        <div class="filter-row">
          <input id="searchBox" class="search-input" type="search" placeholder="{html.escape(ph_en)}" aria-label="{html.escape(ph_en)}" data-ph-ar="{html.escape(ph_ar)}" data-ph-en="{html.escape(ph_en)}" oninput="filterSystems()">
          <select id="modeFilter" class="field mode-select" onchange="filterSystems()" aria-label="Filter by theme mode" data-ar-label="تصفية حسب نمط الإضاءة" data-en-label="Filter by theme mode">
            <option value="all" data-ar="كل الأنماط" data-en="All Modes">All Modes</option>
            <option value="light" data-ar="النمط الفاتح" data-en="Light Mode">Light Mode</option>
            <option value="dark" data-ar="النمط الداكن" data-en="Dark Mode">Dark Mode</option>
          </select>
        </div>

        <h2 class="section-title" style="margin-block-start:12px">
          <span data-ar="أنظمة التصميم الكاملة متعددة الصفحات (5 صفحات لكل نظام + درج القياسات + تصدير)" data-en="Complete Multi-Page Interactive Design Systems (5 Pages Each + Spec Drawer + Export)">Complete Multi-Page Interactive Design Systems (5 Pages Each + Spec Drawer + Export)</span>
          <span class="count" id="sysCountLbl">{len(matched_sys)} systems · {len(matched_sys) * 5} live pages</span>
        </h2>
        <section class="{"kind-bands" if slug == "systems" else "systems-grid frames-" + frame}" aria-label="Design systems" data-ar-label="أنظمة التصميم" data-en-label="Design systems">{sys_cards}</section>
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

        light_n = sum(1 for s in matched_sys if s["mode"] != "dark")
        dark_n = sum(1 for s in matched_sys if s["mode"] == "dark")
        stats = render_stat_chips(
            [
                ("تصاميم متعددة الصفحات", "Multi-Page Systems", f"{len(matched_sys)} × 5 = {len(matched_sys)*5}p", f"{len(matched_sys)} × 5 ({len(matched_sys)*5} صفحة)"),
                ("فاتح · داكن", "Light · Dark", f"{light_n} · {dark_n}", None),
                ("تباين النصوص", "Text Contrast", "WCAG AA · APCA", None),
            ],
            default_lang="en",
        )
        sub_nav = render_sub_nav(
            STYLE_SUB_TABS,
            f"{slug}.html",
            aria_en="Style system categories",
            aria_ar="تصنيفات أنظمة التصميم",
            default_lang="en",
        )
        out_html = render_shell(
            title_ar=c["ar"],
            title_en=c["en"],
            desc_ar=c["desc_ar"],
            desc_en=c["desc_en"],
            active_slug=slug,
            body_html=body,
            default_lang="en",
            eyebrow_ar=f"أنظمة التصميم الأصلية · {meta['sys_count']} نظاماً · {meta['sys_count']*5} صفحة تفاعلية",
            eyebrow_en=f"ORIGINAL STYLE SYSTEMS · {meta['sys_count']} SYSTEMS · {meta['sys_count']*5} LIVE PAGES",
            stats_html=stats,
            sub_nav_html=sub_nav,
            extra_js=filter_js + FRAME_FIT_JS,
            extra_css=HUB_CSS,
            include_modal=True,
            foot_ar=f"design-craft — {meta['sys_count']} نظام تصميم أصلي ({meta['sys_count']*5} صفحة تفاعلية) · {counts['sites']} موقعاً مرجعياً · رخصة MIT.",
            foot_en=f"design-craft — {meta['sys_count']} original multi-page systems ({meta['sys_count']*5} interactive pages) · {counts['sites']} reference sites · MIT License.",
            sys_count=meta["sys_count"],
        )
        (SHOWCASE / f"{slug}.html").write_text(out_html, encoding="utf-8", newline="\n")


def build_generator_page(systems: list, meta: dict) -> None:
    gen_css, gen_html, gen_js = generator_assets(systems)
    gen_js += "\nwindow.onDcLangChange = (lang) => syncGenLang(lang);\n"

    stats = render_stat_chips(
        [
            ("نظام متعدد الصفحات", "Multi-Page Systems", str(len(systems)), None),
            ("صفحة ويب · رموز · تايلويند · أنماط", "HTML · JSON · Tailwind · CSS", "4 Live Exports", "4 صيغ فورية"),
            ("تصدير المنصات عبر CLI", "CLI Platform Exports", "Flutter · Qt · Compose · SwiftUI", None),
        ],
        default_lang="en",
    )
    out = render_shell(
        title_ar="مولّد التصاميم متعدد الصفحات والتصدير الفوري",
        title_en="Multi-Page Design Generator & Token Exporter",
        desc_ar=f"ولّد تصميماً كاملاً متعدد الصفحات (4 صفحات قابلة للتنقل) من أي نظام من الـ {len(systems)} نظاماً، وصدّره فوراً كصفحة ويب أو رموز تصميم JSON أو إعدادات تايلويند أو أنماط CSS (ومتوفر أيضاً مباشرة داخل تبويب النظرة العامة).",
        desc_en=f"Generate complete 4-page navigable designs from any of the {len(systems)} systems and export immediately as HTML, design-token JSON, Tailwind, or CSS (also embedded directly inside the Overview tab).",
        active_slug="generator",
        body_html=gen_html,
        default_lang="en",
        eyebrow_ar=f"مولّد التصاميم التفاعلي · {len(systems)} نظاماً أساسياً · 8 صيغ تصدير",
        eyebrow_en=f"INTERACTIVE STARTER GENERATOR · {len(systems)} BASE SYSTEMS · 8 EXPORT FORMATS",
        stats_html=stats,
        extra_css=gen_css,
        extra_js=gen_js,
        include_modal=True,
        sys_count=meta["sys_count"],
    )
    (SHOWCASE / "generator.html").write_text(out, encoding="utf-8", newline="\n")


def main() -> None:
    systems = json.loads((REFS / "catalog-data.json").read_text(encoding="utf-8"))
    demo_count = full_demos.generate_all_demos(systems, SHOWCASE / "demos")
    arabic_count = arabic_demos.generate_all()
    library_count = library_pages.generate_all()
    intelligence_count = intelligence_pages.generate_all()
    meta = {"sys_count": len(systems)}
    build_overview_page(systems, meta)
    build_category_pages(systems, meta)
    build_generator_page(systems, meta)
    palette_count = palette_gallery.generate(SHOWCASE / "palettes.html")
    study_count = study_pages.generate(SHOWCASE / "study")
    sites_count = sites_page.generate(SHOWCASE / "sites.html")
    print(
        f"design-craft showcase built:\n"
        f"  - {demo_count} multi-page interactive demos ({demo_count * 5} live pages) in {SHOWCASE / 'demos'}\n"
        f"  - Overview + {len(CATEGORIES)} style-system pages + standalone generator in {SHOWCASE}\n"
        f"  - {arabic_count} Arabic-first demos (+ unified hub) in {SHOWCASE / 'arabic'}\n"
        f"  - {library_count} pattern-library pages in {SHOWCASE / 'library'}\n"
        f"  - {intelligence_count} design-intelligence pages in {SHOWCASE / 'intelligence'}\n"
        f"  - Palette gallery ({palette_count} palettes) in {SHOWCASE / 'palettes.html'}\n"
        f"  - Colour study ({study_count} chapters) in {SHOWCASE / 'study'}"
    )


if __name__ == "__main__":
    main()
