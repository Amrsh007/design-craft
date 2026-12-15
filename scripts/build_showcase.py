#!/usr/bin/env python3
"""
Builds the design-craft showcase:
  - 35 original multi-page interactive designs (5 navigable pages each = 175 pages) in `showcase/demos/`
  - 8 category pages (overview + 7 categories), every design rendered live from its own tokens
  - Multi-Page Design Generator & Exporter (`generator.html`: HTML, CSS, Tailwind config, design-token JSON)
  - Arabic / English switching and Light / Dark theme sync across all pages, controls, options and demos
  - Arabic-first hub + 4 Arabic-first product demos in `showcase/arabic/` (written by `arabic_demos.py`)
  - 11 pattern-library pages and icon gallery in `showcase/library/` (written by `library_pages.py`)
  - 12 design-intelligence pages in `showcase/intelligence/` (written by `intelligence_pages.py`)

Everything is generated from `references/catalog-data.json` and `data/`; no external images or media are used.
Usage:
  python3 scripts/build_showcase.py
"""

import html
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import arabic_demos  # noqa: E402
import full_demos  # noqa: E402
import intelligence_pages  # noqa: E402
import library_pages  # noqa: E402
from font_links import font_href  # noqa: E402
from showcase_shell import CATEGORIES, render_shell, render_stat_chips  # noqa: E402

SKILL_ROOT = SCRIPT_DIR.parent
REFS = SKILL_ROOT / "references"
SHOWCASE = SKILL_ROOT / "showcase"
SHOWCASE.mkdir(parents=True, exist_ok=True)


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

    search_blob = f"{sys_obj['name_en']} {sys_obj['name_ar']} {' '.join(sys_obj['tags'])} {sys_obj['mode']} {' '.join(sys_obj['categories'])}"
    eng_ar = f"الشبكة {eng['base_grid_px']} بكسل · الزوايا {eng['outer_radius_px']}←{eng['inner_radius_px']} بكسل · اللمس ≥{eng['min_tap_target_px']} بكسل · {eng['motion']['hover_ms']} م.ث"
    eng_en = f"Grid {eng['base_grid_px']}px · R {eng['outer_radius_px']}→{eng['inner_radius_px']}px · Tap ≥{eng['min_tap_target_px']}px · {eng['motion']['hover_ms']}ms"
    open_call = html.escape(f"openFullDemo({url_js}, {title_ar_js}, {title_en_js})", quote=True)
    css_call = html.escape(
        f"copyText({css_js}, {json.dumps('تم نسخ رموز الأنماط!', ensure_ascii=False)}, {json.dumps('CSS Tokens copied!')})",
        quote=True,
    )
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


