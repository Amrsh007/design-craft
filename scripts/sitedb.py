#!/usr/bin/env python3
"""
The design reference database: 118 real websites in 14 sectors, with measured tokens from published
npm design-system packages and live browser stylesheets, verified home page structure, and an
honest "Unavailable" wherever a site blocks access. JSON shards in data/ are the source; SQLite is a build product.

Usage:
  python3 sitedb.py validate                      # schemas, file names, links, duplicates
  python3 sitedb.py build                         # data/build/design.sqlite
  python3 sitedb.py search --sector health --geometry soft
  python3 sitedb.py search "booking" --rtl --theme dark --json
  python3 sitedb.py search --color "#0B64DD"      # nearest measured palette colours (OKLab distance)
  python3 sitedb.py show nhs                      # one site: sources, tokens, scores
  python3 sitedb.py compare nhs va-gov gov-uk
  python3 sitedb.py rank --sector finance
  python3 sitedb.py sector health                 # design rules + what the measured sites share
  python3 sitedb.py icons "قلب" --domain medical
  python3 sitedb.py export ibm --format css       # a site's measured roles as reference CSS (study only)
  python3 sitedb.py report                        # data/reports/README.md and sectors.json
  python3 sitedb.py measure [--site nhs] [--update]   # re-download locked packages and re-measure (network)
  python3 sitedb.py check-links [--online]

Only the standard library is used. Nothing from a package is run; token files are read as text.
"""

from __future__ import annotations

import argparse
import json
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dbkit import db, report, search as S  # noqa: E402
from dbkit.paths import DB_FILE  # noqa: E402


def _print(obj, as_json: bool) -> None:
    if as_json:
        print(json.dumps(obj, indent=1, ensure_ascii=False))


