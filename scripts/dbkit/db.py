"""Load, check, describe and index the site database (JSON shards -> SQLite)."""

from __future__ import annotations

import difflib
import json
import re
import sqlite3
import statistics
from pathlib import Path
from urllib.parse import urlparse

from . import colors as C
from . import rank
from .paths import DATA, DB_FILE, MEASUREMENTS, ROOT, SITES

PAGES = DATA / "pages"
ICON_COLORS = DATA / "icon-colors.json"
SCHEMA_DIR = DATA / "schema"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_sites() -> list[dict]:
    return [_read(p) | {"_file": p.relative_to(ROOT).as_posix()} for p in sorted(SITES.glob("*/*.json"))]


def load_measurement(site_id: str) -> dict | None:
    p = MEASUREMENTS / f"{site_id}.json"
    return _read(p) if p.exists() else None


def load_page(site_id: str) -> dict | None:
    p = PAGES / f"{site_id}.json"
    return _read(p) if p.exists() else None


def icon_colors() -> dict:
    """Colours measured on app icons and TV banners (references/16-icon-banner-color.md)."""
    return _read(ICON_COLORS)


def taxonomy() -> dict:
    return _read(DATA / "taxonomy.json")


def sector_rules() -> dict:
    return _read(DATA / "sectors.json")["sectors"]


# ---------------------------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------------------------
def validate() -> list[str]:
    from .schema import check

    errors: list[str] = []
    schemas = {n: _read(SCHEMA_DIR / f"{n}.schema.json") for n in ("site", "measurement", "page")}
    sites = load_sites()
    sector_ids = {s["id"] for s in taxonomy()["sectors"]}
    for s in sites:
        f = s.pop("_file")
        errors += [f"{f}: {e}" for e in check(s, schemas["site"])]
        if Path(f).stem != s["id"]:
            errors.append(f"{f}: file name and id differ")
        if Path(f).parent.name != s["sector"]:
            errors.append(f"{f}: folder and sector differ")
        if s["sector"] not in sector_ids:
            errors.append(f"{f}: sector not in taxonomy")
        host = (urlparse(s["url"]).hostname or "").lower()
        if not (host == s["domain"] or host.endswith("." + s["domain"])):
            errors.append(f"{f}: url host {host} is not on domain {s['domain']}")
        a = s["analysis"]
        if a["depth"] == "measured":
            m = load_measurement(s["id"])
            if not m:
                errors.append(f"{f}: depth is measured but {a.get('measurement')} is missing")
            else:
                errors += [f"measurements/{s['id']}.json: {e}" for e in check(m, schemas["measurement"])]
                errors += [f"measurements/{s['id']}.json: {e}" for e in consistency(m)]
                npm_srcs = [src for src in m["sources"] if src.get("kind", "npm") == "npm"]
                if npm_srcs:
                    pk = {src["package"] for src in npm_srcs}
                    if s["design_system"] is None or not pk <= set(s["design_system"]["packages"]) | pk:
                        errors.append(f"{f}: measured packages are not listed in design_system")
        else:
            page = load_page(s["id"])
            if not page:
                errors.append(f"{f}: no page record for a {a['depth']} site")
            else:
                errors += [f"pages/{s['id']}.json: {e}" for e in check(page, schemas["page"])]
                if (page["status"] == "ok") != (a["depth"] == "page-structure"):
                    errors.append(f"{f}: depth {a['depth']} does not match page status {page['status']}")
    errors += [f"duplicate: {d}" for d in duplicates(sites)["errors"]]
    errors += [f"icon-colors.json: {e}" for e in icon_color_errors(icon_colors())]
    return errors