def build_category_pages(systems: list, meta: dict):
    extra_css = """
    select.mode-select { min-inline-size: 150px; flex: 0 0 auto; inline-size: auto; cursor: pointer; }
    """
    for c in CATEGORIES:
        slug = c["slug"]
        matched_sys = systems if slug == "index" else [s for s in systems if slug in s["categories"]]
        sys_cards = "\n".join(render_system_card(s) for s in matched_sys)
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

        desc_ar = c["desc_ar"]
        desc_en = c["desc_en"]
        hero_h1 = ""
        hero_cta = ""
        if slug == "index":
            desc_ar = f"{meta['sys_count']} نظام تصميم أصلي متعدد الصفحات ({meta['sys_count']*5} صفحة حيّة)، لكل نظام رموزه وقياساته، مع مولّد يصدّر صفحات جاهزة وأنماط CSS وإعدادات تايلويند ورموز JSON."
            desc_en = f"{meta['sys_count']} original multi-page design systems ({meta['sys_count']*5} live pages), each with its own tokens and specs, plus a generator that exports HTML starters, CSS, Tailwind and design-token JSON."
            hero_h1 = '<span data-ar="مكتبة " data-en="The ">The </span><span class="sel-frame" data-ar="هندسة التصميم" data-en="design-craft">design-craft</span><span data-ar=" للأنماط الأصلية" data-en=" Style Library"> Style Library</span>'
            hero_cta = (
                '<div class="hero-actions">'
                '<a class="btn btn-primary" href="generator.html" data-ar="تشغيل مولّد التصاميم" data-en="Launch Design Generator">Launch Design Generator</a>'
                '<a class="btn" href="apps.html" data-ar="تصفّح تطبيقات الجوال" data-en="Browse Mobile Apps">Browse Mobile Apps</a>'
                '<a class="btn" href="intelligence/index.html" data-ar="ذكاء التصميم (100 موقع)" data-en="Design Intelligence (100 Sites)">Design Intelligence (100 Sites)</a>'
                "</div>"
            )

        out_html = render_shell(
            title_ar=c["ar"],
            title_en=c["en"],
            desc_ar=desc_ar,
            desc_en=desc_en,
            active_slug=slug,
            body_html=body,
            default_lang="en",
            eyebrow_ar=f"مهارة هندسة التصميم · {meta['sys_count']} نظاماً · {meta['sys_count']*5} صفحة تفاعلية",
            eyebrow_en=f"DESIGN ENGINEERING AGENT SKILL · {meta['sys_count']} SYSTEMS · {meta['sys_count']*5} LIVE PAGES",
            hero_h1_html=hero_h1,
            hero_cta_html=hero_cta,
            stats_html=stats,
            extra_css=extra_css,
            extra_js=filter_js,
            include_modal=True,
            foot_ar=f"design-craft — {meta['sys_count']} نظام تصميم أصلي ({meta['sys_count']*5} صفحة تفاعلية) · رخصة MIT.",
            foot_en=f"design-craft — {meta['sys_count']} original multi-page systems ({meta['sys_count']*5} interactive pages) · MIT License.",
            sys_count=meta["sys_count"],
        )
        (SHOWCASE / f"{slug}.html").write_text(out_html, encoding="utf-8", newline="\n")


