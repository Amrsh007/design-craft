# 19 — The Signature Step: Standards That Generate Character

Rules that only forbid (no purple gradient, no emoji, no weak contrast) remove mistakes but never add
character. A page can pass every check and still look like every other generated page. The signature
step turns the same standards into **decisions you must make, write down and show on screen**.

A design has a signature when swapping its palette source for another one changes more than the
colours: the grid, the ornament, the layout and the type change too.

## 1. When
After the palette source (or after reusing the project's own tokens) and before locking tokens.
On an existing product with a brand, keep the brand and declare the signature inside it: the
decisions below are about structure, not new colours.

## 2. The five decisions
Write them in `DESIGN.md` under `## Signature`, one line each, with **where it shows** on screen.
At least three are required (proportion, layout and type always; motif and motion when they fit).

| # | Decision | Draw from | Must say | Measurable as |
|---|---|---|---|---|
| 1 | **Proportion** | `18 §1` (2:3, 1:√2, 1:2 tatami, 12-unit Mesopotamian, Ibn Muqla dot) | the ratio and what it sizes (page split, card, crop, spacing) | the ratio appears in CSS (`aspect-ratio`, grid tracks, the spacing scale) |
| 2 | **Layout pattern** | `18 §2` (bands, field + border, four quadrants, strips, ma, medallion) | which screen uses it **instead of** a card grid | no run of identical icon cards on that screen (DC-032) |
| 3 | **Type pairing + reason** | `02`, `07`, the palette's era or region | two faces and why they belong to the source | the faces are loaded; not Inter / system-ui alone (DC-034) |
| 4 | **Geometric motif** | `scripts/geometry_svg.py` stars and tiles, `18 §4` | one motif and its one place (divider, empty state, hero frame, loader) | the SVG or CSS tile is in the page, used once per screen |
| 5 | **Motion moment** | `18 §6`, `03` | the one animated moment and its curve; everything else stays calm | one named keyframe or transition beyond the state changes |

Template:

```markdown
## Signature
Source: Umayyad Damascus (ablaq stone, mosaic gold)
- Proportion: 2:3 — page split 40/60, card crops 2:3, spacing 4·6·9·12·18·27
- Layout: horizontal bands on Home (one theme per band, ablaq rule between bands), no card grid
- Type: Amiri for headings (Damascene naskh tradition) + IBM Plex Sans Arabic for UI (plain, wide counters)
- Motif: 8-point star tile (`geometry_svg.py tile --points 8 --format css`) as the band divider only
- Motion: the active band's rule draws in from the reading side, 320ms emphasized-decelerate
```

The 35 catalogue systems each declare one under `signature` in `catalog-data.json`;
`export_design_md.py --style <id>` writes it into `## Signature`, and their demos draw it on the first
screen (`scripts/demo_signature.py --list` prints them all). Use them as worked examples.

## 3. Anti-sameness (what the validator checks)
- **DC-031** Signature declared: a `DESIGN.md` next to the page must carry `## Signature` with at least
  three filled decisions, each naming something concrete (a ratio such as `2:3` or `1:√2`, a heritage
  layout from `18 §2`, a font family, a named motif, a curve or duration); "Layout: good" only warns.
- **DC-032** Identical card runs: three or more sibling cards with the same icon + title + paragraph shape.
- **DC-033** Hero stat strip, or uppercase/mono eyebrows above most headings.
- **DC-034** Inter or system-ui as the only typeface on a landing page.
- **DC-035** One border-radius value on every element.
- **DC-036** The same demo figure (for example `$184,920`) repeated across pages (`--all`).
- **DC-037** The same sentence on five or more demos (`--all`); the spec page and drawer are left out.
- **DC-038** Model default taste (`04` telltale #13): warm cream ground + display serif + a red-orange
  accent, Inter alone + slate text + one large radius everywhere, or a dark ground + neon accent. Always a
  WARN; keep it with `dc-ignore DC-038: <reason>` when the product really calls for that look.

Levels (DC-031 to DC-035): WARN in product screens, FAIL on landing and brand pages, marked with
`<meta name="dc-page" content="landing">` (or `brand`).

## 4. The swap test
`scripts/signature_check.py page.html` compares the page's structure (DOM shape, layout tokens, radii,
fonts) with a library of generic templates and reports how close it is. Run it twice with two palette
sources: if only colours differ, the design has no signature yet.

## 5. What not to do
- Do not paste a motif everywhere; one place per screen. Ornament is a frame, not wallpaper.
- Do not use sacred symbols as decoration (`17 §4`).
- Do not claim a proportion you do not use; the ratio must be visible in the CSS.
- Character is not novelty: keep every accessibility rule. The signature lives inside them.
