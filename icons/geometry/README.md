# Geometric stars and tiles

Islamic geometric ornament drawn by `../../scripts/geometry_svg.py`. Nothing here is traced or typed
in: every point comes from a compass-and-straightedge step done with trigonometry
(`../../references/18-heritage-proportion-ornament.md §4`). These files are examples of its output;
they are not part of the Lucide set and are not listed in `../manifest.json`.

## Stars (24-unit icon grid)
Centred at `(12, 12)`, outer points on the base circle `r = 10`, inside the 20-unit live area. A star
`{n/k}` joins every k-th of n points on that circle; the outline runs through the outer points and the
points where neighbouring edges cross, on the circle `r_in = 10 · cos(πk/n) / cos(π(k−1)/n)`
(`{8/2}`, two squares: `7.654`). Outline icons match the Lucide set: `stroke="currentColor"`,
`fill="none"`, stroke `2`, round caps and joins. No colour is written into them.

| File | Star | Command |
|---|---|---|
| `star-6.svg` | `{6/2}`, two triangles, r_in 5.774 | `python3 scripts/geometry_svg.py star --points 6` |
| `star-8.svg` | `{8/2}`, two squares, r_in 7.654 | `python3 scripts/geometry_svg.py star --points 8` |
| `star-10.svg` | `{10/3}`, r_in 7.265 | `python3 scripts/geometry_svg.py star --points 10 --family 3` |
| `star-12.svg` | `{12/4}`, four triangles, r_in 7.071 | `python3 scripts/geometry_svg.py star --points 12 --family 4` |
| `star-8-solid.svg` | `{8/2}` filled with `currentColor` | `python3 scripts/geometry_svg.py star --points 8 --style solid` |

Add `--draw lines` to draw the polygons themselves with their crossings, and `--stroke 1.5` for
icons shown at 32px and above (`08 §2`).

## Tiles (seamless background cells)
Built with Hankin's polygons-in-contact method: a tiling of regular polygons, two rays from every
edge midpoint at the contact angle, each kept until it meets its neighbour's ray. Lines pass straight
through shared midpoints, so they run unbroken across cells. A hex cell is `size × size·√3`.

| File | Tiling | Command |
|---|---|---|
| `tile-8-square.svg` | 4.8.8 octagons and squares, 67.5° | `python3 scripts/geometry_svg.py tile --points 8 --lattice square --size 96` |
| `tile-6-hex.svg` | 6.6.6 hexagons, 60° | `python3 scripts/geometry_svg.py tile --points 6 --lattice hex --size 96` |
| `tile-12-hex.svg` | 3.12.12 dodecagons and triangles, 75° | `python3 scripts/geometry_svg.py tile --points 12 --lattice hex --size 96` |
| `tile-12-square.svg` | dodecagons, squares and triangles, 75° | `python3 scripts/geometry_svg.py tile --points 12 --lattice square --size 96` |
| `tile-10-square.svg` | one `{10/3}` star per square cell | `python3 scripts/geometry_svg.py tile --points 10 --size 96` |

The ten-fold cell is not a true ten-fold tiling (no periodic pattern has that symmetry); it repeats
seamlessly, but the field as a whole is four-fold.

The files are black at 6% opacity, as a background would use them, so they look almost empty on
their own. For CSS, ask for a data URI in your colour:
`python3 scripts/geometry_svg.py tile --points 8 --color "#1F3C88" --format css`. Keep the opacity
between 5% and 8% and check text contrast with the pattern present.

## Ornament only
These are geometric ornament. Religious calligraphy, and Quranic text above all, is never used as a
pattern, a texture or a background (`../../references/17-palette-sources.md §5`).