def icon_color_errors(data: dict) -> list[str]:
    """The icon table matches its schema, and every OKLCH and contrast value follows from its hex pair."""
    from .schema import check

    out = check(data, _read(SCHEMA_DIR / "icon-colors.schema.json"))
    if out:
        return out
    names = [p["name"] for p in data["pairs"]] + data["black_white_only"]
    out += [f"duplicate name {n}" for n in sorted({n for n in names if names.count(n) > 1})]
    for p in data["pairs"]:
        rgb = {part: C.parse(p[part]["hex"])[0] for part in ("ground", "logo")}
        for part, colour in rgb.items():
            l, c, h = C.to_oklch(colour)
            stored = p[part]
            if abs(l - stored["l"]) > 0.0015 or abs(c - stored["c"]) > 0.0015:
                out.append(f"{p['name']} {part}: l and c do not match {stored['hex']}")
            if (stored["h"] is None) != (c < 0.005) or (stored["h"] is not None and C.hue_distance(h, stored["h"]) > 1):
                out.append(f"{p['name']} {part}: hue does not match {stored['hex']}")
        if abs(C.contrast(rgb["ground"], rgb["logo"]) - p["contrast"]) > 0.06:
            out.append(f"{p['name']}: contrast does not match its colours")
    for g in data["groups"] + [data["banners"]]:
        if not g["flat_at_4_5"] <= g["flat"] <= g["icons"]:
            out.append(f"{g.get('id', 'banners')}: counts do not add up")
    return out


def consistency(m: dict) -> list[str]:
    """Values that cannot be true together, so a label never claims more than was measured."""
    out: list[str] = []
    c, t = m.get("color", {}), m.get("typography", {})
    if not c.get("palette") and c.get("harmony") != "Unavailable":
        out.append(f"harmony '{c.get('harmony')}' given with no measured colours")
    if c.get("roles") and not c.get("palette"):
        out.append("colour roles given with no measured colours")
    sizes = t.get("sizes_px") or []
    if t.get("scale_ratio") and len(sizes) < 3:
        out.append(f"type-scale ratio from {len(sizes)} sizes (needs 3 or more)")
    if t.get("body_px_nearest_16") and not sizes:
        out.append("body size given with no measured type sizes")
    if t.get("ui_family") and t["ui_family"] not in {f.get("primary") for f in t.get("families", [])}:
        out.append(f"interface family {t['ui_family']} is not among the measured families")
    for role, pair in (c.get("contrast") or {}).items():
        if not 1 <= pair.get("ratio", 0) <= 21:
            out.append(f"contrast {role} ratio {pair.get('ratio')} is outside 1 to 21")
    sp = m.get("spacing", {})
    if sp.get("base_px") and not sp.get("values_px"):
        out.append("spacing base given with no measured spacing values")
    return out


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower().replace("www.", ""))


def duplicates(sites: list[dict] | None = None) -> dict:
    sites = sites or load_sites()
    errors, warnings = [], []
    seen: dict[str, dict[str, str]] = {"id": {}, "url": {}, "domain": {}, "name": {}}
    for s in sites:
        keys = {"id": s["id"], "url": s["url"].rstrip("/").lower(), "domain": s["domain"], "name": _norm(s["name"])}
        for k, v in keys.items():
            if v in seen[k]:
                if k == "domain":
                    warnings.append(f"{s['id']} and {seen[k][v]} share the domain {v} (allowed for different language editions)")
                else:
                    errors.append(f"{s['id']} and {seen[k][v]} have the same {k}: {v}")
            seen[k][v] = s["id"]
    names = list(seen["name"].items())
    for i, (a, ida) in enumerate(names):
        for b, idb in names[i + 1:]:
            if difflib.SequenceMatcher(None, a, b).ratio() > 0.9:
                warnings.append(f"{ida} and {idb} have very similar names")
    return {"errors": errors, "warnings": warnings}


