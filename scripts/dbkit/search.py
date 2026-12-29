"""Search the site database. Every answer comes from the SQLite index built from the JSON shards."""

from __future__ import annotations

import json
import math
import re
import sqlite3

from . import colors as C

SECTOR_WORDS = {
    # English and Arabic words that point at a sector, for free-text briefs. Words are matched whole
    # (see words_in), so "art" never matches inside "chart" and "طبي" never inside "تطبيق".
    "health": ["health", "hospital", "clinic", "medical", "doctor", "patient", "pharma", "pharmacy", "dental",
               "dentist", "nurse", "صحة", "مستشفى", "عيادة", "طبي", "طبيب", "مريض", "دواء", "صيدلية", "أسنان",
               "ممرض"],
    "engineering": ["engineering", "architecture", "construction", "bim", "cad", "infrastructure", "هندسة", "عمارة",
                    "بناء", "إنشاءات", "مهندس"],
    "sports": ["sport", "football", "soccer", "basketball", "league", "match", "club", "fitness", "esports", "workout",
               "gym", "رياضة", "كرة", "دوري", "مباراة", "مباريات", "نادي", "لياقة", "تمارين"],
    "science": ["science", "physics", "research", "lab", "laboratory", "journal", "particle", "علوم", "فيزياء", "بحث",
                "مختبر", "مجلة علمية"],
    "space": ["space", "astronomy", "telescope", "satellite", "mission", "rocket", "observatory", "planet", "فضاء",
              "فلك", "تلسكوب", "قمر صناعي", "صاروخ", "مرصد", "كوكب"],
    "earth-science": ["geology", "earth", "weather", "climate", "earthquake", "map", "gis", "forecast", "جيولوجيا",
                      "أرض", "طقس", "مناخ", "زلزال", "خريطة", "خرائط"],
    "media": ["news", "media", "magazine", "newspaper", "broadcast", "podcast", "journalism", "article", "editorial",
              "blog", "أخبار", "خبر", "إعلام", "مجلة", "صحيفة", "بث", "بودكاست", "مقال"],
    "finance": ["finance", "bank", "banking", "payment", "fintech", "invest", "stock", "trading", "invoice", "billing",
                "freelance", "accounting", "bookkeeping", "expense", "payroll", "wallet",
                "مال", "بنك", "مصرف", "دفع", "استثمار", "أسهم", "تداول", "فاتورة", "فواتير", "محاسبة",
                "محفظة", "عمل حر"],
    "logistics": ["logistics", "delivery", "deliver", "shipping", "shipment", "courier", "fleet", "driver", "dispatch",
                  "freight", "parcel", "warehouse", "tracking", "توصيل", "شحن", "سائق", "مندوب",
                  "طرد", "طرود", "أسطول", "مستودع"],
    "industry": ["industry", "industrial", "manufacturing", "factory", "automotive", "car", "energy", "rail",
                 "صناعة", "صناعي", "مصنع", "سيارات", "طاقة", "قطار"],
    "technology": ["software", "saas", "developer", "cloud", "tech", "app", "platform", "api", "desktop", "برمجيات",
                   "تقنية", "مطور", "سحابة", "تطبيق", "منصة"],
    "education": ["education", "course", "school", "university", "learning", "student", "تعليم", "دورة", "مدرسة",
                  "جامعة", "تعلم", "طالب"],
    "government": ["government", "public service", "ministry", "municipality", "citizen", "حكومة", "خدمة عامة",
                   "وزارة", "بلدية", "مواطن"],
    "commerce": ["shop", "store", "ecommerce", "e-commerce", "marketplace", "booking", "travel", "telecom", "grocery",
                 "checkout", "cart", "متجر", "تسوق", "سوق", "حجز", "سفر", "اتصالات", "بقالة", "سلة"],
    "culture": ["museum", "gallery", "heritage", "art", "culture", "متحف", "معرض", "تراث", "فن", "ثقافة"],
}

