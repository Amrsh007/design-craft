#!/usr/bin/env python3
"""Turn a plain product request into a sector design brief backed by the site database.

    python3 scripts/sector_brief.py "hospital appointment app"
    python3 scripts/sector_brief.py "تطبيق لنادي كرة قدم" --lang ar --html board.html
    python3 scripts/sector_brief.py "observatory dashboard" --sector space --json
    python3 scripts/sector_brief.py "tax filing service" --remix culture,sports
    python3 scripts/sector_brief.py "clinic booking" --seed 7

--remix and --seed add cross-sector ideas: patterns that real sites in other sectors use and no
site in this sector does (from the site records, so each idea names the sites it comes from).
--remix names the donor sectors; --seed picks them at random, and the same seed always gives
the same ideas. The ideas are prompts to think about (Inferred), not findings.

Steps: detect the sector (Arabic or English words, or --sector), pick the best analysed reference
sites in that sector, summarise what their measured systems share (radius, density, body size, type
scale, spacing base, light or dark), add the sector's own guidance (goals, components, colour, type,
accessibility, what to avoid, icon subject areas), then build three ORIGINAL directions: each one a
brand hue from the sector's hue list that sits at least MIN_HUE_GAP degrees away from every
reference accent, solved into a checked light + dark palette by palette.py.

References are for study only. The output never copies a reference's colours, fonts, logos or
pictures. Facts from the database keep their confidence label; the directions are design-craft's
own suggestions (Inferred). Standard library only; no network.
"""
from __future__ import annotations

import argparse
import random
import html
import json
import statistics
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from collections import Counter
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from dbkit import colors as C  # noqa: E402
from dbkit import db  # noqa: E402
from dbkit.search import SECTOR_PRIORITY, match_sectors  # noqa: E402
from icons import inline_svg, load_manifest  # noqa: E402
from palette import ORDER, build, hexa, to_css  # noqa: E402
from validate_ui import check_contrast  # noqa: E402

MIN_HUE_GAP = 20.0
DIRECTION_NAMES = [
    ("norm", "على عادة القطاع", "Sector norm"),
    ("calm", "أهدأ وأوسع", "Calmer and airier"),
    ("bold", "أجرأ وأكثف", "Bolder and denser"),
]
GEOMETRY_ORDER = ["sharp", "soft", "rounded", "very-rounded"]
DENSITY_ORDER = ["compact", "regular", "airy"]
RADIUS = {"sharp": 2, "soft": 6, "rounded": 12, "very-rounded": 20}


def _majority(values: list, fallback):
    values = [v for v in values if v]
    if not values:
        return fallback
    counts = Counter(values)
    return max(sorted(counts), key=counts.get)


def _median(values: list, digits: int = 2):
    values = [v for v in values if v]
    return round(statistics.median(values), digits) if values else None


GENERAL = "general"
GENERAL_RULES = {
    # Used when the request names no sector: plain guidance, no references (design-craft's own, Inferred).
    "en": "General (no sector found)", "ar": "عام (لم يُعرف القطاع)",
    "goals_en": ["Make the main task obvious on the first screen", "Say what happened after every action"],
    "goals_ar": ["جعل المهمة الرئيسية واضحة في الشاشة الأولى", "قول ما حدث بعد كل إجراء"],
    "components": ["navigation", "forms", "lists", "empty-states", "feedback"],
    "color": "Tinted neutrals with one accent for the main action; status colours always paired with text or an icon.",
    "type": "One readable body face at 16px or more; a second face only with a reason (references/19-signature.md).",
    "density": "regular", "geometry": "soft",
    "motion": "Short and functional; honour reduced motion.",
    "accessibility": ["AA contrast in light and dark", "44px tap targets", "Visible focus"],
    "avoid": ["The hero + three cards + stat strip default", "A second accent"],
    "icon_domains": ["navigation", "communication", "data-visualization"],
    "direction_hues": [250, 160, 30, 300],
}


