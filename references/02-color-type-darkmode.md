# 02 — Color Systems, OKLCH, Dark Mode & Typography

## 1. Color Hierarchy (`60 / 30 / 10`) & Blur Test
Where the colours come from (nature, an era, a region, an artwork, a mood) is step 1 of the workflow: `17-palette-sources.md`. The split below is a **starting point**, not a law.
- **60% Dominant Neutral:** Canvas/page background (`0–25%` saturation).
- **30% Secondary Surface:** Cards, sidebars, elevated containers (`25–60%` saturation or stepped neutral).
- **10% Single Accent:** Primary CTA and active state ONLY (`60–100%` saturation).
- **Starting cap:** about **3 accent-filled elements** per screen. If an element is coloured but NOT clickable, strip its colour. Heritage palettes such as Iznik, kente or Bauhaus break this on purpose; keep their density to hero, cover and ornament areas. `validate_ui.py` only warns here (`DC-029`); record a deliberate break with `dc-ignore DC-029: <reason>`.
- **Blur Test:** Blur the entire screen heavily — you should see 3 calm flat zones, never scattered colored confetti.
- **Tinted Neutrals:** Mix `~4%` of the brand hue into grays (`#18181B` → tinted slate/warm stone) instead of dead `#808080` or pure `#000000` / `#FFFFFF`. This is about surfaces people read on; an app-icon tile may be pure black or white (`16-icon-banner-color.md §6`).
- **Two colours together:** people like a pair most when the hues are close and the **lightness** differs. Opposite hues make a figure stand out but are not liked more as a pair, so "complementary" is no reason to pick an accent. Evidence, and the rules for icons, logos and TV banners: `16-icon-banner-color.md`.

## 2. Semantic Roles & Status Colors (WCAG)
- **Text Contrast:** `≥ 4.5:1` for body (`≥ 7:1` AAA); `≥ 3:1` for large text (`≥ 24px` or `18.66px bold`), UI borders, icons, and focus rings.
- **APCA as a second opinion:** WCAG 2 ratios stay the rule, but they over-rate light text on dark. APCA (the WCAG 3 draft) reports lightness contrast `Lc`: aim for `|Lc| ≥ 75` on body text, `≥ 60` on other reading text, and keep anything under `60` to large or non-essential text. `validate_ui.py` prints the weakest `--ink`/`--muted` pair's `Lc`; dark-mode secondary text is where it usually falls short, so lift `--muted` there before shrinking it.
- **Quiet text is still text:** a third grey for tags, captions or placeholders (`--faint`, `--subtle`, `--placeholder`, `--text-tertiary`) needs 4.5:1 like any other text. `validate_ui.py` checks it whenever the file paints text with it (`color: var(--faint)`). If three greys can't all pass, drop to two: `--ink` and `--muted`, and let size or weight do the rest.
- **Lightest Safe Gray on White:** `#767676` (`4.54:1`); prefer `#6B6B6B` or darker for comfort. Avoid `#B0B0B0` / `#808080` for readable copy.
- **Never Rely on Color Alone (WCAG 1.4.1):** Status = **Color + Icon + Clear Label** (~8% of men have red-green color blindness).
- **Avoid Pure Primaries:**
  - Never `#FF0000` for errors → use calibrated crimson/coral (`#DC2626`, `#E5484D`, `#C81E1E`).
  - Never `#00FF00` for success → use deep emerald/green (`#15803D`, `#16A34A`, `#22C55E` on dark).
  - Never `#FFFF00` for warning with white text → use amber (`#D97706` / `#B45309`) or dark ink `#161513` on warm yellow (`#FED480`).
  - Never `#0000FF` for links → use refined blue (`#2563EB`, `#2E5BFF`, `#0060FC`).
- **Domain Sensitivity:** In medical/health apps, avoid alarming bright red for elevated metrics — use soft blush tint (`#FFEDEB`) with calm dark text.
- **Dual Brand Shades:** Keep a lighter tint for surface fills (`#E6DDFF`) and a darker shade for readable text (`#6440E0` at `6.27:1` on white).

## 3. Dark Mode Engineering
- **Canvas:** a tinted near-black, `oklch(0.14–0.24 L, chroma ≤ 0.04)`: neutral `#0B0D10`–`#121212` (L 0.16–0.18), or the
  palette's hue as a tint (`#141A2B` Mamluk night, `#111F30` Bauhaus). Below L 0.14, down to pure `#000000`, only for
  a deliberate OLED or noir look. A lighter or more saturated dark from the source (Prussian blue `#12355B`, dusk
  `#2B3A55`) is a colour field for one band, header or panel, never the page: the surface ladder needs the headroom
  and the ink its 7:1. `palette.py` and `heritage_palette.py` follow the bound; a heritage `dark_bg` outside it is
  moved inside with its hue kept, and the report says so.
