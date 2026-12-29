#!/usr/bin/env python3
"""
Generates 35 complete, standalone, MULTI-PAGE interactive HTML designs
in `showcase/demos/<id>.html` (5 navigable pages per design = 175 interactive pages),
complete with a built-in Engineering Spec & Measurements Inspector, live Pure AR/EN toggle,
and 1-click Import-Ready Exporters (CSS :root, design-token JSON, Tailwind config).
"""

import html
import re
import json
from pathlib import Path

import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder

from font_links import font_link_tags
from icons import inline_svg
from validate_ui import contrast_ratio, parse_color
import demo_signature
import brief_pages


def _bi(ar: str, en: str, tag: str = "span", cls: str = "", style: str = "", extra: str = "") -> str:
    attrs = [f'data-ar="{html.escape(ar)}"', f'data-en="{html.escape(en)}"']
    if cls:
        attrs.append(f'class="{html.escape(cls)}"')
    if style:
        attrs.append(f'style="{html.escape(style)}"')
    if extra:
        attrs.append(extra)
    return f'<{tag} {" ".join(attrs)}>{html.escape(en)}</{tag}>'


def _ic(name: str, size: int = 18) -> str:
    """Decorative Lucide icon (icons/, ISC) that takes the text colour."""
    return inline_svg(name, size)


def _icon_btn(icon: str, ar: str, en: str, cls: str, onclick: str, style: str = "") -> str:
    """Button with an icon and a label; only the inner span swaps language, so the icon survives."""
    st = f' style="{html.escape(style)}"' if style else ""
    return (f'<button type="button" class="{cls}"{st} onclick="{onclick}">{_ic(icon)}'
            f'{_bi(ar, en)}</button>')


def _split_page_label(raw: str) -> tuple[str, str]:
    if " · " in raw:
        left, right = raw.split(" · ", 1)
        return left.strip(), right.strip()
    return raw.strip(), raw.strip()


def _focus_ring(t: dict) -> str:
    """The accent draws the focus ring unless it is under 3:1 on the page; then the ink does."""
    accent, bg = parse_color(t["--accent"], t), parse_color(t["--bg"], t)
    if accent and bg and contrast_ratio(accent, bg) < 3.0:
        return "var(--ink)"
    return "var(--accent)"


def _base_css(sys_obj: dict) -> str:
    t = sys_obj["tokens"]
    eng = sys_obj.get("engineering", {})
    raw_rad = eng.get("outer_radius_px")
    rad = int(raw_rad) if raw_rad is not None else int("".join(ch for ch in t["--radius-card"] if ch.isdigit()) or "16")
    raw_in = eng.get("inner_radius_px")
    inner = int(raw_in) if raw_in is not None else (0 if rad == 0 else max(4, rad - 8))
    return f"""
    :root {{
      --bg: {t['--bg']};
      --surface: {t['--surface']};
      --ink: {t['--ink']};
      --muted: {t['--muted']};
      --line: {t['--line']};
      --accent: {t['--accent']};
      --accent-ink: {t['--accent-ink']};
      --focus-ring: {_focus_ring(t)};
      --r-card: {rad}px;
      --r-inner: {inner}px;
      --r-btn: {t['--radius-btn']};
      --font-display: {t['--font-display']};
      --font-body: {t['--font-body']};
      --ease: {t['--ease']};
      --shadow: {t['--shadow']};
      --badge-bg: color-mix(in srgb, var(--accent) 14%, transparent);
      --soft-tint: color-mix(in srgb, var(--ink) 5%, transparent);
      --hud-bg: color-mix(in srgb, var(--surface) 92%, transparent);
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      min-height: 100vh;
      min-height: 100dvh;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-body);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    :focus-visible {{ outline: 2px solid var(--focus-ring); outline-offset: 2px; }}
    .num {{ font-variant-numeric: tabular-nums; }}
    .mono {{ font-family: ui-monospace, 'JetBrains Mono', 'IBM Plex Mono', monospace; }}
    .demo-bar {{
      position: sticky; top: 0; z-index: 90;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
      padding: 10px 20px;
      background: var(--hud-bg);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(18px);
    }}
    html.embed-mode .demo-bar, body.embed-mode .demo-bar {{ display: none; }}
    html.embed-mode, body.embed-mode {{ overflow: hidden; }}
    .demo-brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 13px; }}
    .demo-dot {{ width: 10px; height: 10px; border-radius: 999px; background: var(--accent); flex-shrink: 0; }}
    .page-tabs {{ display: flex; flex-wrap: nowrap; gap: 6px; overflow-x: auto; max-inline-size: 100%; scrollbar-width: thin; padding-block: 2px; }}
    .page-tab {{
      flex: none; white-space: nowrap;
      min-height: 44px; padding: 0 13px; border-radius: 999px;
      border: 1px solid var(--line); background: transparent; color: var(--muted);
      font: 600 12px/1 var(--font-body); cursor: pointer;
      transition: background 140ms var(--ease), color 140ms var(--ease), border-color 140ms var(--ease);
    }}
    .page-tab.active {{ background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }}
    .demo-tools {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .tool-btn {{
      min-height: 44px; padding: 0 12px; border-radius: 8px;
      border: 1px solid var(--line); background: var(--surface); color: var(--ink);
      font: 600 12px/1 var(--font-body); cursor: pointer;
      transition: border-color 140ms var(--ease), transform 140ms var(--ease);
    }}
    .tool-btn:active {{ transform: scale(0.96); }}
    .icon {{ flex-shrink: 0; vertical-align: -0.2em; }}
    [dir="rtl"] .icon--mirror {{ transform: scaleX(-1); }}
    .tool-btn, .page-tab, .tab-item {{ display: inline-flex; align-items: center; gap: 6px; }}
    .tab-bar {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-top: 14px; padding-top: 6px; border-top: 1px solid var(--line); }}
    .tab-item {{
      flex-direction: column; justify-content: center; gap: 3px; min-height: 48px; border: 0; background: none;
      color: var(--muted); font: 700 11px/1.1 var(--font-body); cursor: pointer; border-radius: 10px;
    }}
    .tab-item[aria-current="page"] {{ color: var(--accent-text, var(--accent)); }}
    .icon-row {{ display: flex; align-items: end; gap: 18px; color: var(--ink); }}
    .icon-row figure {{ margin: 0; display: grid; justify-items: center; gap: 6px; font: 600 11px/1 var(--font-body); color: var(--muted); }}
    .page-view {{ display: none; }}
    .page-view.active {{ display: block; animation: dcFade 220ms var(--ease); }}
    @keyframes dcFade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}

    .btn-main {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      min-height: 44px; padding: 0 22px; border-radius: var(--r-btn);
      background: var(--accent); color: var(--accent-ink); border: 1px solid transparent;
      font: 600 14px/1 var(--font-body); cursor: pointer; text-decoration: none;
      transition: transform 160ms var(--ease), filter 160ms var(--ease);
    }}
    .btn-main:active {{ transform: scale(0.96); }}
    .btn-ghost {{
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      min-height: 44px; padding: 0 18px; border-radius: var(--r-btn);
      background: var(--surface); color: var(--ink); border: 1px solid var(--line);
      font: 600 14px/1 var(--font-body); cursor: pointer; text-decoration: none;
      transition: transform 160ms var(--ease), border-color 160ms var(--ease);
    }}
    .btn-ghost:active {{ transform: scale(0.96); }}
    .btn-disabled {{ opacity: 0.48; cursor: not-allowed; pointer-events: none; }}
    .card, .device {{
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-card);
      box-shadow: var(--shadow);
      padding: 24px;
    }}
    .well {{
      background: var(--bg);
      border-radius: var(--r-inner);
      padding: 16px;
    }}
    .pill {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 5px 12px; border-radius: 999px;
      background: var(--badge-bg); color: var(--ink);
      font-size: 12px; font-weight: 600;
    }}
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 28px 24px 64px; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 18px; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; }}
    .field {{
      width: 100%; min-height: 44px; padding: 10px 14px;
      border-radius: var(--r-inner); border: 1px solid var(--line);
      background: var(--bg); color: var(--ink); font: 500 16px/1.4 var(--font-body);
    }}
    @media (min-width: 768px) {{ .field {{ font-size: 14px; }} }}
    table.dc-tbl {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    table.dc-tbl th, table.dc-tbl td {{ padding: 12px 10px; border-bottom: 1px solid var(--line); text-align: start; }}
    table.dc-tbl th {{ color: var(--muted); font-size: 11px; }}
    :lang(en) table.dc-tbl th {{ text-transform: uppercase; letter-spacing: 0.05em; }}

    /* A non-modal <dialog>: closed, it is display:none, so its buttons leave the tab order. */
    .spec-drawer {{
      position: fixed; inset-block: 0; inset-inline-start: auto; inset-inline-end: 0; margin: 0;
      width: min(460px, 95vw); max-width: none; height: 100dvh; max-height: none; color: var(--ink);
      background: var(--surface); border: 0; border-inline-start: 1px solid var(--line);
      box-shadow: var(--shadow); z-index: 120; padding: 20px; overflow-y: auto;
      transform: translateX(105%);
      transition: transform 240ms var(--ease), display 240ms allow-discrete;
    }}
    [dir="rtl"] .spec-drawer {{ transform: translateX(-105%); }}
    .spec-drawer[open] {{ transform: translateX(0); }}
    @starting-style {{ .spec-drawer[open] {{ transform: translateX(105%); }} [dir="rtl"] .spec-drawer[open] {{ transform: translateX(-105%); }} }}
    .swatch-row {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 12px; }}
    .swatch-chip {{ width: 22px; height: 22px; border-radius: 6px; border: 1px solid var(--line); flex-shrink: 0; }}
    .spec-kv {{ display: flex; justify-content: space-between; gap: 12px; padding: 7px 0; border-bottom: 1px solid var(--line); font-size: 12px; }}
    .spec-kv span:first-child {{ color: var(--muted); }}
    .toast-bar {{
      position: fixed; bottom: 20px; inset-inline-end: 20px; z-index: 150;
      padding: 10px 16px; border-radius: 10px; background: var(--ink); color: var(--bg);
      font-size: 13px; font-weight: 600; opacity: 0; pointer-events: none;
      transition: opacity 180ms var(--ease);
    }}
    .toast-bar.show {{ opacity: 1; }}
    @media (hover: hover) and (pointer: fine) {{
      .btn-main:hover {{ filter: brightness(1.07); transform: translateY(-1px); }}
      .btn-ghost:hover {{ border-color: var(--accent); }}
      .page-tab:hover:not(.active) {{ color: var(--ink); border-color: var(--accent); }}
      .tool-btn:hover {{ border-color: var(--accent); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }}
    }}
    """


