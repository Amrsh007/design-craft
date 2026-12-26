# 18 — Heritage Proportion, Layout, Ornament & Texture

Load this with `17-palette-sources.md` when a design takes its look from an era or region and needs
more than colour: a proportion system, a layout archetype, an icon language, geometric ornament or a
surface texture. Spacing, radii and grids stay in `01`; icon sizes and RTL flips in `08`; motion
curves in `03`.

## 1. Proportion Systems
Pick **one** per product and apply it everywhere (page splits, cards, image crops, type scale).
- **Column grid first:** 4 / 8 / 12 columns (`01 §4`) is the default; the systems below shape the
  areas inside it.
- **Simple ratios** 1:2, 2:3, 3:4: classical architecture and Pompeian walls; easy to build, easy to read.
- **√2 rectangle** (ISO paper): halves keep the same shape, good for print-like layouts and posters.
- **1:2 tatami module:** Japanese rooms; strong for card grids and settings screens.
- **Egyptian 18-square canon:** figures on a fixed grid; good for consistent illustration and avatars.
- **Modulor** (Le Corbusier): a human-scale series for spacing in architectural or editorial products.
- **Ibn Muqla's dot module:** proportioned script measured in rhombic dots, a model for a vertical
  rhythm tied to the stroke of the type.
- **Phyllotaxis:** golden angle `137.5°`, `r = c·√n` for radial and organic layouts (data blooms,
  loaders, generative patterns).
- **Golden ratio (`1.618`):** an option, not the default. Its presence in the Parthenon and similar
  buildings is unproven. Use it for large display headings and marks (`02 §5`), or a `61.8/38.2` split
  when a design calls for it; the UI type scale stays at `1.25` unless the context says otherwise.

## 2. Layout Archetypes From Heritage
| Archetype | Origin | Use for |
|---|---|---|
| Four quadrants around a centre (chahar-bagh, Mesoamerican centre + four) | Persian gardens, Maya and Andean cosmograms | Dashboards: one key figure in the middle, four related panels |
| Horizontal registers / bands | Standard of Ur, Pompeian walls, Egyptian registers | Long scroll pages: one theme per band, a rule between bands |
| Field + border | Carpets, kilims, illuminated pages | Cards and hero panels: calm field, patterned frame used once |
| Narrow strips | Kente and other strip-woven cloth | Modular columns, timelines, mobile feeds |
| Ma (deliberate empty space) | Japanese rooms and gardens | Calm apps, reading, meditation, premium products |
| Single vanishing point | Renaissance painting | One primary action per screen, everything leading to it |
| Central medallion | Safavid book covers, carpets | Profile, product hero, onboarding |

## 3. Icon Languages
Choose one language per product and keep it, alongside the 24-unit grid and stroke rules in `08`.
- Flat silhouette with a dark outline (Egypt, Ndebele): bold, readable at 16 px.
- Hand-drawn line (cave painting): friendly, informal; keep stroke weight even.
- Brush stroke + red seal (China): one seal-red accent per icon at most.
- Few primitives + fixed composition rules (Hangul): systematic families.
- Square-grid glyphs (Andean tocapu): pixel-like, good for status and category sets.
- Named symbols with documented meanings (adinkra): use only a symbol whose meaning you have checked.
- Nature metaphors (leaf, drop, sun, crescent, star, wave) must still be recognised at 16, 24 and 48 px.

## 4. Islamic Geometric Construction
Build icons and patterns with compass and straightedge logic on the 24-unit icon grid:
- **Base circle:** `r = 10` centred at `(12, 12)`; every point of the star sits on it or on a circle
  derived from it.
- **8-point star:** two squares inscribed in the circle, the second rotated `45°`. As a single
  `clip-path` or path, an outer radius of 10 gives an inner radius of about `7.654`; draw the two
  squares and take their intersections rather than typing the numbers.
- **6-point star and hexagonal grids:** six circles of the same radius centred on the base circle;
  their intersections give the hexagon and the star.
- **Inner radius of an {n/k} star** (join every k-th of n points on the circle `R`):
  `r = R · cos(πk/n) / cos(π(k−1)/n)`. With `R = 10`: {6/2} 5.774, {8/2} 7.654, {8/3} 5.412,
  {10/3} 7.265, {12/4} 7.071, {12/5} 5.176.
- **Generator:** `scripts/geometry_svg.py star --points 6|8|10|12 [--family k] [--style outline|solid]`
  writes a 24-grid icon in `currentColor` (stroke 2, round caps, like the Lucide set);
  `scripts/geometry_svg.py tile --points 8 --lattice square --color "#1F3C88" --opacity 0.06 --format css`
  writes a seamless background tile (Hankin polygons-in-contact on 4.8.8, 3.12.12 or 6.6.6 tilings) as a
  data-URI rule. Opacity outside `0.05–0.08` prints a warning. Examples: `icons/geometry/`. A periodic
  pattern can't have 10-fold symmetry, so the 10-point tile is one star per square cell.
- **Tiling:** repeat the cell on a square (8-fold) or triangular (6-fold) lattice. As a background, use
  `5–8%` opacity so text contrast is unchanged; check contrast with the pattern present.
- Patterns are ornament. Religious calligraphy, and Quranic text above all, is not a pattern (`17 §5`).

## 5. Texture & Surface
- Grain, paper, stone, plaster or glaze at `2–8%` opacity (SVG `feTurbulence` or a small tiling PNG).
  Never under body text if it lowers measured contrast.
- One light source for every shadow and highlight, as in nature.
- Glass over bright content gets a dimming layer (about 35%) so text on it keeps its ratio.

## 6. Heritage Moments in Motion
Curves and durations come from each platform (`03 §1`). Heritage gives the idea, used once per flow:
outline-then-fill reveal (Egyptian painting), a backlit stained-glass card, a spotlight on the active
element (Caravaggio), a soft `200–300ms` crossfade (sfumato), a glazed sheen on the primary button
(Ishtar Gate), a slow gold shimmer on scroll. Reduced motion replaces each with a fade and keeps the
feedback.
