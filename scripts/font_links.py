#!/usr/bin/env python3
"""
Font loading for the generated showcase pages, demos and redesign boards.

The style systems name open-licensed families (Inter, Manrope, Sora, IBM Plex Sans Arabic, ...).
Naming a family in `font-family` does not load it, so every generated page adds one Google Fonts
stylesheet <link> with `display=swap`: text shows at once in the fallback font, then swaps in.
Offline, pages keep working on the fallback fonts in each stack.

FONT_WEIGHTS lists the weights each family actually ships among 400-800 (checked against the
Google Fonts CSS2 API). A family missing from this table, such as 'Segoe UI' or 'Georgia', is
treated as a system font and not requested. It covers every Google Font that
references/07-arabic-rtl.md and scripts/arabic_size.py recommend (weights rechecked 2026-12-28).

  python3 scripts/font_links.py Cairo Inter                  # <link> tags for these families
  python3 scripts/font_links.py "'Cairo', system-ui, sans-serif"   # a CSS stack: its first web font
  python3 scripts/font_links.py --href "IBM Plex Sans Arabic"  # only the stylesheet URL
  python3 scripts/font_links.py --list                       # every family and its weights

Exit codes: 0 done, 1 a family named on its own is not in FONT_WEIGHTS (a system font or a typo;
the tags for the others are still printed), 2 no web font at all.
"""

import argparse
import html
import re
import sys
from urllib.parse import quote_plus

FONT_CDN = "https://fonts.googleapis.com/css2"

FONT_WEIGHTS = {
    "Albert Sans": (400, 500, 600, 700, 800),
    "Alexandria": (400, 500, 600, 700, 800),
    "Almarai": (400, 700, 800),
    "Amiri": (400, 700),
    "Amiri Quran": (400,),
    "Archivo": (400, 500, 600, 700, 800),
    "Bricolage Grotesque": (400, 500, 600, 700, 800),
    "Cairo": (400, 500, 600, 700, 800),
    "DM Sans": (400, 500, 600, 700, 800),
    "EB Garamond": (400, 500, 600, 700, 800),
    "El Messiri": (400, 500, 600, 700),
    "Figtree": (400, 500, 600, 700, 800),
    "Fraunces": (400, 500, 600, 700, 800),
    "Geist": (400, 500, 600, 700, 800),
    "IBM Plex Mono": (400, 500, 600, 700),
    "IBM Plex Sans": (400, 500, 600, 700),
    "IBM Plex Sans Arabic": (400, 500, 600, 700),
    "Instrument Sans": (400, 500, 600, 700),
    "Instrument Serif": (400,),
    "Inter": (400, 500, 600, 700, 800),
    "Inter Tight": (400, 500, 600, 700, 800),
    "JetBrains Mono": (400, 500, 600, 700, 800),
    "Jost": (400, 500, 600, 700, 800),
    "Lexend": (400, 500, 600, 700, 800),
    "Literata": (400, 500, 600, 700, 800),
    "Manrope": (400, 500, 600, 700, 800),
    "Newsreader": (400, 500, 600, 700, 800),
    "Noto Kufi Arabic": (400, 500, 600, 700, 800),
    "Noto Naskh Arabic": (400, 500, 600, 700),
    "Noto Sans": (400, 500, 600, 700, 800),
    "Noto Sans Arabic": (400, 500, 600, 700, 800),
    "Noto Serif": (400, 500, 600, 700, 800),
    "Nunito": (400, 500, 600, 700, 800),
    "Onest": (400, 500, 600, 700, 800),
    "Plus Jakarta Sans": (400, 500, 600, 700, 800),
    "Public Sans": (400, 500, 600, 700, 800),
    "Readex Pro": (400, 500, 600, 700),
    "Red Hat Display": (400, 500, 600, 700, 800),
    "Red Hat Text": (400, 500, 600, 700),
    "Reem Kufi": (400, 500, 600, 700),
    "Rubik": (400, 500, 600, 700, 800),
    "Schibsted Grotesk": (400, 500, 600, 700, 800),
    "Sora": (400, 500, 600, 700, 800),
    "Source Sans 3": (400, 500, 600, 700, 800),
    "Space Grotesk": (400, 500, 600, 700),
    "Space Mono": (400, 700),
    "Tajawal": (400, 500, 700, 800),
    "Unbounded": (400, 500, 600, 700, 800),
    "Urbanist": (400, 500, 600, 700, 800),
    "Vazirmatn": (400, 500, 600, 700, 800),
    "Work Sans": (400, 500, 600, 700, 800),
}


