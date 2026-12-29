#!/usr/bin/env python3
"""
The signature of each catalogue system (references/19-signature.md), drawn on its demo.

Every system in references/catalog-data.json declares a `signature`: a source, one proportion, one
heritage layout, a type pairing with a reason, an optional geometric motif and one motion moment.
This module turns that declaration into the demo's first screen:

- the layout replaces the plain run of three cards (or frames the phones on mobile demos);
- the proportion sizes that layout (a two-track grid in the ratio, or an aspect-ratio);
- the motif, when the system has one, appears once (frame, fourth quarter, medallion or divider);
- the motion moment plays once when the first page opens; reduced motion turns it off.

    python3 scripts/demo_signature.py --list      # print every system's signature
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder

from geometry_svg import tile_css

ROOT = Path(__file__).resolve().parent.parent
RATIOS = {"2:3": (2, 3), "3:4": (3, 4), "1:2": (1, 2), "1:√2": (1, 1.414), "golden": (1, 1.618)}
LAYOUTS = {
    "bands": ("horizontal bands, one theme per band", "أشرطة أفقية، موضوع لكل شريط"),
    "registers": ("ruled registers, like a ledger page", "سجلات مسطّرة كصفحة دفتر"),
    "ablaq": ("ablaq bands of alternating stone", "أشرطة الأبلق بحجر متناوب"),
    "field-border": ("a calm field inside a patterned border", "حقل هادئ داخل إطار مزخرف"),
    "quadrants": ("four quarters around crossing channels", "أربعة أرباع حول قنوات متقاطعة"),
    "kente-strips": ("narrow strips side by side", "أشرطة ضيقة جنبًا إلى جنب"),
    "ma-space": ("ma: deliberate empty space on the reading side", "الـ ما: فراغ مقصود في جهة البداية"),
    "medallion": ("a central medallion between two panels", "ميدالية مركزية بين لوحين"),
    "tatami": ("tatami mats: one long mat and two short ones", "حُصُر التاتامي: حصيرة طويلة واثنتان قصيرتان"),
}
MOTIONS = {
    "rise": ("the first group settles in, one item after another", "المجموعة الأولى تستقر عنصرًا بعد عنصر"),
    "crossfade": ("a slow crossfade as the first page opens", "ظهور تدريجي بطيء عند فتح الصفحة الأولى"),
    "fill": ("outline first, then the fill", "الخط أولًا ثم التعبئة"),
    "draw": ("a rule draws in from the reading side", "خط يُرسم من جهة البداية"),
    "sheen": ("one glazed sheen across the main button", "لمعة واحدة تمر على الزر الرئيسي"),
    "spotlight": ("a spotlight on the middle item, the rest come up after", "ضوء على العنصر الأوسط ثم يظهر الباقي"),
    "shimmer": ("one slow shimmer across the first group", "بريق بطيء واحد يمر على المجموعة الأولى"),
}
MOTIF_PLACE = {"field-border": ("the border of the first group", "إطار المجموعة الأولى"),
               "quadrants": ("the fourth quarter", "الربع الرابع"),
               "medallion": ("the medallion's field", "أرضية الميدالية")}
DIVIDER_PLACE = ("a divider above the first group", "فاصل فوق المجموعة الأولى")


def ratio(sig: dict) -> tuple[float, float]:
    return RATIOS[sig["ratio"]]


def _n(v: float) -> str:
    return f"{v:g}"


def motif_parts(sig: dict) -> tuple[int, str] | None:
    if not sig.get("motif"):
        return None
    points, lattice = sig["motif"].split("-")
    return int(points), lattice


def motif_class(sig: dict) -> str:
    m = motif_parts(sig)
    return f"pattern-{m[0]}-{m[1]}" if m else ""


def motif_place(sig: dict) -> tuple[str, str] | None:
    if not sig.get("motif"):
        return None
    return MOTIF_PLACE.get(sig["layout"], DIVIDER_PLACE)


def _accent_hex(tokens: dict) -> str:
    value = tokens.get("--accent", "")
    return value if re.fullmatch(r"#[0-9a-fA-F]{6}", value) else "#000000"


def css(sys_obj: dict) -> str:
    sig = sys_obj["signature"]
    a, b = ratio(sig)
    lay = sig["layout"]
    split = f"{_n(a)}fr {_n(b)}fr"
    out = [f"""
    /* Signature ({html.escape(sig['source_en'])}): {sig['ratio']}, {lay}, motion {sig['motion']} */
    .sig-caption {{ margin: 14px 0 0; font-size: 13px; color: var(--muted); }}
    .sig-motif {{ grid-column: 1 / -1; block-size: 40px; border-radius: var(--r-inner); margin-block-end: 14px; background-color: var(--surface); }}
    .sig-stage {{ display: grid; gap: 28px; align-items: start; padding: clamp(16px, 3vw, 32px); border-radius: var(--r-card); }}
    .sig-note {{ max-inline-size: 34ch; background: var(--bg); padding: 14px 16px; border-radius: var(--r-inner); }}
    .sig-note h2 {{ font-family: var(--font-display); font-size: clamp(22px, 3vw, 30px); margin: 0 0 8px; }}
    .sig-note p {{ margin: 0; color: var(--muted); font-size: 14px; }}
    .sig-note .sig-caption {{ margin-block-start: 10px; }}
    .device-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 380px)); gap: 24px; justify-content: center; }}
    @media (min-width: 1100px) {{ .sig-stage {{ grid-template-columns: {split}; }} }}
