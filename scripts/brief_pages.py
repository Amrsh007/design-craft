#!/usr/bin/env python3
"""
Pages 1 to 4 of each demo, built from the system's own brief (data/system-briefs.json).

Every style system describes one product of its own: its name, audience, page names, headline, three
key points, five records (listings, issues, articles, rows) and three figures. The brief's kind picks a
page composition that fits the product:

    launch     product site: split hero, point-by-point page, changelog timeline, sign-up page
    commerce   storefront, item page, basket, checkout
    editorial  cover, long article with a pull quote, archive, subscribe or book page
    dashboard  overview with sidebar, chart and insights, status board, settings
    desktop    app window with panes, full table, command palette, reading page
    component  component previews, states matrix, sandbox, empty/loading/error states
    brand      wordmark on its construction grid, construction, icon set, usage
    mobile     two phone screens per page; the first screen's hero follows the brief's variant

Page 5 (the engineering spec page) stays in full_demos.py. The first page always holds one group of
three items (`grid-3`) or a phone row (`device-row`), where demo_signature.py draws the signature.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from icons import inline_svg

ROOT = Path(__file__).resolve().parent.parent
BRIEFS = ROOT / "data" / "system-briefs.json"
E = html.escape


def load() -> dict:
    return json.loads(BRIEFS.read_text(encoding="utf-8"))


def bi(pair, tag: str = "span", cls: str = "", style: str = "") -> str:
    en, ar = pair[0], pair[1]
    c = f' class="{cls}"' if cls else ""
    s = f' style="{E(style)}"' if style else ""
    return f'<{tag}{c}{s} data-ar="{E(ar)}" data-en="{E(en)}">{E(en)}</{tag}>'


def ic(name: str, size: int = 18) -> str:
    return inline_svg(name, size)


def btn(pair, cls: str = "btn-main", go: int | None = None, toast=None, style: str = "") -> str:
    if go is not None:
        action = f"goPage({go})"
    else:
        en, ar = toast or (pair[0], pair[1])
        action = f"showToast(tBi('{E(ar)}', '{E(en)}'))"
    s = f' style="{E(style)}"' if style else ""
    return (f'<button type="button" class="{cls}"{s} onclick="{action}" data-ar="{E(pair[1])}" '
            f'data-en="{E(pair[0])}">{E(pair[0])}</button>')


def item(b, i) -> tuple:
    t = b["items"][i]
    return (t[0], t[1]), (t[2], t[3])


def rec(b, i) -> tuple:
    r = b["records"][i]
    return (r[0], r[1]), (r[2], r[3]), r[4]


def kpi(b, i) -> tuple:
    k = b["kpis"][i]
    return (k[0], k[1]), k[2]


def page_name(b, i) -> tuple:
    return tuple(b["pages"][i])


H1 = "font-family:var(--font-display);font-size:clamp(30px,4.6vw,54px);line-height:1.06;letter-spacing:-0.025em;margin:0 0 16px"
H1S = "font-family:var(--font-display);font-size:clamp(26px,3.4vw,40px);line-height:1.1;margin:0 0 14px"
H2 = "font-family:var(--font-display);font-size:1.2em;margin:0 0 8px"
MUTED = "color:var(--muted);margin:0"


def three_items(b, cls: str = "card") -> str:
    out = []
    for i in range(3):
        title, text = item(b, i)
        out.append(f'<article class="{cls}">{bi(title, "h2", style=H2)}{bi(text, "p", style=MUTED + ";font-size:14px")}</article>')
    return f'<section class="grid-3">{"".join(out)}</section>'


def records_table(b, heads, status_col: bool = True) -> str:
    rows = []
    for i in range(5):
        name, detail, val = rec(b, i)
        cell = f'<span class="pill">{E(val)}</span>' if status_col else f'<strong class="num">{E(val)}</strong>'
        rows.append(f"<tr><td>{bi(name, 'strong')}</td><td>{bi(detail)}</td><td>{cell}</td></tr>")
    th = "".join(f"<th>{bi(h)}</th>" for h in heads)
    return f'<table class="dc-tbl"><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def is_money(v: str) -> bool:
    return any(sym in v for sym in "$€£") or v.startswith("SAR")


# --- launch -----------------------------------------------------------------------------------
def launch(b) -> list[str]:
    prod = tuple(b["product"])
    nav = "".join(f'<a href="#p{i}" onclick="goPage({i});return false" style="color:inherit;text-decoration:none" '
                  f'data-ar="{E(b["pages"][i][1])}" data-en="{E(b["pages"][i][0])}">{E(b["pages"][i][0])}</a>' for i in (1, 2, 3))
    figures = "".join(f'<div style="padding-block:14px;border-block-end:1px solid var(--line)">{bi(kpi(b, i)[0], "div", style="font-size:13px;color:var(--muted)")}'
                      f'<div class="num" style="font-family:var(--font-display);font-size:34px;font-weight:700">{E(kpi(b, i)[1])}</div></div>' for i in range(3))
    p1 = f"""
    <div class="wrap">
      <header style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:48px">
        {bi(prod, "strong", style="font-family:var(--font-display);font-size:20px")}
        <nav style="display:flex;gap:18px;font-size:14px;color:var(--muted)">{nav}</nav>
        {btn(tuple(b["cta"]), go=3)}
      </header>
      <section style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:40px;align-items:end;margin-bottom:48px">
        <div>{bi(tuple(b["headline"]), "h1", style=H1)}{bi(tuple(b["lead"]), "p", style=MUTED + ";font-size:18px;max-width:52ch;margin-bottom:24px")}
          <div style="display:flex;gap:12px;flex-wrap:wrap">{btn(tuple(b["cta"]), go=3)}{btn(page_name(b, 1), "btn-ghost", go=1)}</div></div>
        <div>{figures}</div>
      </section>
      {three_items(b)}
    </div>"""
    rows = []
    for i in range(3):
        title, text = item(b, i)
        label, val = kpi(b, i)
        rows.append(f"""<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:28px;align-items:center;padding-block:32px;border-block-end:1px solid var(--line)">
          <div>{bi(title, "h2", style=H1S)}{bi(text, "p", style=MUTED + ";font-size:17px")}</div>
          <div class="well" style="padding:28px">{bi(label, "div", style="font-size:13px;color:var(--muted)")}<div class="num" style="font-family:var(--font-display);font-size:48px;font-weight:700">{E(val)}</div></div>
        </div>""")
    p2 = f'<div class="wrap">{bi(page_name(b, 1), "h1", style=H1S)}{"".join(rows)}</div>'
    entries = []
    for i in range(5):
        name, date, tag = rec(b, i)
        entries.append(f"""<li style="display:grid;grid-template-columns:8em 1fr auto;gap:18px;align-items:baseline;padding-block:16px;border-block-end:1px solid var(--line)">
          {bi(date, "span", style="color:var(--muted);font-size:13px")}{bi(name, "strong")}<span class="pill">{E(tag)}</span></li>""")
    p3 = f'<div class="wrap" style="max-width:860px">{bi(page_name(b, 2), "h1", style=H1S)}<ol style="list-style:none;margin:24px 0 0;padding:0">{"".join(entries)}</ol></div>'
    p4 = conversion_page(b, 3)
    return [p1, p2, p3, p4]


def conversion_page(b, idx: int) -> str:
    checks = "".join(f'<li style="display:flex;gap:10px;align-items:flex-start;padding-block:8px">{ic("check", 18)}<span>{bi(item(b, i)[0], "strong")} · {bi(item(b, i)[1])}</span></li>' for i in range(3))
    return f"""
    <div class="wrap">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:40px;align-items:start">
        <div>{bi(page_name(b, idx), "h1", style=H1S)}{bi(tuple(b["lead"]), "p", style=MUTED + ";margin-bottom:18px")}<ul style="list-style:none;margin:0;padding:0">{checks}</ul></div>
        <form class="card" onsubmit="event.preventDefault();showToast(tBi('تم الإرسال', 'Sent'))" style="display:grid;gap:12px">
          <label style="display:grid;gap:6px;font-size:13px">{bi(("Name", "الاسم"))}<input class="field" type="text" autocomplete="name"></label>
          <label style="display:grid;gap:6px;font-size:13px">{bi(("Email", "البريد الإلكتروني"))}<input class="field" type="email" autocomplete="email" dir="ltr"></label>
          <button type="submit" class="btn-main" data-ar="{E(b["cta"][1])}" data-en="{E(b["cta"][0])}">{E(b["cta"][0])}</button>
        </form>
      </div>
    </div>"""


# --- commerce ---------------------------------------------------------------------------------
def thumb(i: int, tall: bool = False) -> str:
    ratio = "3 / 4" if tall else "4 / 3"
    tints = ("var(--soft-tint)", "var(--badge-bg)", "var(--surface)", "var(--soft-tint)", "var(--badge-bg)")
    return f'<div aria-hidden="true" style="aspect-ratio:{ratio};border-radius:var(--r-inner);background:{tints[i % 5]};border:1px solid var(--line)"></div>'


def commerce(b) -> list[str]:
    prod = tuple(b["product"])
    name0, det0, price0 = rec(b, 0)
    cards = []
    for i in range(1, 5):
        name, det, price = rec(b, i)
        cards.append(f'<article style="display:grid;gap:8px">{thumb(i)}{bi(name, "h2", style="font-size:15px;margin:0")}{bi(det, "p", style=MUTED + ";font-size:13px")}<strong class="num">{E(price)}</strong></article>')
    p1 = f"""
    <div class="wrap">
      <header style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-bottom:32px">
        {bi(prod, "strong", style="font-family:var(--font-display);font-size:22px;margin-inline-end:auto")}
        <input class="field" type="search" style="max-width:280px" aria-label="Search" data-label-ar="بحث" data-label-en="Search">
        <button type="button" class="tool-btn" onclick="goPage(2)">{ic("shopping-cart")}{bi(page_name(b, 2))}</button>
      </header>
      <section style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:32px;align-items:center;margin-bottom:40px">
        <div>{bi(tuple(b["headline"]), "h1", style=H1)}{bi(tuple(b["lead"]), "p", style=MUTED + ";font-size:17px")}</div>
        <article class="card" style="display:grid;gap:10px">{thumb(0)}{bi(name0, "h2", style=H2)}{bi(det0, "p", style=MUTED)}
          <div style="display:flex;justify-content:space-between;align-items:center"><strong class="num" style="font-size:22px">{E(price0)}</strong>{btn(tuple(b["cta"]), go=1)}</div></article>
      </section>
      {three_items(b)}
      <section class="grid-4" style="margin-top:32px">{"".join(cards)}</section>
    </div>"""
    specs = "".join(f'<div style="padding-block:12px;border-block-end:1px solid var(--line)">{bi(item(b, i)[0], "strong")}{bi(item(b, i)[1], "p", style=MUTED + ";font-size:14px")}</div>' for i in range(3))
    p2 = f"""
    <div class="wrap">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:40px;align-items:start">
        {thumb(0, tall=True)}
        <div>{bi(name0, "h1", style=H1S)}{bi(det0, "p", style=MUTED + ";margin-bottom:12px")}
          <div class="num" style="font-size:30px;font-weight:700;margin-bottom:18px">{E(price0)}</div>
          {btn(tuple(b["cta"]), go=2, style="width:100%")}<div style="margin-top:20px">{specs}</div></div>
      </div>
    </div>"""
    lines = []
    for i in (0, 2, 4):
        name, det, price = rec(b, i)
        lines.append(f"<tr><td>{bi(name, 'strong')}</td><td>{bi(det)}</td><td>1</td><td class=\"num\">{E(price)}</td></tr>")
    p3 = f"""
    <div class="wrap">
      {bi(page_name(b, 2), "h1", style=H1S)}
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:28px;align-items:start">
        <table class="dc-tbl" style="grid-column:span 2"><thead><tr><th>{bi(("Item", "الصنف"))}</th><th>{bi(("Detail", "التفاصيل"))}</th><th>{bi(("Qty", "الكمية"))}</th><th>{bi(("Price", "السعر"))}</th></tr></thead><tbody>{"".join(lines)}</tbody></table>
        <div class="card">{bi(("Three items in your basket", "ثلاثة أصناف في سلتك"), "p", style="margin:0 0 14px")}{btn(page_name(b, 3), go=3, style="width:100%")}</div>
      </div>
    </div>"""
    p4 = f"""
    <div class="wrap" style="max-width:760px">
      {bi(page_name(b, 3), "h1", style=H1S)}
      <form class="card" onsubmit="event.preventDefault();showToast(tBi('تم تأكيد الطلب', 'Order confirmed'))" style="display:grid;gap:12px">
        <label style="display:grid;gap:6px;font-size:13px">{bi(("Full name", "الاسم الكامل"))}<input class="field" autocomplete="name"></label>
        <label style="display:grid;gap:6px;font-size:13px">{bi(("Delivery address", "عنوان التوصيل"))}<input class="field" autocomplete="street-address"></label>
        <label style="display:grid;gap:6px;font-size:13px">{bi(("Delivery day", "يوم التوصيل"))}<select class="field"><option>Thursday</option><option>Friday</option><option>Saturday</option></select></label>
        <button type="submit" class="btn-main" data-ar="أكّد الطلب" data-en="Confirm order">Confirm order</button>
      </form>
    </div>"""
    return [p1, p2, p3, p4]


# --- editorial --------------------------------------------------------------------------------
def editorial(b) -> list[str]:
    prod = tuple(b["product"])
    contents = []
    for i in range(3):
        title, text = item(b, i)
        contents.append(f'<article class="card"><span class="num" style="font-family:var(--font-display);font-size:28px;color:var(--accent)">{i + 1:02d}</span>{bi(title, "h2", style=H2 + ";margin-top:6px")}{bi(text, "p", style=MUTED + ";font-size:14px")}</article>')
    p1 = f"""
    <div class="wrap">
      <header style="text-align:center;border-block-end:2px solid var(--ink);padding-block-end:14px;margin-bottom:36px">
        {bi(prod, "strong", style="font-family:var(--font-display);font-size:clamp(30px,5vw,58px);letter-spacing:-0.02em;display:block")}
        {bi(page_name(b, 0), "span", style="color:var(--muted);font-size:13px")}
      </header>
      <section style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:36px;margin-bottom:40px;align-items:end">
        {bi(tuple(b["headline"]), "h1", style=H1 + ";font-size:clamp(34px,5.4vw,64px)")}
        <div>{bi(tuple(b["lead"]), "p", style="font-size:19px;line-height:1.55;margin:0 0 18px")}{btn(page_name(b, 1), go=1)}</div>
      </section>
      <section class="grid-3">{"".join(contents)}</section>
    </div>"""
    t0, d0 = item(b, 0)
    t1, d1 = item(b, 1)
    t2, d2 = item(b, 2)
    p2 = f"""
    <div class="wrap" style="max-width:720px">
      {bi(page_name(b, 1), "span", "pill")}
      {bi(t0, "h1", style=H1S + ";margin-top:12px")}
      {bi(tuple(b["lead"]), "p", style="font-size:20px;line-height:1.55;margin:0 0 24px")}
      <p style="font-size:17px;line-height:1.75">{bi(d0)} {bi(d2)}</p>
      <blockquote style="margin:28px 0;padding-inline-start:20px;border-inline-start:3px solid var(--accent);font-family:var(--font-display);font-size:24px;line-height:1.35">{bi(d1)}</blockquote>
      {bi(t2, "h2", style=H2)}
      <p style="font-size:17px;line-height:1.75">{bi(d2)} {bi(d0)}</p>
    </div>"""
    rows = []
    for i in range(5):
        name, det, val = rec(b, i)
        rows.append(f'<li style="display:grid;grid-template-columns:1fr auto auto;gap:18px;padding-block:14px;border-block-end:1px solid var(--line);align-items:baseline">'
                    f'{bi(name, "strong", style="font-family:var(--font-display);font-size:19px")}{bi(det, "span", style="color:var(--muted);font-size:13px")}<span class="num" style="font-size:13px">{E(val)}</span></li>')
    p3 = f'<div class="wrap" style="max-width:860px">{bi(page_name(b, 2), "h1", style=H1S)}<ol style="list-style:none;margin:0;padding:0;border-block-start:2px solid var(--ink)">{"".join(rows)}</ol></div>'
    return [p1, p2, p3, conversion_page(b, 3)]


# --- dashboard --------------------------------------------------------------------------------
def sidebar(b) -> str:
    links = "".join(f'<button type="button" class="page-tab" style="justify-content:flex-start;border-radius:var(--r-inner)" onclick="goPage({i})" '
                    f'data-ar="{E(b["pages"][i][1])}" data-en="{E(b["pages"][i][0])}">{E(b["pages"][i][0])}</button>' for i in range(4))
    return (f'<aside class="card" style="padding:16px;display:flex;flex-direction:column;gap:6px">'
            f'{bi(tuple(b["product"]), "strong", style="font-family:var(--font-display);font-size:17px;padding:4px 8px 12px")}{links}</aside>')


def dashboard(b) -> list[str]:
    kp = []
    for i in range(3):
        label, val = kpi(b, i)
        kp.append(f'<article class="card">{bi(label, "div", style="font-size:13px;color:var(--muted)")}'
                  f'<div class="num" style="font-size:30px;font-weight:700;margin-block:6px">{E(val)}</div>{bi(item(b, i)[1], "p", style=MUTED + ";font-size:13px")}</article>')
    shell = '<div class="wrap" style="display:grid;grid-template-columns:minmax(180px,220px) 1fr;gap:20px;align-items:start">{side}<main>{main}</main></div>'
    p1 = shell.format(side=sidebar(b), main=f"""
        <div style="display:flex;justify-content:space-between;align-items:end;gap:12px;flex-wrap:wrap;margin-bottom:18px">
          <div>{bi(tuple(b["headline"]), "h1", style="font-family:var(--font-display);font-size:26px;margin:0")}{bi(page_name(b, 0), "p", style=MUTED + ";font-size:13px")}</div>
          {btn(tuple(b["cta"]))}
        </div>
        <section class="grid-3" style="margin-bottom:18px">{"".join(kp)}</section>
        <div class="card">{bi(page_name(b, 1), "h2", style=H2)}{records_table(b, (("Name", "الاسم"), ("Detail", "التفاصيل"), ("Value", "القيمة")), status_col=False)}</div>""")
    bars = "".join(f'<div style="block-size:{h}%;background:{"var(--accent)" if i == 9 else "var(--line)"};border-radius:4px 4px 0 0"></div>'
                   for i, h in enumerate((38, 52, 47, 61, 55, 68, 72, 64, 79, 88, 74, 81)))
    insights = "".join(f'<li style="padding-block:10px;border-block-end:1px solid var(--line)">{bi(item(b, i)[0], "strong")} · {bi(item(b, i)[1], "span", style="color:var(--muted)")}</li>' for i in range(3))
    p2 = shell.format(side=sidebar(b), main=f"""
        {bi(page_name(b, 1), "h1", style="font-family:var(--font-display);font-size:26px;margin:0 0 16px")}
        <div class="card" style="margin-bottom:18px"><div role="img" aria-label="Twelve months, highest in the tenth" style="display:grid;grid-template-columns:repeat(12,1fr);gap:8px;align-items:end;block-size:180px">{bars}</div></div>
        <ul class="card" style="list-style:none;margin:0">{insights}</ul>""")
    groups = {}
    for i in range(5):
        groups.setdefault(rec(b, i)[2] if not is_money(rec(b, i)[2]) else ("Open", "مفتوح")[0], []).append(i)
    if len(groups) < 2:
        groups = {"A": [0, 1, 2], "B": [3, 4]}
    cols = []
    for key, idxs in list(groups.items())[:3]:
        cards = "".join(f'<div class="well" style="margin-top:10px">{bi(rec(b, i)[0], "strong", style="display:block")}{bi(rec(b, i)[1], "span", style="font-size:13px;color:var(--muted)")}</div>' for i in idxs)
        label = key if key not in ("A", "B") else ""
        cols.append(f'<div class="card"><strong>{E(label)}</strong> <span class="num" style="color:var(--muted)">{len(idxs)}</span>{cards}</div>')
    p3 = shell.format(side=sidebar(b), main=f'{bi(page_name(b, 2), "h1", style="font-family:var(--font-display);font-size:26px;margin:0 0 16px")}<div class="grid-2">{"".join(cols)}</div>')
    toggles = "".join(f'<label style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding-block:12px;border-block-end:1px solid var(--line)">'
                      f'<span>{bi(item(b, i)[0], "strong", style="display:block")}{bi(item(b, i)[1], "span", style="font-size:13px;color:var(--muted)")}</span>'
                      f'<input type="checkbox" {"checked" if i != 1 else ""} style="inline-size:22px;block-size:22px;accent-color:var(--accent)"></label>' for i in range(3))
    p4 = shell.format(side=sidebar(b), main=f'{bi(page_name(b, 3), "h1", style="font-family:var(--font-display);font-size:26px;margin:0 0 16px")}<div class="card">{toggles}</div>')
    return [p1, p2, p3, p4]


# --- desktop ----------------------------------------------------------------------------------
def desktop(b) -> list[str]:
    prod = tuple(b["product"])
    status = " · ".join(f"{E(kpi(b, i)[0][0])} {E(kpi(b, i)[1])}" for i in range(3))
    rows = "".join(f'<button type="button" class="well" style="display:grid;gap:2px;text-align:start;border:0;inline-size:100%;cursor:pointer;margin-bottom:6px{";outline:2px solid var(--accent)" if i == 0 else ""}" onclick="goPage(1)">'
                   f'{bi(rec(b, i)[0], "strong", style="font-size:13px")}{bi(rec(b, i)[1], "span", style="font-size:12px;color:var(--muted)")}</button>' for i in range(5))
    window = f"""
      <div class="card" style="padding:0;overflow:hidden">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 14px;border-block-end:1px solid var(--line);font-size:12px">
          {bi(prod, "strong")}<span class="num" style="color:var(--muted)">{status}</span></div>
        <div style="display:grid;grid-template-columns:minmax(220px,300px) 1fr;min-block-size:420px">
          <div style="padding:12px;border-inline-end:1px solid var(--line)">{rows}</div>
          <div style="padding:20px">{{detail}}</div>
        </div>
      </div>"""
    name0, det0, val0 = rec(b, 0)
    p1 = f"""
    <div class="wrap">
      {bi(tuple(b["headline"]), "h1", style=H1S)}{bi(tuple(b["lead"]), "p", style=MUTED + ";max-width:64ch;margin-bottom:24px")}
      {three_items(b)}
      <div style="margin-top:24px">{window.format(detail=bi(name0, "h2", style=H2) + bi(det0, "p", style=MUTED) + f'<span class="pill" style="margin-top:12px">{E(val0)}</span>')}</div>
    </div>"""
    p2 = f'<div class="wrap">{bi(page_name(b, 1), "h1", style=H1S)}<div class="card">{records_table(b, (("Name", "الاسم"), ("Detail", "التفاصيل"), ("State", "الحالة")))}</div></div>'
    actions = "".join(f'<li style="display:flex;justify-content:space-between;padding:10px 12px;border-radius:var(--r-inner){";background:var(--soft-tint)" if i == 0 else ""}">{bi(item(b, i)[0])}<kbd class="mono" style="color:var(--muted)">{"↵" if i == 0 else f"⌘{i + 1}"}</kbd></li>' for i in range(3))
    actions += "".join(f'<li style="display:flex;justify-content:space-between;padding:10px 12px">{bi(rec(b, i)[0])}<span style="color:var(--muted);font-size:12px">{E(rec(b, i)[2])}</span></li>' for i in range(3))
    p3 = f"""
    <div class="wrap" style="max-width:640px">
      {bi(page_name(b, 2), "h1", style=H1S)}
      <div class="card" style="padding:10px"><input class="field" type="search" aria-label="Command" data-label-ar="أمر" data-label-en="Command"><ul style="list-style:none;margin:8px 0 0;padding:0">{actions}</ul></div>
    </div>"""
    sections = "".join(f'{bi(item(b, i)[0], "h2", style=H2 + ";margin-top:24px")}{bi(item(b, i)[1], "p", style="line-height:1.7;margin:0")}' for i in range(3))
    p4 = f'<div class="wrap" style="max-width:700px">{bi(page_name(b, 3), "h1", style=H1S)}{bi(tuple(b["lead"]), "p", style="font-size:18px;line-height:1.6")}{sections}</div>'
    return [p1, p2, p3, p4]


# --- component --------------------------------------------------------------------------------
def component(b) -> list[str]:
    previews = [
        '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px"><button type="button" class="btn-main" onclick="showToast(tBi(\'تم\', \'Done\'))">OK</button><button type="button" class="btn-ghost">Cancel</button></div>',
        '<input class="field" style="margin-top:14px" aria-label="Sample field" data-label-ar="حقل تجريبي" data-label-en="Sample field">',
        '<input type="range" min="0" max="100" value="62" style="inline-size:100%;margin-top:18px;accent-color:var(--accent)" aria-label="Level" data-label-ar="المستوى" data-label-en="Level">',
    ]
    cards = []
    for i in range(3):
        title, text = item(b, i)
        cards.append(f'<article class="card">{bi(title, "h2", style=H2)}{bi(text, "p", style=MUTED + ";font-size:14px")}{previews[i]}</article>')
    p1 = f"""
    <div class="wrap">
      {bi(tuple(b["product"]), "span", "pill")}
      {bi(tuple(b["headline"]), "h1", style=H1 + ";margin-top:12px")}{bi(tuple(b["lead"]), "p", style=MUTED + ";max-width:62ch;font-size:17px;margin-bottom:28px")}
      <section class="grid-3">{"".join(cards)}</section>
    </div>"""
    p2 = f'<div class="wrap">{bi(page_name(b, 1), "h1", style=H1S)}<div class="card">{records_table(b, (("Component", "المكون"), ("States", "الحالات"), ("Size", "الحجم")))}</div></div>'
    p3 = f"""
    <div class="wrap">
      {bi(page_name(b, 2), "h1", style=H1S)}
      <div class="grid-2">
        <div class="card" style="display:grid;gap:12px">{previews[0]}{previews[1]}{previews[2]}</div>
        <div class="card" style="display:grid;gap:10px">
          <label style="display:flex;gap:10px;align-items:center"><input type="checkbox" checked style="accent-color:var(--accent);inline-size:20px;block-size:20px">{bi(item(b, 0)[0])}</label>
          <label style="display:flex;gap:10px;align-items:center"><input type="checkbox" style="accent-color:var(--accent);inline-size:20px;block-size:20px">{bi(item(b, 1)[0])}</label>
          <label style="display:flex;gap:10px;align-items:center"><input type="radio" name="opt-{E(b["product"][0])}" checked style="accent-color:var(--accent)">{bi(item(b, 2)[0])}</label>
        </div>
      </div>
    </div>"""
    states = [("Loading", "جارٍ التحميل", "loader-circle"), ("Empty", "فارغ", "inbox"), ("Error", "خطأ", "shield-alert")]
    st = "".join(f'<div class="card" style="text-align:center;display:grid;gap:8px;justify-items:center">{ic(icon, 28)}{bi((en, ar), "strong")}{bi(item(b, i)[1], "p", style=MUTED + ";font-size:13px")}</div>' for i, (en, ar, icon) in enumerate(states))
    p4 = f'<div class="wrap">{bi(page_name(b, 3), "h1", style=H1S)}<div class="grid-2">{st}</div></div>'
    return [p1, p2, p3, p4]


# --- brand ------------------------------------------------------------------------------------
def brand(b) -> list[str]:
    prod = tuple(b["product"])
    grid_bg = ("background-image:linear-gradient(var(--line) 1px, transparent 1px),linear-gradient(90deg, var(--line) 1px, transparent 1px);"
               "background-size:32px 32px")
    p1 = f"""
    <div class="wrap">
      <section class="card" style="{grid_bg};text-align:center;padding:clamp(32px,7vw,88px) 20px;margin-bottom:28px">
        {bi(prod, "strong", style="font-family:var(--font-display);font-size:clamp(44px,9vw,110px);letter-spacing:-0.03em;line-height:1;display:block")}
      </section>
      {bi(tuple(b["headline"]), "h1", style=H1S)}{bi(tuple(b["lead"]), "p", style=MUTED + ";max-width:62ch;margin-bottom:24px")}
      {three_items(b)}
    </div>"""
    svg = ('<svg viewBox="0 0 240 240" role="img" aria-label="Construction circles" style="inline-size:100%;max-inline-size:320px">'
           '<g fill="none" stroke="var(--line)" stroke-width="1"><rect x="20" y="20" width="200" height="200"/><line x1="120" y1="20" x2="120" y2="220"/><line x1="20" y1="120" x2="220" y2="120"/></g>'
           '<g fill="none" stroke="var(--accent)" stroke-width="1.5"><circle cx="120" cy="120" r="80"/><circle cx="120" cy="80" r="40"/><circle cx="120" cy="160" r="40"/><circle cx="80" cy="120" r="40"/><circle cx="160" cy="120" r="40"/></g></svg>')
    p2 = f"""
    <div class="wrap">
      {bi(page_name(b, 1), "h1", style=H1S)}
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:32px;align-items:center">
        <div class="card" style="display:grid;place-items:center">{svg}</div>
        <div>{"".join(f'<div style="padding-block:12px;border-block-end:1px solid var(--line)">{bi(item(b, i)[0], "strong")}{bi(item(b, i)[1], "p", style=MUTED)}</div>' for i in range(3))}</div>
      </div>
    </div>"""
    names = ("house", "search", "bell", "settings", "user", "calendar", "clock", "map-pin", "file-text", "layers", "star", "download")
    icons = "".join(f'<div class="well" style="display:grid;place-items:center;aspect-ratio:1">{ic(n, 28)}</div>' for n in names)
    p3 = f'<div class="wrap">{bi(page_name(b, 2), "h1", style=H1S)}<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:10px">{icons}</div></div>'
    p4 = f'<div class="wrap">{bi(page_name(b, 3), "h1", style=H1S)}<div class="card">{records_table(b, (("Asset", "الملف"), ("Spec", "المواصفة"), ("Format", "الصيغة")))}</div></div>'
    return [p1, p2, p3, p4]


# --- mobile -----------------------------------------------------------------------------------
TAB_ICONS = ("house", "compass", "chart-column", "user")


def phone(b, body: str, active: int = 0, tabs: bool = True) -> str:
    bar = ""
    if tabs:
        cur = ' aria-current="page"'
        items = "".join(f'<button type="button" class="tab-item"{cur if i == active else ""} onclick="goPage({i})">{ic(TAB_ICONS[i], 22)}'
                        f'<span data-ar="{E(b["pages"][i][1])}" data-en="{E(b["pages"][i][0])}">{E(b["pages"][i][0])}</span></button>' for i in range(4))
        bar = f'<nav class="tab-bar" aria-label="Tab bar">{items}</nav>'
    return (f'<section class="device" style="border-radius:36px;padding:18px;display:flex;flex-direction:column;min-height:640px">'
            f'<div class="screen">{body}</div><div style="flex:1"></div>{bar}</section>')


def list_rows(b, idxs) -> str:
    out = []
    for n, i in enumerate(idxs):
        name, det, val = rec(b, i)
        border = "border-bottom:1px solid var(--line);" if n < len(idxs) - 1 else ""
        out.append(f'<div style="display:flex;justify-content:space-between;gap:10px;padding:10px 0;{border}"><div>{bi(name, "div", style="font-weight:600;font-size:13px")}'
                   f'{bi(det, "div", style="font-size:11px;color:var(--muted)")}</div><strong class="num" style="font-size:13px">{E(val)}</strong></div>')
    return "".join(out)


def hero_widget(b) -> str:
    v = b["variant"]
    (l0, v0), (l1, v1), (l2, v2) = kpi(b, 0), kpi(b, 1), kpi(b, 2)
    name0, det0, val0 = rec(b, 0)
    if v in ("ring", "breath"):
        ring = "border:12px solid var(--accent)" if v == "ring" else "background:var(--badge-bg);border:2px solid var(--accent)"
        return (f'<div class="card" style="text-align:center;margin-bottom:14px"><div style="inline-size:136px;block-size:136px;border-radius:50%;{ring};margin:0 auto 12px;display:grid;place-items:center">'
                f'<div class="num" style="font-size:34px;font-weight:800">{E(v0)}</div></div>{bi(l0, "div", style="font-size:13px;color:var(--muted)")}</div>')
    if v == "balance":
        return (f'<div class="card" style="margin-bottom:14px">{bi(l0, "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-family:var(--font-display);font-size:36px;font-weight:700">{E(v0)}</div>'
                f'<span class="pill num">{E(v1)}</span></div>')
    if v == "booking":
        return (f'<div class="card" style="margin-bottom:14px">{bi(l0, "div", style="font-size:12px;color:var(--muted)")}<div class="num" style="font-size:34px;font-weight:800">{E(v0)}</div>'
                f'{bi(name0, "div", style="font-weight:600")}{bi(det0, "div", style="font-size:12px;color:var(--muted);margin-bottom:12px")}{btn(tuple(b["cta"]), go=3, style="width:100%")}</div>')
    if v == "list":
        checks = "".join(f'<label style="display:flex;gap:10px;align-items:center;padding-block:7px"><input type="checkbox" {"checked" if i == 4 else ""} style="inline-size:20px;block-size:20px;accent-color:var(--accent)">{bi(rec(b, i)[0])}<span class="num" style="margin-inline-start:auto;color:var(--muted);font-size:12px">{E(rec(b, i)[2])}</span></label>' for i in range(5))
        return f'<div class="card" style="margin-bottom:14px">{checks}</div>'
    if v == "canvas":
        tools = "".join(f'<button type="button" class="tool-btn" style="min-height:44px">{bi(rec(b, i)[0])}</button>' for i in range(3))
        return (f'<div class="card" style="margin-bottom:14px"><div aria-hidden="true" style="aspect-ratio:3/4;border-radius:var(--r-inner);background:var(--bg);border:1px dashed var(--line);margin-bottom:10px"></div>'
                f'<div style="display:flex;gap:6px;flex-wrap:wrap">{tools}</div></div>')
    if v == "reel":
        return (f'<div class="card" style="margin-bottom:14px"><div aria-hidden="true" style="aspect-ratio:4/5;border-radius:var(--r-inner);background:var(--soft-tint);margin-bottom:10px"></div>'
                f'{bi(name0, "strong")}{bi(det0, "div", style="font-size:12px;color:var(--muted)")}</div>')
    if v == "product":
        return (f'<div class="card" style="margin-bottom:14px"><div aria-hidden="true" style="aspect-ratio:1;border-radius:var(--r-inner);background:var(--soft-tint);margin-bottom:10px"></div>'
                f'{bi(name0, "strong")}{bi(det0, "div", style="font-size:12px;color:var(--muted)")}<div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px">'
                f'<strong class="num" style="font-size:20px">{E(val0)}</strong>{btn(tuple(b["cta"]), go=2)}</div></div>')
    # reading
    return (f'<div class="card" style="margin-bottom:14px">{bi(name0, "strong", style="font-family:var(--font-display);font-size:18px")}{bi(det0, "div", style="font-size:12px;color:var(--muted);margin-bottom:10px")}'
            f'<div style="block-size:6px;border-radius:3px;background:var(--line);overflow:hidden"><div style="inline-size:{E(val0)};block-size:100%;background:var(--accent)"></div></div></div>')


def mobile(b) -> list[str]:
    prod = tuple(b["product"])
    head = (f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">{bi(prod, "strong", style="font-family:var(--font-display);font-size:19px")}'
            f'{bi(page_name(b, 0), "span", "pill")}</div>')
    screen1 = phone(b, head + hero_widget(b) + f'<div class="well">{list_rows(b, (1, 2, 3))}</div>')
    points = "".join(f'<div class="well" style="margin-bottom:10px">{bi(item(b, i)[0], "strong", style="display:block;font-size:14px")}{bi(item(b, i)[1], "span", style="font-size:12px;color:var(--muted)")}</div>' for i in range(3))
    screen2 = phone(b, bi(tuple(b["headline"]), "h2", style="font-family:var(--font-display);font-size:22px;margin:4px 0 14px") + points
                    + f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px">'
                    + "".join(f'<div class="well" style="padding:10px">{bi(kpi(b, i)[0], "div", style="font-size:11px;color:var(--muted)")}<strong class="num">{E(kpi(b, i)[1])}</strong></div>' for i in (1, 2))
                    + f'</div>{btn(tuple(b["cta"]), go=3, style="width:100%")}', tabs=False)
    p1 = f'<div class="wrap"><div class="device-row">{screen1}{screen2}</div></div>'
    chips = "".join(f'<span class="pill">{bi(item(b, i)[0])}</span>' for i in range(3))
    s21 = phone(b, bi(page_name(b, 1), "h1", style="font-family:var(--font-display);font-size:24px;margin:0 0 10px") + f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">{chips}</div>'
                + f'<div class="well">{list_rows(b, (0, 1, 2, 3, 4))}</div>', active=1)
    name0, det0, val0 = rec(b, 0)
    s22 = phone(b, bi(name0, "h2", style="font-family:var(--font-display);font-size:22px;margin:0 0 4px") + bi(det0, "p", style=MUTED + ";font-size:13px;margin-bottom:12px")
                + f'<div class="num" style="font-size:28px;font-weight:700;margin-bottom:12px">{E(val0)}</div>' + points, tabs=False)
    p2 = f'<div class="wrap"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,380px));gap:24px;justify-content:center">{s21}{s22}</div></div>'
    bars = "".join(f'<div style="block-size:{h}%;background:{"var(--accent)" if i == 4 else "var(--line)"};border-radius:6px"></div>' for i, h in enumerate((44, 62, 51, 70, 92, 66, 58)))
    s3 = phone(b, bi(page_name(b, 2), "h1", style="font-family:var(--font-display);font-size:24px;margin:0 0 12px")
               + f'<div class="well" style="margin-bottom:12px"><div role="img" aria-label="Seven days, highest on the fifth" style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;align-items:end;block-size:130px">{bars}</div></div>'
               + "".join(f'<div style="padding-block:8px;border-bottom:1px solid var(--line)"><div style="display:flex;justify-content:space-between">{bi(kpi(b, i)[0], "span", style="font-size:13px")}<strong class="num">{E(kpi(b, i)[1])}</strong></div>{bi(item(b, i)[1], "p", style=MUTED + ";font-size:12px")}</div>' for i in range(3)), active=2)
    p3 = f'<div class="wrap"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,380px));gap:24px;justify-content:center">{s3}</div></div>'
    s4 = phone(b, bi(page_name(b, 3), "h1", style="font-family:var(--font-display);font-size:24px;margin:0 0 12px") + bi(tuple(b["lead"]), "p", style=MUTED + ";font-size:13px;margin-bottom:14px")
               + f'<form onsubmit="event.preventDefault();showToast(tBi(\'تم\', \'Done\'))" style="display:grid;gap:10px"><label style="display:grid;gap:6px;font-size:13px">{bi(("Name", "الاسم"))}<input class="field" autocomplete="name"></label>'
               + f'<button type="submit" class="btn-main" data-ar="{E(b["cta"][1])}" data-en="{E(b["cta"][0])}">{E(b["cta"][0])}</button></form>', active=3)
    p4 = f'<div class="wrap"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,380px));gap:24px;justify-content:center">{s4}</div></div>'
    return [p1, p2, p3, p4]


KINDS = {"launch": launch, "commerce": commerce, "editorial": editorial, "dashboard": dashboard,
         "desktop": desktop, "component": component, "brand": brand, "mobile": mobile}


def pages(sys_obj: dict, brief: dict) -> list[str]:
    return KINDS[brief["kind"]](brief)


def tab_labels(brief: dict) -> list[tuple[str, str]]:
    """(ar, en) labels for the five page tabs: the brief's four pages, then the spec page."""
    return [(ar, en) for en, ar in brief["pages"]] + [("المواصفات", "Specs")]
