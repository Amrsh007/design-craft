# 17 — Palette Sources: Nature, Eras, Regions, Artwork & Mood

Load this when the user names an era, a region, a landscape, a season, an artwork or a mood, or asks
for a palette "inspired by" something. It is step 1 of the workflow: choose where the colours come
from, then lock them as tokens (`02`) and audit them (`validate_ui.py`). Contrast, dark mode, CVD,
type and RTL rules stay in `02`, `07` and `15`; this file adds the source and the meaning.

## 1. Pick One Source
One of: a natural scene or biome (§3), an era or region (§4), an artwork or photo the user gives
(§2.1), or an emotional tone (§5). If the user gives none, pick one that fits the product, say which
in one line, and keep it for the whole product. Trace every token back to it.

## 2. From Source to Tokens
### 2.1 From a photo, painting or scene
1. Downscale to about 200 px and convert pixels to OKLab.
2. k-means++ with `k = 5–8`; weight clusters by pixel count; rank by area.
3. Keep nature's order: the largest, least saturated clusters become `--bg` / `--surface` (sky,
   ground, wall); the middle ones become text and neutrals; the smallest, most saturated cluster is the
   accent (the flower, the tile, the robe).
4. Push the text colour to OKLCH `L ≤ .25` (light mode) and the page to `L ≥ .95`, then solve contrast
   with `scripts/palette.py` (one colour) or by hand, never by eye.

### 2.2 From an era, region or mood
`scripts/heritage_palette.py <id>` completes a palette from `data/heritage-palettes.json` into the
design-craft token set (`--bg … --accent-ink`, status colours, a dark theme, plus `--accent-2` and
`--ornament`). A source colour that fails is darkened (lightened in dark mode) with its hue kept,
and the report lists each change. Export it like any style:
`scripts/export_tokens.py --style <style> --heritage <id> --mode light|dark --format compose`
(also `flutter`, `qss`, `swiftui`, `tailwind4`, `dtcg`, `css`) and
`scripts/export_design_md.py --style <style> --heritage <id>`.

### 2.3 Roles, not colours
- Every colour gets one fixed job, as Egyptian painters and Forbidden City roof tiles did: page,
  surface, ink, secondary ink, one accent, at most one **precious** highlight (gold, yellow, turquoise),
  status colours.
- **Precious colours** (gold, yellow, turquoise, light ochre, pink) fail as text on light grounds.
  Use them as fills behind dark text (`--ornament` + `--ornament-ink`) or as ornament. Gold that fails
  on parchment often passes on a dark ground (`#B8892A`: 2.71 on vellum, 5.92 on `#141210`).
- Historical pigment colours are approximations: grinding, binder, age and lighting change them. Treat
  the hex as a starting point and let contrast win.
- **Ramps:** define in OKLCH. One lightness ladder for every hue keeps steps comparable:
  `50 .97 · 100 .93 · 200 .87 · 300 .79 · 400 .70 · 500 .61 · 600 .53 · 700 .45 · 800 .37 · 900 .29 · 950 .22`,
  with chroma lower at both ends. White text usually passes AA from step 600 and AAA from 700; verify.
- **Wide gamut:** ship the sRGB value, and a higher-chroma value inside `@media (color-gamut: p3)` for
  brand fills, never for text pairs you have not re-checked.

### 2.4 60/30/10 is a starting point
Ground : secondary : accent `60/30/10` mirrors sky and ground, vegetation and buildings, flower. Start
there. Iznik tile fields, kente cloth, Asir painted walls and Bauhaus posters break it on purpose; when
you follow them, keep the dense colour to hero, onboarding, covers and ornament, and keep reading
screens calm. Checks only warn: `heritage_palette.py <id> --mix 50,30,20` and validator rule `DC-029`
(more than about 3 accent fills in one region). Accept a deliberate break with
`dc-ignore DC-029: <reason>`.

## 3. Nature: Light, Biomes, Seasons
- **Light:** light mode is daylight (about 6500 K, neutral). Golden hour (about 3000–3500 K) for warm,
  hospitable products; blue hour for dark mode and calm. **Aerial perspective** is depth: far layers
  lighter, cooler and less saturated, near layers higher in contrast. Use it for elevation and focus.
- **Biomes:** desert = sand, ochre, sky blue; Mediterranean = whitewash, terracotta, olive, sea blue;
  rainforest = deep greens with small saturated accents; savanna = straw gold, umber, acacia green;
  arctic = blue-whites and greys; reef = teal and coral; alpine = granite, snow, pine; volcanic =
  basalt, oxide red, sulphur yellow.
- **Seasons:** swap accents by season, as Japanese practice does: spring pale greens and pinks, summer
  saturated, autumn ochres and reds, winter greys and blues.
