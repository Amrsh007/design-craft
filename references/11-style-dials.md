# 11 · Style Dials

Three numbers from 0 to 100 turn "make it calmer" or "make it feel more premium" into token changes that
can be checked. Set them in `PRODUCT.md`; when they are missing, use the defaults below and say so once.
The dials move values inside the rules of files 01–03, never past them: contrast, `44px` targets on
touch, `prefers-reduced-motion` and the De-AI checklist hold at every setting.

| Dial | Default | Low end (0) | High end (100) |
|---|---|---|---|
| **Density** | 40 | Airy: few items per view, generous space | Dense: pro tools, tables, many items per view |
| **Motion** | 40 | Still: state changes only | Expressive: entrances, staggering, springs |
| **Character** | 40 | Quiet: the product's content leads | Bold: type and colour carry the brand |

Pick by the product, not by taste: a trading terminal sits near density 85, motion 15; a children's
learning app near density 25, motion 70, character 70; a government form near 40 / 10 / 15.

## Density
| Value | Spacing base | Section gap | Row / control height | Body size | Items per row (desktop) |
|---|---|---|---|---|---|
| 0–25 | `8px` | `64–96px` | `48–56px` | `17–18px` | 1–2 |
| 26–60 | `8px` | `40–64px` | `44–48px` | `16px` | 2–3 |
| 61–85 | `4px` | `24–32px` | `36–40px` (pointer) / `44px` (touch) | `14–15px` | 3–4 |
| 86–100 | `4px` | `16–24px` | `28–32px` (pointer only, `dc-ignore DC-012` with the reason) | `13–14px` | tables |

- Density never goes above 60 on a touch-first phone screen; raise information density there with better
  grouping and progressive disclosure, not smaller targets.
- Arabic text keeps its larger line height (`1.65–1.8`) at every density; take space from gaps, not from lines.

## Motion
| Value | Enter | Exit | What moves |
|---|---|---|---|
| 0–20 | `0–120ms`, opacity only | `≤ 100ms` | Focus, pressed and loading states only |
| 21–60 | `200–300ms` `cubic-bezier(.16,1,.3,1)` | `~150ms` | Plus sheets, menus, toasts, list inserts |
| 61–85 | `250–400ms`, light spring | `~180ms` | Plus staggered entrances (`30–50ms` apart, at most 6 items) |
| 86–100 | up to `500ms` for hero moments only | `~200ms` | Plus one signature transition per flow |

- Hold a pressed state for at least `90ms` so a quick tap is still seen.
- Never block input while something animates, and never animate layout properties; `transform` and `opacity` only.
- At every value, `prefers-reduced-motion: reduce` drops to the 0–20 row.

## Character
| Value | Type | Scale ratio | Colour | Shape |
|---|---|---|---|---|
| 0–25 | One neutral family (system-ui or Inter only in product screens) | `1.125–1.2` | Tinted neutrals, one accent for actions only | Two small radius steps nested inner/outer, hairlines |
| 26–60 | One family with a distinct display weight | `1.2–1.25` | Accent also marks selection and key data | Three radius steps, soft depth |
| 61–85 | A display face for headings, a plain face for text | `1.25–1.333` | One brand colour field per screen (a header or a hero band) | Shapes from the brand |
| 86–100 | Expressive display type, large contrast between sizes | `1.333–1.5` | Colour fields and duotone imagery | A signature shape or crop |

- A low dial is quiet, not uniform, so it never conflicts with the anti-sameness rules (`19 §3`): even at
  0–25 the radii keep two steps (DC-035 flags one radius on every element), and a landing or brand page
  names a family that is not a default (DC-034 flags Inter, system-ui, Roboto or Arial alone there; a neutral sans
  such as IBM Plex Sans or Source Sans 3 passes). In product screens a system face is fine.
- Character is not decoration: every step up must come from the product's point of view in `PRODUCT.md`
  ("three words for how it should feel"), not from the default looks the De-AI checklist bans.
- The `quieter` command moves Character and Density down; `bolder` moves Character up. Both report the
  values they changed.

## Writing the dials down
In `PRODUCT.md`:

```
## Style dials
- Density: 70 (operators scan many orders at once)
- Motion: 20 (used all day; motion must not slow work)
- Character: 35 (the brand shows in colour, not in type)
```

Each value carries its reason. When the user changes a dial, change the tokens that the tables above name
and nothing else, then run `audit`.
