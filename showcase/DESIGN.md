# design-craft showcase

The site's own design, held to the same signature step it asks of every design (references/19-signature.md).

## Signature
Source: Umayyad Damascus (ablaq stone courses, mosaic green, Damascene blue, gilt)
- Proportion: 2:3 - radius and rhythm steps 4, 6, 9, 12, 18, 27; ablaq courses 18px dark to 12px light; the hero motif field is 2:3
- Layout: horizontal registers (bands) instead of card grids - the home directory is a numbered list of bands, like a manuscript's table of contents
- Type: Amiri for display (a naskh face in the Damascene and Cairene book tradition, with Latin) + IBM Plex Sans Arabic for the interface (plain, wide counters, both scripts)
- Motif: one 8-point star tile (scripts/geometry_svg.py tile --points 8) behind the page title only, at 7% and faded toward the text
- Motion: the hero's ablaq band draws in once from the reading side, 640ms emphasized-decelerate; everything else only changes state

## Colors
Light and dark tokens come from `scripts/heritage_palette.py damascus-umayyad` (contrast solved in both themes).