def sector_names() -> dict:
    """Display names: the database sectors, plus brief-only sectors that carry their own names."""
    names = {s["id"]: s for s in db.taxonomy()["sectors"]}
    for k, v in db.sector_rules().items():
        if k not in names and v.get("en"):
            names[k] = {"id": k, "en": v["en"], "ar": v["ar"]}
    return names | {GENERAL: {"id": GENERAL, "en": GENERAL_RULES["en"], "ar": GENERAL_RULES["ar"]}}


def pick_sector(text: str, sector: str = "") -> tuple[str, list]:
    """The sector id and the ranked matches [(sector, [words]), ...].

    Best is the sector with the most distinct matched words; a tie goes to the sector listed first in
    dbkit.search.SECTOR_PRIORITY (specific fields before generic ones such as technology). With no
    match the brief falls back to GENERAL and says so, instead of failing."""
    rules = db.sector_rules()
    if sector:
        if sector not in rules:
            raise ValueError(f"Unknown sector {sector!r}. Sectors: {', '.join(rules)}")
        return sector, []
    hits = match_sectors(text)
    if not hits:
        return GENERAL, []
    return hits[0][0], hits


def rules_for(sector: str) -> dict:
    return GENERAL_RULES if sector == GENERAL else db.sector_rules()[sector]


def sector_records(sector: str, records: list[dict] | None = None) -> list[dict]:
    """The sites a sector studies: those filed under it, or, for a brief-only sector, those whose
    subsector it lists (data/sectors.json reference_subsectors)."""
    records = db.full_records() if records is None else records
    if sector == GENERAL:
        return []
    subs = db.sector_rules()[sector].get("reference_subsectors")
    if subs:
        return [r for r in records if r["site"]["subsector"] in subs]
    return [r for r in records if r["site"]["sector"] == sector]


def references(sector: str, limit: int) -> list[dict]:
    recs = sector_records(sector)
    depth_rank = {"measured": 0, "page-structure": 1, "registry": 2}
    recs.sort(key=lambda r: (depth_rank[r["site"]["analysis"]["depth"]], -(r["score"]["percent_of_checked"] or 0),
                             r["site"]["id"]))
    return recs[:limit]


def shared_traits(refs: list[dict], rules: dict) -> dict:
    measured = [r for r in refs if r["measurement"]]
    d = [r["descriptors"] for r in measured]
    m = [r["measurement"] for r in measured]
    grids = [x["spacing"]["base_px"] for x in m if x["spacing"]["values_px"]]
    return {
        "measured_references": len(measured),
        "confidence": "Measured" if measured else "Unavailable",
        "source": ("measured design-system packages of the references" if measured else
                   "no reference in this sector has a measured design system: geometry and density fall back "
                   "to the sector guidance (Inferred), the rest is Unavailable"),
        "geometry": _majority([x["geometry"] for x in d], rules["geometry"]),
        "density": _majority([x["density"] for x in d], rules["density"]),
        "default_theme": _majority([x["default_theme"] for x in d], "light"),
        "with_dark_theme": sum(1 for x in d if x["has_dark_theme"]),
        "median_radius_px": _median([x["median_radius_px"] for x in d], 1),
        "body_px": _median([x["typography"]["body_px_nearest_16"] for x in m], 1),
        "type_scale_ratio": _median([x["typography"]["scale_ratio"] for x in m], 3),
        # The grid most measured references share, or None when most have no single grid; a tie goes
        # to a found grid, then the coarser one. 2px is never a grid (dbkit/measure.py _base).
        "spacing_base_px": max(set(grids), key=lambda g: (grids.count(g), g is not None, g or 0), default=None),
        "spacing_grids": dict(Counter(str(b) if b else "none" for b in grids).most_common()),
        "ui_families": [f for f, _ in Counter(x["ui_family"] for x in d if x["ui_family"]).most_common(3)],
        "accent_families": dict(Counter(x["accent_family"] for x in d if x["accent_family"]).most_common()),
    }


def _shift(order: list, value: str, step: int) -> str:
    i = order.index(value) if value in order else 1
    return order[max(0, min(len(order) - 1, i + step))]