def _specs_page_html(sys_obj: dict) -> str:
    t = sys_obj["tokens"]
    eng = sys_obj["engineering"]
    ts = eng["type_scale"]
    mot = eng["motion"]
    swatch_rows = "".join(
        f'<div class="swatch-row"><div style="display:flex;align-items:center;gap:10px">'
        f'<span class="swatch-chip" style="background:var({k})"></span>'
        f'<code class="mono">{html.escape(k)}</code></div>'
        f'<code class="mono">{html.escape(v)}</code></div>'
        for k, v in t.items() if k.startswith(("--bg", "--surface", "--ink", "--muted", "--line", "--accent"))
    )
    type_rows = "".join(
        f'<tr><td><strong>{k.upper()}</strong></td><td class="mono" dir="ltr">{html.escape(v)}</td></tr>'
        for k, v in ts.items()
    )
    return f"""
    <div class="wrap">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:16px;margin-bottom:24px">
        <div>
          {_bi("الصفحة 5 · المواصفات الهندسية وحزمة التصدير", "Page 5 · Engineering Spec & Import Kit", "span", "pill")}
          <h1 style="font-family:var(--font-display);font-size:clamp(24px,3vw,38px);margin:10px 0 6px;letter-spacing:-0.025em" data-ar="{html.escape('المواصفات الهندسية الكاملة · ' + sys_obj['name_ar'])}" data-en="{html.escape('Complete Engineering Specs · ' + sys_obj['name_en'])}">{html.escape('Complete Engineering Specs · ' + sys_obj['name_en'])}</h1>
          <p style="margin:0;color:var(--muted);max-width:66ch" data-ar="{html.escape(sys_obj['summary_ar'])}" data-en="{html.escape(sys_obj['summary_en'])}">{html.escape(sys_obj['summary_en'])}</p>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          <button type="button" class="btn-main" onclick="exportCSS()" data-ar="نسخ رموز الأنماط" data-en="Copy CSS :root">Copy CSS :root</button>
          <button type="button" class="btn-ghost" onclick="exportW3CJson()" data-ar="تحميل رموز التصميم" data-en="Download Tokens JSON">Download Tokens JSON</button>
          <button type="button" class="btn-ghost" onclick="exportTailwind()" data-ar="نسخ إعدادات تايلويند" data-en="Copy Tailwind Config">Copy Tailwind Config</button>
        </div>
      </div>

      <div class="grid-2" style="margin-bottom:18px">
        <div class="card">
          {_bi("1. هندسة الأبعاد والزوايا البصرية", "1. Geometry & Optical Math", "h2", style="margin:0 0 12px;font-size:17px")}
          <div class="spec-kv">{_bi("وحدة الشبكة الأساسية", "Base Spatial Grid")}<strong class="mono">{eng['base_grid_px']}px</strong></div>
          <div class="spec-kv">{_bi("أقصى عرض للحاوية", "Container Max Width")}<strong class="mono">{eng['container_max_px']}px</strong></div>
          <div class="spec-kv">{_bi("توزيع الأعمدة", "Grid Columns")}<strong class="mono">{html.escape(eng['columns'])}</strong></div>
          <div class="spec-kv">{_bi("انحناء البطاقة الخارجي", "Outer Card Radius")}<strong class="mono">{eng['outer_radius_px']}px</strong></div>
          <div class="spec-kv">{_bi("الحشوة الداخلية للبطاقة", "Card Padding")}<strong class="mono">{eng['card_padding_px']}px</strong></div>
          <div class="spec-kv">{_bi("انحناء العنصر الداخلي", "Inner Nested Radius")}<strong class="mono">{eng['inner_radius_px']}px</strong></div>
          <div class="spec-kv">{_bi("معادلة التمركز البصري", "Concentric Formula")}<strong class="mono" dir="ltr">{html.escape(eng['radius_formula'])}</strong></div>
          <div class="spec-kv">{_bi("الحد الأدنى لمساحة اللمس", "Min Tap Target (iOS/Android)")}<strong class="mono">{eng['min_tap_target_px']}px × {eng['min_tap_target_px']}px</strong></div>
          <div class="spec-kv">{_bi("نقاط التوقف المتجاوبة", "Breakpoints (px)")}<strong class="mono">{', '.join(str(b) for b in eng['breakpoints_px'])}</strong></div>
        </div>

        <div class="card">
          {_bi("2. نظام الألوان والتباين", "2. Color Tokens & Contrast", "h2", style="margin:0 0 12px;font-size:17px")}
          {swatch_rows}
          <div class="spec-kv" style="margin-top:8px">{_bi("معيار التباين البصري", "Contrast Compliance")}<strong>{html.escape(eng['contrast_target'])}</strong></div>
          <div class="spec-kv">{_bi("ظل الارتفاع", "Shadow Elevation")}<code class="mono" style="font-size:11px" dir="ltr">{html.escape(t['--shadow'])}</code></div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          {_bi("3. السلم الطباعي والخطوط", "3. Typography Scale", "h2", style="margin:0 0 12px;font-size:17px")}
          <div class="spec-kv">{_bi("خط العناوين", "Display Family")}<strong class="mono" style="font-size:11px" dir="ltr">{html.escape(t['--font-display'])}</strong></div>
          <div class="spec-kv">{_bi("خط النصوص", "Body Family")}<strong class="mono" style="font-size:11px" dir="ltr">{html.escape(t['--font-body'])}</strong></div>
          <table class="dc-tbl" style="margin-top:10px">
            <thead><tr><th>{_bi("الدور", "Role")}</th><th>{_bi("الحجم / ارتفاع السطر / التباعد", "Size / Line-Height / Tracking")}</th></tr></thead>
            <tbody>{type_rows}</tbody>
          </table>
        </div>

        <div class="card">
          {_bi("4. فيزياء الحركة والتفاعل", "4. Motion & Interaction", "h2", style="margin:0 0 12px;font-size:17px")}
          <div class="spec-kv">{_bi("منحنى التسارع الأساسي", "Primary Easing Curve")}<strong class="mono" dir="ltr">{html.escape(mot['curve'])}</strong></div>
          <div class="spec-kv">{_bi("فيزياء النابض", "Spring Physics")}<strong class="mono" dir="ltr">{html.escape(mot['spring'])}</strong></div>
          <div class="spec-kv">{_bi("زمن استجابة التمرير", "Hover Response")}<strong class="mono">{mot['hover_ms']}ms</strong></div>
          <div class="spec-kv">{_bi("زمن انتقال الصفحات", "Route / Sheet Transition")}<strong class="mono">{mot['transition_ms']}ms</strong></div>
          <div class="spec-kv">{_bi("مقياس الضغط الفوري", "Active Press Scale")}<strong class="mono" dir="ltr">scale({mot['press_scale']})</strong></div>
          <div class="spec-kv">{_bi("حماية أجهزة اللمس", "Hover Media Guard")}<strong class="mono" dir="ltr">@media (hover: hover) and (pointer: fine)</strong></div>
          <div class="spec-kv">{_bi("حماية تقليل الحركة", "Reduced Motion Guard")}<strong class="mono" dir="ltr">@media (prefers-reduced-motion: reduce)</strong></div>
          <div style="margin-top:14px;display:flex;gap:10px;align-items:center">
            <button type="button" class="btn-main" onclick="triggerMotionSample()" data-ar="اختبار الحركة الآن" data-en="Test Motion Now">Test Motion Now</button>
            <div id="motionBox" style="width:42px;height:42px;border-radius:var(--r-inner);background:var(--accent);transition:transform 360ms var(--ease)"></div>
          </div>
        </div>
      </div>
    </div>
    """


