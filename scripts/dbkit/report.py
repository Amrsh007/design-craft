"""Research reports built from the database: coverage, per-sector findings and the score table."""

from __future__ import annotations

import json
import statistics
from collections import Counter

from . import db
from .paths import REPORTS


def _median(values):
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def sector_summary(records: list[dict]) -> dict:
    tax = {s["id"]: s for s in db.taxonomy()["sectors"]}
    return {sector: summarise([r for r in records if r["site"]["sector"] == sector], tax[sector]["en"], tax[sector]["ar"])
            for sector in tax}


def summarise(recs: list[dict], en: str, ar: str) -> dict:
    """Coverage and measured findings for one group of site records."""
    meas = [r for r in recs if r["measurement"]]
    d = [r["descriptors"] for r in meas]
    text_c = [r["measurement"]["color"]["contrast"].get("text_on_background", {}).get("ratio") for r in meas]
    return {
        "en": en, "ar": ar,
        "sites": len(recs),
        "depth": dict(Counter(r["site"]["analysis"]["depth"] for r in recs)),
        "measured_sites": [r["site"]["id"] for r in meas],
        "confidence": "Measured" if meas else "Unavailable",
        "median_text_contrast": _median(text_c),
        "geometry": dict(Counter(x["geometry"] for x in d)),
        "density": dict(Counter(x["density"] for x in d)),
        "temperature": dict(Counter(x["temperature"] for x in d)),
        "accent_families": dict(Counter(x["accent_family"] for x in d if x.get("accent_family"))),
        "dark_theme_share": round(sum(1 for x in d if x["has_dark_theme"]) / len(d), 2) if d else None,
        "spacing_base": dict(Counter(str(r["measurement"]["spacing"]["base_px"]) for r in meas)),
        "median_body_px": _median([r["measurement"]["typography"]["body_px_nearest_16"] for r in meas]),
        "median_scale_ratio": _median([r["measurement"]["typography"]["scale_ratio"] for r in meas]),
        "ui_families": dict(Counter(x["ui_family"] for x in d if x.get("ui_family")).most_common(6)),
        "patterns": dict(Counter(p for r in recs for p in r["site"]["patterns"]).most_common(10)),
    }


def build_reports(out_dir=None) -> dict:
    out_dir = out_dir or REPORTS
    records = db.full_records()
    out_dir.mkdir(parents=True, exist_ok=True)
    sectors = sector_summary(records)
    (out_dir / "sectors.json").write_text(json.dumps({"_about": "Built by: python3 scripts/sitedb.py report. Do not edit by hand.",
                                                      "sectors": sectors}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    depth = Counter(r["site"]["analysis"]["depth"] for r in records)
    npm_measured = sum(1 for r in records if r["measurement"] and any(s.get("kind", "npm") == "npm" for s in r["measurement"]["sources"]))
    live_measured = sum(1 for r in records if r["measurement"] and all(s.get("kind", "npm") == "live-css" for s in r["measurement"]["sources"]))
    lines = [
        "# Site database report",
        "",
        "Built from the JSON shards by `python3 scripts/sitedb.py report`. Do not edit by hand.",
        "",
        "## Coverage",
        "",
        f"- Sites: {len(records)} in {len(sectors)} sectors",
        f"- Measured design tokens: {depth.get('measured', 0)} ({npm_measured} from locked npm design-system packages, {live_measured} from live browser stylesheets)",
        f"- Home page structure read only: {depth.get('page-structure', 0)}",
        f"- Listed with sources only (page blocked or inaccessible): {depth.get('registry', 0)}",
        "",
        "| Sector | Sites | Measured | Page read | Listed only | Median text contrast |",
        "|---|---|---|---|---|---|",
    ]
    for k, v in sectors.items():
        lines.append(f"| {v['en']} | {v['sites']} | {v['depth'].get('measured', 0)} | {v['depth'].get('page-structure', 0)} | "
                     f"{v['depth'].get('registry', 0)} | {v['median_text_contrast'] or 'n/a'} |")
    lines += ["", "## Scores (measured sites)", "",
              "Points are out of what could be checked from tokens (`checked`), never out of 100: visual quality, UX and "
              "performance need a live review and are left Unavailable. Compare sites with similar checked points.", "",
              "| Site | Sector | Earned | Checked | % of checked | Colour | Type | Layout | A11y |", "|---|---|---|---|---|---|---|---|---|"]
    meas = sorted((r for r in records if r["measurement"]), key=lambda r: (-(r["score"]["percent_of_checked"] or 0), r["site"]["id"]))
    for r in meas:
        sc, cr = r["score"], r["score"]["criteria"]
        f = lambda k: "n/a" if cr[k]["score"] is None else f"{cr[k]['score']}/{cr[k]['checked']}"
        lines.append(f"| {r['site']['name']} | {r['site']['sector']} | {sc['earned']} | {sc['checked']} | {sc['percent_of_checked']} | "
                     f"{f('color')} | {f('typography')} | {f('layout')} | {f('accessibility')} |")
    lines += ["", "## Not reached", ""]
    for r in records:
        if r["site"]["analysis"]["depth"] == "registry":
            lines.append(f"- {r['site']['name']} ({r['site']['url']}): {r['site']['analysis'].get('unavailable_reason', 'page not read')}")
    lines += ["", "## How to read the confidence labels", "",
              "- Measured: computed from locked npm design-system packages (sha512 verified) or live browser stylesheets (sha256 recorded).",
              "- Verified: read directly from the named source (package metadata, or the live home page DOM/text on the date given).",
              "- Inferred: a judgement from names or patterns (colour roles, style descriptors, sector guidance).",
              "- Unavailable: not read; the reason is recorded.", ""]
    (out_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
    return {"sectors": len(sectors), "sites": len(records), **dict(depth)}