"""]
    # Layout on the first group of cards (web, dashboard, component and brand demos).
    g = ".sig-layout"
    if lay in ("bands", "registers", "ablaq"):
        out.append(f"""
    {g}.{lay} {{ grid-template-columns: 1fr; gap: 0; }}
    {g}.{lay} > * {{ display: grid; grid-template-columns: {split}; column-gap: 28px; align-items: start;
      border-radius: 0; border-inline: 0; border-block-start: 0; box-shadow: none; }}
    {g}.{lay} > * > :first-child {{ grid-column: 1; grid-row: 1 / span 3; align-self: start; justify-self: start; }}
    {g}.{lay} > * > :not(:first-child) {{ grid-column: 2; }}
    @media (max-width: 640px) {{ {g}.{lay} > * {{ grid-template-columns: 1fr; }} {g}.{lay} > * > * {{ grid-column: 1; grid-row: auto; }} }}
""")
        if lay == "bands":
            out.append(f"    {g}.bands > :nth-child(even) {{ background: var(--bg); }}\n")
        elif lay == "registers":
            out.append(f"    {g}.registers {{ border-block-start: 2px solid var(--ink); }}\n"
                       f"    {g}.registers > * {{ background: transparent; border-block-end: 1px solid var(--ink); padding-inline: 0; }}\n")
        else:
            out.append(f"    {g}.ablaq > * {{ border-block-start: 10px solid transparent;"
                       " border-image: repeating-linear-gradient(90deg, var(--accent) 0 24px, var(--bg) 24px 48px) 10; }\n")
    elif lay == "field-border":
        # The frame is patterned: the motif tile when the system has one, otherwise a fine hatch on the accent.
        frame = ("var(--surface)" if sig.get("motif") else
                 "var(--accent); background-image: repeating-linear-gradient(45deg, transparent 0 6px,"
                 " color-mix(in srgb, var(--ink) 22%, transparent) 6px 8px)")
        out.append(f"""
    {g}.field-border {{ padding: clamp(12px, 2vw, 22px); gap: 12px; background-color: {frame};
      border: 1px solid var(--line); border-radius: var(--r-card); }}
    {g}.field-border > * {{ aspect-ratio: {_n(b)} / {_n(a)}; box-shadow: none; }}
""")
    elif lay == "quadrants":
        out.append(f"""
    {g}.quadrants {{ grid-template-columns: {split}; gap: 8px; padding: 8px; background: var(--line); border-radius: var(--r-card); }}
    {g}.quadrants > * {{ border-radius: var(--r-inner); box-shadow: none; border: 0; }}
    {g}.quadrants::after {{ content: ""; border-radius: var(--r-inner); background-color: var(--bg); min-block-size: 96px; }}
    @media (max-width: 640px) {{ {g}.quadrants {{ grid-template-columns: 1fr; }} }}