- **Structural colour** (butterfly, peacock, opal iridescence) is for brand moments only and never
  carries meaning.

## 4. Era & Region Palettes (computed)
Light theme ratios are WCAG 2 against `--bg`; accent-fill ratios are the label on the fill; dark ink is
against the dark `--bg`. Every row passes `validate_ui.check_contrast` in both themes. Regenerate after
any change: `python3 scripts/heritage_palette.py <id> --format report`.

| id | Source | bg / ink | accent fill (label) | accent-2 text | ornament (text on it) | dark bg / ink | 60/30/10 |
|---|---|---|---|---|---|---|---|
| `sand-sky` | Sand & Sky · رمل وسماء | `#F6F1E7` / `#22252A` 13.66 | `#2D6A8E` (5.89) | `#974D0E` 5.51 | `#D9A441` (8.59) | `#2B3A55` / `#F4EFE5` 9.96 | fits |
| `trust-calm` | Trust & Calm · ثقة وهدوء | `#FAFAF7` / `#1F2430` 14.84 | `#1F5FA8` (6.44) | `#0F766E` 5.23 | `#1F5FA8` (6.44) | `#1A1D24` / `#EBEBE8` 14.12 | fits |
| `prehistoric-caves` | Prehistoric caves · رسوم الكهوف | `#EDE3D1` / `#1F1A17` 13.55 | `#8E2B1E` (8.35) | `#A94823` 4.54 | `#C8962E` (7.23) | `#2B2522` / `#F4EAD8` 12.66 | fits |
| `mesopotamia-levant` | Mesopotamia & Levant · بلاد الرافدين والشام | `#E9DCC3` / `#1E1B18` 12.64 | `#26428B` (9.40) | `#AB3922` 4.64 | `#D4A63A` (8.57) | `#14213D` / `#F7EAD0` 13.41 | fits |
| `ancient-egypt` | Ancient Egypt · مصر القديمة | `#EFE4C8` / `#1C1A17` 13.73 | `#1F4FA0` (7.82) | `#A8322A` 5.26 | `#E3B23C` (9.84) | `#0F2A3F` / `#F6EBCE` 12.43 | fits |
| `greco-roman-byzantine` | Greece, Rome & Byzantium · اليونان وروما وبيزنطة | `#F2EEE6` / `#1A1714` 15.42 | `#9E2B25` (7.43) | `#1F3A93` 8.70 | `#C9A44C` (8.18) | `#141B33` / `#EFEBE3` 14.31 | fits |
| `safavid-persia` | Safavid Persia · فارس الصفوية | `#F5EEDC` / `#1E1B18` 14.81 | `#1B3F8B` (9.86) | `#B23A24` 5.15 | `#E0C060` (10.93) | `#0A111F` / `#F2EBD9` 15.87 | fits |
| `ottoman-iznik` | Ottoman Iznik · إزنيق العثمانية | `#F7F5EF` / `#1A2230` 14.64 | `#1F3C88` (10.19) | `#B5332A` 5.55 | `#C9A227` (7.98) | `#121826` / `#EDEBE5` 14.87 | breaks on purpose |
| `najd-asir` | Najd & Asir · نجد وعسير | `#FAF7F0` / `#1B1A1A` 16.23 | `#2A5DA8` (6.50) | `#B23B2E` 5.52 | `#E8B931` (10.50) | `#09121F` / `#EEEBE4` 15.78 | breaks on purpose |
| `india` | India · الهند | `#FBF6EC` / `#1C1A17` 16.12 | `#26306B` (12.23) | `#C52F1C` 5.13 | `#E3A72F` (9.05) | `#0E111D` / `#F0EBE1` 15.83 | fits |
| `china` | China · الصين | `#F3EBDD` / `#1F1B18` 14.44 | `#B02E1C` (6.45) | `#1E3F8A` 8.32 | `#E8B623` (10.25) | `#1D0C09` / `#F2EADC` 15.85 | fits |
| `japan-korea` | Japan & Korea · اليابان وكوريا | `#F4EFE4` / `#22201E` 14.16 | `#1F3A5F` (11.48) | `#B33A24` 5.16 | `#C9A24A` (8.05) | `#0C121A` / `#F0EBE0` 15.81 | fits |
| `sub-saharan-africa` | Sub-Saharan Africa · أفريقيا جنوب الصحراء | `#EFE6D6` / `#231B15` 13.69 | `#1E2F57` (13.13) | `#991E16` 6.65 | `#E0A526` (8.81) | `#0D111A` / `#F3EADA` 15.82 | breaks on purpose |
| `mesoamerica-andes` | Mesoamerica & Andes · أمريكا الوسطى والأنديز | `#F1E7D6` / `#1D1A1A` 14.11 | `#1F6F86` (5.71) | `#A3153A` 6.29 | `#73B7C7` (8.58) | `#071418` / `#F4EAD9` 15.70 | fits |
| `europe-medieval-baroque` | Medieval to Baroque Europe · أوروبا الوسيطة والباروك | `#F4EDE0` / `#2B221B` 13.39 | `#1E2F6B` (12.54) | `#A8302A` 5.78 | `#B8892A` (6.12) | `#141210` / `#F1EADD` 15.62 | fits |
| `bauhaus-modern` | Modern & Bauhaus · الحداثة والباوهاوس | `#F5F3EE` / `#111111` 17.03 | `#1F4E9C` (7.99) | `#B8231A` 5.75 | `#F7C600` (11.99) | `#12355B` / `#EDEBE6` 10.45 | breaks on purpose |
| `contemporary-digital` | Contemporary & digital · المعاصر والرقمي | `#F0EEE9` / `#1C1B1F` 14.77 | `#002FA7` (10.69) | `#B3261E` 5.64 | `#F6A21E` (9.30) | `#0B0B0F` / `#EDEBE6` 16.49 | fits |