def directions(rules: dict, traits: dict, refs: list[dict], count: int = 3) -> list[dict]:
    """Original directions: hues from the sector list that keep clear of every reference accent."""
    ref_hues = []
    for r in refs:
        acc = (r["descriptors"] or {}).get("accent_hex")
        if acc and not C.is_neutral(C.parse(acc)[0]):
            ref_hues.append(C.to_oklch(C.parse(acc)[0])[2])
    candidates = []
    for base in rules["direction_hues"]:
        hue = float(base)
        for nudge in (0, 12, -12, 24, -24, 36, -36):
            h = (hue + nudge) % 360
            if all(C.hue_distance(h, r) >= MIN_HUE_GAP for r in ref_hues):
                candidates.append(h)
                break
    candidates = candidates or [float(h) for h in rules["direction_hues"]]
    geometry, density = traits["geometry"], traits["density"]
    plans = [(geometry, density, 0.13), (_shift(GEOMETRY_ORDER, geometry, 1), _shift(DENSITY_ORDER, density, 1), 0.09),
             (_shift(GEOMETRY_ORDER, geometry, -1), _shift(DENSITY_ORDER, density, -1), 0.17)]
    out = []
    for i in range(min(count, len(plans))):
        hue = candidates[i % len(candidates)]
        geo, dens, chroma = plans[i]
        brand = f"oklch(0.55 {chroma} {hue:.0f})"
        sets = build(brand)
        css = to_css(sets)
        verdict = check_contrast(css)[0]
        key, ar, en = DIRECTION_NAMES[i]
        out.append({
            "id": key, "name_ar": ar, "name_en": en, "confidence": "Inferred",
            "brand": hexa(sets["light"]["accent"]), "hue": round(hue), "geometry": geo, "density": dens,
            "radius_px": RADIUS[geo],
            "min_hue_gap_to_references": round(min(C.hue_distance(hue, r) for r in ref_hues)) if ref_hues else None,
            "tokens": {t: {f"--{k}": hexa(v[k]) for k in ORDER} for t, v in sets.items()},
            "css": css, "contrast": f"{verdict['level']}: {verdict['detail']}",
        })
    return out


def sector_icons(rules: dict, per_domain: int = 6) -> list[dict]:
    """Icons for the sector: its icons_first, then up to per_domain icons from each subject area.

    In each area, icons whose main (first) area it is come first, then by category and name. An icon
    whose main area is another subject the sector does not list is skipped: radiation belongs to
    physics, so it is not offered to a bank for its security area."""
    manifest = load_manifest()["icons"]
    by_name = {e["name"]: e for e in manifest}
    areas = {d["id"] for d in db.taxonomy()["icon_domains"]}
    own = set(rules["icon_domains"])
    picked, seen = [], set()

    def add(e: dict, dom: str) -> None:
        picked.append({"name": e["name"], "domain": dom, "ar": e["keywords_ar"][0], "rtl": e["rtl"]})
        seen.add(e["name"])

    for name in rules.get("icons_first", []):
        e = by_name[name]
        add(e, next((d for d in rules["icon_domains"] if d in e.get("domains", [])), e["domains"][0]))
    for dom in rules["icon_domains"]:
        pool = [e for e in manifest if dom in e.get("domains", []) and e["name"] not in seen
                and not (e["domains"][0] in areas and e["domains"][0] not in own)]
        pool.sort(key=lambda e: (e["domains"][0] != dom, e["category"] != dom, e["name"]))
        for e in pool[:per_domain]:
            add(e, dom)
    return picked


