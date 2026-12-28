# 08 — Icon System: UI Icons, App Icons & Favicons

One icon language per product. Mixed sets, emoji and stretched glyphs are the fastest way to make a screen look assembled rather than designed.

## 1. The bundled set
- **Source:** `icons/lucide/` is a 277-icon subset of [Lucide](https://lucide.dev) (ISC licence, `icons/LICENSE-lucide.txt`). 24×24 grid, 2px stroke, round caps and joins, `fill="none"`, `stroke="currentColor"`.
- **Find:** `python3 scripts/icons.py search <word>` takes English or Arabic keywords (`search سلة`). `list --category <name>` lists a group.
- **Inline:** `python3 scripts/icons.py svg <name> --size 20` prints one-line markup. Add `--label "…"` only when the icon is the control's only content.
- **Browse:** `showcase/library/icons.html` has search, copy-SVG and an RTL preview.
- **Missing icon:** take it from the same Lucide release; never mix in a second set for one glyph.

## 2. Sizes and stroke
| Size | Use | Stroke |
|---|---|---|
| `12px` | Inline in captions, badges | `2` (thicken to `2.5` only if it fades on low-DPI screens) |
| `16px` | Dense tables, desktop menus, inputs | `2` |
| `20px` | Default UI: buttons, list rows, nav items | `2` |
| `24px` | Mobile tab bars, toolbars | `2` |
| `32px+` | Empty states, onboarding, settings headers | `1.5`, so large glyphs don't look heavy |

- **Constant visual weight:** the stroke steps down only at 32px+, as above; never mix stroke widths at the same size on one screen.
- **Optical size:** the icon box equals `1lh` of the text beside it (`20px` icon beside `15/20` body). Align with `vertical-align: -0.2em` or a flex row with `align-items: center`.
- **Never scale with `transform`** to change size: it scales the stroke too. Change `width`/`height` only.

## 3. Colour and state
- Icons inherit `currentColor`, so they follow the text colour, the theme and forced-colours mode.
- Non-decorative icons need `3:1` contrast against their background (WCAG 1.4.11).
- Active nav: same glyph with the accent colour **and** a second cue (label weight, pill, indicator bar). Colour alone fails colour-blind users.
- Filled variants for "on" states only where the set ships them; don't fake a fill by setting `fill` on an outline icon.

## 4. Accessibility
- **Decorative** (beside a visible label): `aria-hidden="true"` and no title. This is the default from `icons.py`.
- **Icon-only button:** the label goes on the button (`aria-label="Search"`), or use `--label` so the SVG gets `role="img"` and `aria-label`. Add a tooltip on hover/focus for desktop.
- **Tap target:** the icon can be 20px, the button around it is `44px` (`24px` is the hard floor).

## 5. RTL
- `icons/manifest.json` marks the icons that flip in RTL with `"rtl": "mirror"` (32 today; `validate_ui.py --skill` reports the count): arrows, chevrons, send, reply, undo/redo, log-in/out, list indents. `icons.py` adds `class="icon--mirror"` to them.
- One rule flips them: `[dir="rtl"] .icon--mirror { transform: scaleX(-1); }`.
- Pick the glyph for left-to-right ("next" = `arrow-right`); the rule flips it, so never pre-flip for Arabic.
- **Never mirror:** clocks, checkmarks, play/pause/skip media controls, search, logos, charts' time axis icons. See `07-arabic-rtl.md §6`.

## 6. App icons and favicons
- **Master:** one `1024×1024` SVG. Keep the mark inside the centre `~68%` so OS masks never clip it.
- **Colour:** choose the ground and the logo colour with `16-icon-banner-color.md`, then check the pair: `python3 scripts/icon_colors.py "#043342" "#EAF4F8"`.
- **Kit:** `python3 scripts/app_icon_kit.py --svg mark.svg --bg "#043342" --out icon-kit/` writes `favicon.svg`, `icon-maskable.svg`, `site.webmanifest` and the `<head>` tags. With `cairosvg` installed it also writes `favicon-32.png`, `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png` and `icon-maskable-512.png`; without it, it prints the sizes still needed.
- **Maskable:** Android crops to a circle or squircle inside an `80%` safe zone; the kit scales the mark to 60% on a full-bleed background.
- **Test at 16px:** if the mark doesn't read at favicon size, simplify it or use a single letter; don't shrink a detailed logo.
- **Never** ship a library icon (Lucide or any other) as the app icon or brand mark.