def build_generator_page(systems: list, meta: dict):
    extra_css = """
    .gen-layout { display: grid; grid-template-columns: minmax(290px, 360px) 1fr; gap: 20px; align-items: start; }
    @media (max-width: 920px) { .gen-layout { grid-template-columns: 1fr; } }
    .panel { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius-outer); padding: 18px; display: flex; flex-direction: column; gap: 12px; }
    .form-field { display: flex; flex-direction: column; gap: 5px; }
    .form-field label { font-size: 12px; font-weight: 500; color: var(--muted); }
    .form-field input, .form-field select { min-height: 44px; padding-inline: 12px; border-radius: var(--radius-inner); border: 1px solid var(--line); background: var(--bg); color: var(--ink); font-size: 16px; font-family: var(--font-ui); }
    @media (min-width: 768px) { .form-field input, .form-field select { font-size: 13.5px; } }
    .form-field input[type="color"] { padding: 4px; cursor: pointer; inline-size: 100%; }
    .preview-iframe-shell { border-radius: var(--radius-outer); border: 1px solid var(--line); overflow: hidden; background: var(--surface); }
    .preview-iframe-shell iframe { inline-size: 100%; block-size: 680px; border: 0; display: block; }
    .code-box { background: var(--code-bg); color: var(--code-ink); padding: 16px; border-radius: var(--radius-inner); font-family: var(--font-mono); font-size: 12px; overflow-x: auto; white-space: pre; line-height: 1.55; max-block-size: 280px; }
    .export-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    """

    sys_options = "\n".join(
        f'<option value="{html.escape(s["id"])}" data-ar="{html.escape(s["name_ar"])} ({"داكن" if s["mode"]=="dark" else "فاتح"})" data-en="{html.escape(s["name_en"])} ({s["mode"]})">{html.escape(s["name_en"])} ({s["mode"]})</option>'
        for s in systems
    )

    body = f"""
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
      return `<!DOCTYPE html><html lang="${{isAr?'ar':'en'}}" dir="${{dir}}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${{title}}</title>${{s.font_href ? `<link rel="stylesheet" href="${{s.font_href}}">` : ''}}<style>${{css}}\\n*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font-body);line-height:1.55}}.bar{{position:sticky;top:0;display:flex;gap:10px;align-items:center;justify-content:space-between;padding:10px 20px;background:var(--surface);border-bottom:1px solid var(--line)}}.ptabs{{display:flex;gap:6px;overflow-x:auto;max-width:100%;scrollbar-width:thin;padding-block:2px}}.ptab{{flex:none;white-space:nowrap;min-height:44px;padding:0 12px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--muted);font-weight:600;cursor:pointer}}.ptab.on{{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}}.wrap{{max-width:1080px;margin:0 auto;padding:28px 20px}}.pv{{display:none}}.pv.on{{display:block}}.hero-card,.card{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-card);padding:24px;box-shadow:var(--shadow)}}.hero-card{{margin-bottom:18px}}.g3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}}.row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}.bmain{{min-height:44px;padding:0 20px;border-radius:var(--radius-btn);border:0;background:var(--accent);color:var(--accent-ink);font-weight:700;cursor:pointer}}.bghost{{min-height:44px;padding:0 18px;border-radius:var(--radius-btn);border:1px solid var(--line);background:var(--surface);color:var(--ink);font-weight:600;cursor:pointer}}.pill{{display:inline-block;padding:4px 10px;border-radius:999px;background:color-mix(in srgb,var(--accent) 14%,transparent);font-size:12px;font-weight:700}}.big{{font-size:32px;font-weight:800;margin:8px 0}}.mut{{color:var(--muted)}}.acc{{color:var(--accent)}}.sm{{font-size:12.5px}}.num{{font-variant-numeric:tabular-nums}}.mono{{font-family:ui-monospace,monospace}}:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}@media(hover:hover) and (pointer:fine){{.bmain:hover{{filter:brightness(1.06)}}.bghost:hover{{border-color:var(--accent)}}}}@media(prefers-reduced-motion:reduce){{*{{transition:none!important;animation:none!important}}}}</style></head><body><header class="bar"><strong>${{title}}</strong><div class="ptabs" id="ptabs">${{navBtns}}</div></header>${{p1}}${{p2}}${{p3}}${{p4}}<script>function gp(i){{document.querySelectorAll('.pv').forEach((e,k)=>e.classList.toggle('on',k===i));document.querySelectorAll('.ptab').forEach((e,k)=>e.classList.toggle('on',k===i));}}document.getElementById('ptabs').addEventListener('wheel',function(e){{if(this.scrollWidth>this.clientWidth&&Math.abs(e.deltaY)>Math.abs(e.deltaX)){{e.preventDefault();this.scrollLeft+=(document.documentElement.dir==='rtl'?-1:1)*e.deltaY;}}}},{{passive:false}});<\\/script></body></html>`;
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

    stats = render_stat_chips(
        [
            ("نظام متعدد الصفحات", "Multi-Page Systems", str(len(systems)), None),
            ("صفحة ويب · رموز · تايلويند · أنماط", "HTML · JSON · Tailwind · CSS", "4 Exports", "4 صيغ"),
            ("تداخل الزوايا", "Concentric Radii", "Auto Math", "حساب تلقائي"),
        ],
        default_lang="en",
    )
    out = render_shell(
        title_ar="مولّد التصاميم متعدد الصفحات والتصدير الفوري",
        title_en="Multi-Page Design Generator & Token Exporter",
        desc_ar=f"ولّد تصميماً كاملاً متعدد الصفحات (4 صفحات قابلة للتنقل) من أي نظام من الـ {len(systems)} نظاماً، وصدّره فوراً كصفحة ويب أو رموز تصميم JSON أو إعدادات تايلويند أو أنماط جاهزة.",
        desc_en=f"Generate complete 4-page navigable designs from any of the {len(systems)} systems and export immediately as HTML, design-token JSON, Tailwind, or CSS.",
        active_slug="generator",
        body_html=body,
        default_lang="en",
        eyebrow_ar=f"مولّد التصاميم التفاعلي · {len(systems)} نظاماً أساسياً",
        eyebrow_en=f"INTERACTIVE STARTER GENERATOR · {len(systems)} BASE SYSTEMS",
        stats_html=stats,
        extra_css=extra_css,
        extra_js=gen_js,
        include_modal=True,
        sys_count=meta["sys_count"],
    )
    (SHOWCASE / "generator.html").write_text(out, encoding="utf-8", newline="\n")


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
        f"  - {arabic_count} Arabic-first demos (+ hub) in {SHOWCASE / 'arabic'}\n"
        f"  - {library_count} pattern-library pages in {SHOWCASE / 'library'}\n"
        f"  - {intelligence_count} design-intelligence pages in {SHOWCASE / 'intelligence'}"
    )


if __name__ == "__main__":
    main()