def _mobile_app_pages(sys_obj: dict) -> list[str]:
    name_en = html.escape(sys_obj["name_en"].split()[0])
    name_ar = html.escape(sys_obj["name_ar"].split()[0] if len(sys_obj["name_ar"].split()) else sys_obj["name_ar"])
    is_health = "Health" in sys_obj.get("tags", [])
    hero_widget = (
        f"""
        <div class="card" style="text-align:center;padding:24px 18px;margin-bottom:14px">
          {_bi("جاهزية الصباح", "Morning Readiness", "span", "pill", "margin-bottom:12px")}
          <div style="width:132px;height:132px;border-radius:50%;border:12px solid var(--accent);margin:0 auto 12px;display:grid;place-items:center">
            <div><div class="num" style="font-size:38px;font-weight:800;line-height:1">89</div><div style="font-size:11px;color:var(--muted)">/ 100</div></div>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;text-align:start">
            <div class="well" style="padding:10px">{_bi("التعافي", "Recovery", "div", style="font-size:11px;color:var(--muted)")}<strong class="num">94%</strong></div>
            <div class="well" style="padding:10px">{_bi("النوم", "Sleep", "div", style="font-size:11px;color:var(--muted)")}<strong class="num" data-ar="7س 38د" data-en="7h 38m">7h 38m</strong></div>
            <div class="well" style="padding:10px">{_bi("تقلب النبض", "HRV", "div", style="font-size:11px;color:var(--muted)")}<strong class="num">72 ms</strong></div>
            <div class="well" style="padding:10px">{_bi("التوتر", "Stress", "div", style="font-size:11px;color:var(--muted)")}{_bi("هادئ", "Calm", "strong")}</div>
          </div>
        </div>"""
        if is_health
        else f"""
        <div class="card" style="margin-bottom:14px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
            {_bi("الرصيد المتاح", "Available Balance", "span", style="font-size:12px;color:var(--muted)")}
            <span class="pill num">+14.2%</span>
          </div>
          <div class="num" style="font-family:var(--font-display);font-size:36px;font-weight:800;letter-spacing:-0.03em">$28,490.50</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:16px">
            <button type="button" class="btn-main" onclick="goPage(3)" data-ar="تحويل" data-en="Transfer">Transfer</button>
            <button type="button" class="btn-ghost" onclick="goPage(2)" data-ar="التحليلات" data-en="Analytics">Analytics</button>
          </div>
        </div>"""
    )

    p1 = f"""
    <div class="wrap">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,380px));gap:24px;justify-content:center">
        <section class="device" style="border-radius:36px;padding:18px;display:flex;flex-direction:column;min-height:660px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
            <div>{_bi("صباح الخير", "Good morning", "div", style="font-size:12px;color:var(--muted)")}<strong style="font-family:var(--font-display);font-size:18px" data-ar="{name_ar}" data-en="{name_en}">{name_en}</strong></div>
            <div style="width:38px;height:38px;border-radius:999px;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;font-weight:700" data-ar="عم" data-en="AM">AM</div>
          </div>
          {hero_widget}
          <div class="well" style="flex:1">
            <div style="display:flex;justify-content:space-between;margin-bottom:10px">{_bi("النشاط الأخير", "Recent Activity", "strong", style="font-size:14px")}<button type="button" class="tool-btn" style="min-height:28px" onclick="goPage(1)" data-ar="استكشاف" data-en="Explore">Explore</button></div>
            <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--line)"><div>{_bi("محمصة القهوة المختصة", "Specialty Roastery", "div", style="font-weight:600;font-size:13px")}{_bi("اليوم · 09:14", "Today · 09:14", "div", style="font-size:11px;color:var(--muted)")}</div><strong class="num">-$6.50</strong></div>
            <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--line)"><div>{_bi("تسوية دفعة عميل", "Client Settlement", "div", style="font-weight:600;font-size:13px")}{_bi("أمس · حوالة بنكية", "Yesterday · Wire", "div", style="font-size:11px;color:var(--muted)")}</div><strong class="num" style="color:var(--accent)">+$3,200.00</strong></div>
            <div style="display:flex;justify-content:space-between;padding:10px 0"><div>{_bi("حساب السحابة", "Cloud Compute", "div", style="font-weight:600;font-size:13px")}{_bi("29 نوفمبر · تلقائي", "Nov 29 · Auto", "div", style="font-size:11px;color:var(--muted)")}</div><strong class="num">-$24.00</strong></div>
          </div>
          <nav class="tab-bar" aria-label="Tab bar">
            <button type="button" class="tab-item" aria-current="page" onclick="goPage(0)">{_ic("house", 22)}{_bi("الرئيسية", "Home")}</button>
            <button type="button" class="tab-item" onclick="goPage(1)">{_ic("compass", 22)}{_bi("الاستكشاف", "Explore")}</button>
            <button type="button" class="tab-item" onclick="goPage(2)">{_ic("chart-column", 22)}{_bi("الرؤى", "Insights")}</button>
            <button type="button" class="tab-item" onclick="goPage(3)">{_ic("shopping-cart", 22)}{_bi("الدفع", "Checkout")}</button>
          </nav>
        </section>

        <section class="device" style="border-radius:36px;padding:18px;display:flex;flex-direction:column;min-height:660px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
            {_bi("رؤى مباشرة", "Live Insights", "strong", style="font-family:var(--font-display);font-size:18px")}
            {_bi("نوفمبر 2026", "Nov 2026", "span", "pill")}
          </div>
          <div class="well" style="margin-bottom:14px">
            {_bi("الإيقاع الأسبوعي", "Weekly Rhythm", "div", style="font-size:12px;color:var(--muted);margin-bottom:12px")}
            <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;align-items:end;height:130px">
              <div style="height:44%;background:var(--line);border-radius:8px"></div>
              <div style="height:68%;background:var(--line);border-radius:8px"></div>
              <div style="height:56%;background:var(--line);border-radius:8px"></div>
              <div style="height:92%;background:var(--accent);border-radius:8px"></div>
              <div style="height:74%;background:var(--line);border-radius:8px"></div>
              <div style="height:84%;background:var(--line);border-radius:8px"></div>
              <div style="height:60%;background:var(--line);border-radius:8px"></div>
            </div>
          </div>
          <div class="well" style="margin-bottom:14px;flex:1">
            {_bi("الأهداف السريعة", "Quick Goals", "strong", style="font-size:14px")}
            <div style="margin-top:12px">
              <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:6px">{_bi("احتياطي الطوارئ", "Emergency Reserve")}<strong class="num">82%</strong></div>
              <div style="height:8px;border-radius:999px;background:var(--line);overflow:hidden"><div style="width:82%;height:100%;background:var(--accent)"></div></div>
            </div>
            <div style="margin-top:14px">
              <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:6px">{_bi("ترقية المعدات", "Equipment Upgrade")}<strong class="num">54%</strong></div>
              <div style="height:8px;border-radius:999px;background:var(--line);overflow:hidden"><div style="width:54%;height:100%;background:var(--ink)"></div></div>
            </div>
          </div>
          <button type="button" class="btn-main" style="width:100%" onclick="goPage(3)" data-ar="فتح شاشة الدفع" data-en="Open Checkout Screen">Open Checkout Screen</button>
        </section>
      </div>
    </div>
    """

    p2 = f"""
    <div class="wrap">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:14px;margin-bottom:20px">
        <div>{_bi("الصفحة 2 · الاستكشاف والعروض", "Page 2 · Explore & Discovery", "span", "pill")}<h1 style="font-family:var(--font-display);margin:8px 0 4px" data-ar="{html.escape('كتالوج وعروض ' + sys_obj['name_ar'])}" data-en="{html.escape(name_en + ' Catalog & Offers')}">{name_en} Catalog &amp; Offers</h1></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">{_bi("الكل", "All Items", "span", "pill")}{_bi("الأعلى تقييماً", "Top Rated", "span", "pill")}{_bi("توصيل سريع", "Fast Delivery", "span", "pill")}</div>
      </div>
      <div class="grid-3">
        <article class="card">{_bi("مميز", "Featured", "span", "pill")}{_bi("محصول مختص أحادي المصدر", "Single-Origin Reserve", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("حبوب محمصة بدقة بإيحاءات الياسمين وتوازن عطري عالٍ.", "Washed Ethiopian beans with jasmine aroma and calibrated roast profile.", "p", style="margin:0 0 16px;color:var(--muted);font-size:13px")}<div style="display:flex;justify-content:space-between;align-items:center"><strong class="num" style="font-size:18px">$18.50</strong><button type="button" class="btn-main" style="min-height:38px;padding:0 16px" onclick="goPage(3)" data-ar="اختيار" data-en="Select">Select</button></div></article>
        <article class="card">{_bi("الأكثر طلباً", "Popular", "span", "pill")}{_bi("طقم تقطير خزفي مطفي", "Ceramic Pour-Over Kit", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("قمع معماري بثبات حراري ممتاز وتصميم أضلاع دقيقة للترشيح.", "Matte architectural dripper with thermal stability and precision filter rib geometry.", "p", style="margin:0 0 16px;color:var(--muted);font-size:13px")}<div style="display:flex;justify-content:space-between;align-items:center"><strong class="num" style="font-size:18px">$46.00</strong><button type="button" class="btn-main" style="min-height:38px;padding:0 16px" onclick="goPage(3)" data-ar="اختيار" data-en="Select">Select</button></div></article>
        <article class="card">{_bi("جديد", "New", "span", "pill")}{_bi("ميزان رقمي فائق الدقة", "Precision Digital Scale", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("قراءة بصرية بدقة 0.1 غرام مع مؤقت مدمج ومقاومة للماء.", "0.1g optical readout, built-in bloom timer, and USB-C sealed waterproof deck.", "p", style="margin:0 0 16px;color:var(--muted);font-size:13px")}<div style="display:flex;justify-content:space-between;align-items:center"><strong class="num" style="font-size:18px">$74.00</strong><button type="button" class="btn-main" style="min-height:38px;padding:0 16px" onclick="goPage(3)" data-ar="اختيار" data-en="Select">Select</button></div></article>
      </div>
    </div>
    """

    p3 = f"""
    <div class="wrap">
      {_bi("الصفحة 3 · التحليلات والقياس", "Page 3 · Analytics & Telemetry", "span", "pill")}
      {_bi("تفصيل الأداء والعادات الشهرية", "Performance & Habits Breakdown", "h1", style="font-family:var(--font-display);margin:10px 0 18px")}
      <div class="grid-4" style="margin-bottom:18px">
        <div class="card">{_bi("الحجم الشهري", "Monthly Volume", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:28px;font-weight:800;margin-top:6px">$14,820</div></div>
        <div class="card">{_bi("نسبة الإنجاز", "Completion Rate", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:28px;font-weight:800;margin-top:6px;color:var(--accent)">94.6%</div></div>
        <div class="card">{_bi("متوسط الاستجابة", "Avg Response", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:28px;font-weight:800;margin-top:6px" data-ar="140 م.ث" data-en="140 ms">140 ms</div></div>
        <div class="card">{_bi("سلسلة الالتزام", "Active Streak", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:28px;font-weight:800;margin-top:6px" data-ar="28 يوماً" data-en="28 days">28 days</div></div>
      </div>
      <div class="card">
        {_bi("توزيع الفئات", "Category Distribution", "h2", style="font-size:1.17em;margin:0 0 14px")}
        <table class="dc-tbl">
          <thead><tr><th>{_bi("الفئة", "Category")}</th><th>{_bi("الجلسات", "Sessions")}</th><th>{_bi("الحصة", "Share")}</th><th>{_bi("الاتجاه", "Trend")}</th></tr></thead>
          <tbody>
            <tr><td>{_bi("التحويلات الأساسية", "Core Transfers", "strong")}</td><td class="num">412</td><td class="num">48%</td><td class="num" style="color:var(--accent)">+12.4%</td></tr>
            <tr><td>{_bi("الفواتير المجدولة", "Scheduled Bills", "strong")}</td><td class="num">238</td><td class="num">28%</td><td class="num">+4.1%</td></tr>
            <tr><td>{_bi("خزائن الادخار", "Savings Vaults", "strong")}</td><td class="num">196</td><td class="num">24%</td><td class="num" style="color:var(--accent)">+18.9%</td></tr>
          </tbody>
        </table>
      </div>
    </div>
    """

    p4 = f"""
    <div class="wrap">
      <div style="max-width:520px;margin:0 auto">
        <div class="card">
          {_bi("الصفحة 4 · الدفع والتأكيد", "Page 4 · Checkout & Confirmation", "span", "pill")}
          {_bi("تأكيد الطلب الفوري", "Confirm Instant Order", "h2", style="font-family:var(--font-display);margin:12px 0 6px")}
          {_bi("جميع الأزرار تلتزم بحد أدنى 44 بكسل للمس مع أرقام أسعار مجدولة وواضحة.", "All interactive targets meet 44px minimum height with clear tabular pricing.", "p", style="margin:0 0 18px;color:var(--muted);font-size:13px")}
          <div class="well" style="margin-bottom:14px">
            <div style="display:flex;justify-content:space-between;padding:6px 0">{_bi("محصول مختص أحادي المصدر × 2", "Single-Origin Reserve × 2")}<strong class="num">$37.00</strong></div>
            <div style="display:flex;justify-content:space-between;padding:6px 0">{_bi("توصيل سريع", "Express Courier")}<strong class="num">$4.50</strong></div>
            <div style="display:flex;justify-content:space-between;padding:10px 0 0;margin-top:8px;border-top:1px solid var(--line);font-size:16px">{_bi("الإجمالي المستحق", "Total Due", "strong")}<strong class="num" style="color:var(--accent)">$41.50</strong></div>
          </div>
          {_bi("عنوان التوصيل", "Delivery Address", "label", style="display:block;font-size:12px;font-weight:600;margin-bottom:6px")}
          <input class="field" id="addrInput" aria-label="Delivery address" data-label-ar="عنوان التوصيل" data-label-en="Delivery address" value="42 Al Olaya St, Suite 12" data-val-ar="شارع العليا 42، مكتب 12" data-val-en="42 Al Olaya St, Suite 12" style="margin-bottom:14px" />
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
            <button type="button" class="btn-main" onclick="showToast(tBi('تم تأكيد الطلب #DC-4092 بنجاح!', 'Order #DC-4092 confirmed successfully!'))" data-ar="ادفع $41.50" data-en="Pay $41.50">Pay $41.50</button>
            <button type="button" class="btn-ghost" onclick="goPage(0)" data-ar="العودة للرئيسية" data-en="Back Home">Back Home</button>
          </div>
        </div>
      </div>
    </div>
    """
    return [p1, p2, p3, p4, _specs_page_html(sys_obj)]