def font_families(*stacks: str) -> list[str]:
    """The first web font of each CSS font stack, in order, without duplicates.

    Later names in a stack are fallbacks, so they are not downloaded. Pass a family as a stack
    of its own to load it as well (e.g. an Arabic face behind a Latin one).
    """
    picked = []
    for stack in stacks:
        for name in re.findall(r"['\"]([^'\"]+)['\"]", stack or ""):
            if name in FONT_WEIGHTS:
                if name not in picked:
                    picked.append(name)
                break
    return picked


def font_href(*stacks: str) -> str:
    """One Google Fonts CSS2 URL for the stacks' web fonts, or "" when all are system fonts."""
    params = [
        f"family={quote_plus(name)}:wght@{';'.join(str(w) for w in FONT_WEIGHTS[name])}"
        for name in font_families(*stacks)
    ]
    if not params:
        return ""
    return f"{FONT_CDN}?{'&'.join(params)}&display=swap"


def font_link_tags(*stacks: str, indent: str = "  ") -> str:
    """preconnect + stylesheet <link> tags for the stacks' web fonts ("" when there are none)."""
    href = font_href(*stacks)
    if not href:
        return ""
    return (
        f'{indent}<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        f'{indent}<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'{indent}<link rel="stylesheet" href="{html.escape(href)}">\n'
    )


def as_stack(arg: str) -> tuple[str, str | None]:
    """A CLI argument as a font stack, plus the bare family name when it is not a known web font."""
    if "'" in arg or '"' in arg or "," in arg:
        quoted = ", ".join(n if n.strip()[:1] in "'\"" else f"'{n.strip()}'" for n in arg.split(","))
        return quoted, None
    known = {name.lower(): name for name in FONT_WEIGHTS}
    name = known.get(arg.strip().lower())
    return (f"'{name}'", None) if name else (f"'{arg.strip()}'", arg.strip())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Google Fonts <link> tags for font families or CSS font stacks")
    parser.add_argument("families", nargs="*", help="Family names (Cairo, \"IBM Plex Sans Arabic\") or CSS stacks")
    parser.add_argument("--href", action="store_true", help="Print only the stylesheet URL")
    parser.add_argument("--list", action="store_true", help="List the known web fonts and their weights")
    parser.add_argument("--indent", default="", help="Indent for each <link> line (default: none)")
    args = parser.parse_args(argv)
    if args.list:
        for name, weights in FONT_WEIGHTS.items():
            print(f"{name:24s} {', '.join(str(w) for w in weights)}")
        return 0
    if not args.families:
        parser.error("name at least one family or CSS stack (or use --list)")
    stacks, unknown = [], []
    for arg in args.families:
        stack, missing = as_stack(arg)
        stacks.append(stack)
        if missing:
            unknown.append(missing)
    for name in unknown:
        print(f"font_links: '{name}' is not a known Google Font here; treated as a system font and not loaded "
              f"(see --list)", file=sys.stderr)
    out = font_href(*stacks) if args.href else font_link_tags(*stacks, indent=args.indent).rstrip("\n")
    if not out:
        print("font_links: no web font to load", file=sys.stderr)
        return 2
    print(out)
    return 1 if unknown else 0


if __name__ == "__main__":
    raise SystemExit(main())
