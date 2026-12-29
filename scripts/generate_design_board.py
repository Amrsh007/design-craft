#!/usr/bin/env python3
"""
Automatic Redesign / Design Direction Board Generator for `design-craft`.

When a user asks to redesign an app, website, dashboard, desktop software, or icon,
agents invoke this script to generate a single-file HTML comparison board with live
mockups and copyable CSS Design Tokens. The directions are ranked for the product: systems
in the requested category first, then by how many words of --title and --brief they match
(tags, names, summaries, mode), with a light and a dark direction mixed in unless the brief
names a mode. --styles pins exact system IDs.

Usage:
  python generate_design_board.py --title "Sample Wallet" --brief "Arabic personal finance wallet" --category apps --lang ar --out board.html
  python generate_design_board.py --title "Sample Wallet" --styles quiet-ledger,arabic-rtl-fintech --out board.html
"""

import argparse
import html
import json
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

from font_links import font_link_tags

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFS = SKILL_ROOT / "references"
SHOWCASE = SKILL_ROOT / "showcase"

STOPWORDS = {
    "the", "and", "for", "with", "our", "your", "new", "app", "apps", "application", "design",
    "redesign", "website", "site", "web", "page", "pages", "product", "platform",
    "تطبيق", "موقع", "تصميم", "إعادة", "اعادة", "لوحة", "منصة", "نظام", "صفحة",
}
MODE_WORDS = {"dark", "light", "داكن", "فاتح", "ليلي", "نهاري"}


def query_terms(text: str) -> list[str]:
    terms = []
    for word in re.findall(r"\w+", text.lower()):
        if len(word) >= 5 and word.startswith("ال"):
            word = word[2:]  # Arabic definite article: «المالية» should match «مالية»
        if len(word) >= 3 and not word.isdigit() and word not in STOPWORDS and word not in terms:
            terms.append(word)
    return terms


def match_score(system: dict, terms: list[str], lang: str) -> int:
    hay = " ".join(
        [system["id"], system["name_en"], system["name_ar"], system["summary_en"], system["summary_ar"], system["mode"], *system["tags"]]
    ).lower()
    score = sum(1 for t in terms if t in hay)
    if lang == "ar" and any("arabic" in tag.lower() or "rtl" in tag.lower() for tag in system["tags"]):
        score += 1
    return score


def pick_directions(systems: list[dict], category: str, terms: list[str], lang: str, count: int, pinned: list[str]) -> list[dict]:
    by_id = {s["id"]: s for s in systems}
    order = {s["id"]: i for i, s in enumerate(systems)}
    ranked = sorted(systems, key=lambda s: (category not in s["categories"], -match_score(s, terms, lang), order[s["id"]]))
    picks = [by_id[i] for i in pinned]
    for s in ranked:
        if len(picks) >= count:
            break
        if s not in picks:
            picks.append(s)

    # Mix a light and a dark direction unless the brief asked for one mode; pinned styles are never replaced.
    free = len(picks) - len(pinned)
    if free >= 1 and len(picks) >= 2 and not MODE_WORDS & set(terms) and len({s["mode"] for s in picks}) == 1:
        other = next(
            (s for s in ranked if category in s["categories"] and s["mode"] != picks[0]["mode"] and s not in picks),
            None,
        )
        if other is not None:
            picks[-1] = other
    return picks