Source changes made by the solver (hue kept): Sand & Sky accent text `#2D6A8E → #29678A` on the
limestone surface and `--accent-2` `#9A4F12 → #974D0E`; cave ochre `#B5532F → #A94823`; carnelian
`#B3412A → #AB3922`; sindoor `#C8321F → #C52F1C`; Chinese ink wash `#6B6560 → #66605C`; bogolan brown
`#5C4A3B → #5A4839` and Africa ochre red `#A3291F → #991E16`. The rest pass as found.

Key rule per source (`--format report` prints it with the numbers):
- **Caves:** red, black and white earths only; hand-drawn line icons; 2–4% stone grain.
- **Mesopotamia & Levant:** horizontal bands (Standard of Ur); spacing in 12s; Tyrian purple `#66023C` for premium only.
- **Egypt:** one meaning per colour; 18-unit grid; flat silhouette icons with a dark outline.
- **Greece, Rome & Byzantium:** ratios 1:2, 2:3, 3:4; inscriptional capitals for display only; one gold touch.
- **Safavid Persia:** four-part garden around a central medallion; turquoise `#2FA4A9` only behind dark text (white on it is 3.00).
- **Ottoman Iznik:** cobalt and turquoise on white frit; bole red small; sage `#3E6B4A` as the quiet second colour.
- **Najd & Asir:** triangle borders and two-tone stripes as dividers; yellow only behind black text.
- **India:** mandala directions for categories; Jaipur pink `#D9897A` never for text (white on it 2.69).
- **China:** five-step ink neutrals; red means luck and "up" in Chinese locales, so errors need icon and words.
- **Japan & Korea:** generous empty space (ma); 1:2 tatami grid; layered edges.
- **Sub-Saharan Africa:** kente-strip grid at several scales; symbols only with their documented meanings.
- **Mesoamerica & Andes:** square tocapu icon grid; centre plus four quadrants for dashboards.
- **Medieval–Baroque Europe:** one primary action per screen, like a single vanishing point; spotlight focus.
- **Bauhaus:** 12-column grid; primary blocks; judge each colour in its setting (Albers).
- **Contemporary:** seed colour with a fixed fallback; colour only the primary on glass.

## 5. Meaning, Culture & Mood
- **Meaning is local.** White is mourning in China and Japan; green carries Islam and paradise in the
  Arab world; red is luck in China and danger in the West; saffron is sacred in India. Check the
  market before giving a colour a job, and never let colour alone say "error" where red means luck.
- **Sacred and ceremonial imagery is not decoration.** Don't use Navajo sandpaintings, royal or funeral
  African motifs, or religious calligraphy (Quranic verses) as filler or texture.
- **Perception is relative.** Simultaneous contrast and the Bezold effect change a colour by its
  neighbours: test colours in place, on the real surface, at the real size.
- **Arousal:** warm, saturated colours raise it; cool, desaturated ones calm. Blue and teal read as
  trust and calm, red as urgency. Colour-emotion research is early and many findings are weak: A/B
  test, don't assert, and say so when you justify a palette by mood.
- **Large soft fields of one colour set a mood** (Goethe, Kandinsky, Rothko): use them for onboarding,
  empty states and hero areas, never for dense data.
- Status and charts stay CVD-safe whatever the source: colour + icon + label (`02 §2`), blue vs orange
  or a uniform ramp (`02 §4`, `15`).

## 6. Checklist
1. The source is named and every token traces back to it.
2. One job per colour; precious colours never as small text.
3. `heritage_palette.py` or `palette.py` report attached, and `validate_ui.py` passes.
4. 60/30/10 kept, or broken on purpose with the reason recorded (`dc-ignore DC-029: …`).
5. Colour meanings checked for the market; no sacred imagery as decoration.