# Ties on the number of matched words go to the sector listed first here: specific fields before the
# generic ones ("app", "platform", "booking" and "تطبيق" say little about the field on their own).
SECTOR_PRIORITY = ["health", "finance", "logistics", "media", "sports", "education", "government", "space",
                   "science", "earth-science", "engineering", "industry", "culture", "commerce", "technology"]

_AR_MARKS = re.compile("[\u064B-\u0652\u0670\u0640]")  # harakat, dagger alef, tatweel
_AR_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})
_TOKEN = re.compile(r"\w+(?:-\w+)*")
_AR = re.compile("[\u0600-\u06FF]")
# Arabic clitics written on the front of a word: the conjunctions و ف, then the prepositions ب ل ك with
# the article (بال لل كال), the article ال, or ب ل alone. A bare ك is left alone: it eats real letters (كمال).
_AR_FRONT = ("بال", "كال", "لل", "ال", "ب", "ل")
_AR_BACK = ("ات", "ون", "ين", "يه", "ان", "ه", "ي")  # plurals, nisba and taa marbuta (written ه after normalising)
_EN_BACK = (("ies", "y"), ("ments", ""), ("ment", ""), ("ers", ""), ("ers", "e"), ("ing", ""), ("ing", "e"),
            ("ed", ""), ("ed", "e"), ("er", ""), ("er", "e"), ("es", ""), ("s", ""))


def normalize(text: str) -> str:
    """Lower case; Arabic without marks, with one alef, ya and ha (taa marbuta) form."""
    return _AR_MARKS.sub("", text.lower()).translate(_AR_LETTERS)


def _ar_bare(word: str) -> set[str]:
    out = {word}
    for suffix in _AR_BACK:
        if word.endswith(suffix) and len(word) - len(suffix) >= 2:
            out.add(word[:-len(suffix)])
            if suffix == "ات":  # feminine plural: عيادات -> عيادة
                out.add(word[:-2] + "ه")
    return out


def word_forms(token: str) -> set[str]:
    """The forms a token of the request may stand for: itself, without clitics, without an ending.
    Only the request is cut this way; the listed words are compared whole, so "الرياض" (a city) never
    meets "رياضة" (sport) through a shared root."""
    if _AR.search(token):
        stems = [token]
        if token[0] in "وف" and len(token) > 3:
            stems.append(token[1:])
        for s in list(stems):
            for front in _AR_FRONT:
                if s.startswith(front) and len(s) - len(front) >= 2:
                    stems.append(s[len(front):])
        return {f for s in stems for f in _ar_bare(s)}
    out = {token}
    for suffix, add in _EN_BACK:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            out.add(token[:-len(suffix)] + add)
    return out


def _tokens(text: str) -> list[set[str]]:
    out = []
    for tok in _TOKEN.findall(normalize(text)):
        parts = [tok] + (tok.split("-") if "-" in tok else [])
        out.append(set().union(*(word_forms(p) for p in parts)))
    return out


def _positions(toks: list[set[str]], word: str) -> set[int]:
    parts = [normalize(p) for p in word.split()]
    n = len(parts)
    return {i + j for i in range(len(toks) - n + 1) if all(parts[j] in toks[i + j] for j in range(n)) for j in range(n)}


def words_in(text: str, words: list[str]) -> list[str]:
    """The listed words that occur in the text as whole words or phrases, in list order. A word of the
    text counts once: "invoices" and "invoice" are one match, not two."""
    toks, used, found = _tokens(text), set(), []
    for w in words:
        pos = _positions(toks, w) - used
        if pos:
            found.append(w)
            used |= pos
    return found


def match_sectors(text: str) -> list[tuple[str, list[str]]]:
    """Sectors whose words occur in the text, best first: most distinct words, then SECTOR_PRIORITY."""
    hits = {s: words_in(text, words) for s, words in SECTOR_WORDS.items()}
    order = {s: i for i, s in enumerate(SECTOR_PRIORITY)}
    return sorted(((s, w) for s, w in hits.items() if w), key=lambda kv: (-len(kv[1]), order.get(kv[0], 99)))


def detect_sector(text: str) -> list[tuple[str, int]]:
    return [(s, len(w)) for s, w in match_sectors(text)]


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
