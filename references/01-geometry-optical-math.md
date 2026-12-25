# 01 — UI Geometry, Optical Math, Grids & RTL

## 1. Concentric Border Radius (Nested Corners)
Inner and outer corners should share the same center to avoid pinched or bloated diagonal gaps. Keep them concentric whenever the padding allows it.
- **Standard Formula (concentric):** `inner-radius = outer-radius - padding - border-width`
- **Large-Padding Exception (deliberately not concentric):** When `padding + border-width > outer-radius / 2`, the formula pushes the inner radius toward `0px`, and a near-square panel inside a soft card reads as a mistake. Here the rule breaks concentricity on purpose: the inner radius stays at `outer-radius / 2` so both corners still read as rounded. The `max()` below applies the concentric formula while it gives at least that, and the optical floor after:
  ```css
  .card { --r: 16px; --p: 6px; --b: 1px; border-radius: var(--r); padding: var(--p); border: var(--b) solid var(--line); }
  .card > .inner { border-radius: max(calc(var(--r) - var(--p) - var(--b)), calc(var(--r) / 2)); }
  ```
- **Radius Scale (Semantic, Not Uniform `8px` Everywhere):**
  - `0–2px`: Formal / authoritative / editorial
  - `4–8px`: Neutral / technical / inputs & tooltips
  - `12–16px`: Cards & standard containers
  - `20–28px`: Modals, sheets, large bento panels
  - `999px`: Pills, chips, primary rounded buttons

## 2. Optical Corrections (Eye Over Math)
- **Play Triangle:** Shift right by `~8%` of icon width so visual weight centers inside its container.
- **Circle vs Square:** Circles and triangles need `+13%` larger bounding size than squares to look equal (e.g., `226px` circle ≈ `200px` square).
- **Logo Overshoot:** Curved and pointed glyphs must overshoot cap-height/baseline by `2–4%`.
- **Optical Center:** Perceived vertical center sits `2–6%` above geometric center (`~44%` from top).
- **Dark Mode Weight Reduction (Irradiation Illusion):** Light text on dark looks heavier; drop font weight one step (e.g., `600 → 500`) or use optical sizing.
- **Icon + Multi-Line Text Alignment:** Never use `align-items: center` on toasts/list rows that can wrap. Use `align-items: start` and align the icon to the first line:
  ```css
  .row { --icon: 20px; display: flex; align-items: start; gap: 10px; }
  .row > .icon { inline-size: var(--icon); block-size: var(--icon); margin-block: calc((1lh - var(--icon)) / 2); flex: none; }
  ```
- **Optically Balanced Button Padding:**
  - Compensate line-height vs cap-height: `--px: calc(var(--py) + (1lh - 1cap) / 2);`
  - Pill end compensation (the rounded ends visually eat into the label): add the area each end loses,
    `padding-inline: calc(var(--px) + var(--r) * (1 - pi / 4));` (about `+0.21 × radius` per side).
- **External Link Arrow (`↗`) Without Orphan Wrap:**
  `a[target="_blank"]::after { content: "\2060" / ""; padding-inline-start: 1em; }` + CSS mask icon.

## 3. Spacing Systems & Proximity
- **Base Scale:** `8pt` grid with `4pt` half-step for icons/micro-adjustments (`4, 8, 12, 16, 24, 32, 48, 64`).
- **3-Value Rule:** Most screens only need three spacing roles:
  - `tight (8px)`: Inside a related group (icon + label, stacked fields)
  - `default (16px)`: Standard card padding & sibling gap
  - `section (32–48px)`: Between distinct sections
- **Padding-to-Gap Ratio:** Container `padding ≥ 1.5 × inner gap` so elements visually belong inside their container.
- **Chunking (Miller/Gestalt):** Group `3–5` items max; gap between groups must be `1.5–2×` the gap inside a group.
- **Forms with CSS Subgrid:** `row-gap: 28px` between fields, `12px` inside a field group; `label` column `max-content` + `subgrid`.

## 4. Responsive Grids & Real-Content Safety
- **Responsive Columns:** Mobile `4 cols` (`16px` margin), Tablet `8 cols`, Desktop `12 cols` (`max-width: 1200–1280px`, fluid gutter `clamp(16px, 4vw, 56px)`).
- **Mobile Viewport Range:** Design for `360–440pt`, NOT `375px` alone. Verify zero clipping at `360px` and `375px`.
- **Golden Ratio (`1.618`) is an option, not the default:** split content and sidebar on the column grid (`8 / 4`, `9 / 3`); a `61.8% / 38.2%` split is one choice among the heritage ratios in `18-heritage-proportion-ornament.md §1`.
- **Real-Content Guards:**
  - Always put `min-width: 0` on flex children that truncate text (`text-overflow: ellipsis`).
  - Use `overflow-wrap: anywhere` instead of `word-break: break-all` for URLs/tokens.
  - Use `100dvh` (not `100vh`) on mobile; `tabular-nums` for live numbers/prices/timers.

## 5. Arabic & RTL Geometry Rules
The basics below; `07-arabic-rtl.md` has bidi isolation, digits and dates, Arabic fonts, the full mirror table, forms and stress data.
- **Logical Properties Everywhere:** Use `margin-inline`, `padding-inline`, `inset-inline-start`, `border-start-start-radius`, `text-align: start` instead of `left`/`right`.
- **Directional Mirroring:** Flip navigation chevrons, back arrows, progress fills, and hold-to-confirm sweeps in RTL; **do NOT flip** clocks, media play/pause buttons, or checkmarks.
- **Arabic Typography Adjustment:** Arabic scripts have taller ascenders/descenders and smaller apparent x-height than Latin. Set Arabic `1.05–1.20×` the Latin size of the same role, starting at `1.10×` and tuned per font pair (`07 §4`, `scripts/arabic_size.py`), and set `line-height: 1.65–1.8` (`letter-spacing: 0` — NEVER add positive tracking to connected Arabic glyphs!).
