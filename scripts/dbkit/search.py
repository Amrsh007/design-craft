"""Search the site database. Every answer comes from the SQLite index built from the JSON shards."""

from __future__ import annotations

import json
import math
import sqlite3

from . import colors as C

SECTOR_WORDS = {
    # English and Arabic words that point at a sector, for free-text briefs
    "health": ["health", "hospital", "clinic", "medical", "doctor", "patient", "pharma", "صحة", "مستشفى", "عيادة", "طبي", "طبيب", "مريض", "دواء"],
    "engineering": ["engineering", "architecture", "construction", "bim", "cad", "infrastructure", "هندسة", "عمارة", "بناء", "إنشاءات", "مهندس"],
    "sports": ["sport", "football", "soccer", "basketball", "league", "match", "club", "fitness", "esports", "رياضة", "كرة", "دوري", "مباراة", "نادي", "لياقة"],
    "science": ["science", "physics", "research", "lab", "laboratory", "journal", "particle", "علوم", "فيزياء", "بحث", "مختبر", "مجلة علمية"],
    "space": ["space", "astronomy", "telescope", "satellite", "mission", "rocket", "observatory", "planet", "فضاء", "فلك", "تلسكوب", "قمر صناعي", "صاروخ", "مرصد", "كوكب"],
    "earth-science": ["geology", "earth", "weather", "climate", "earthquake", "map", "gis", "forecast", "جيولوجيا", "أرض", "طقس", "مناخ", "زلزال", "خريطة", "خرائط"],
    "media": ["news", "media", "magazine", "newspaper", "broadcast", "podcast", "journalism", "أخبار", "إعلام", "مجلة", "صحيفة", "بث", "بودكاست"],
    "finance": ["finance", "bank", "banking", "payment", "fintech", "invest", "stock", "trading", "مال", "بنك", "مصرف", "دفع", "استثمار", "أسهم", "تداول"],
    "industry": ["industry", "industrial", "manufacturing", "factory", "automotive", "car", "energy", "logistics", "rail", "صناعة", "صناعي", "مصنع", "سيارات", "طاقة", "شحن", "قطار"],
    "technology": ["software", "saas", "developer", "cloud", "tech", "app", "platform", "api", "برمجيات", "تقنية", "مطور", "سحابة", "تطبيق", "منصة"],
    "education": ["education", "course", "school", "university", "learning", "student", "تعليم", "دورة", "مدرسة", "جامعة", "تعلم", "طالب"],
    "government": ["government", "public service", "ministry", "municipality", "citizen", "حكومة", "خدمة عامة", "وزارة", "بلدية", "مواطن"],
    "commerce": ["shop", "store", "ecommerce", "e-commerce", "marketplace", "booking", "travel", "telecom", "متجر", "تسوق", "سوق", "حجز", "سفر", "اتصالات"],
    "culture": ["museum", "gallery", "heritage", "art", "culture", "متحف", "معرض", "تراث", "فن", "ثقافة"],
}


def detect_sector(text: str) -> list[tuple[str, int]]:
    t = text.lower()
    hits = {s: sum(1 for w in words if w in t) for s, words in SECTOR_WORDS.items()}
    return sorted(((s, n) for s, n in hits.items() if n), key=lambda kv: -kv[1])


def _oklab(hex_value: str) -> tuple[float, float, float]:
    l, c, h = C.to_oklch(C.parse(hex_value)[0])
    return l, c * math.cos(math.radians(h)), c * math.sin(math.radians(h))


def color_distance(a: str, b: str) -> float:
    return math.dist(_oklab(a), _oklab(b))


