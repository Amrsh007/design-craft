---
description: Pull the colours, type, radii and spacing an existing product already uses into a draft token set and DESIGN.md.
argument-hint: "[CSS/HTML file or folder]"
---

# Extract

Start a redesign from what `$ARGUMENTS` (or the project's styles) already uses, not from a blank page.

1. Run `python3 <skill-dir>/scripts/extract_tokens.py $ARGUMENTS` for the report, then
   `--format json` if you need the full numbers.
2. Show the user the guessed colour roles, the near-duplicate colours and the spacing values off the grid.
   Roles are guesses from usage: ask once to confirm the accent and the page background if either looks wrong.
   If the product has a dark theme (`prefers-color-scheme: dark`, `[data-theme="dark"]`, `.dark` or
   `light-dark()`), the report lists its roles separately; confirm both sets, and keep the same mechanism.
3. With the roles confirmed, write the draft with `--format design-md --out DESIGN.md` (or `--format css`
   for a `:root` block), then replace the draft note with the reason for each choice.
4. Propose, do not apply: list which near duplicates to merge and which off-grid values to snap, with the
   value each one becomes. Change product files only if the user asks, then run `audit`.
5. If the extracted colours fail contrast or there are none worth keeping, build a fresh set from the
   confirmed accent: `python3 <skill-dir>/scripts/palette.py "<accent>" --format report`, and show which
   tokens it changed and why before using it.
