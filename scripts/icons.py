#!/usr/bin/env python3
"""
Find and inline icons from the bundled Lucide subset (`icons/`, ISC licence).

Usage:
  python3 icons.py search cart            # English or Arabic keywords: python3 icons.py search سلة
  python3 icons.py list --category finance
  python3 icons.py list --domain medical   # subject areas: medical, astronomy, geology, sports ...
  python3 icons.py domains                 # list the 18 subject areas with Arabic names
  python3 icons.py svg shopping-cart --size 20 --label "السلة"

`svg` prints inline markup ready to paste. It uses `currentColor`, so the icon takes the text colour,
and adds the class `icon--mirror` to icons that point along the reading direction; flip those in RTL
with `[dir="rtl"] .icon--mirror { transform: scaleX(-1); }`. Without --label the icon is decorative
(`aria-hidden="true"`); give a label only when the icon is the button's only content.
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path

ICON_ROOT = Path(__file__).resolve().parent.parent / "icons"


def load_manifest() -> dict:
    return json.loads((ICON_ROOT / "manifest.json").read_text(encoding="utf-8"))


def find(name: str) -> dict:
    for entry in load_manifest()["icons"]:
        if entry["name"] == name:
            return entry
    raise KeyError(f"No icon named '{name}'. Try: python3 icons.py search <word>")


def inline_svg(name: str, size: int = 20, label: str = "", cls: str = "icon") -> str:
    """Return one-line inline SVG markup for a bundled icon."""
    entry = find(name)
    svg = (ICON_ROOT / entry["file"]).read_text(encoding="utf-8").strip()
    classes = cls + (" icon--mirror" if entry["rtl"] == "mirror" else "")
    a11y = f'role="img" aria-label="{html.escape(label)}"' if label else 'aria-hidden="true" focusable="false"'
    svg = re.sub(r'\swidth="\d+"', f' width="{size}"', svg, count=1)
    svg = re.sub(r'\sheight="\d+"', f' height="{size}"', svg, count=1)
    svg = svg.replace(' xmlns="http://www.w3.org/2000/svg"', "", 1)
    return svg.replace("<svg", f'<svg class="{classes}" {a11y}', 1).replace(" />", "/>")


def load_domains() -> dict:
    """Subject areas from data/taxonomy.json (id -> {en, ar}); empty if the file is missing."""
    path = ICON_ROOT.parent / "data" / "taxonomy.json"
    if not path.exists():
        return {}
    return {d["id"]: d for d in json.loads(path.read_text(encoding="utf-8")).get("icon_domains", [])}


def search(query: str, domain: str = "") -> list[dict]:
    q = query.strip().lower()
    domains = load_domains()
    hits = []
    for entry in load_manifest()["icons"]:
        doms = entry.get("domains", [])
        if domain and domain not in doms:
            continue
        words = [entry["name"], entry["category"], *entry["keywords_en"], *entry["keywords_ar"], *doms,
                 *(domains[d][k] for d in doms if d in domains for k in ("en", "ar"))]
        if any(q in w.lower() for w in words):
            hits.append(entry)
    return hits


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description="Search and inline the bundled Lucide icons")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_search = sub.add_parser("search", help="Find icons by English or Arabic keyword")
    p_search.add_argument("query")
    p_search.add_argument("--domain", default="", help="Only icons in this subject area")
    p_list = sub.add_parser("list", help="List icons, optionally by category or subject area")
    p_list.add_argument("--category")
    p_list.add_argument("--domain")
    sub.add_parser("domains", help="List the subject areas and how many icons each has")
    p_svg = sub.add_parser("svg", help="Print inline SVG for one icon")
    p_svg.add_argument("name")
    p_svg.add_argument("--size", type=int, default=20)
    p_svg.add_argument("--label", default="")
    args = parser.parse_args()

    if args.cmd == "svg":
        try:
            print(inline_svg(args.name, args.size, args.label))
        except KeyError as err:
            print(err.args[0], file=sys.stderr)
            return 1
        return 0

    if args.cmd == "domains":
        icons = load_manifest()["icons"]
        for d in load_domains().values():
            n = sum(1 for e in icons if d["id"] in e.get("domains", []))
            print(f"{d['id']:<20} {n:>3}  {d['en']} / {d['ar']}")
        return 0

    entries = search(args.query, args.domain) if args.cmd == "search" else [
        e for e in load_manifest()["icons"]
        if (not args.category or e["category"] == args.category)
        and (not args.domain or args.domain in e.get("domains", []))
    ]
    for e in entries:
        flag = "  (mirror in RTL)" if e["rtl"] == "mirror" else ""
        print(f"{e['name']:<28} {e['category']:<14} {' '.join(e['keywords_ar'])}{flag}")
    if not entries:
        print("No match.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
