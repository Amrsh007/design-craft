#!/usr/bin/env python3
"""
Search the 35 style systems by meaning words in Arabic or English, or draw directions at random.

Usage:
  python3 query_styles.py fintech calm             # ranked matches, any word may match
  python3 query_styles.py داكن متجر                  # Arabic works the same way
  python3 query_styles.py --category dashboards --mode dark
  python3 query_styles.py --random 4 --seed 7      # four different directions for a board
  python3 query_styles.py fintech --json           # machine-readable

Pass the ids to `generate_design_board.py --styles a,b,c` or `export_tokens.py --style a`.
Matching is plain word overlap over names, summaries, tags and categories (both languages);
nothing is guessed beyond what references/catalog-data.json says.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

CATALOG = Path(__file__).resolve().parent.parent / "references" / "catalog-data.json"

# A few bridges between everyday words and the catalog's vocabulary, in both languages.
SYNONYMS = {
    "dark": ["night", "noir", "obsidian", "ink", "داكن", "ليلي"],
    "داكن": ["dark"], "ليلي": ["dark"],
    "light": ["paper", "airy", "فاتح"], "فاتح": ["light"],
    "shop": ["store", "commerce", "cart", "checkout", "متجر"], "متجر": ["store", "commerce", "cart"],
    "store": ["commerce", "cart", "checkout"],
    "bank": ["fintech", "finance", "wallet", "بنك"], "بنك": ["fintech", "finance"],
    "fintech": ["finance", "wallet", "ledger"], "مالي": ["fintech", "finance"],
    "health": ["wellness", "fitness", "صحة"], "صحة": ["health", "wellness"],
    "dashboard": ["dashboards", "saas", "analytics", "لوحة"], "لوحة": ["dashboard", "dashboards"],
    "arabic": ["rtl", "عربي"], "عربي": ["arabic", "rtl"],
    "calm": ["quiet", "soft", "هادئ"], "هادئ": ["calm", "quiet", "soft"],
    "bold": ["vivid", "loud", "brutal", "جريء"], "جريء": ["bold", "vivid"],
    "luxury": ["premium", "editorial", "فاخر"], "فاخر": ["luxury", "premium"],
    "app": ["apps", "mobile", "تطبيق"], "تطبيق": ["app", "apps", "mobile"],
    "website": ["websites", "landing", "موقع"], "موقع": ["website", "websites", "landing"],
    "desktop": ["windows", "macos", "مكتبي"], "مكتبي": ["desktop"],
}
WORD_RE = re.compile(r"[\w؀-ۿ]+", re.UNICODE)


def words(text: str) -> set[str]:
    return {w.lower() for w in WORD_RE.findall(text)}


def haystack(s: dict) -> set[str]:
    parts = [s["id"].replace("-", " "), s["name_en"], s["name_ar"], s["summary_en"], s["summary_ar"], s["mode"],
             s.get("preview_type", ""), " ".join(s.get("tags", [])), " ".join(s.get("categories", []))]
    return words(" ".join(parts))


def expand(query: list[str]) -> list[set[str]]:
    groups = []
    for q in query:
        for w in words(q):
            groups.append({w, *[x.lower() for x in SYNONYMS.get(w, [])]})
    return groups


def score(s: dict, groups: list[set[str]]) -> int:
    hay = haystack(s)
    total = 0
    for g in groups:
        if g & hay:
            total += 2
        elif any(h.startswith(w) or w.startswith(h) for w in g for h in hay if len(w) > 3 and len(h) > 3):
            total += 1
    return total


def main() -> int:
    ap = argparse.ArgumentParser(description="Search or draw design-craft style systems")
    ap.add_argument("query", nargs="*", help="Words in Arabic or English")
    ap.add_argument("--category", help="apps, websites, dashboards, desktop, components, branding-icons, motion-shaders")
    ap.add_argument("--mode", choices=["light", "dark"])
    ap.add_argument("--random", type=int, default=0, help="Draw N different systems at random")
    ap.add_argument("--seed", type=int, help="Seed for a repeatable draw")
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    systems = json.loads(CATALOG.read_text(encoding="utf-8"))
    pool = [s for s in systems
            if (not args.category or args.category in s.get("categories", []))
            and (not args.mode or s["mode"] == args.mode)]

    if args.random:
        rng = random.Random(args.seed)
        # Spread the draw: no two picks share their first tag when the pool allows it.
        rng.shuffle(pool)
        picked, seen = [], set()
        for s in pool:
            key = (s.get("tags") or [""])[0]
            if key not in seen:
                picked.append(s)
                seen.add(key)
            if len(picked) == args.random:
                break
        for s in pool:
            if len(picked) == args.random:
                break
            if s not in picked:
                picked.append(s)
        ranked = [(0, s) for s in picked]
    elif args.query:
        groups = expand(args.query)
        ranked = sorted(((score(s, groups), s) for s in pool), key=lambda x: (-x[0], x[1]["id"]))
        ranked = [r for r in ranked if r[0] > 0][: args.limit]
    else:
        ranked = [(0, s) for s in pool][: args.limit]

    if args.json:
        print(json.dumps([{"id": s["id"], "name_en": s["name_en"], "name_ar": s["name_ar"], "mode": s["mode"],
                           "score": sc, "summary_en": s["summary_en"]} for sc, s in ranked], ensure_ascii=False, indent=2))
        return 0
    if not ranked:
        print("No match. Try fewer or broader words, or --random 4.")
        return 1
    for sc, s in ranked:
        print(f"{s['id']:24s} {s['mode']:5s} {s['name_en']} / {s['name_ar']}")
        print(f"{'':24s} {s['summary_en']}")
    print("\nBoard: python3 scripts/generate_design_board.py --title \"…\" --styles " + ",".join(s["id"] for _, s in ranked[:4]) + " --out board.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