# ---------------------------------------------------------------------------------------------
# Describe
# ---------------------------------------------------------------------------------------------
def descriptors(m: dict | None) -> dict:
    """Plain style descriptors derived from measured values (rules in data/taxonomy.json)."""
    if not m:
        return {}
    radii = [r for r in m["radius"]["values_px"] if r > 0]
    med_r = statistics.median(radii) if radii else 0
    geometry = "sharp" if med_r <= 2 else "soft" if med_r <= 6 else "rounded" if med_r <= 16 else "very-rounded"
    body = m["typography"]["body_px_nearest_16"] or 16
    sp = m["spacing"]["values_px"]
    big = sum(1 for v in sp if v > 24) / len(sp) if sp else 0
    small = sum(1 for v in sp if v < 8) / len(sp) if sp else 0
    if m["spacing"]["base_px"] == 2 and small > 0.4 or body < 15:
        density = "compact"
    elif body >= 18 or big > 0.6:
        density = "airy"
    else:
        density = "regular"
    chroma = [p for p in m["color"]["palette"] if p["family"] != "neutral"]
    temps = [p["temperature"] for p in chroma for _ in range(min(p["uses"], 5))]
    temperature = max(sorted(set(temps)), key=temps.count) if temps else "neutral"
    bg = m["color"]["roles"].get("background")
    theme_default = None
    if bg:
        theme_default = "dark" if C.to_oklch(C.parse(bg["hex"])[0])[0] < 0.4 else "light"
    accent = m["color"]["roles"].get("accent")
    return {
        "geometry": geometry, "pill": m["radius"]["pill"], "median_radius_px": med_r,
        "density": density, "temperature": temperature,
        "default_theme": theme_default, "has_dark_theme": bool(m["color"]["dark_theme_tokens"]),
        "accent_hex": accent["hex"] if accent else None,
        "accent_family": C.hue_family(C.parse(accent["hex"])[0]) if accent else None,
        "ui_family": m["typography"].get("ui_family"), "arabic_family": m["typography"]["arabic_family"],
        "has_motion": bool(m["motion"]["durations_ms"] or m["motion"]["easings"]),
        "rtl_ready": bool(m["signals"].get("logical_properties") or m["signals"].get("rtl_selectors")),
    }


def full_records() -> list[dict]:
    out = []
    for s in load_sites():
        s.pop("_file", None)
        m = load_measurement(s["id"]) if s["analysis"]["depth"] == "measured" else None
        page = load_page(s["id"])
        score = rank.score_measurement(m, page) if m else rank.score_page(page)
        out.append({"site": s, "measurement": m, "page": page, "descriptors": descriptors(m), "score": score})
    return out


# ---------------------------------------------------------------------------------------------
# SQLite
# ---------------------------------------------------------------------------------------------
DDL = """
CREATE TABLE sites (id TEXT PRIMARY KEY, name TEXT, url TEXT, domain TEXT, sector TEXT, subsector TEXT, country TEXT,
  languages TEXT, platform TEXT, depth TEXT, analysed TEXT, design_system TEXT, ds_docs TEXT, ds_scope TEXT,
  rationale_en TEXT, rationale_ar TEXT, geometry TEXT, density TEXT, temperature TEXT, default_theme TEXT,
  has_dark INTEGER, has_motion INTEGER, rtl_ready INTEGER, rtl_language INTEGER, ui_family TEXT, arabic_family TEXT,
  accent_hex TEXT, accent_family TEXT, score_earned REAL, score_checked REAL, score_pct REAL, json TEXT);
CREATE TABLE patterns (site_id TEXT, pattern TEXT);
CREATE TABLE palette (site_id TEXT, hex TEXT, l REAL, c REAL, h REAL, family TEXT, temperature TEXT, uses INTEGER, themes TEXT);
CREATE TABLE roles (site_id TEXT, role TEXT, hex TEXT, token TEXT);
CREATE TABLE contrast (site_id TEXT, pair TEXT, ratio REAL, wcag TEXT);
CREATE TABLE fonts (site_id TEXT, family TEXT, stack TEXT, uses INTEGER, arabic INTEGER, mono INTEGER);
CREATE TABLE type_sizes (site_id TEXT, px REAL);
CREATE TABLE spacing (site_id TEXT, px REAL);
CREATE TABLE breakpoints (site_id TEXT, px REAL);
CREATE TABLE scores (site_id TEXT, criterion TEXT, weight REAL, score REAL, checked REAL, confidence TEXT, notes TEXT);
CREATE TABLE pages (site_id TEXT, status TEXT, retrieved_at TEXT, top_nav TEXT, sections TEXT, features TEXT, languages TEXT, note TEXT);
CREATE TABLE icons (name TEXT, category TEXT, domains TEXT, rtl TEXT, keywords_en TEXT, keywords_ar TEXT, file TEXT, license TEXT, source TEXT);
CREATE TABLE sector_rules (sector TEXT PRIMARY KEY, json TEXT);
"""
RTL_LANGS = {"ar", "he", "fa", "ur"}