def cross_pollinate(sector: str, donors: list[str] | None = None, seed: int | None = None, count: int = 3) -> dict:
    """Patterns other sectors use and this one does not: ordered, then shuffled by the seed."""
    sites = db.load_sites()
    sector_ids = [s["id"] for s in db.taxonomy()["sectors"]]
    unknown = [d for d in donors or [] if d not in sector_ids]
    if unknown:
        raise ValueError(f"Unknown sector(s) for --remix: {', '.join(unknown)}. Choose from: {', '.join(sector_ids)}")
    rng = random.Random(seed)
    if not donors:
        others = [x for x in sector_ids if x != sector]
        donors = rng.sample(others, k=min(2, len(others)))
    own = {p for r in sector_records(sector) for p in r["site"]["patterns"]}
    pool: dict[str, list[dict]] = {}
    for s in sorted(sites, key=lambda x: x["id"]):
        if s["sector"] in donors and s["sector"] != sector:
            for p in s["patterns"]:
                if p not in own:
                    pool.setdefault(p, []).append(s)
    # Systematic first: patterns more donor sites share; then randomness breaks ties and adds one wild card.
    ranked = sorted(pool, key=lambda p: (-len(pool[p]), p))
    picked = ranked[:max(0, count - 1)]
    rest = [p for p in ranked if p not in picked]
    if rest:
        picked.append(rng.choice(rest))
    rng.shuffle(picked)
    ideas = [{
        "pattern": p, "from_sectors": sorted({s["sector"] for s in pool[p]}),
        "seen_on": [{"id": s["id"], "name": s["name"], "url": s["url"]} for s in pool[p][:3]],
        "question_en": f"What would '{p.replace('-', ' ')}' look like for this product, in this sector's tone?",
        "question_ar": f"كيف يبدو نمط '{p.replace('-', ' ')}' في هذا المنتج، بنبرة هذا القطاع؟",
        "confidence": "Inferred",
    } for p in picked]
    return {"donors": sorted(donors), "seed": seed, "ideas": ideas,
            "note": "Patterns are labels recorded when each site was picked; study the idea, never copy the site."}


def make_brief(text: str, sector: str = "", refs: int = 5, remix: list[str] | None = None,
               seed: int | None = None) -> dict:
    sector, hits = pick_sector(text, sector)
    rules = rules_for(sector)
    names = sector_names()
    chosen = references(sector, refs) if sector != GENERAL else []
    traits = shared_traits(chosen, rules)
    extra = {"cross_pollination": cross_pollinate(sector, remix, seed)} if (remix or seed is not None) else {}
    return extra | {
        "request": text,
        "sector": {"id": sector, "en": names[sector]["en"], "ar": names[sector]["ar"],
                   "matched_words": dict(hits[:1]), "confidence": "Inferred",
                   "runner_up": ({"id": hits[1][0], "en": names[hits[1][0]]["en"], "ar": names[hits[1][0]]["ar"],
                                  "matched_words": hits[1][1]} if len(hits) > 1 else None),
                   "tie_break": ("same number of matched words: the sector listed first in SECTOR_PRIORITY wins ("
                                 + " > ".join(SECTOR_PRIORITY) + ")") if len(hits) > 1 and len(hits[0][1]) == len(hits[1][1]) else None,
                   "note": _sector_note(sector, text, hits)},
        "references": [{
            "id": r["site"]["id"], "name": r["site"]["name"], "url": r["site"]["url"],
            "depth": r["site"]["analysis"]["depth"],
            "design_system": (r["site"]["design_system"] or {}).get("name"),
            "score": {k: r["score"][k] for k in ("earned", "checked", "percent_of_checked")},
            "descriptors": r["descriptors"],
            "use": "study only: do not copy colours, fonts, logos or pictures",
        } for r in chosen],
        "shared_traits": traits,
        "guidance": {k: rules[k] for k in ("goals_en", "goals_ar", "components", "color", "type", "motion",
                                           "accessibility", "avoid", "icon_domains")} | {"confidence": "Inferred"},
        "directions": directions(rules, traits, chosen),
        "icons": sector_icons(rules),
        "next_steps": [
            "Pick one direction, then build screens with the components above.",
            "python3 scripts/validate_ui.py <your-page.html>",
            "python3 scripts/export_tokens.py / export_design_md.py to move the tokens to other platforms",
        ],
    }


def _sector_note(sector: str, text: str, hits: list) -> str | None:
    if sector == GENERAL:
        return ("No sector words found in the request, so this is a general brief with no sector references. "
                "Pass --sector to choose one: " + ", ".join(db.sector_rules()) + ".")
    note = db.sector_rules()[sector].get("reference_note")
    return note