""")
    elif lay == "kente-strips":
        out.append(f"""
    {g}.kente-strips {{ grid-template-columns: repeat(auto-fit, minmax(170px, 230px)); gap: 6px; justify-content: center; }}
    {g}.kente-strips > * {{ aspect-ratio: {_n(a)} / {_n(b)}; border-radius: 0; border-inline-start: 6px solid var(--accent); }}
    {g}.kente-strips > :nth-child(even) {{ border-inline-start-color: var(--ink); }}
""")
    elif lay == "ma-space":
        out.append(f"""
    {g}.ma-space {{ grid-template-columns: {split}; row-gap: 40px; padding-block: 24px; }}
    {g}.ma-space > * {{ grid-column: 2; background: transparent; border: 0; box-shadow: none; padding-inline: 0; }}
    @media (max-width: 720px) {{ {g}.ma-space {{ grid-template-columns: 1fr; }} {g}.ma-space > * {{ grid-column: 1; }} }}
""")
    elif lay == "medallion":
        out.append(f"""
    {g}.medallion {{ grid-template-columns: 1fr minmax(0, 1.3fr) 1fr; align-items: center; gap: 24px; }}
    {g}.medallion > :nth-child(2) {{ aspect-ratio: {_n(b)} / {_n(a)}; display: grid; align-content: center; text-align: center;
      padding: 32px; outline: 1px solid var(--accent); outline-offset: 8px; background-color: var(--surface); }}
    @media (max-width: 860px) {{ {g}.medallion {{ grid-template-columns: 1fr; }} {g}.medallion > :nth-child(2) {{ aspect-ratio: auto; }} }}
""")
    elif lay == "tatami":
        out.append(f"""
    {g}.tatami {{ grid-template-columns: {_n(b)}fr {_n(a)}fr; gap: 6px; }}
    {g}.tatami > * {{ border-radius: var(--r-inner); }}
    {g}.tatami > :first-child {{ grid-row: span 2; }}
    @media (max-width: 640px) {{ {g}.tatami {{ grid-template-columns: 1fr; }} {g}.tatami > :first-child {{ grid-row: auto; }} }}
""")
    # The same layout as a stage around the phones (mobile demos).
    st = ".sig-stage"
    stage = {
        "bands": f"{st}.bands {{ background: repeating-linear-gradient(180deg, var(--surface) 0 140px, var(--bg) 140px 280px); }}",
        "registers": f"{st}.registers {{ border-block: 2px solid var(--ink); }}",
        "ablaq": f"{st}.ablaq {{ border-block: 12px solid transparent; border-image: repeating-linear-gradient(90deg, var(--accent) 0 28px, var(--bg) 28px 56px) 12; }}",
        "field-border": (f"{st}.field-border {{ border: 10px solid var(--accent);"
                         " border-image: repeating-linear-gradient(45deg, var(--accent) 0 6px, var(--ink) 6px 8px) 10; }"),
        "quadrants": f"{st}.quadrants {{ background: var(--line); }}",
        "kente-strips": f"{st}.kente-strips {{ background: repeating-linear-gradient(90deg, var(--surface) 0 56px, var(--bg) 56px 70px, var(--accent) 70px 76px, var(--bg) 76px 90px); }}",
        "ma-space": f"{st}.ma-space {{ padding-block: clamp(32px, 6vw, 72px); }} {st}.ma-space .device-row {{ justify-content: end; }}",
        "medallion": (f"{st}.medallion .device-row {{ background: radial-gradient(circle at 50% 50%, color-mix(in srgb, var(--accent) 16%, transparent), transparent 62%); }}"
                      f" {st}.medallion .device:nth-child(2) {{ outline: 1px solid var(--accent); outline-offset: 10px; }}"),
        "tatami": (f"{st}.tatami {{ background-image: linear-gradient(var(--line) 1px, transparent 1px), linear-gradient(90deg, var(--line) 1px, transparent 1px);"
                   " background-size: 240px 120px; }"),
    }
    out.append("    " + stage[lay] + "\n")
    # Motif, once.
    m = motif_parts(sig)
    if m:
        selector = f".{motif_class(sig)}"
        if lay == "quadrants":
            selector += f", {g}.quadrants::after"
        elif lay == "medallion":
            selector += f", {g}.medallion > :nth-child(2)"
        out.append(tile_css(m[0], m[1], 48 if m[1] == "square" else 32, _accent_hex(sys_obj["tokens"]), 0.07, 1.0, selector))
    # Motion moment, once, when the first page opens.
    target = f".page-view.active {g} > *, .page-view.active {st} .device"
    mo = sig["motion"]
    if mo == "rise":
        out.append(f"""
    @keyframes sig-rise {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
    {target} {{ animation: sig-rise 420ms var(--ease) both; }}
    .page-view.active {g} > :nth-child(2), .page-view.active {st} .device:nth-child(2) {{ animation-delay: 80ms; }}
    .page-view.active {g} > :nth-child(3), .page-view.active {st} .device:nth-child(3) {{ animation-delay: 160ms; }}
""")
    elif mo == "crossfade":
        out.append(f"""
    @keyframes sig-crossfade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    {target} {{ animation: sig-crossfade 280ms var(--ease) both; }}
""")
    elif mo == "fill":
        out.append(f"""
    @keyframes sig-fill {{ from {{ background-color: transparent; box-shadow: inset 0 0 0 1px var(--accent); }} }}
    {target} {{ animation: sig-fill 560ms var(--ease) both; }}
""")
    elif mo == "draw":
        out.append(f"""
    @keyframes sig-draw {{ from {{ background-size: 0 2px; }} to {{ background-size: 100% 2px; }} }}
    {target} {{ background-image: linear-gradient(var(--accent), var(--accent)); background-repeat: no-repeat;
      background-size: 100% 2px; background-position: left bottom; animation: sig-draw 520ms var(--ease) both; }}
    [dir="rtl"] .page-view.active {g} > *, [dir="rtl"] .page-view.active {st} .device {{ background-position: right bottom; }}
""")
    elif mo == "sheen":
        out.append("""
    @keyframes sig-sheen { from { background-position: 150% 0; } to { background-position: -50% 0; } }
    #dc-page-0.active .btn-main { background-image: linear-gradient(110deg, transparent 35%, color-mix(in srgb, var(--accent-ink) 28%, transparent) 50%, transparent 65%);
      background-size: 250% 100%; background-repeat: no-repeat; animation: sig-sheen 900ms var(--ease) 1 both; }