def build(db_file: Path = DB_FILE) -> dict:
    db_file.parent.mkdir(parents=True, exist_ok=True)
    if db_file.exists():
        db_file.unlink()
    con = sqlite3.connect(db_file)
    con.executescript(DDL)
    recs = full_records()
    for r in recs:
        s, m, d, sc, page = r["site"], r["measurement"], r["descriptors"], r["score"], r["page"]
        ds = s["design_system"] or {}
        con.execute("INSERT INTO sites VALUES (" + ",".join("?" * 32) + ")", (
            s["id"], s["name"], s["url"], s["domain"], s["sector"], s["subsector"], s["country"], ",".join(s["languages"]),
            s["platform"], s["analysis"]["depth"], s["analysis"]["date"], ds.get("name"), ds.get("docs_url"), ds.get("scope"),
            s["selection"]["rationale_en"], s["selection"]["rationale_ar"], d.get("geometry"), d.get("density"),
            d.get("temperature"), d.get("default_theme"), int(bool(d.get("has_dark_theme"))), int(bool(d.get("has_motion"))),
            int(bool(d.get("rtl_ready"))), int(bool(RTL_LANGS & set(s["languages"]))), d.get("ui_family"), d.get("arabic_family"),
            d.get("accent_hex"), d.get("accent_family"), sc["earned"], sc["checked"], sc["percent_of_checked"],
            json.dumps(r, ensure_ascii=False)))
        con.executemany("INSERT INTO patterns VALUES (?,?)", [(s["id"], p) for p in s["patterns"]])
        for k, v in sc["criteria"].items():
            con.execute("INSERT INTO scores VALUES (?,?,?,?,?,?,?)", (s["id"], k, v["weight"], v["score"], v["checked"], v["confidence"], " | ".join(v["notes"])))
        if page:
            con.execute("INSERT INTO pages VALUES (?,?,?,?,?,?,?,?)", (s["id"], page["status"], page.get("retrieved_at"),
                        json.dumps(page["top_nav"], ensure_ascii=False), json.dumps(page["sections"], ensure_ascii=False),
                        json.dumps(page["features"], ensure_ascii=False), json.dumps(page["language_options"], ensure_ascii=False), page.get("note", "")))
        if not m:
            continue
        for p in m["color"]["palette"]:
            l, c, h = C.to_oklch(p["rgb"])
            con.execute("INSERT INTO palette VALUES (?,?,?,?,?,?,?,?,?)", (s["id"], p["hex"], l, c, h, p["family"], p["temperature"], p["uses"], ",".join(p["themes"])))
        con.executemany("INSERT INTO roles VALUES (?,?,?,?)", [(s["id"], k, v["hex"], v["token"]) for k, v in m["color"]["roles"].items()])
        con.executemany("INSERT INTO contrast VALUES (?,?,?,?)", [(s["id"], k, v["ratio"], v["wcag"]) for k, v in m["color"]["contrast"].items()])
        con.executemany("INSERT INTO fonts VALUES (?,?,?,?,?,?)", [(s["id"], f["primary"], f["stack"], f["uses"], int(f["arabic"]), int(f["mono"])) for f in m["typography"]["families"]])
        con.executemany("INSERT INTO type_sizes VALUES (?,?)", [(s["id"], v) for v in m["typography"]["sizes_px"]])
        con.executemany("INSERT INTO spacing VALUES (?,?)", [(s["id"], v) for v in m["spacing"]["values_px"]])
        con.executemany("INSERT INTO breakpoints VALUES (?,?)", [(s["id"], v) for v in (m["breakpoints_px"] or m.get("media_query_widths_px", []))])
    manifest = _read(ROOT / "icons" / "manifest.json")
    for i in manifest["icons"]:
        con.execute("INSERT INTO icons VALUES (?,?,?,?,?,?,?,?,?)", (i["name"], i["category"], ",".join(i.get("domains", [])), i["rtl"],
                    " ".join(i["keywords_en"]), " ".join(i["keywords_ar"]), i["file"], "ISC", "Lucide " + manifest["version"]))
    for k, v in sector_rules().items():
        con.execute("INSERT INTO sector_rules VALUES (?,?)", (k, json.dumps(v, ensure_ascii=False)))
    con.commit()
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("sites", "palette", "fonts", "scores", "pages", "icons")}
    con.close()
    return counts


def connect(db_file: Path = DB_FILE) -> sqlite3.Connection:
    if not db_file.exists():
        build(db_file)
    con = sqlite3.connect(db_file)
    con.row_factory = sqlite3.Row
    return con
