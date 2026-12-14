---
description: Score a screen or page on five design axes and name the three fixes that matter most. Read-only.
argument-hint: "[file, folder or URL to review]"
---

# Critique

Review `$ARGUMENTS` (or the UI files changed in this session if empty). Do not edit anything.

1. Read `PRODUCT.md` or `DESIGN.md` if present for the audience, the one primary action and the tokens.
   Without them, state your assumption about the audience in one line. Ask at most one question, and only
   if the answer would change the scores.
2. Run `python3 <skill-dir>/scripts/validate_ui.py --ui <path> --format text` and read the findings.
3. Score each axis 1–5, with one line of evidence each (a selector, a measurement or a quote of the copy):

| Axis | 5 means | 1 means |
| --- | --- | --- |
| Hierarchy | One obvious first read and one primary action per region | Everything shouts, or nothing does |
| System | Every colour, size, radius and gap comes from tokens on a scale | Raw values and near-duplicates |
| States | Empty, loading, error, offline, focus and disabled all designed | Only the happy path |
| Language | Arabic and English both laid out, bidi-safe, honest specific copy | Translated over one layout, filler copy |
| Character | A clear point of view that fits the product | Default template look, AI clichés |

4. Write the three highest-impact fixes, most important first, each as: what to change, where, and why it
   moves the score. Then one line on what already works and should stay.

Keep the whole critique under 250 words. Point to `references/04-de-ai-audit-checklist.md` for anything
that needs the long explanation instead of repeating it.