def _website_pages(sys_obj: dict) -> list[str]:
    name_ar = html.escape(sys_obj["name_ar"])
    name_en = html.escape(sys_obj["name_en"])
    sum_ar = html.escape(sys_obj["summary_ar"])
    sum_en = html.escape(sys_obj["summary_en"])
    p1 = f"""
    <div class="wrap">
      <header style="display:flex;justify-content:space-between;align-items:center;padding-bottom:20px;border-bottom:1px solid var(--line);margin-bottom:44px;flex-wrap:wrap;gap:12px">
        <strong style="font-family:var(--font-display);font-size:20px;letter-spacing:-0.02em" data-ar="{name_ar}" data-en="{name_en}">{name_en}</strong>
        <nav style="display:flex;gap:18px;font-size:14px;color:var(--muted)">
          <a href="#f" onclick="goPage(1);return false" style="color:inherit;text-decoration:none" data-ar="المميزات" data-en="Features">Features</a>
          <a href="#c" onclick="goPage(2);return false" style="color:inherit;text-decoration:none" data-ar="دراسة الحالة" data-en="Case Study">Case Study</a>
          <a href="#p" onclick="goPage(3);return false" style="color:inherit;text-decoration:none" data-ar="الأسعار" data-en="Pricing">Pricing</a>
        </nav>
        <button type="button" class="btn-main" onclick="goPage(3)" data-ar="ابدأ مشروعك" data-en="Start Project">Start Project</button>
      </header>
      <section style="text-align:center;max-width:780px;margin:0 auto 48px">
        {_bi("الصفحة 1 · نظام تصميم متعدد الصفحات", "Page 1 · Flagship Multi-Page System", "span", "pill", "margin-bottom:16px")}
        {_bi("واجهات مُهندَسة بدقة بصرية فائقة.", "Interfaces engineered with optical precision.", "h1", style="font-family:var(--font-display);font-size:clamp(34px,5.2vw,60px);line-height:1.05;letter-spacing:-0.035em;margin:0 0 18px")}
        <p style="font-size:17px;color:var(--muted);margin:0 0 28px" data-ar="{sum_ar}" data-en="{sum_en}">{sum_en}</p>
        <div style="display:flex;justify-content:center;gap:12px;flex-wrap:wrap">
          <button type="button" class="btn-main" onclick="goPage(1)" data-ar="استكشاف المميزات" data-en="Explore Features">Explore Features</button>
          <button type="button" class="btn-ghost" onclick="goPage(4)" data-ar="استعراض المواصفات الهندسية" data-en="Inspect Engineering Specs">Inspect Engineering Specs</button>
        </div>
      </section>
      <section class="grid-3">
        <article class="card">{_bi("01 · الهندسة", "01 · Geometry", "span", "pill")}{_bi("تداخل الزوايا المتمركز", "Concentric Nesting", "h2", style="font-size:1.17em;margin:14px 0 8px;font-family:var(--font-display)")}{_bi("كل سطح داخلي يتبع معادلة رياضية دقيقة لانحناء الزوايا لتبقى الحواف متوازية بصرياً.", "Every nested surface follows strict mathematical inner-radius offsets so corners stay visually parallel.", "p", style="margin:0;color:var(--muted);font-size:14px")}</article>
        <article class="card">{_bi("02 · الألوان", "02 · Color", "span", "pill")}{_bi("انضباط لون تمييز واحد", "Single Accent Discipline", "h2", style="font-size:1.17em;margin:14px 0 8px;font-family:var(--font-display)")}{_bi("90% درجات محايدة هادئة، و10% لون تمييز مخصص للإجراءات الأساسية والإشارات النشطة.", "90% calm neutrals, 10% purposeful brand accent reserved for primary actions and active telemetry.", "p", style="margin:0;color:var(--muted);font-size:14px")}</article>
        <article class="card">{_bi("03 · الحركة", "03 · Motion", "span", "pill")}{_bi("منحنيات حركة معايرة", "Calibrated Easing", "h2", style="font-size:1.17em;margin:14px 0 8px;font-family:var(--font-display)")}{_bi("منحنيات تباطؤ ناعمة تستقر بثبات دون ارتداد مبالغ فيه أو إجهاد للمعالج الرسومي.", "Exponential ease-out curves settle smoothly without childish overshoot or GPU-blocking blur thrash.", "p", style="margin:0;color:var(--muted);font-size:14px")}</article>
      </section>
    </div>
    """

    p2 = f"""
    <div class="wrap">
      {_bi("الصفحة 2 · بنية المنتج والمميزات", "Page 2 · Product Architecture & Features", "span", "pill")}
      {_bi("مصمم لفرق الإنتاج التي تطلق بسرعة وجودة عالية", "Built for production teams shipping fast", "h1", style="font-family:var(--font-display);font-size:clamp(28px,4vw,44px);margin:10px 0 24px;letter-spacing:-0.03em")}
      <div class="grid-2" style="margin-bottom:20px">
        <div class="card">
          {_bi("خط أنابيب الرموز", "Token Pipeline", "span", "pill")}
          {_bi("رموز تصميم بلا انحراف", "Zero-Drift Design Tokens", "h2", style="font-family:var(--font-display);margin:14px 0 8px")}
          {_bi("صدّر متغيرات الأنماط ورموز التصميم وإعدادات تايلويند مباشرة من مصدر حقيقة موحّد.", "Export CSS custom properties, design-token JSON and Tailwind themes directly from one verified source of truth.", "p", style="color:var(--muted);font-size:14px")}
          <div class="well mono" style="font-size:12px;margin-top:14px" dir="ltr">--radius-card: {html.escape(sys_obj['tokens']['--radius-card'])}<br>--accent: {html.escape(sys_obj['tokens']['--accent'])}<br>--ease: {html.escape(sys_obj['tokens']['--ease'])}</div>
        </div>
        <div class="card">
          {_bi("النظام المكاني", "Spatial System", "span", "pill")}
          {_bi("إيقاع متجاوب من 12 عموداً", "12-Column Responsive Rhythm", "h2", style="font-family:var(--font-display);margin:14px 0 8px")}
          {_bi("مضاعفات مسافات 8 بكسل متناسقة ومحاذاة بصرية للأيقونات ودعم تلقائي للاتجاهين.", "Consistent 8px spacing multiples, optical alignment for icons at 1lh, and automatic RTL logical properties.", "p", style="color:var(--muted);font-size:14px")}
          <div style="display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin-top:16px">
            <div style="height:56px;border-radius:var(--r-inner);background:var(--badge-bg)"></div>
            <div style="height:56px;border-radius:var(--r-inner);background:var(--badge-bg)"></div>
            <div style="height:56px;border-radius:var(--r-inner);background:var(--badge-bg)"></div>
            <div style="height:56px;border-radius:var(--r-inner);background:var(--badge-bg)"></div>
            <div style="height:56px;border-radius:var(--r-inner);background:var(--badge-bg)"></div>
            <div style="height:56px;border-radius:var(--r-inner);background:var(--accent)"></div>
          </div>
        </div>
      </div>
      <div style="text-align:end"><button type="button" class="btn-main" onclick="goPage(2)" data-ar="قراءة دراسة الحالة" data-en="Read Case Study">Read Case Study</button></div>
    </div>
    """

    p3 = f"""
    <div class="wrap">
      {_bi("الصفحة 3 · دراسة حالة مرجعية", "Page 3 · Flagship Case Study", "span", "pill")}
      {_bi("إعادة تصميم تجربة الدفع المؤسسي بنسبة إتمام 98.4%", "Redesigning Enterprise Checkout to 98.4% Completion", "h1", style="font-family:var(--font-display);font-size:clamp(28px,4vw,44px);margin:10px 0 12px;letter-spacing:-0.03em")}
      {_bi("كيف أدى توحيد طبقات الأسطح وإزالة التشويش البصري وضبط أهداف اللمس إلى رفع التحويل خلال 6 أسابيع.", "How unifying surface hierarchy, removing visual noise, and tightening mobile tap targets lifted conversion in 6 weeks.", "p", style="color:var(--muted);max-width:68ch;margin:0 0 24px")}
      <div class="grid-3" style="margin-bottom:20px">
        <div class="card">{_bi("نمو معدل التحويل", "Conversion Lift", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:38px;font-weight:800;color:var(--accent)">+34.8%</div></div>
        <div class="card">{_bi("زمن الإتمام", "Time to Complete", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:38px;font-weight:800" data-ar="19.2 ث" data-en="19.2s">19.2s</div></div>
        <div class="card">{_bi("تقييم إتاحة الوصول", "Accessibility Score", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:38px;font-weight:800">100/100</div></div>
      </div>
      <div class="card">
        {_bi("مقارنة التدقيق الهندسي قبل وبعد", "Before vs. After Engineering Audit", "h2", style="font-size:1.17em;margin:0 0 10px")}
        <table class="dc-tbl">
          <thead><tr><th>{_bi("المعيار", "Dimension")}</th><th>{_bi("الواجهة القديمة", "Legacy UI")}</th><th>{_bi("النظام المُعاد هندسته", "Redesigned System")}</th></tr></thead>
          <tbody>
            <tr><td>{_bi("مساحات النقر واللمس", "Interactive Hit Targets")}</td><td>{_bi("30 بكسل غير متسقة", "30px inconsistent")}</td><td>{_bi("44 بكسل كحد أدنى إلزامي", "44px minimum enforced", "strong")}</td></tr>
            <tr><td>{_bi("هرمية الألوان", "Color Hierarchy")}</td><td>{_bi("7 ألوان متنافسة", "7 competing accents")}</td><td>{_bi("لون تمييز واحد منضبط", "1 disciplined brand accent", "strong")}</td></tr>
            <tr><td>{_bi("محاذاة الأرقام", "Numeric Alignment")}</td><td>{_bi("اهتزاز عرضي للأرقام", "Proportional jitter")}</td><td>{_bi("أرقام مجدولة ثابتة العرض", "tabular-nums everywhere", "strong")}</td></tr>
          </tbody>
        </table>
      </div>
    </div>
    """

    p4 = f"""
    <div class="wrap">
      <div style="text-align:center;margin-bottom:28px">
        {_bi("الصفحة 4 · أسعار شفافة وواضحة", "Page 4 · Transparent Pricing", "span", "pill")}
        {_bi("خطط واضحة تناسب كل فريق عمل", "Predictable Plans for Every Team", "h1", style="font-family:var(--font-display);font-size:clamp(28px,4vw,44px);margin:10px 0 8px")}
      </div>
      <div class="grid-3">
        <article class="card">
          {_bi("الباقة الأساسية", "Starter", "div", style="font-size:13px;color:var(--muted);font-weight:600")}
          <div class="num" style="font-size:38px;font-weight:800;margin:10px 0">$0{_bi("/شهرياً", "/mo", "span", style="font-size:14px;color:var(--muted)")}</div>
          {_bi("الرموز الأساسية و5 شاشات وتصدير الأنماط.", "Core tokens, 5 screens, and CSS export.", "p", style="font-size:13px;color:var(--muted);margin-bottom:18px")}
          <button type="button" class="btn-ghost" style="width:100%" onclick="showToast(tBi('تم اختيار الباقة الأساسية', 'Starter workspace selected'))" data-ar="ابدأ مجاناً" data-en="Get Started">Get Started</button>
        </article>
        <article class="card" style="border-color:var(--accent);border-width:2px">
          <div style="display:flex;justify-content:space-between;align-items:center">{_bi("خطة الفريق", "Team Plan", "span", style="font-size:13px;font-weight:700")}{_bi("موصى بها", "Recommended", "span", "pill")}</div>
          <div class="num" style="font-size:38px;font-weight:800;margin:10px 0;color:var(--accent)">$49{_bi("/شهرياً", "/mo", "span", style="font-size:14px;color:var(--muted)")}</div>
          {_bi("جميع الأنظمة الـ 35 ورموز التصميم ودعم كامل للاتجاهين وأداة الفحص.", "All 35 systems, design-token JSON, RTL & audit CLI.", "p", style="font-size:13px;color:var(--muted);margin-bottom:18px")}
          <button type="button" class="btn-main" style="width:100%" onclick="showToast(tBi('تم تفعيل تجربة خطة الفريق', 'Team plan trial activated'))" data-ar="ابدأ تجربة 14 يوماً" data-en="Start 14-Day Trial">Start 14-Day Trial</button>
        </article>
        <article class="card">
          {_bi("باقة المؤسسات", "Enterprise", "div", style="font-size:13px;color:var(--muted);font-weight:600")}
          <div class="num" style="font-size:38px;font-weight:800;margin:10px 0">$199{_bi("/شهرياً", "/mo", "span", style="font-size:14px;color:var(--muted)")}</div>
          {_bi("رموز علامة مخصصة وفحص تلقائي للمستودعات واتفاقية مستوى خدمة.", "Custom brand tokens, multi-repo CI gate, SLA.", "p", style="font-size:13px;color:var(--muted);margin-bottom:18px")}
          <button type="button" class="btn-ghost" style="width:100%" onclick="showToast(tBi('تم فتح نموذج تواصل المؤسسات', 'Enterprise contact opened'))" data-ar="تواصل مع المبيعات" data-en="Contact Sales">Contact Sales</button>
        </article>
      </div>
    </div>
    """
    return [p1, p2, p3, p4, _specs_page_html(sys_obj)]