def cmd_validate(a) -> int:
    errors = db.validate()
    warns = db.duplicates()["warnings"]
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    n = len(db.load_sites())
    print(f"{n} sites checked: {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


def cmd_build(a) -> int:
    counts = db.build()
    print(f"Built {DB_FILE.relative_to(Path.cwd()) if DB_FILE.is_relative_to(Path.cwd()) else DB_FILE}: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    return 0


def _fresh_con(a):
    if getattr(a, "rebuild", False) or not DB_FILE.exists():
        db.build()
    return db.connect()


def cmd_search(a) -> int:
    con = _fresh_con(a)
    sector = a.sector
    if a.brief and not sector:
        found = S.detect_sector(a.brief)
        sector = found[0][0] if found else ""
    rows = S.search(con, text=a.text or "", sector=sector or "", subsector=a.subsector or "", pattern=a.pattern or "",
                    depth=a.depth or "", color=a.color or "", font=a.font or "", geometry=a.geometry or "",
                    density=a.density or "", theme=a.theme or "", rtl=a.rtl, motion=a.motion,
                    temperature=a.temperature or "", country=a.country or "", language=a.language or "", limit=a.limit)
    if a.json:
        _print(rows, True)
        return 0
    if not rows:
        print("No sites match. Try fewer filters.")
        return 0
    for r in rows:
        extra = f" nearest {r['color_match'][1]} (distance {r['color_match'][0]})" if r.get("color_match") else ""
        score = f"{r['score_earned']}/{r['score_checked']} checked" if r["score_checked"] else "not scored"
        print(f"{r['id']:<22} {r['sector']:<14} {r['depth']:<15} {r['geometry'] or '-':<8} {r['density'] or '-':<8} {score}{extra}")
        print(f"    {r['url']}  {r['design_system'] or ''}")
    return 0


def cmd_show(a) -> int:
    rec = S.record(_fresh_con(a), a.id)
    if not rec:
        print(f"No site with id {a.id}")
        return 1
    if a.json:
        _print(rec, True)
        return 0
    s, m, d, sc, page = rec["site"], rec["measurement"], rec["descriptors"], rec["score"], rec["page"]
    print(f"{s['name']}  {s['url']}\n  {s['sector']} / {s['subsector']}  {s['country']}  languages {', '.join(s['languages'])}")
    print(f"  Why it is here ({s['selection']['confidence']}): {s['selection']['rationale_en']}")
    print(f"  Analysis depth: {s['analysis']['depth']} on {s['analysis']['date']}; unavailable: {', '.join(s['analysis']['unavailable']) or 'none'}")
    if s["design_system"]:
        ds = s["design_system"]
        print(f"  Design system: {ds['name']} ({ds['docs_url']}); scope: {ds['scope']}")
    if m:
        c, t = m["color"], m["typography"]
        print(f"  Measured {m['measured_at']} from " + ", ".join(f"{x['package']}@{x['version']}" for x in m["sources"]))
        print("  Roles (Inferred from token names): " + ", ".join(f"{k} {v['hex']}" for k, v in c["roles"].items()))
        print("  Contrast: " + (", ".join(f"{k} {v['ratio']}:1 {v['wcag']}" for k, v in c["contrast"].items()) or "Unavailable"))
        print(f"  Palette: {c['unique']} colours ({c['chromatic']} chromatic), harmony {c['harmony']} (Inferred)")
        print(f"  Type: UI {t.get('ui_family')}, Arabic {t['arabic_family']}, mono {t['mono_family']}; sizes {t['sizes_px'][:10]}; ratio {t['scale_ratio']}")
        print(f"  Spacing base {m['spacing']['base_px']} ({m['spacing']['on_4px_grid_pct']}% on 4px); radii {m['radius']['values_px'][:8]} pill {m['radius']['pill']}")
        print(f"  Motion {m['motion']['durations_ms'][:6]} ms; breakpoints {m['breakpoints_px'] or m.get('media_query_widths_px')}")
        print("  Style (Inferred): " + ", ".join(f"{k} {v}" for k, v in d.items() if v not in (None, False)))
    if page:
        print(f"  Home page ({page['confidence']}, read {page.get('retrieved_at') or 'date unknown'}): nav {page['top_nav'][:8]}")
        if page.get("note"):
            print(f"    note: {page['note']}")
    print(f"  Score: {sc['earned']} of {sc['checked']} checkable points ({sc['percent_of_checked']}%). {sc['overall_note']}")
    for k, v in sc["criteria"].items():
        val = "Unavailable" if v["score"] is None else f"{v['score']}/{v['checked']} ({v['confidence']})"
        print(f"    {k:<26} weight {v['weight']:<3} {val}")
    return 0


def cmd_compare(a) -> int:
    con = _fresh_con(a)
    recs = [S.record(con, i) for i in a.ids]
    missing = [i for i, r in zip(a.ids, recs) if not r]
    if missing:
        print("Unknown ids: " + ", ".join(missing))
        return 1
    rows = []
    for r in recs:
        m, d = r["measurement"], r["descriptors"]
        rows.append({
            "id": r["site"]["id"], "sector": r["site"]["sector"], "depth": r["site"]["analysis"]["depth"],
            "background": m and m["color"]["roles"].get("background", {}).get("hex"),
            "text": m and m["color"]["roles"].get("text", {}).get("hex"),
            "accent": m and m["color"]["roles"].get("accent", {}).get("hex"),
            "text_contrast": m and m["color"]["contrast"].get("text_on_background", {}).get("ratio"),
            "ui_font": d.get("ui_family"), "body_px": m and m["typography"]["body_px_nearest_16"],
            "scale_ratio": m and m["typography"]["scale_ratio"], "spacing_base": m and m["spacing"]["base_px"],
            "geometry": d.get("geometry"), "density": d.get("density"), "dark_theme": d.get("has_dark_theme"),
            "score": f"{r['score']['earned']}/{r['score']['checked']}",
        })
    if a.json:
        _print(rows, True)
        return 0
    keys = list(rows[0])
    width = max(len(k) for k in keys)
    for k in keys:
        print(f"{k:<{width}}  " + "  ".join(f"{str(r[k] if r[k] is not None else 'n/a'):<18}" for r in rows))
    return 0


def cmd_rank(a) -> int:
    con = _fresh_con(a)
    sql = "SELECT id, name, sector, score_earned, score_checked, score_pct FROM sites WHERE depth = 'measured'"
    args = []
    if a.sector:
        sql += " AND sector = ?"
        args.append(a.sector)
    rows = [dict(r) for r in con.execute(sql + " ORDER BY score_pct DESC, score_checked DESC", args)]
    if a.json:
        _print(rows, True)
        return 0
    print("Points earned out of the points that tokens let us check (visual, UX and performance are Unavailable).")
    for i, r in enumerate(rows, 1):
        print(f"{i:>3}. {r['name']:<34} {r['sector']:<14} {r['score_earned']:>5} / {r['score_checked']:<5} {r['score_pct']}%")
    return 0


def cmd_sector(a) -> int:
    rules = db.sector_rules()
    if a.sector not in rules:
        print("Sectors: " + ", ".join(rules))
        return 1
    recs = db.full_records()
    summary = report.sector_summary(recs).get(a.sector)
    if summary is None:  # a brief-only sector: its sites are the ones whose subsector it lists (data/sectors.json)
        subs = rules[a.sector]["reference_subsectors"]
        summary = report.summarise([r for r in recs if r["site"]["subsector"] in subs], rules[a.sector]["en"],
                                   rules[a.sector]["ar"])
    out = {"rules": rules[a.sector], "rules_confidence": "Inferred (design-craft guidance)", "measured": summary}
    if a.json:
        _print(out, True)
        return 0
    r = rules[a.sector]
    print(f"{summary['en']} / {summary['ar']}: {summary['sites']} sites, depth {summary['depth']}")
    print("Goals: " + "; ".join(r["goals_en"]))
    print("Components: " + ", ".join(r["components"]))
    print(f"Colour: {r['color']}\nType: {r['type']}\nDensity {r['density']}, geometry {r['geometry']}. Motion: {r['motion']}")
    print("Accessibility: " + "; ".join(r["accessibility"]))
    print("Avoid: " + "; ".join(r["avoid"]))
    print(f"Measured across {len(summary['measured_sites'])} sites: median text contrast {summary['median_text_contrast']}, "
          f"geometry {summary['geometry']}, density {summary['density']}, accents {summary['accent_families']}, "
          f"median body {summary['median_body_px']}px, dark theme share {summary['dark_theme_share']}")
    return 0


def cmd_icons(a) -> int:
    rows = S.search_icons(_fresh_con(a), a.query or "", a.domain or "", a.category or "", a.limit)
    if a.json:
        _print(rows, True)
        return 0
    for r in rows:
        print(f"{r['name']:<24} {r['category']:<14} {r['domains'] or '-':<30} rtl:{r['rtl']:<6} {r['keywords_ar']}")
    print(f"{len(rows)} icons (Lucide, ISC). Inline one with: python3 scripts/icons.py svg <name>")
    return 0


def cmd_export(a) -> int:
    rec = S.record(_fresh_con(a), a.id)
    if not rec or not rec["measurement"]:
        print(f"{a.id}: no measured tokens to export (depth: {rec['site']['analysis']['depth'] if rec else 'unknown'})")
        return 1
    m = rec["measurement"]
    src = ", ".join(f"{x['package']}@{x['version']}" for x in m["sources"])
    if a.format == "json":
        print(json.dumps({"reference_only": True, "site": a.id, "sources": src, "roles": m["color"]["roles"],
                          "type_sizes_px": m["typography"]["sizes_px"], "spacing_px": m["spacing"]["values_px"],
                          "radius_px": m["radius"]["values_px"], "durations_ms": m["motion"]["durations_ms"]}, indent=1, ensure_ascii=False))
        return 0
    lines = [f"/* Reference values measured from {src} on {m['measured_at']}.",
             "   For study and comparison only: build original palettes with scripts/palette.py, do not ship a brand's colours. */",
             f".ref-{a.id} {{"]
    for k, v in m["color"]["roles"].items():
        lines.append(f"  --ref-{k}: {v['hex']};")
    for i, v in enumerate(m["typography"]["sizes_px"][:12]):
        lines.append(f"  --ref-size-{i}: {v}px;")
    for i, v in enumerate(m["spacing"]["values_px"][:12]):
        lines.append(f"  --ref-space-{i}: {v}px;")
    for i, v in enumerate(m["radius"]["values_px"][:6]):
        lines.append(f"  --ref-radius-{i}: {v}px;")
    lines.append("}")
    print("\n".join(lines))
    return 0


def cmd_report(a) -> int:
    out = report.build_reports()
    print("Wrote data/reports/README.md and data/reports/sectors.json: " + ", ".join(f"{k} {v}" for k, v in out.items()))
    return 0


def cmd_measure(a) -> int:
    from dbkit.measure_sites import measure_all
    results = measure_all(a.site or None, a.update)
    for k, v in results.items():
        print(f"{k:<22} {v}")
    return 1 if any(v.startswith("failed") for v in results.values()) else 0


def cmd_check_links(a) -> int:
    errors = [e for e in db.validate() if "url" in e or "domain" in e]
    sites = db.load_sites()
    urls = sorted({s["url"] for s in sites} | {e["url"] for s in sites for e in s["selection"]["evidence"]})
    print(f"{len(urls)} distinct links; {len(errors)} format problems")
    for e in errors:
        print("ERROR", e)
    if a.online:
        for u in urls:
            req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "design-craft-linkcheck/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    print(f"{r.status} {u}")
            except Exception as exc:  # reported, never hidden
                print(f"unreachable from this network ({exc.__class__.__name__}: {exc}) {u}")
    return 1 if errors else 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Design reference database of 118 real websites")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("build")
    sp = sub.add_parser("search")
    sp.add_argument("text", nargs="?")
    for flag in ("sector", "subsector", "pattern", "depth", "color", "font", "temperature", "country", "language", "brief"):
        sp.add_argument(f"--{flag}")
    sp.add_argument("--geometry", choices=["sharp", "soft", "rounded", "very-rounded"])
    sp.add_argument("--density", choices=["compact", "regular", "airy"])
    sp.add_argument("--theme", choices=["light", "dark"])
    sp.add_argument("--rtl", action="store_true")
    sp.add_argument("--motion", action="store_true")
    sp.add_argument("--limit", type=int, default=20)
    sh = sub.add_parser("show"); sh.add_argument("id")
    cp = sub.add_parser("compare"); cp.add_argument("ids", nargs="+")
    rk = sub.add_parser("rank"); rk.add_argument("--sector")
    se = sub.add_parser("sector"); se.add_argument("sector")
    ic = sub.add_parser("icons"); ic.add_argument("query", nargs="?"); ic.add_argument("--domain"); ic.add_argument("--category"); ic.add_argument("--limit", type=int, default=30)
    ex = sub.add_parser("export"); ex.add_argument("id"); ex.add_argument("--format", choices=["css", "json"], default="css")
    sub.add_parser("report")
    me = sub.add_parser("measure"); me.add_argument("--site", action="append"); me.add_argument("--update", action="store_true")
    cl = sub.add_parser("check-links"); cl.add_argument("--online", action="store_true")
    for name, sp_ in sub.choices.items():
        sp_.add_argument("--json", action="store_true", help="machine-readable output")
        sp_.add_argument("--rebuild", action="store_true", help="rebuild the SQLite index first")
    a = p.parse_args()
    return globals()["cmd_" + a.cmd.replace("-", "_")](a)


if __name__ == "__main__":
    sys.exit(main())