- **Elevation via Surface Lightness + Hairlines:** Step surfaces (`#0F0F12 → #18181D → #222229`) with `1px` borders at `rgba(255,255,255, 0.08)` instead of heavy black drop shadows.
- **Desaturate Accents:** Reduce chroma by `20–30%` in dark mode so colors don't vibrate against dark surfaces.
- **Text Tiers:** Primary `87%` (off-white `#F2F2F0` / `#E5E7EB`, not blinding `#FFFFFF`), Secondary about `70%` (60% lands near APCA `Lc 50` on `#121212`, too faint for reading), Disabled `38%` for things nobody needs to read. Bake the tiers into solid tokens rather than opacity, so they keep their contrast on every surface.
- **Declare each theme where the validator can see it:** `[data-theme="dark"]`, a `.dark` class, `@media (prefers-color-scheme: dark) { :root { … } }` or `light-dark(light, dark)` values. `validate_ui.py` checks contrast once per theme, reads `hsl()`, `oklch()` and `oklab()`, and labels each failure with its theme.
- **Start from one colour:** with only a brand colour, `scripts/palette.py "#1F7A6D"` builds both themes: tinted neutrals, `--ink` at 7:1 and `Lc 90`, `--muted` at 4.5:1 and `Lc 63` on every surface, an accent with a label colour at `Lc 60`, and success, danger and warning text. It keeps the hue and moves only lightness, so the brand still reads as itself. Treat the output as a starting point and tune it by eye. For Flutter, Qt, Compose or SwiftUI, pass the same colour to `scripts/export_tokens.py --brand "#1F7A6D" --mode light|dark`; for a DESIGN.md, `scripts/export_design_md.py` takes the same two options.

## 4. Mud-Free Gradients (`OKLCH`)
- **Data colour:** no rainbow or jet ramp for sequential data (uneven lightness invents edges); use a perceptually uniform ramp that still reads in greyscale, never red against green at similar lightness, and name series on the chart rather than in a colour-only legend. Evidence and the one case for a rainbow: `references/15-research-notes.md`.
- Interpolate in `oklch` (`linear-gradient(in oklch, ...)`) so midpoints stay vibrant instead of turning muddy gray.
- Keep hue shift `≤ 60°` for calm surfaces and add `2–3%` subtle film grain/noise to eliminate color banding.

## 5. Modular Typography System
- **Scale Ratios (Base `16px`):** default `1.250` when nothing below points elsewhere.
  - `1.125` (Major Second): Dense dashboards / desktop tools (`13–14px` UI labels)
  - `1.200` (Minor Third): Mobile apps (`17pt` iOS body)
  - `1.250` (Major Third): Standard web (`16 / 20 / 25 / 31 / 39px`)
  - `1.333` (Perfect Fourth): Editorial / marketing / hero sites
  - `1.618` (golden ratio): an option for large display headings and marks only (for example `16 / 26 / 42px`), never for the UI scale.
- **Font Families & Roles:** Max **1–2 families** with strict roles (e.g., Display/Editorial Serif + Clean Sans, or Geometric Sans + Mono for metadata/numbers). Load with `display=swap`.
- **Context Rule for System Fonts & Inter:**
  - *Native iOS/Android & Dense SaaS Tools:* The platform system font (`system-ui`) or `Inter` is ideal when paired with strict type scale and tracking.
  - *Marketing, Landing Pages, Brand Sites:* Pick a characterful typeface matching the brand from open-licensed families (e.g., `Instrument Sans`, `Archivo + Instrument Serif`, `Fraunces`, `Sora`, `Outfit`, `Bricolage Grotesque`, `Plus Jakarta Sans`).
- **Line Height & Tracking:**
  - Headings: `line-height: 1.05–1.2`, negative tracking (`-0.02em` to `-0.05em`), `text-wrap: balance`.
  - Body: `line-height: 1.45–1.6` (Arabic: `1.65–1.8`), `max-width: 65ch` (`45–75` chars desktop, `35–45` mobile).
  - Eyebrows/Kickers are optional, never a default: use one only when it carries information the heading doesn't (a category, step or status), at most one per section, never above every heading (see `04` telltale #10). When used: 1–3 words, `10–12px`, uppercase with `letter-spacing: +0.08em to +0.20em` (Latin only; Arabic gets no caps or tracking, use weight or colour instead).
- **Shadows (Layered Elevation):** Replace single heavy `25%` black shadows with 2–3 layered shadows (tight contact + soft ambient, optionally tinted with surface/brand hue):
  ```css
  box-shadow: 0 1px 2px rgba(10,10,13,.06), 0 8px 24px -8px rgba(10,10,13,.12);
  ```
  Only apply shadows to elements that genuinely float above other layers.