# --- output -----------------------------------------------------------------------------------
def to_text(b: dict, lang: str = "en") -> str:
    ar = lang == "ar"
    s, t = b["sector"], b["shared_traits"]
    lines = [f"{'القطاع' if ar else 'Sector'}: {s['ar'] if ar else s['en']} ({s['id']})"]
    if s["matched_words"]:
        lines.append(f"  {'الكلمات' if ar else 'matched'}: {', '.join(next(iter(s['matched_words'].values())))}")
    ru = s.get("runner_up")
    if ru:
        lines.append(f"  {'الثاني' if ar else 'runner-up'}: {ru['ar'] if ar else ru['en']} ({ru['id']}: {', '.join(ru['matched_words'])})")
    if s.get("tie_break"):
        lines.append(f"  tie: {s['tie_break']}")
    if s.get("note"):
        lines.append(f"  {s['note']}")
    lines.append("")
    lines.append("المراجع (للدراسة فقط):" if ar else "References (study only):")
    for r in b["references"]:
        sc = r["score"]
        pct = f"{sc['percent_of_checked']}% of {sc['checked']} checked points" if sc["checked"] else "no score"
        lines.append(f"  - {r['name']:<28} {r['depth']:<15} {pct}  {r['url']}")
    lines += ["", ("ما تشترك فيه المراجع المقيسة" if ar else "What the measured references share")
              + f" ({t['measured_references']}, {t['confidence']}):"]
    if not t["measured_references"]:
        lines.append("  " + t["source"])
    for k in ("geometry", "density", "default_theme", "median_radius_px", "body_px", "type_scale_ratio",
              "spacing_base_px", "spacing_grids", "ui_families", "accent_families"):
        lines.append(f"  {k:<18} {t[k]}")
    g = b["guidance"]
    lines += ["", "الأهداف:" if ar else "Goals:"] + [f"  - {x}" for x in (g["goals_ar"] if ar else g["goals_en"])]
    lines += ["", ("المكونات: " if ar else "Components: ") + ", ".join(g["components"]),
              ("الألوان: " if ar else "Colour: ") + g["color"], ("الخط: " if ar else "Type: ") + g["type"],
              ("تجنّب: " if ar else "Avoid: ") + "; ".join(g["avoid"]), ""]
    lines.append("الاتجاهات (أصلية، مقترحة):" if ar else "Directions (original, Inferred):")
    for d in b["directions"]:
        gap = f"{d['min_hue_gap_to_references']}°" if d["min_hue_gap_to_references"] is not None else "n/a"
        lines.append(f"  {d['name_ar'] if ar else d['name_en']:<20} brand {d['brand']}  hue {d['hue']}  "
                     f"{d['geometry']}/{d['density']}  radius {d['radius_px']}px  "
                     f"gap to refs {gap}  {d['contrast'].split(';')[0]}")
    lines += ["", ("أيقونات: " if ar else "Icons: ") + ", ".join(i["name"] for i in b["icons"])]
    cp = b.get("cross_pollination")
    if cp:
        lines += ["", (f"أفكار من قطاعات أخرى ({', '.join(cp['donors'])}، مقترحة):" if ar else
                       f"Ideas from other sectors ({', '.join(cp['donors'])}, Inferred):")]
        for i in cp["ideas"]:
            seen = ", ".join(x["name"] for x in i["seen_on"])
            lines.append(f"  - {i['pattern']:<22} {'مثل' if ar else 'as on'} {seen}")
            lines.append(f"    {i['question_ar'] if ar else i['question_en']}")
        if not cp["ideas"]:
            lines.append("  " + ("لا نمط جديد عند هذه القطاعات." if ar else "These sectors add no pattern this one lacks."))
    return "\n".join(lines) + "\n"