# Each demo gets its own figures and clients, picked from its id, so no two systems share the same
# invented numbers (validate_ui DC-036, references/04 #7).
CLIENTS = [
    ("نسيج الشهباء", "Shahba Textiles"), ("مطبعة الوراق", "Warraq Press"), ("نقل البادية", "Badia Freight"),
    ("مخبز السنابل", "Sanabel Bakery"), ("ورشة النحاس", "Copperline Works"), ("سحابة المرفأ", "Harbour Cloud"),
    ("عيادة الياسمين", "Jasmine Clinic"), ("مزارع الغوطة", "Ghouta Farms"), ("دار الخط", "Calligraphy House"),
    ("بيت القهوة", "Qahwa House"), ("مصنع الزجاج", "Glassworks North"), ("استوديو الضوء", "Daylight Studio"),
]


def _demo_figures(sys_obj: dict) -> dict:
    import hashlib
    seed = int(hashlib.sha256(sys_obj["id"].encode()).hexdigest(), 16)
    pick = lambda n, lo, hi: lo + (seed // (7919 ** n)) % (hi - lo)  # noqa: E731
    clients = [CLIENTS[(seed >> (5 * i)) % len(CLIENTS)] for i in range(6)]
    seen, uniq = set(), []
    for c in clients + CLIENTS:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return {
        "revenue": f"${pick(1, 41, 389)},{pick(2, 100, 999)}",
        "growth": f"+{pick(3, 2, 26)}.{pick(4, 0, 9)}%",
        "inv": [f"${pick(5 + i, 2, 48)},{pick(8 + i, 100, 999)}.00" for i in range(3)],
        "inv_no": pick(11, 1200, 9800),
        "clients": uniq[:3],
    }


def _dashboard_pages(sys_obj: dict) -> list[str]:
    fig = _demo_figures(sys_obj)
    name_en = html.escape(sys_obj["name_en"].split()[0])
    name_ar = html.escape(sys_obj["name_ar"].split()[0] if len(sys_obj["name_ar"].split()) else sys_obj["name_ar"])
    sidebar = f"""
      <aside class="card" style="padding:18px;display:flex;flex-direction:column;gap:6px">
        <strong style="font-family:var(--font-display);font-size:16px;padding:6px 10px 14px" data-ar="{name_ar}" data-en="{name_en} OS">{name_en} OS</strong>
        {_icon_btn("layout-dashboard", "النظرة العامة", "Overview", "page-tab", "goPage(0)", "justify-content:flex-start;border-radius:10px")}
        {_icon_btn("chart-line", "التحليلات", "Analytics", "page-tab", "goPage(1)", "justify-content:flex-start;border-radius:10px")}
        {_icon_btn("folder", "المشاريع", "Projects", "page-tab", "goPage(2)", "justify-content:flex-start;border-radius:10px")}
        {_icon_btn("credit-card", "الفوترة", "Billing", "page-tab", "goPage(3)", "justify-content:flex-start;border-radius:10px")}
        {_icon_btn("sliders-horizontal", "المواصفات الهندسية", "Engineering Specs", "page-tab", "goPage(4)", "justify-content:flex-start;border-radius:10px")}
      </aside>
    """
    p1 = f"""
    <div class="wrap" style="display:grid;grid-template-columns:220px 1fr;gap:20px;align-items:start">
      {sidebar}
      <main>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;flex-wrap:wrap;gap:12px">
          <div>{_bi("الصفحة 1 · النظرة التنفيذية", "Page 1 · Executive Overview", "span", "pill")}{_bi("الإيرادات والعمليات", "Revenue & Operations", "h1", style="font-family:var(--font-display);margin:8px 0 0;font-size:26px")}</div>
          <button type="button" class="btn-main" onclick="showToast(tBi('تم تصدير التقرير بنجاح', 'CSV report exported'))" data-ar="تصدير التقرير" data-en="Export Report">Export Report</button>
        </div>
        <div class="grid-3" style="margin-bottom:18px">
          <div class="card">{_bi("صافي الإيرادات", "Net Revenue", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:32px;font-weight:800;margin-top:6px">{fig["revenue"]}</div>{_bi(f"{fig['growth']} نمو شهري", f"{fig['growth']} MoM", "div", style="font-size:12px;color:var(--accent);font-weight:600;margin-top:4px")}</div>
          <div class="card">{_bi("الحسابات النشطة", "Active Accounts", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:32px;font-weight:800;margin-top:6px">4,218</div>{_bi("99.2% نسبة الاحتفاظ", "99.2% retention", "div", style="font-size:12px;color:var(--muted);margin-top:4px")}</div>
          <div class="card">{_bi("سرعة التسوية", "Settlement Speed", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:32px;font-weight:800;margin-top:6px" data-ar="1.4 ث" data-en="1.4s">1.4s</div>{_bi("ضمن معيار الجودة", "P99 SLA met", "div", style="font-size:12px;color:var(--accent);font-weight:600;margin-top:4px")}</div>
        </div>
        <div class="card">
          {_bi("الفواتير الأخيرة", "Recent Invoices", "h2", style="font-size:1.17em;margin:0 0 12px")}
          <table class="dc-tbl">
            <thead><tr><th>{_bi("الفاتورة", "Invoice")}</th><th>{_bi("الحساب", "Account")}</th><th>{_bi("الحالة", "Status")}</th><th>{_bi("المبلغ", "Amount")}</th></tr></thead>
            <tbody>
              <tr><td class="mono">#INV-{fig["inv_no"] + 2}</td><td>{_bi(*fig["clients"][0])}</td><td>{_bi("مسددة", "Settled", "span", "pill")}</td><td class="num"><strong>{fig["inv"][0]}</strong></td></tr>
              <tr><td class="mono">#INV-{fig["inv_no"] + 1}</td><td>{_bi(*fig["clients"][1])}</td><td>{_bi("مسددة", "Settled", "span", "pill")}</td><td class="num"><strong>{fig["inv"][1]}</strong></td></tr>
              <tr><td class="mono">#INV-{fig["inv_no"]}</td><td>{_bi(*fig["clients"][2])}</td><td>{_bi("قيد الانتظار", "Pending", "span", "pill")}</td><td class="num"><strong>{fig["inv"][2]}</strong></td></tr>
            </tbody>
          </table>
        </div>
      </main>
    </div>
    """
    p2 = f"""
    <div class="wrap" style="display:grid;grid-template-columns:220px 1fr;gap:20px;align-items:start">
      {sidebar}
      <main class="card">
        {_bi("الصفحة 2 · تحليلات النمو والأفواج", "Page 2 · Cohort & Funnel Analytics", "span", "pill")}
        {_bi("مسار النمو خلال 12 شهراً", "12-Month Growth Trajectory", "h2", style="font-family:var(--font-display);margin:10px 0 18px")}
        <div style="display:grid;grid-template-columns:repeat(12,1fr);gap:10px;align-items:end;height:220px;padding:12px 0">
          {''.join(f'<div style="height:{h}%;background:{"var(--accent)" if i>=9 else "var(--line)"};border-radius:8px 8px 3px 3px"></div>' for i, h in enumerate([34,42,38,51,58,64,61,72,78,86,91,98]))}
        </div>
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--muted)" class="mono">{_bi("يناير", "JAN")}{_bi("مارس", "MAR")}{_bi("يونيو", "JUN")}{_bi("سبتمبر", "SEP")}{_bi("ديسمبر", "DEC")}</div>
      </main>
    </div>
    """
    p3 = f"""
    <div class="wrap" style="display:grid;grid-template-columns:220px 1fr;gap:20px;align-items:start">
      {sidebar}
      <main>
        {_bi("الصفحة 3 · المشاريع النشطة والسباقات", "Page 3 · Active Projects & Sprints", "span", "pill")}
        {_bi("خط تسليم المنتجات", "Delivery Pipeline", "h2", style="font-family:var(--font-display);margin:10px 0 18px")}
        <div class="grid-3">
          <div class="card">{_bi("قيد التنفيذ", "In Progress", "span", "pill")}{_bi("إطلاق تجربة الدفع الجديدة", "Checkout v4 Rollout", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("بطاقات متداخلة الزوايا مع مسار دفع فوري.", "Concentric cards + instant one-tap pay flow.", "p", style="font-size:13px;color:var(--muted)")}{_bi("مكتمل بنسبة 78%", "78% complete", "div", "num", "font-weight:700;color:var(--accent)")}</div>
          <div class="card">{_bi("قيد المراجعة", "Review", "span", "pill")}{_bi("دعم كامل للغة العربية", "Arabic RTL Support", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("ترحيل الخصائص المنطقية عبر 42 مكوّناً.", "Logical CSS migration across 42 components.", "p", style="font-size:13px;color:var(--muted)")}{_bi("مكتمل بنسبة 92%", "92% complete", "div", "num", "font-weight:700")}</div>
          <div class="card">{_bi("تم الإطلاق", "Shipped", "span", "pill")}{_bi("مزامنة رموز التصميم تلقائياً", "Token Sync CLI", "h2", style="font-size:1.17em;margin:12px 0 6px")}{_bi("تحويل آلي من رموز التصميم إلى متغيرات الأنماط.", "Automated token JSON to CSS variables CI.", "p", style="font-size:13px;color:var(--muted)")}{_bi("مكتمل 100% ومباشر", "100% live", "div", "num", "font-weight:700;color:var(--accent)")}</div>
        </div>
      </main>
    </div>
    """
    p4 = f"""
    <div class="wrap" style="display:grid;grid-template-columns:220px 1fr;gap:20px;align-items:start">
      {sidebar}
      <main class="card">
        {_bi("الصفحة 4 · الفوترة والاستهلاك", "Page 4 · Billing & Usage", "span", "pill")}
        {_bi("خطة مساحة العمل المؤسسية", "Enterprise Workspace Plan", "h2", style="font-family:var(--font-display);margin:10px 0 16px")}
        <div class="grid-2" style="margin-bottom:18px">
          <div class="well">{_bi("طلبات الواجهة البرمجية", "API Requests", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:26px;font-weight:800">842,190 / 1M</div></div>
          <div class="well">{_bi("تاريخ الفاتورة القادمة", "Next Billing Date", "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:26px;font-weight:800" data-ar="15 ديسمبر 2026" data-en="Dec 15, 2026">Dec 15, 2026</div></div>
        </div>
        <button type="button" class="btn-main" onclick="showToast(tBi('تم فتح بوابة الفوترة', 'Billing portal opened'))" data-ar="إدارة وسيلة الدفع" data-en="Manage Payment Method">Manage Payment Method</button>
      </main>
    </div>
    """
    return [p1, p2, p3, p4, _specs_page_html(sys_obj)]


def _component_and_brand_pages(sys_obj: dict) -> list[str]:
    name_ar = html.escape(sys_obj["name_ar"])
    name_en = html.escape(sys_obj["name_en"])
    p1 = f"""
    <div class="wrap">
      {_bi("الصفحة 1 · الأسس وهرمية الأسطح", "Page 1 · Foundations & Surface Hierarchy", "span", "pill")}
      <h1 style="font-family:var(--font-display);font-size:clamp(28px,4vw,42px);margin:10px 0 18px" data-ar="{name_ar}" data-en="{name_en}">{name_en}</h1>
      <div class="grid-3">
        <div class="card">{_bi("الطبقة 01 · الأساس", "LAYER 01 · BASE", "div", "mono", "font-size:11px;color:var(--muted)")}{_bi("الخلفية والأرضية", "Canvas & Ground", "h2", style="font-size:1.17em;margin:8px 0")}<div class="well" style="height:80px;display:grid;place-items:center"><code class="mono">--bg</code></div></div>
        <div class="card">{_bi("الطبقة 02 · السطح", "LAYER 02 · ELEVATED", "div", "mono", "font-size:11px;color:var(--muted)")}{_bi("البطاقة والحدود الدقيقة", "Card & Hairline", "h2", style="font-size:1.17em;margin:8px 0")}<div class="well" style="height:80px;display:grid;place-items:center;background:var(--surface)"><code class="mono">--surface</code></div></div>
        <div class="card">{_bi("الطبقة 03 · الإشارة", "LAYER 03 · SIGNAL", "div", "mono", "font-size:11px;color:var(--muted)")}{_bi("لون التمييز التفاعلي", "Action Accent", "h2", style="font-size:1.17em;margin:8px 0")}<div class="well" style="height:80px;display:grid;place-items:center;background:var(--accent);color:var(--accent-ink)"><code class="mono">--accent</code></div></div>
      </div>
    </div>
    """
    p2 = f"""
    <div class="wrap">
      {_bi("الصفحة 2 · عناصر التحكم التفاعلية وجميع الحالات", "Page 2 · Interactive Controls & All UI States", "span", "pill")}
      {_bi("الأزرار، الشارات، الحقول وحالة التعطيل", "Buttons, Pills, Inputs & Disabled States", "h2", style="font-family:var(--font-display);margin:10px 0 18px")}
      <div class="card" style="margin-bottom:18px">
        <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center">
          <button type="button" class="btn-main" onclick="showToast(tBi('تم تنفيذ الإجراء الرئيسي', 'Primary Action Fired'))" data-ar="إجراء رئيسي" data-en="Primary Action">Primary Action</button>
          <button type="button" class="btn-ghost" onclick="showToast(tBi('تم تنفيذ الإجراء الثانوي', 'Secondary Action Fired'))" data-ar="إجراء ثانوي" data-en="Secondary Action">Secondary Action</button>
          <button type="button" class="btn-main btn-disabled" disabled aria-disabled="true" data-ar="حالة معطّلة" data-en="Disabled State">Disabled State</button>
          {_bi("شارة نشطة", "Active Badge", "span", "pill")}
          {_bi("توافر 99.98%", "99.98% SLA", "span", "pill num")}
        </div>
      </div>
      <div class="grid-2">
        <div class="card">{_bi("نمط حقول رمز التحقق", "OTP Verification Pattern", "h2", style="font-size:1.17em;margin:0 0 12px")}<div style="display:flex;gap:10px" dir="ltr"><input class="field num" style="text-align:center;font-size:22px;font-weight:700" maxlength="1" aria-label="Digit 1 of 4" inputmode="numeric" value="4" /><input class="field num" style="text-align:center;font-size:22px;font-weight:700" maxlength="1" aria-label="Digit 2 of 4" inputmode="numeric" value="8" /><input class="field num" style="text-align:center;font-size:22px;font-weight:700" maxlength="1" aria-label="Digit 3 of 4" inputmode="numeric" value="2" /><input class="field num" style="text-align:center;font-size:22px;font-weight:700" maxlength="1" aria-label="Digit 4 of 4" inputmode="numeric" value="9" /></div></div>
        <div class="card">{_bi("مقاسات الأيقونات (12 ← 32 بكسل، خط ثابت)", "Icon Sizes (12px → 32px, constant stroke)", "h2", style="font-size:1.17em;margin:0 0 12px")}<div class="icon-row"><figure>{_ic("bell", 12)}<figcaption class="num">12</figcaption></figure><figure>{_ic("bell", 16)}<figcaption class="num">16</figcaption></figure><figure>{_ic("bell", 20)}<figcaption class="num">20</figcaption></figure><figure>{_ic("bell", 24)}<figcaption class="num">24</figcaption></figure><figure>{_ic("bell", 32)}<figcaption class="num">32</figcaption></figure></div></div>
      </div>
    </div>
    """
    p3 = f"""
    <div class="wrap">
      {_bi("الصفحة 3 · شبكة الأيقونات 1024 بكسل وعينة الهوية", "Page 3 · 1024px Icon Squircle & Brand Specimen", "span", "pill")}
      {_bi("خطوط التوازن البصري والهرمية الطباعية", "Optical Keylines & Typography Hierarchy", "h2", style="font-family:var(--font-display);margin:10px 0 18px")}
      <div class="grid-2">
        <div class="card" style="display:grid;place-items:center;min-height:260px">
          <div style="width:168px;height:168px;border-radius:38px;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;box-shadow:var(--shadow);position:relative">
            <svg width="76" height="76" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
          </div>
          {_bi("أيقونة أساسية 1024 بكسل · نسبة انحناء 22.3% · سماكة خط 1.75 بكسل", "1024px Master · 22.3% Squircle Radius · 1.75px Stroke", "div", "mono", "font-size:12px;color:var(--muted);margin-top:14px")}
        </div>
        <div class="card">
          {_bi("أ ب ج د 0123", "Aa Bb Cc 0123", "div", style="font-family:var(--font-display);font-size:40px;font-weight:800;line-height:1.06;letter-spacing:-0.03em")}
          {_bi("عناوين مضبوطة التباعد مع نصوص مريحة بارتفاع سطر 1.55 وأرقام مجدولة ثابتة المحاذاة: $1,284,990.00", "Display tight tracking (-0.03em) paired with readable 1.55 line-height body and aligned tabular numbers: $1,284,990.00", "p", style="color:var(--muted);font-size:14px")}
        </div>
      </div>
    </div>
    """
    p4 = f"""
    <div class="wrap">
      {_bi("الصفحة 4 · مختبر الحركة والتفاعلات الدقيقة", "Page 4 · Motion & Micro-Interaction Lab", "span", "pill")}
      {_bi("معايرة الفيزياء والاستجابة اللمسية", "Live Physics & Gesture Calibration", "h2", style="font-family:var(--font-display);margin:10px 0 18px")}
      <div class="card">
        {_bi("اضغط على أي زر لاختبار استجابة الضغط الفوري (0.96) ومنحنيات التباطؤ السلسة.", "Click any button to test active press feedback (scale 0.96) and smooth exponential easing.", "p", style="color:var(--muted);margin:0 0 16px")}
        <div class="grid-3">
          <button type="button" class="btn-main" onclick="showToast(tBi('تم تشغيل نابض 380 / 32', 'Spring 380/32 triggered'))" data-ar="تشغيل النابض" data-en="Trigger Spring">Trigger Spring</button>
          <button type="button" class="btn-ghost" onclick="showToast(tBi('انتقال تبويب انزلاقي 200 م.ث', '200ms slide tab transition'))" data-ar="انتقال انزلاقي" data-en="Slide Transition">Slide Transition</button>
          <button type="button" class="btn-ghost" onclick="toggleDrawer()" data-ar="فتح درج المواصفات" data-en="Open Spec Drawer">Open Spec Drawer</button>
        </div>
      </div>
    </div>
    """
    return [p1, p2, p3, p4, _specs_page_html(sys_obj)]



FIGURE_RE = re.compile(r"(?<![\w.,])([$€£])(\d{1,3}(?:,\d{3})+)(\.\d+)?|(?<![\w.])([+−-])(\d{1,2})\.(\d)%")


def _vary_figures(page: str, system_id: str) -> str:
    """Scale every invented money figure and signed percentage by a factor drawn from the system id.

    Shared page templates keep their layout, but no two systems show the same numbers (DC-036).
    Scripts and styles are left alone; the same figure maps to the same value within a page.
    """
    import hashlib

    def factor(fig: str) -> float:
        h = int(hashlib.sha256(f"{system_id}:{fig}".encode()).hexdigest()[:8], 16)
        return 0.55 + (h % 1250) / 1000  # 0.55 - 1.80

    def swap(m: re.Match) -> str:
        if m.group(1):
            value = int(m.group(2).replace(",", "")) * factor(m.group(0))
            cents = m.group(3) or ""
            return f"{m.group(1)}{round(value):,}{cents}"
        value = float(f"{m.group(5)}.{m.group(6)}") * factor(m.group(0))
        return f"{m.group(4)}{min(value, 99.9):.1f}%"

    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", page, flags=re.S | re.I)
    return "".join(part if i % 2 else FIGURE_RE.sub(swap, part) for i, part in enumerate(parts))


# Four page shells, picked from the system id, so the 35 demos do not share one top bar with pills
# (references/04 #13, ROADMAP-v2 W5). All keep the same tabs, tools and keyboard order.
BRIEFS = brief_pages.load()
SHELLS = ("bar", "rail", "masthead", "index")
SHELL_CSS = """
    /* rail: page list as a vertical rail on the reading side */
    @media (min-width: 900px) {
      body.shell-rail { padding-inline-start: 212px; }
      body.shell-rail .demo-bar { position: fixed; inset-block: 0; inset-inline-start: 0; inline-size: 200px;
        flex-direction: column; align-items: stretch; justify-content: flex-start; gap: 18px; padding: 22px 14px;
        border-bottom: 0; border-inline-end: 1px solid var(--line); }
      body.shell-rail .page-tabs { flex-direction: column; overflow: visible; }
      body.shell-rail .page-tab { border-radius: 0; border: 0; border-inline-start: 3px solid transparent; justify-content: flex-start; }
      body.shell-rail .page-tab.active { background: transparent; color: var(--ink); border-inline-start-color: var(--accent); }
      body.shell-rail .demo-tools { margin-block-start: auto; }
    }
    /* masthead: a large name like a journal's masthead, page names as an underlined contents line */
    body.shell-masthead .demo-bar { position: static; display: grid; justify-items: center; gap: 10px; padding-block: 26px 0;
      backdrop-filter: none; background: var(--bg); }
    body.shell-masthead .demo-brand { font-family: var(--font-display); font-size: clamp(24px, 4vw, 40px); font-weight: 700; }
    body.shell-masthead .demo-brand .demo-dot { display: none; }
    body.shell-masthead .page-tabs { justify-content: center; gap: 0; border-block: 1px solid var(--ink); inline-size: 100%; }
    body.shell-masthead .page-tab { border: 0; border-radius: 0; text-transform: none; }
    body.shell-masthead .page-tab.active { background: transparent; color: var(--ink); box-shadow: inset 0 -3px 0 var(--accent); }
    body.shell-masthead .demo-tools { position: absolute; inset-block-start: 12px; inset-inline-end: 14px; }
    /* index: numbered page list with the tools folded to the end, no pill buttons */
    body.shell-index .demo-bar { counter-reset: pg; }
    body.shell-index .page-tab { border: 0; border-radius: 0; padding-inline: 10px; }
    body.shell-index .page-tab::before { counter-increment: pg; content: counter(pg, decimal-leading-zero) " "; color: var(--accent); font-variant-numeric: tabular-nums; }
    body.shell-index .page-tab.active { background: transparent; color: var(--ink); text-decoration: underline 2px var(--accent); text-underline-offset: 6px; }
"""


def _shell_of(sys_obj: dict) -> str:
    import hashlib
    return SHELLS[int(hashlib.sha256(("shell:" + sys_obj["id"]).encode()).hexdigest(), 16) % len(SHELLS)]


def _ignore_css(sys_obj: dict) -> str:
    """Audit exceptions a system's brief states on purpose, written as reasoned dc-ignore comments."""
    brief = BRIEFS.get(sys_obj.get("id"), {}) if isinstance(BRIEFS, dict) else {}
    return "".join(f"/* dc-ignore {rule}: {why} */\n" for rule, why in sorted((brief.get("dc_ignore") or {}).items()))


def render_demo_html(sys_obj: dict) -> str:
    eng = sys_obj["engineering"]
    arch = eng["architecture"]
    if arch == "mobile-app":
        pages_html = _mobile_app_pages(sys_obj)
    elif arch in ("saas-dashboard", "desktop-software"):
        pages_html = _dashboard_pages(sys_obj)
    elif arch in ("component-system", "brand-icon-kit"):
        pages_html = _component_and_brand_pages(sys_obj)
    else:
        pages_html = _website_pages(sys_obj)

    brief = BRIEFS.get(sys_obj["id"])
    if brief:
        pages_html = brief_pages.pages(sys_obj, brief) + [_specs_page_html(sys_obj)]
    default_lang = "ar" if sys_obj.get("rtl") else "en"
    dir_attr = "rtl" if default_lang == "ar" else "ltr"
    labels = brief_pages.tab_labels(brief) if brief else [_split_page_label(pt) for pt in eng["pages"]]
    tabs_list = []
    for i, (ar_t, en_t) in enumerate(labels):
        active = " active" if i == 0 else ""
        tabs_list.append(
            f'<button type="button" class="page-tab{active}" data-page="{i}" data-ar="{html.escape(ar_t)}" data-en="{html.escape(en_t)}" onclick="goPage({i})">{html.escape(en_t)}</button>'
        )
    tabs_html = "".join(tabs_list)
    if sys_obj.get("signature"):
        pages_html = [demo_signature.apply(pages_html[0], sys_obj), *pages_html[1:]]
    views_html = "".join(
        f'<section class="page-view{" active" if i == 0 else ""}" id="dc-page-{i}">{content}</section>'
        for i, content in enumerate(pages_html)
    )

    tokens_json_str = json.dumps(sys_obj["tokens"], ensure_ascii=False)
    eng_json_str = json.dumps(eng, ensure_ascii=False)
    sys_id = html.escape(sys_obj["id"])
    sys_name_en = html.escape(sys_obj["name_en"])
    sys_name_ar = html.escape(sys_obj["name_ar"])

    drawer_swatches = "".join(
        f'<div class="swatch-row"><div style="display:flex;align-items:center;gap:8px"><span class="swatch-chip" style="background:var({k})"></span><code class="mono">{html.escape(k)}</code></div><code class="mono">{html.escape(v)}</code></div>'
        for k, v in sys_obj["tokens"].items() if k.startswith(("--bg", "--surface", "--ink", "--muted", "--line", "--accent"))
    )

    return _vary_figures(f"""<!DOCTYPE html>
<html lang="{default_lang}" dir="{dir_attr}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title data-ar="{sys_name_ar} — تصميم تفاعلي متعدد الصفحات" data-en="{sys_name_en} — Multi-Page Interactive Design">{sys_name_en} — Multi-Page Interactive Design</title>
  <script>(function(){{try{{var s=new URLSearchParams(location.search),r=document.documentElement;if(s.get('embed')==='1')r.classList.add('embed-mode');var l=s.get('lang');if(l==='ar'||l==='en'){{r.setAttribute('lang',l);r.setAttribute('dir',l==='ar'?'rtl':'ltr');}}}}catch(e){{}}}})();</script>
{font_link_tags(sys_obj["tokens"]["--font-display"], sys_obj["tokens"]["--font-body"])}  <style>{_ignore_css(sys_obj)}{_base_css(sys_obj)}{SHELL_CSS}{demo_signature.css(sys_obj) if sys_obj.get("signature") else ""}</style>
</head>
<body class="shell-{_shell_of(sys_obj)}">
  <header class="demo-bar">
    <div class="demo-brand">
      <span class="demo-dot"></span>
      <span data-ar="{sys_name_ar}" data-en="{sys_name_en}">{sys_name_en}</span>
    </div>
    <nav class="page-tabs" aria-label="Multi-page switcher">{tabs_html}</nav>
    <div class="demo-tools">
      {_icon_btn("languages", "English", "العربية", "tool-btn", "toggleLang()")}
      {_icon_btn("sliders-horizontal", "القياسات", "Specs", "tool-btn", "toggleDrawer()")}
      {_icon_btn("download", "تصدير الرموز", "Tokens JSON", "tool-btn", "exportW3CJson()")}
    </div>
  </header>

  {views_html}

  <dialog class="spec-drawer" id="specDrawer" aria-label="Engineering Specifications">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      {_bi("القياسات والمواصفات الهندسية", "Engineering Specifications", "h2", style="font-size:inherit;margin:0")}
      {_icon_btn("x", "إغلاق", "Close", "tool-btn", "toggleDrawer()")}
    </div>
    <div class="spec-kv">{_bi("الشبكة الأساسية", "Grid Base")}<strong class="mono">{eng['base_grid_px']}px</strong></div>
    <div class="spec-kv">{_bi("الانحناء الخارجي", "Outer Radius")}<strong class="mono">{eng['outer_radius_px']}px</strong></div>
    <div class="spec-kv">{_bi("الانحناء الداخلي", "Inner Radius")}<strong class="mono">{eng['inner_radius_px']}px</strong></div>
    <div class="spec-kv">{_bi("معادلة التداخل", "Formula")}<strong class="mono" dir="ltr">{html.escape(eng['radius_formula'])}</strong></div>
    <div class="spec-kv">{_bi("أدنى هدف لمس", "Min Tap Target")}<strong class="mono">{eng['min_tap_target_px']}px</strong></div>
    <div class="spec-kv">{_bi("منحنى الحركة", "Motion Curve")}<strong class="mono" dir="ltr">{html.escape(eng['motion']['curve'])}</strong></div>
    <div class="spec-kv">{_bi("النابض", "Spring")}<strong class="mono" dir="ltr">{html.escape(eng['motion']['spring'])}</strong></div>
    {demo_signature.drawer_rows(sys_obj) if sys_obj.get("signature") else ""}
    {_bi("رموز الألوان", "Color Tokens", "h3", style="margin:16px 0 8px;font-size:13px")}
    {drawer_swatches}
    <div style="display:grid;gap:8px;margin-top:16px">
      <button type="button" class="btn-main" onclick="exportCSS()" data-ar="نسخ رموز الأنماط" data-en="Copy CSS :root">Copy CSS :root</button>
      <button type="button" class="btn-ghost" onclick="exportW3CJson()" data-ar="تحميل رموز التصميم" data-en="Download Tokens JSON">Download Tokens JSON</button>
      <button type="button" class="btn-ghost" onclick="exportTailwind()" data-ar="نسخ إعدادات تايلويند" data-en="Copy Tailwind Theme">Copy Tailwind Theme</button>
    </div>
  </dialog>

  <div class="toast-bar" id="toastBar" role="status" aria-live="polite"></div>

  <script>
    const DC_ID = "{sys_id}";
    const DC_TOKENS = {tokens_json_str};
    const DC_ENG = {eng_json_str};
    function isArLang() {{ return document.documentElement.getAttribute("lang") === "ar"; }}
    function tBi(ar, en) {{ return isArLang() ? ar : en; }}
    function applyDemoLang(lang) {{
      const isAr = lang === "ar";
      document.documentElement.setAttribute("lang", isAr ? "ar" : "en");
      document.documentElement.setAttribute("dir", isAr ? "rtl" : "ltr");
      document.querySelectorAll("[data-ar][data-en]").forEach(el => {{
        el.textContent = el.getAttribute(isAr ? "data-ar" : "data-en");
      }});
      document.querySelectorAll("input[data-val-ar][data-val-en]").forEach(el => {{
        el.value = el.getAttribute(isAr ? "data-val-ar" : "data-val-en");
        if (el.hasAttribute("data-label-ar")) el.setAttribute("aria-label", el.getAttribute(isAr ? "data-label-ar" : "data-label-en"));
      }});
      const titleEl = document.querySelector("title[data-ar][data-en]");
      if (titleEl) document.title = titleEl.getAttribute(isAr ? "data-ar" : "data-en");
    }}
    function toggleLang() {{
      const next = isArLang() ? "en" : "ar";
      applyDemoLang(next);
      try {{ localStorage.setItem("dc-lang", next); }} catch (e) {{}}
      showToast(next === "ar" ? "تم التبديل إلى اللغة العربية" : "Switched to English");
    }}
    (function initDemoPrefs() {{
      const sp = new URLSearchParams(location.search);
      if (sp.get("embed") === "1") {{
        document.documentElement.classList.add("embed-mode");
        document.body.classList.add("embed-mode");
      }}
      let wpLang = null, lsLang = null;
      try {{ if (window.name && window.name.startsWith("DC_PREFS:")) wpLang = JSON.parse(window.name.slice(9)).lang; }} catch (e) {{}}
      try {{ lsLang = localStorage.getItem("dc-lang"); }} catch (e) {{}}
      const defLang = document.documentElement.getAttribute("lang") === "ar" ? "ar" : "en";
      const lang = sp.get("lang") || wpLang || lsLang || defLang;
      applyDemoLang(lang);
      window.addEventListener("message", (ev) => {{
        if (ev.data && ev.data.type === "dc-sync" && (ev.data.lang === "ar" || ev.data.lang === "en")) {{
          applyDemoLang(ev.data.lang);
        }}
      }});
    }})();
    function goPage(idx) {{
      document.querySelectorAll(".page-view").forEach((el, i) => el.classList.toggle("active", i === idx));
      document.querySelectorAll(".demo-bar .page-tab").forEach((btn, i) => {{
        const on = i === idx;
        btn.classList.toggle("active", on);
        if (on) {{
          const bar = btn.parentElement;
          if (bar && bar.scrollWidth > bar.clientWidth + 2) {{
            const br = bar.getBoundingClientRect(), ar = btn.getBoundingClientRect();
            bar.scrollLeft += (ar.left + ar.width / 2) - (br.left + br.width / 2);
          }}
        }}
      }});
      document.querySelectorAll(".tab-bar .tab-item").forEach((btn, i) => {{
        if (i === idx) btn.setAttribute("aria-current", "page"); else btn.removeAttribute("aria-current");
      }});
      window.scrollTo({{ top: 0, behavior: "smooth" }});
    }}
    document.querySelectorAll(".page-tabs").forEach(bar => {{
      bar.addEventListener("wheel", (e) => {{
        if (bar.scrollWidth > bar.clientWidth + 2 && Math.abs(e.deltaY) > Math.abs(e.deltaX)) {{
          e.preventDefault();
          bar.scrollLeft += (getComputedStyle(bar).direction === "rtl" ? -1 : 1) * e.deltaY;
        }}
      }}, {{ passive: false }});
    }});
    let drawerOpener = null;
    function toggleDrawer() {{
      const d = document.getElementById("specDrawer");
      if (d.open) {{ d.close(); return; }}
      drawerOpener = document.activeElement;
      if (d.show) d.show(); else d.setAttribute("open", "");
    }}
    document.getElementById("specDrawer").addEventListener("close", () => {{
      if (drawerOpener && drawerOpener.focus) drawerOpener.focus();
    }});
    document.addEventListener("keydown", (e) => {{
      const d = document.getElementById("specDrawer");
      if (e.key === "Escape" && d.open) d.close();
    }});
    let motionFlip = false;
    function triggerMotionSample() {{
      const box = document.getElementById("motionBox");
      if (!box) return;
      motionFlip = !motionFlip;
      const dx = isArLang() ? -84 : 84;
      box.style.transform = motionFlip ? `translateX(${{dx}}px) scale(1.06)` : "translateX(0) scale(1)";
    }}
    function showToast(msg) {{
      const t = document.getElementById("toastBar");
      t.textContent = msg;
      t.classList.add("show");
      clearTimeout(window._dcToast);
      window._dcToast = setTimeout(() => t.classList.remove("show"), 2200);
    }}
    function exportCSS() {{
      const css = ":root {{\\n" + Object.entries(DC_TOKENS).map(([k,v]) => `  ${{k}}: ${{v}};`).join("\\n") + "\\n}}";
      navigator.clipboard?.writeText(css);
      showToast(tBi("تم نسخ رموز الأنماط!", "CSS :root tokens copied!"));
    }}
    function exportTailwind() {{
      const tw = JSON.stringify({{
        theme: {{
          extend: {{
            colors: {{ bg: DC_TOKENS["--bg"], surface: DC_TOKENS["--surface"], ink: DC_TOKENS["--ink"], muted: DC_TOKENS["--muted"], accent: DC_TOKENS["--accent"] }},
            borderRadius: {{ card: DC_TOKENS["--radius-card"], btn: DC_TOKENS["--radius-btn"] }}
          }}
        }}
      }}, null, 2);
      navigator.clipboard?.writeText(tw);
      showToast(tBi("تم نسخ إعدادات تايلويند!", "Tailwind config copied!"));
    }}
    function exportW3CJson() {{
      const w3c = {{ system: DC_ID, tokens: DC_TOKENS, engineering: DC_ENG }};
      const blob = new Blob([JSON.stringify(w3c, null, 2)], {{ type: "application/json" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = DC_ID + ".tokens.json";
      a.click();
      showToast(tBi("تم تحميل " + DC_ID + ".tokens.json", "Downloaded " + DC_ID + ".tokens.json"));
    }}
  </script>
</body>
</html>
""", sys_obj["id"])


def generate_all_demos(systems: list, demos_dir: Path) -> int:
    demos_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for sys_obj in systems:
        out_file = demos_dir / f"{sys_obj['id']}.html"
        out_file.write_text(render_demo_html(sys_obj), encoding="utf-8", newline="\n")
        count += 1
    return count


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    systems = json.loads((root / "references" / "catalog-data.json").read_text(encoding="utf-8"))
    n = generate_all_demos(systems, root / "showcase" / "demos")
    print(f"Generated {n} complete 5-page interactive demos ({n * 5} pages total) in {root / 'showcase' / 'demos'}")