def main():
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to cp1252; never crash on a path
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description="Generate a tailored HTML redesign comparison board")
    parser.add_argument("--title", required=True, help="Name of the app/website/product being designed or redesigned")
    parser.add_argument(
        "--brief",
        default="",
        help="What the product is and who it is for, e.g. 'Arabic personal finance wallet'. Its words rank the systems.",
    )
    parser.add_argument(
        "--category",
        default="apps",
        choices=["apps", "websites", "dashboards", "desktop", "components", "branding-icons", "motion-shaders"],
        help="Target design domain",
    )
    parser.add_argument("--styles", default="", help="Comma-separated system IDs to include first (see references/06-style-systems-index.md)")
    parser.add_argument("--lang", default="ar", choices=["ar", "en"], help="Primary board language")
    parser.add_argument("--count", type=int, default=4, help="Number of visual directions to include (default 4)")
    parser.add_argument("--out", required=True, help="Output HTML path")
    args = parser.parse_args()

    systems = json.loads((REFS / "catalog-data.json").read_text(encoding="utf-8"))

    known = {s["id"] for s in systems}
    pinned = list(dict.fromkeys(p.strip() for p in args.styles.split(",") if p.strip()))
    unknown = [p for p in pinned if p not in known]
    if unknown:
        parser.error(f"unknown --styles {unknown}; valid IDs: {', '.join(sorted(known))}")
    if args.count < 1:
        parser.error("--count must be at least 1")

    terms = query_terms(f"{args.title} {args.brief}")
    picks = pick_directions(systems, args.category, terms, args.lang, max(args.count, len(pinned)), pinned)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dir_attr = "rtl" if args.lang == "ar" else "ltr"

    cards_html = []
    for idx, s in enumerate(picks, 1):
        t = s["tokens"]
        raw_rad = s.get("engineering", {}).get("outer_radius_px")
        rad = int(raw_rad) if raw_rad is not None else int("".join(ch for ch in t["--radius-card"] if ch.isdigit()) or "12")
        inner = 0 if rad == 0 else max(4, rad - 6)
        css_block = f":root {{\n" + "\n".join(f"  {k}: {v};" for k, v in t.items()) + f"\n  --radius-inner: {inner}px;\n}}"
        name = s["name_ar"] if args.lang == "ar" else s["name_en"]
        summary = s["summary_ar"] if args.lang == "ar" else s["summary_en"]

        cards_html.append(f"""
        <article class="dir-card">
          <div class="dir-head">
            <span class="badge">Option 0{idx} · {html.escape(s['mode'].upper())}</span>
            <h2>{html.escape(name)}</h2>
            <p>{html.escape(summary)}</p>
          </div>
          <div class="live-box" style="background:{t['--bg']};color:{t['--ink']};border:1px solid {t['--line']};border-radius:{rad}px;font-family:{t['--font-body']}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px">
              <strong style="font-family:{t['--font-display']};font-size:17px">{html.escape(args.title)}</strong>
              <span style="padding:7px 14px;border-radius:{t['--radius-btn']};background:{t['--accent']};color:{t['--accent-ink']};font-size:12px;font-weight:600">Primary CTA</span>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr;gap:10px">
              <div style="background:{t['--surface']};border:1px solid {t['--line']};border-radius:{inner}px;padding:12px">
                <div style="font-size:11px;color:{t['--muted']}">Main KPI</div>
                <div style="font-size:22px;font-weight:600;font-variant-numeric:tabular-nums">94.8%</div>
              </div>
              <div style="background:{t['--surface']};border:1px solid {t['--line']};border-radius:{inner}px;padding:12px">
                <div style="font-size:11px;color:{t['--muted']}">Radius</div>
                <div style="font-size:13px;font-weight:600">{rad}px → {inner}px</div>
              </div>
            </div>
          </div>
          <pre class="code">{html.escape(css_block)}</pre>
          <button type="button" class="btn" onclick='navigator.clipboard.writeText({json.dumps(css_block)})'>Copy CSS Tokens / نسخ الرموز</button>
        </article>""")

    heading = f"لوحة مقارنة إعادة التصميم: {args.title}" if args.lang == "ar" else f"Redesign Direction Board: {args.title}"
    sub = f"الفئة: {args.category} — اختر الاتجاه البصري المفضّل لتطبيقه بالكامل." if args.lang == "ar" else f"Category: {args.category} — pick your preferred visual direction to apply across Home + Busiest Screen."

    # Load each direction's display and body faces so the live previews render in their real type.
    font_stacks_links = font_link_tags(*(s["tokens"][k] for s in picks for k in ("--font-display", "--font-body")))

    doc = f"""<!DOCTYPE html>
<html lang="{args.lang}" dir="{dir_attr}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(heading)}</title>
{font_stacks_links}  <style>
    :root {{ --bg:#F5F4F0; --surface:#FFFFFF; --ink:#141518; --muted:#5E626C; --line:rgba(20,21,24,.12); --accent:#2452E6; --badge-bg:#EAEAF2; --code-bg:#10131A; --code-ink:#E8ECF4; --btn-ink:#FFFFFF; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:'Segoe UI','Inter',system-ui,sans-serif; background:var(--bg); color:var(--ink); line-height:1.6; padding:clamp(16px,3vw,40px); }}
    :focus-visible {{ outline:2px solid var(--accent); outline-offset:2px; }}
    .wrap {{ max-width:1280px; margin-inline:auto; }}
    h1 {{ margin:0 0 6px; font-size:clamp(24px,3.2vw,36px); }}
    .sub {{ margin:0 0 28px; color:var(--muted); }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:22px; }}
    .dir-card {{ background:var(--surface); border:1px solid var(--line); border-radius:20px; padding:18px; display:flex; flex-direction:column; gap:14px; }}
    .dir-head h2 {{ margin:6px 0 4px; font-size:18px; }}
    .dir-head p {{ margin:0; font-size:13px; color:var(--muted); }}
    .badge {{ display:inline-block; font-size:11px; font-weight:700; padding:4px 10px; border-radius:999px; background:var(--badge-bg); color:var(--accent); }}
    .live-box {{ padding:18px; }}
    .code {{ margin:0; background:var(--code-bg); color:var(--code-ink); padding:12px; border-radius:12px; font-size:11px; overflow-x:auto; }}
    .btn {{ min-height:44px; border-radius:999px; border:none; background:var(--ink); color:var(--btn-ink); font-weight:600; cursor:pointer; }}
    .btn:active {{ transform:scale(0.96); }}
    @media (hover: hover) and (pointer: fine) {{ .btn:hover {{ filter:brightness(1.12); }} }}
    @media (prefers-reduced-motion:reduce) {{ * {{ transition:none!important; animation:none!important; }} }}
  </style>
</head>
<body>
  <main class="wrap">
    <h1>{html.escape(heading)}</h1>
    <p class="sub">{html.escape(sub)}</p>
    <section class="grid">{"".join(cards_html)}</section>
  </main>
</body>
</html>"""

    out_path.write_text(doc, encoding="utf-8")
    print(f"Generated redesign board: {out_path} ({len(picks)} directions)")
    for idx, s in enumerate(picks, 1):
        hits = match_score(s, terms, args.lang)
        why = "pinned" if s["id"] in pinned else f"{hits} brief match{'' if hits == 1 else 'es'}"
        print(f"  {idx:02d}. {s['id']} ({s['mode']}, {why})")


if __name__ == "__main__":
    main()