CSS = """
:root { color-scheme: light; font-family: system-ui, -apple-system, "Segoe UI", Tahoma, sans-serif; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); line-height: 1.55; font-size: 16px; }
main { max-width: 72rem; margin-inline: auto; padding: 2rem 1.25rem 4rem; }
h1 { font-size: 1.75rem; line-height: 1.25; margin: 0 0 .5rem; }
h2 { font-size: 1.25rem; margin: 2.25rem 0 .75rem; }
h3 { font-size: 1.05rem; margin: 0 0 .5rem; }
p, li { max-width: 68ch; }
.muted { color: var(--muted); }
.grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr)); }
.dir { border: 1px solid var(--line); background: var(--surface); padding: 1.25rem; }
.swatches { display: flex; flex-wrap: wrap; gap: .375rem; margin: .75rem 0; padding: 0; list-style: none; }
.swatches li { inline-size: 2.75rem; block-size: 2.75rem; border: 1px solid var(--line-strong); }
.sample { margin-top: .75rem; padding: 1rem; }
.sample a { display: inline-flex; align-items: center; min-block-size: 44px; padding-inline: 1rem;
  font-weight: 600; text-decoration: none; }
.chips { display: flex; flex-wrap: wrap; gap: .5rem; padding: 0; list-style: none; }
.chips li { border: 1px solid var(--line); padding: .25rem .625rem; background: var(--surface); }
.icons { display: grid; grid-template-columns: repeat(auto-fill, minmax(8.5rem, 1fr)); gap: .5rem; padding: 0; list-style: none; }
.icons li { display: flex; align-items: center; gap: .5rem; border: 1px solid var(--line); padding: .5rem; background: var(--surface); }
.icon { flex: none; }
[dir="rtl"] .icon--mirror { transform: scaleX(-1); }
table { border-collapse: collapse; inline-size: 100%; }
th, td { text-align: start; padding: .5rem; border-block-end: 1px solid var(--line); vertical-align: top; }
td a { color: var(--accent-text); }
:focus-visible { outline: 3px solid var(--accent-text); outline-offset: 2px; }
@media (hover: hover) { td a:hover, .sample a:hover { text-decoration: underline; text-underline-offset: 3px; } }
@media (prefers-reduced-motion: reduce) { * { animation: none; transition: none; } }
"""


