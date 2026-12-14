# Icons — Lucide subset (168 icons)

A curated subset of [Lucide](https://lucide.dev) `1.91.0`, picked for apps, dashboards, stores,
government services and Arabic products. Licence: ISC, with MIT for the icons Lucide took from
Feather; both notices are in [`LICENSE-lucide.txt`](LICENSE-lucide.txt) and must ship with any copy.

- `lucide/*.svg` — the original files, unchanged apart from being on one line.
- `manifest.json` — name, category, English and Arabic keywords, and an `rtl` flag per icon.
- `../scripts/icons.py` — search (`search سلة`), list by category, or print inline SVG.
- `../showcase/library/icons.html` — gallery with search, copy-SVG and RTL preview.
- `../references/08-icon-system.md` — sizes, accessibility, RTL and the app-icon kit (`../scripts/app_icon_kit.py`).

## Rules for using them
- **One set per product.** Don't mix Lucide with another family or with emoji.
- **Sizes:** `16` (dense tables, inline with 13–14px text), `20` (buttons, inputs, list rows), `24`
  (navigation bars, tab bars), `32+` only for empty states. Keep stroke `2` at 16–24px; use `1.5`
  at 32px and above so lines don't look heavy.
- **Colour:** the SVGs use `currentColor`. Set colour on the parent (`color: var(--muted)`), never
  inside the SVG, so dark mode and states work for free. Icon-only controls need `≥ 3:1` contrast.
- **Optical alignment:** next to text, align to the text's x-height centre, not the line box
  (`vertical-align: -0.125em` or a flex row with `align-items: center`). Gap `6–8px`.
- **Labels:** decorative next to a text label → `aria-hidden="true"`. Icon-only button → the button
  gets `aria-label`, the icon stays hidden. Tap area `≥ 44px` even when the glyph is 20px.
- **RTL:** icons marked `"rtl": "mirror"` point along the reading direction (back/next arrows,
  chevrons, send, reply, undo/redo, lists, cart, truck, volume, sidebar panels). Flip only those:

```css
[dir="rtl"] .icon--mirror { transform: scaleX(-1); }
```

Never flip clocks, media play/pause, checkmarks, search, logos, numbers or anything that shows a
real object. See `references/07-arabic-rtl.md` §6 for the full mirror table.