""")
    elif mo == "spotlight":
        out.append(f"""
    @keyframes sig-spotlight {{ from {{ opacity: 0.35; }} to {{ opacity: 1; }} }}
    {target} {{ animation: sig-spotlight 520ms var(--ease) 260ms both; }}
    .page-view.active {g} > :nth-child(2), .page-view.active {st} .device:nth-child(2) {{ animation-delay: 0ms; }}
""")
    elif mo == "shimmer":
        out.append(f"""
    @keyframes sig-shimmer {{ from {{ background-position: 120% 0; }} to {{ background-position: -20% 0; }} }}
    {target} {{ background-image: linear-gradient(100deg, transparent 40%, color-mix(in srgb, var(--accent) 16%, transparent) 50%, transparent 60%);
      background-size: 300% 100%; background-repeat: no-repeat; animation: sig-shimmer 1600ms var(--ease) both; }}
""")
    return "".join(out)


GROUP_RE = re.compile(r'<(div|section) class="grid-3"')
DEVICE_ROW_RE = re.compile(r'<div class="device-row">|<div style="display:grid;grid-template-columns:repeat\(auto-fit,minmax\(330px,380px\)\);gap:24px;justify-content:center">')


def _bi(ar: str, en: str, tag: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-ar="{html.escape(ar)}" data-en="{html.escape(en)}">{html.escape(en)}</{tag}>'


def caption(sig: dict) -> str:
    lay_en, lay_ar = LAYOUTS[sig["layout"]]
    return _bi(f"التوقيع: {sig['source_ar']} · نسبة {sig['ratio']} · {lay_ar}",
               f"Signature: {sig['source_en']} · {sig['ratio']} · {lay_en}", "p", "sig-caption")


def apply(page: str, sys_obj: dict) -> str:
    """Put the signature on the first page's first group (or around the phones)."""
    sig = sys_obj["signature"]
    lay = sig["layout"]
    divider = (f'<div class="sig-motif {motif_class(sig)}" aria-hidden="true"></div>'
               if sig.get("motif") and lay not in MOTIF_PLACE else "")
    group = GROUP_RE.search(page)
    if group:
        start = group.start()
        tag = group.group(1)
        extra = f" {motif_class(sig)}" if sig.get("motif") and lay == "field-border" else ""
        page = page[:start] + divider + page[start:].replace(
            f'<{tag} class="grid-3"', f'<{tag} class="grid-3 sig-layout {lay}{extra}"', 1)
        close = _matching_close(page, page.rindex("<", 0, page.index("sig-layout")), tag)
        return page[:close] + caption(sig) + page[close:]
    row = DEVICE_ROW_RE.search(page)
    if not row:
        raise ValueError(f"{sys_obj['id']}: no first group or phone row to carry the signature")
    name_en, name_ar = sys_obj["name_en"], sys_obj["name_ar"]
    note = (f'<aside class="sig-note">{_bi(name_ar, name_en, "h2")}'
            f'{_bi(sys_obj["summary_ar"], sys_obj["summary_en"], "p")}{caption(sig)}</aside>')
    opening = f'<div class="sig-stage {lay}">{divider}{note}<div class="device-row">'
    page = page[:row.start()] + opening + page[row.end():]
    close = _matching_close(page, page.index('<div class="device-row">'), "div")
    return page[:close] + "</div>" + page[close:]