def search(con: sqlite3.Connection, *, text: str = "", sector: str = "", subsector: str = "", pattern: str = "",
           depth: str = "", color: str = "", font: str = "", geometry: str = "", density: str = "",
           theme: str = "", rtl: bool = False, motion: bool = False, temperature: str = "", country: str = "",
           language: str = "", limit: int = 20) -> list[dict]:
    where, args = [], []
    if sector:
        where.append("s.sector = ?"); args.append(sector)
    if subsector:
        where.append("s.subsector LIKE ?"); args.append(f"%{subsector}%")
    if depth:
        where.append("s.depth = ?"); args.append(depth)
    if geometry:
        where.append("s.geometry = ?"); args.append(geometry)
    if density:
        where.append("s.density = ?"); args.append(density)
    if temperature:
        where.append("s.temperature = ?"); args.append(temperature)
    if country:
        where.append("s.country = ?"); args.append(country.upper())
    if language:
        where.append("(',' || s.languages || ',') LIKE ?"); args.append(f"%,{language},%")
    if theme == "dark":
        where.append("(s.has_dark = 1 OR s.default_theme = 'dark')")
    elif theme == "light":
        where.append("s.default_theme = 'light'")
    if rtl:
        where.append("(s.rtl_ready = 1 OR s.rtl_language = 1 OR s.arabic_family IS NOT NULL)")
    if motion:
        where.append("s.has_motion = 1")
    if pattern:
        where.append("s.id IN (SELECT site_id FROM patterns WHERE pattern LIKE ?)"); args.append(f"%{pattern}%")
    if font:
        where.append("s.id IN (SELECT site_id FROM fonts WHERE family LIKE ? OR stack LIKE ?)"); args += [f"%{font}%"] * 2
    if text:
        like = f"%{text}%"
        where.append("(s.name LIKE ? OR s.rationale_en LIKE ? OR s.rationale_ar LIKE ? OR s.subsector LIKE ? OR s.design_system LIKE ? "
                     "OR s.id IN (SELECT site_id FROM patterns WHERE pattern LIKE ?) "
                     "OR s.id IN (SELECT site_id FROM pages WHERE top_nav LIKE ? OR sections LIKE ? OR features LIKE ?))")
        args += [like] * 9
    sql = "SELECT s.* FROM sites s" + (" WHERE " + " AND ".join(where) if where else "")
    rows = [dict(r) for r in con.execute(sql, args)]
    if color:
        target = C.to_hex(C.parse(color)[0]) if C.parse(color) else None
        if target:
            for r in rows:
                pal = [p[0] for p in con.execute("SELECT hex FROM palette WHERE site_id = ? AND c >= 0.03", (r["id"],))]
                r["color_match"] = min(((round(color_distance(target, h), 4), h) for h in pal), default=(None, None))
            rows = [r for r in rows if r["color_match"][0] is not None]
            rows.sort(key=lambda r: r["color_match"][0])
        else:  # a hue family name such as "teal"
            rows = [r for r in rows if con.execute("SELECT 1 FROM palette WHERE site_id = ? AND family = ? AND uses >= 1", (r["id"], color.lower())).fetchone()]
    else:
        rows.sort(key=lambda r: (r["depth"] != "measured", (r["score_checked"] or 0) < 30, -(r["score_pct"] or 0), r["id"]))
    out = []
    for r in rows[:limit]:
        r.pop("json", None)
        out.append(r)
    return out


def search_icons(con: sqlite3.Connection, query: str = "", domain: str = "", category: str = "", limit: int = 30) -> list[dict]:
    where, args = [], []
    if query:
        like = f"%{query.lower()}%"
        where.append("(name LIKE ? OR keywords_en LIKE ? OR keywords_ar LIKE ? OR category LIKE ? OR domains LIKE ?)")
        args += [like, like, f"%{query}%", like, like]
    if domain:
        where.append("(',' || domains || ',') LIKE ?"); args.append(f"%,{domain},%")
    if category:
        where.append("category = ?"); args.append(category)
    sql = "SELECT * FROM icons" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY name LIMIT ?"
    return [dict(r) for r in con.execute(sql, args + [limit])]


def record(con: sqlite3.Connection, site_id: str) -> dict | None:
    row = con.execute("SELECT json FROM sites WHERE id = ?", (site_id,)).fetchone()
    return json.loads(row[0]) if row else None
