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
| 1 | **Proportion** | `18 §1` (2:3, 1:√2, 1:2 tatami, 12-unit Mesopotamian, Ibn Muqla dot) | the ratio and what it sizes (page split, card, crop, spacing) | the ratio appears in CSS: an `aspect-ratio`, two adjacent `fr` tracks of a grid (`1fr 2fr 1fr` is 1:2), or the step of a spacing or type scale (`4·6·9·13.5` is 2:3) |
| 2 | **Layout pattern** | `18 §2` (bands, field + border, four quadrants, strips, ma, medallion) | which screen uses it **instead of** a card grid | the named element has that layout's structure in CSS (§4); no run of identical icon cards on that screen (DC-032) |
| 3 | **Type pairing + reason** | `02`, `07`, the palette's era or region | two faces and why they belong to the source | the faces are loaded; not Inter / system-ui alone (DC-034) |
| 4 | **Geometric motif** | `scripts/geometry_svg.py` stars and tiles, `18 §4` | one motif and its one place (divider, empty state, hero frame, loader) | a named motif (`data-motif`, a tile class) that the page draws (§4), used once per screen |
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

## 4. What `signature_check.py` counts
`scripts/signature_check.py page.html` reduces the page to section shapes, names the closest generic
template with the shapes they share and the ones only one side has, and looks for the five decisions.
A class name or an attribute never counts on its own; each piece of evidence must be built:

- **Proportion:** a ratio from `18 §1` (2:3, 3:4, 1:2, 1:√2, golden, within 2%) in an `aspect-ratio`,
  between two adjacent `fr` tracks, or as the step of a custom-property scale (`--s1…--s6`,
  `--t-sm…--t-h1`; at least two steps in the ratio). Screen formats (16:9, 16:10) and the default
  `1.25` type scale (`02`) are not a chosen proportion.
- **Layout:** an element whose class names a layout (`bands`/`band`, `registers`/`register`, `ablaq`,
  `field-border`, `quadrants`/`chahar-bagh`, `medallion`, `ma-space`, `tatami`, `kente-strips`; a BEM
  modifier such as `band--ablaq` names both) and whose CSS has that layout's structure:

  | Layout | Structure the CSS must build |
  |---|---|
  | bands | three or more full-width sections stacked (not side by side at any wide breakpoint), with alternating grounds or a rule between bands; or horizontal stripes of alternating ground drawn across the element |
  | registers | stacked rows with a rule between them (a border on the rows, or an `<hr>`) |
  | ablaq | alternating light and dark courses: a `repeating-linear-gradient` of two colours (background or `border-image`), or children whose grounds alternate |
  | field-border | an inner field inside a patterned frame (gradient, tile or `border-image`), a double-ruled frame (border + outline), or a patterned border strip beside the field |
  | quadrants | a 2x2 grid (two tracks, four cells; generated `::after` cells count), or four `grid-template-areas` around a centre |
  | medallion | a centred round or radial emblem (radius 50% or a pill, `radial-gradient`, a circle clip-path), or a centre track set off between two equal side tracks |
  | ma-space | content kept off one grid track, a wide empty inline margin (15% or 96px and more), or content pushed to one side |
  | tatami | a grid where one mat spans two cells, or a ruled mat grid in 1:2 |
  | kente-strips | narrow strips side by side: `repeat(auto-fit, minmax(≤260px, …))`, four or more tracks, or vertical stripes |

  When a named layout does not count, the report says why (`layout not counted: …`).
- **Motif:** a named motif on a visible element (not `hidden`, not visually hidden) that draws it. The
  name is `data-motif="…"` on the element, a `geometry_svg.py` tile class (`pattern-8-square`, or any
  selector of the rule that tile writes), or `girih`, `zellige`, `geometry-star`, `geometry-tile`. The
  drawing is inline SVG shapes (`path`, `polygon`, `circle`, `pattern`…), a CSS gradient or image, a
  mask, a clip-path shape, a `border-image` or concentric rings (two spread-only `box-shadow`s), on
  the element, its `::before`/`::after` or its children. `data-motif` is a label for readers and the
  check; on an element that draws nothing it is reported as `motif not counted`. An unnamed icon is
  not a motif.
- **Radius steps** (two or more resolved values) and a **typeface** that is not a default (DC-034).

The verdict passes with three of five, at least one of them a layout or a motif someone can see.

## 5. The swap test
The swap test asks whether the signature comes from the source or only from its colours. It measures
section shapes, fonts, proportion, layout, motif, radius steps and the typeface verdict.

- **May stay the same:** content, copy, information architecture, components and their states,
  accessibility, and any of the measured parts that the second source has no reason to change.
- **Must change:** at least one measured part (`Swap test: more than colour changed (…)` lists what
  changed and what was kept). A second source whose only difference is colour has no signature yet.

```bash
python3 scripts/signature_check.py page.html --swap other-source.html             # a second build
python3 scripts/signature_check.py page.html --swap colours-only.html --control   # the control
```

For a design system, a template or a theme meant to be re-skinned, build the second version from
another palette source. For a **single deliverable** you do not rebuild the design: the minimum is
the colours-only control. Copy the page, change only its colour tokens to another source's, and run
it with `--control`; it passes when nothing but colour changed, which shows that every piece of
evidence above lives in the structure. Report it as the control, not as a swap test.

## 6. What not to do
- Do not paste a motif everywhere; one place per screen. Ornament is a frame, not wallpaper.
- Do not use sacred symbols as decoration (`17 §4`).
- Do not claim a proportion you do not use; the ratio must be visible in the CSS.
- Character is not novelty: keep every accessibility rule. The signature lives inside them.