def _matching_close(text: str, open_at: int, tag: str) -> int:
    """Index just after the tag that closes the element opened at open_at."""
    depth = 0
    pattern = re.compile(rf"<(/?){tag}\b[^>]*>")
    for m in pattern.finditer(text, open_at):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError(f"unclosed <{tag}> at {open_at}")


def drawer_rows(sys_obj: dict) -> str:
    sig = sys_obj["signature"]
    lay_en, lay_ar = LAYOUTS[sig["layout"]]
    mo_en, mo_ar = MOTIONS[sig["motion"]]
    place = motif_place(sig)
    motif_en = (f"{sig['motif'].replace('-', '-point ')} tile in {place[0]}" if place else "none: the layout carries the ornament")
    motif_ar = (f"بلاطة {sig['motif'].split('-')[0]} رؤوس في {place[1]}" if place else "لا يوجد: التخطيط يحمل الزخرفة")
    rows = [("المصدر", "Source", sig["source_ar"], sig["source_en"]),
            ("النسبة", "Proportion", sig["ratio"], sig["ratio"]),
            ("التخطيط", "Layout", lay_ar, lay_en),
            ("الخطوط", "Type", sig["type_ar"], sig["type_en"]),
            ("الزخرفة", "Motif", motif_ar, motif_en),
            ("لحظة الحركة", "Motion", mo_ar, mo_en)]
    body = "".join(f'<div class="spec-kv">{_bi(ar_k, en_k, "span")}{_bi(ar_v, en_v, "strong")}</div>'
                   for ar_k, en_k, ar_v, en_v in rows)
    return '<h3 data-ar="التوقيع" data-en="Signature" style="margin:16px 0 8px;font-size:13px">Signature</h3>' + body


def design_md_lines(sys_obj: dict, display_font: str, body_font: str) -> list[str]:
    sig = sys_obj["signature"]
    lay_en = LAYOUTS[sig["layout"]][0]
    place = motif_place(sig)
    if place:
        points, lattice = motif_parts(sig)
        motif = (f"{points}-point tile (`geometry_svg.py tile --points {points} --lattice {lattice} --format css`)"
                 f" in {place[0]} only")
    else:
        motif = "none; the layout carries the ornament"
    return [
        f"Source: {sig['source_en']}",
        f"- Proportion: {sig['ratio']}, sizing the first screen's layout (two-track split or aspect-ratio)",
        f"- Layout: {lay_en}, on the first screen instead of a run of equal cards",
        f"- Type: {sig['type_en']}",
        f"- Motif: {motif}",
        f"- Motion: {MOTIONS[sig['motion']][0]}, on the system curve; reduced motion turns it off",
    ]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Each catalogue system's declared signature")
    ap.add_argument("--list", action="store_true")
    ap.parse_args(argv)
    systems = json.loads((ROOT / "references" / "catalog-data.json").read_text(encoding="utf-8"))
    for s in systems:
        sig = s["signature"]
        print(f"{s['id']:20} {sig['ratio']:7} {sig['layout']:13} {sig.get('motif') or '-':10} {sig['motion']:10} {sig['source_en']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
