#!/usr/bin/env python3
"""
Signature check: does a page have its own character, or is it a generic template in new colours?

  python3 scripts/signature_check.py page.html                 # one page: generic score + signature evidence
  python3 scripts/signature_check.py page.html --swap other.html   # swap test: same page built from another palette source

One page: the page's sections are reduced to shapes (hero, stat strip, run of three cards, pricing tiers,
quotes, FAQ, table, chart, prose) and compared with a few generic templates (SaaS landing, admin
dashboard, portfolio, docs). The page is also searched for the signature decisions of
references/19-signature.md: a proportion visible in the CSS, a heritage layout pattern, a geometric motif,
more than one radius step and a typeface that is not a default.

Swap test: two builds of the same design from two palette sources. If everything except the colours is
the same (structure, fonts, radii, ratios, motif), the design has no signature yet.

Exit code 1 when the page looks generic or the swap test finds only colour changes.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_ui as vu  # noqa: E402

GENERIC_TEMPLATES = {
    "SaaS landing": ["hero", "stats", "cards", "cards", "tiers", "quotes", "faq", "cta"],
    "Admin dashboard": ["nav", "stats", "chart", "table", "cards"],
    "Portfolio grid": ["hero", "cards", "cards", "cta"],
    "Docs home": ["hero", "cards", "prose", "cards"],
}
# Class names that name a heritage layout (references/18 §2); generic words such as "field" or "strip" alone do not count.
LAYOUT_PATTERN_RE = re.compile(r"^(?:bands?|registers?|field-border|field-and-border|quadrants?|chahar-bagh|medallion|"
                               r"ablaq|ma-space|tatami(?:-[\w]+)?|kente-strips?|weave-strips?)(?:$|[-_])", re.I)
# A constructed geometric motif: geometry_svg.py output (pattern-N-lattice class), or a named motif hook.
MOTIF_RE = re.compile(r"\bpattern-(?:6|8|10|12)-(?:hex|square)\b|data-motif=|\b(?:girih|zellige|geometry-(?:star|tile))\b", re.I)
# Ratios from references/18 §1: 2:3, 3:4, 1:2, 1:√2, golden. Screen defaults (16:9, 16:10, 4:3, 1:1) do not count.
HERITAGE_RATIOS = (2 / 3, 3 / 4, 1 / 2, 1 / 2 ** 0.5, 1 / 1.618)
ASPECT_RE = re.compile(r"aspect-ratio\s*:\s*([\d.]+\s*/\s*[\d.]+|[\d.]+)", re.I)
GRID_FR_RE = re.compile(r"grid-template-columns\s*:\s*([^;}{]*\d+(?:\.\d+)?fr[^;}{]*)", re.I)


def _read(path: Path) -> tuple[str, str, str]:
    content = path.read_text(encoding="utf-8", errors="ignore")
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", content, re.S | re.I))
    markup = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", content, flags=re.S | re.I)
    return content, css, markup


def _shape(node) -> str | None:
    tags = Counter(n.tag for n in node.walk())
    text = node.all_text()
    if node.tag == "nav" or (node.tag in ("aside", "header") and tags["a"] >= 4 and not tags["h1"]):
        return "nav"
    for inner in node.walk():
        kids = inner.children
        if len(kids) >= 3:
            shapes = [vu._card_shape(k) for k in kids]
            if sum(1 for sh in shapes if sh) >= 3:
                return "cards"
            stats = [k for k in kids if k.all_text() and len(k.all_text().split()) <= 6
                     and any(vu.STAT_TEXT_RE.match(t) for t in k.all_text().split())]
            if len(stats) >= 3:
                return "stats"
            if sum(1 for k in kids if re.search(r"[$€£]\s?\d|/\s?(?:mo|month|yr)", k.all_text())) >= 3:
                return "tiers"
    if tags["h1"] and (tags["a"] or tags["button"]):
        return "hero"
    if tags["blockquote"] >= 2 or tags["figure"] >= 2 and tags["figcaption"] >= 2:
        return "quotes"
    if tags["details"] >= 3:
        return "faq"
    if tags["table"]:
        return "table"
    if tags["canvas"] or (tags["svg"] and re.search(r"chart|graph|spark", " ".join(n.cls for n in node.walk()), re.I)):
        return "chart"
    if tags["h2"] and (tags["a"] or tags["button"]) and len(text.split()) < 40:
        return "cta"
    if len(text.split()) >= 40:
        return "prose"
    return None


def structure(markup: str) -> list[str]:
    root = vu._tree(markup)
    body = next((n for n in root.walk() if n.tag == "body"), root)
    blocks = []
    for node in body.walk():
        if node.tag in ("section", "header", "nav", "aside", "footer", "article") and node is not body:
            blocks.append(node)
    # keep outermost blocks only
    outer = [b for b in blocks if not any(b is not o and any(b is d for d in o.walk()) for o in blocks)]
    return [sh for sh in (_shape(b) for b in outer) if sh]


def similarity(a: list[str], b: list[str]) -> float:
    ca, cb = Counter(a), Counter(b)
    union = sum((ca | cb).values())
    return sum((ca & cb).values()) / union if union else 0.0


def evidence(css: str, markup: str) -> dict:
    content = css + markup
    radii = {re.sub(r"\s+", " ", v.strip().lower())
             for v in re.findall(r"(?<![\w-])border-radius\s*:\s*([^;}{]+)", css, re.I)}
    radii -= {"0", "0px", "50%", "inherit"}
    # The page's own kind: system faces alone are a fair choice on a product screen (DC-034), not on a landing page.
    faces = vu.check_default_typeface(css, vu._page_kind(content))[0]
    classes = {c for group in re.findall(r"class\s*=\s*[\"']([^\"']+)", markup) for c in group.split()}
    return {
        "proportion": sorted({r for r in (re.sub(r"\s", "", x) for x in ASPECT_RE.findall(css)) if _heritage_ratio(r)}
                             | {re.sub(r"\s+", " ", g.strip()) for g in GRID_FR_RE.findall(css) if _heritage_ratio(g)}),
        "layout_pattern": sorted({c.lower() for c in classes if LAYOUT_PATTERN_RE.match(c)}),
        "motif": bool(MOTIF_RE.search(content)),
        "radius_steps": len(radii),
        "typeface": faces["level"] == "PASS",
    }


def _heritage_ratio(value: str) -> bool:
    """True when an aspect-ratio or a two-track fr grid uses one of the heritage ratios (within 3%)."""
    nums = [float(n) for n in re.findall(r"(\d+(?:\.\d+)?)\s*(?:fr|$|/)", value + " ")] if "fr" in value \
        else [float(n) for n in re.findall(r"\d+(?:\.\d+)?", value)]
    if "fr" in value:
        nums = [float(n) for n in re.findall(r"(\d+(?:\.\d+)?)fr", value)]
        if len(nums) != 2:
            return False
    elif len(nums) == 1:
        nums = [nums[0], 1.0]
    if len(nums) != 2 or not all(nums):
        return False
    if sorted(nums) in ([9.0, 16.0], [10.0, 16.0]):
        return False  # screen formats, not a chosen proportion
    r = min(nums) / max(nums)
    return any(abs(r - h) / h < 0.03 for h in HERITAGE_RATIOS)


def fingerprint(path: Path) -> dict:
    _, css, markup = _read(path)
    ev = evidence(css, markup)
    shapes = structure(markup)
    best = max(((name, similarity(shapes, tpl)) for name, tpl in GENERIC_TEMPLATES.items()), key=lambda kv: kv[1])
    fonts = sorted({f.strip().strip("\"'").lower() for v in re.findall(r"font-family\s*:\s*([^;}{]+)", css, re.I)
                    for f in v.split(",")})
    return {"file": str(path), "shapes": shapes, "closest_template": best[0], "generic_similarity": round(best[1], 2),
            "evidence": ev, "fonts": fonts,
            "signature_score": sum([bool(ev["proportion"]), bool(ev["layout_pattern"]), ev["motif"],
                                    ev["radius_steps"] >= 2, ev["typeface"]])}


def verdict(fp: dict) -> tuple[bool, str]:
    generic = fp["generic_similarity"] >= 0.6 and fp["signature_score"] < 3
    if generic:
        return False, (f"Generic: {int(fp['generic_similarity'] * 100)}% like a {fp['closest_template']} template and "
                       f"{fp['signature_score']}/5 signature decisions visible. Declare and show the signature (references/19).")
    visible = bool(fp["evidence"]["layout_pattern"]) or fp["evidence"]["motif"]
    if fp["signature_score"] < 3 or not visible:
        return False, (f"Weak signature: {fp['signature_score']}/5 decisions visible in the page; need 3, and at least one "
                       "of them a heritage layout or a geometric motif someone can see.")
    return True, f"Signature visible: {fp['signature_score']}/5 decisions; {int(fp['generic_similarity'] * 100)}% like the closest generic template."


def swap(a: dict, b: dict) -> tuple[bool, str]:
    keys = ("shapes", "fonts")
    same = all(a[k] == b[k] for k in keys) and a["evidence"] == b["evidence"]
    if same:
        return False, "Swap test: only the colours changed between the two sources. The design has no signature yet."
    changed = [k for k in keys if a[k] != b[k]] + [k for k in a["evidence"] if a["evidence"][k] != b["evidence"][k]]
    return True, f"Swap test: more than colour changed ({', '.join(changed)})."


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generic-template score, signature evidence and the swap test")
    parser.add_argument("page", type=Path)
    parser.add_argument("--swap", type=Path, help="The same design built from another palette source")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    for p in (args.page, args.swap):
        if p is not None and not p.exists():
            print(f"No such file: {p}", file=sys.stderr)
            return 2
    fp = fingerprint(args.page)
    ok, message = verdict(fp)
    result = {**fp, "ok": ok, "message": message}
    if args.swap:
        other = fingerprint(args.swap)
        swap_ok, swap_msg = swap(fp, other)
        result.update({"swap_ok": swap_ok, "swap_message": swap_msg})
        ok = ok and swap_ok
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{args.page}: {message}")
        print(f"  shapes: {' > '.join(fp['shapes']) or 'none found'}")
        ev = fp["evidence"]
        print(f"  proportion: {', '.join(ev['proportion']) or 'none'} | layout: {', '.join(ev['layout_pattern']) or 'none'} | "
              f"motif: {'yes' if ev['motif'] else 'no'} | radius steps: {ev['radius_steps']} | typeface: {'own' if ev['typeface'] else 'default only'}")
        if args.swap:
            print(f"  {result['swap_message']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
