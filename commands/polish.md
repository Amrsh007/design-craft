---
description: Fix the small P1/P2 details that separate finished work from a draft, without changing the design direction.
argument-hint: "[file or folder]"
---

# Polish

Work on `$ARGUMENTS` (or the UI changed in this session). Keep the layout, palette and type choices.

1. Run the validator first and fix every WARN that is not intentional.
2. Rhythm: snap every gap, padding and size to the token scale; one spacing step between related items,
   two between groups. Remove near-duplicate values.
3. Alignment: shared start edges, optical centring of icons in buttons, concentric radii
   (`inner = outer - padding`, see `references/01-geometry-optical-math.md`).
4. States: hover only under `@media (hover: hover)`, a visible `:focus-visible` ring, pressed feedback,
   disabled that still reads.
5. Type: tabular figures for numbers, no letter-spacing or uppercase on Arabic, balanced line lengths.
6. Copy: replace filler with specific words; buttons say what they do.
7. Re-run the validator and list what changed in five lines or fewer.
