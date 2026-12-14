#!/usr/bin/env python3
"""
Font loading for the generated showcase pages, demos and redesign boards.

The style systems name open-licensed families (Inter, Manrope, Sora, IBM Plex Sans Arabic, ...).
Naming a family in `font-family` does not load it, so every generated page adds one Google Fonts
stylesheet <link> with `display=swap`: text shows at once in the fallback font, then swaps in.
Offline, pages keep working on the fallback fonts in each stack.

FONT_WEIGHTS lists the weights each family actually ships among 400-800 (checked against the
Google Fonts CSS2 API). A family missing from this table, such as 'Segoe UI' or 'Georgia', is
treated as a system font and not requested.
"""

import html
import re
from urllib.parse import quote_plus

FONT_CDN = "https://fonts.googleapis.com/css2"

FONT_WEIGHTS = {
    "Albert Sans": (400, 500, 600, 700, 800),
    "Almarai": (400, 700, 800),
    "Amiri": (400, 700),
    "Archivo": (400, 500, 600, 700, 800),
    "Bricolage Grotesque": (400, 500, 600, 700, 800),
    "DM Sans": (400, 500, 600, 700, 800),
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
    "Lexend": (400, 500, 600, 700, 800),
    "Literata": (400, 500, 600, 700, 800),
    "Manrope": (400, 500, 600, 700, 800),
    "Newsreader": (400, 500, 600, 700, 800),
    "Noto Kufi Arabic": (400, 500, 600, 700, 800),
    "Noto Naskh Arabic": (400, 500, 600, 700),
    "Noto Sans Arabic": (400, 500, 600, 700, 800),
    "Nunito": (400, 500, 600, 700, 800),
    "Onest": (400, 500, 600, 700, 800),
    "Plus Jakarta Sans": (400, 500, 600, 700, 800),
    "Public Sans": (400, 500, 600, 700, 800),
    "Readex Pro": (400, 500, 600, 700),
    "Red Hat Display": (400, 500, 600, 700, 800),
    "Red Hat Text": (400, 500, 600, 700),
    "Schibsted Grotesk": (400, 500, 600, 700, 800),
    "Sora": (400, 500, 600, 700, 800),
    "Source Sans 3": (400, 500, 600, 700, 800),
    "Space Grotesk": (400, 500, 600, 700),
    "Space Mono": (400, 700),
    "Tajawal": (400, 500, 700, 800),
    "Unbounded": (400, 500, 600, 700, 800),
    "Urbanist": (400, 500, 600, 700, 800),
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