def to_html(b: dict, lang: str = "ar") -> str:
    ar = lang == "ar"
    e = html.escape
    first = b["directions"][0]
    light = first["tokens"]["light"]
    root = ":root { " + " ".join(f"{k}: {v};" for k, v in light.items()) + " }"
    s, g, t = b["sector"], b["guidance"], b["shared_traits"]

    def L(a: str, en: str) -> str:
        return e(a if ar else en)

    dirs = []
    for i, d in enumerate(b["directions"]):
        tk = d["tokens"]["light"]
        scope = f"d{i}"
        style = " ".join(f"{k}: {v};" for k, v in tk.items())
        sw = "".join(f'<li style="background: {tk[k]}" title="{k} {tk[k]}"></li>'
                     for k in ("--bg", "--surface-2", "--ink", "--muted", "--accent", "--accent-soft"))
        dirs.append(f"""
      <article class="dir" id="{scope}" style="{style} border-radius: {d['radius_px']}px">
        <h3>{L(d['name_ar'], d['name_en'])}</h3>
        <p class="muted">{e(d['brand'])} · {L('زاوية اللون', 'hue')} {d['hue']}° · {e(d['geometry'])} · {e(d['density'])}</p>
        <ul class="swatches" aria-label="{L('ألوان الاتجاه', 'Direction colours')}">{sw}</ul>
        <div class="sample" style="background: var(--surface-2); color: var(--ink); border-radius: {d['radius_px']}px">
          <p>{L('نص عادي على سطح هادئ.', 'Body text on a quiet surface.')}</p>
          <a href="#{scope}" style="background: var(--accent); color: var(--accent-ink); border-radius: {d['radius_px']}px">{L('الإجراء الرئيسي', 'Main action')}</a>
        </div>
        <p class="muted">{e(d['contrast'])}</p>
      </article>""")
    rows = "".join(
        f"<tr><td><a href=\"{e(r['url'])}\" rel=\"noopener\">{e(r['name'])}</a></td><td>{e(r['depth'])}</td>"
        f"<td>{e(str(r['score']['percent_of_checked']) + '% / ' + str(r['score']['checked']) if r['score']['checked'] else '—')}</td></tr>"
        for r in b["references"])
    icons = "".join(f"<li>{inline_svg(i['name'], 20)}<span>{e(i['ar'] if ar else i['name'])}</span></li>" for i in b["icons"])
    comps = "".join(f"<li>{e(c)}</li>" for c in g["components"])
    goals = "".join(f"<li>{e(x)}</li>" for x in (g["goals_ar"] if ar else g["goals_en"]))
    a11y = "".join(f"<li>{e(x)}</li>" for x in g["accessibility"])
    avoid = "".join(f"<li>{e(x)}</li>" for x in g["avoid"])
    note = f'\n  <p class="note">{e(s["note"])}</p>' if s.get("note") else ""
    trait_rows = "".join(f"<tr><th scope=\"row\">{e(k)}</th><td>{e(str(t[k]))}</td></tr>"
                         for k in ("geometry", "density", "default_theme", "median_radius_px", "body_px",
                                   "type_scale_ratio", "spacing_base_px", "ui_families"))
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if ar else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L('موجز تصميم', 'Design brief')}: {L(s['ar'], s['en'])}</title>
<style>
{root}
{CSS}
</style>
</head>
<body>
<main>
  <h1>{L('موجز تصميم', 'Design brief')}: {L(s['ar'], s['en'])}</h1>
  <p class="muted">{e(b['request'])}</p>{note}
  <h2>{L('ثلاثة اتجاهات أصلية', 'Three original directions')}</h2>
  <div class="grid">{''.join(dirs)}
  </div>
  <h2>{L('الأهداف', 'Goals')}</h2>
  <ul>{goals}</ul>
  <h2>{L('المكونات', 'Components')}</h2>
  <ul class="chips">{comps}</ul>
  <h2>{L('ما تشترك فيه المراجع المقيسة', 'What the measured references share')}</h2>
  <table><tbody>{trait_rows}</tbody></table>
  <h2>{L('المراجع (للدراسة فقط)', 'References (study only)')}</h2>
  <table>
    <thead><tr><th scope="col">{L('الموقع', 'Site')}</th><th scope="col">{L('العمق', 'Depth')}</th><th scope="col">{L('النتيجة من النقاط المفحوصة', 'Score of checked points')}</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <h2>{L('إمكانية الوصول', 'Accessibility')}</h2>
  <ul>{a11y}</ul>
  <h2>{L('تجنّب', 'Avoid')}</h2>
  <ul>{avoid}</ul>
  <h2>{L('أيقونات القطاع', 'Sector icons')}</h2>
  <ul class="icons">{icons}</ul>
</main>
</body>
</html>
"""


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("request", help="What is being designed, in Arabic or English")
    ap.add_argument("--sector", default="", help="Skip detection and use this sector id")
    ap.add_argument("--refs", type=int, default=5, help="How many reference sites to use (default 5)")
    ap.add_argument("--lang", choices=["ar", "en"], default="en")
    ap.add_argument("--remix", default="", help="Comma-separated sectors to borrow patterns from")
    ap.add_argument("--seed", type=int, help="Pick donor sectors and a wild-card pattern at random, repeatably")
    ap.add_argument("--json", action="store_true", help="Print the whole brief as JSON")
    ap.add_argument("--html", help="Also write an HTML preview of the brief to this file")
    args = ap.parse_args(argv)
    try:
        remix = [x.strip() for x in args.remix.split(",") if x.strip()] or None
        brief = make_brief(args.request, args.sector, args.refs, remix, args.seed)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2
    if args.html:
        Path(args.html).write_text(to_html(brief, args.lang), encoding="utf-8")
    if args.json:
        print(json.dumps({k: v for k, v in brief.items()}, ensure_ascii=False, indent=2))
    else:
        print(to_text(brief, args.lang), end="")
        if args.html:
            print(f"\nHTML preview: {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
