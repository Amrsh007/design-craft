# 17 — Palette Sources: Nature, Eras, Regions, Artwork & Mood

Load this when the user names an era, a region, a landscape, a season, an artwork or a mood, or asks
for a palette "inspired by" something. It is step 1 of the workflow: choose where the colours come
from, then lock them as tokens (`02`) and audit them (`validate_ui.py`). Contrast, dark mode, CVD,
type and RTL rules stay in `02`, `07` and `15`; this file adds the source and the meaning.

## 1. Pick One Source
One of: a natural scene or biome (§3), an era or region (§4), an artwork or photo the user gives
(§2.1), or an emotional tone (§5). If the user gives none, pick one that fits the product, say which
in one line, and keep it for the whole product. Trace every token back to it.

**Which colour source wins.** Three tools can propose colours; one rule decides:
1. **The user's brand** (their tokens, `DESIGN.md`, a brand hex) always wins; the source then shapes
   structure and ornament only (`19 §1`).
2. **The chosen palette source**: an image the user gives (`image_palette.py`), else a heritage
   palette (`heritage_palette.py`), else a catalogue style picked on the board *as* the source.
3. **Sector-brief hues** (`sector_brief.py`, the "Sector norm" and other directions) are a reference
   for what the sector expects and which accents competitors use. They become the source only when
   the user picks that direction.

A catalogue style supplies structure (type, radii, spacing, motion, signature), never colour, unless it
was chosen as the source: `export_design_md.py --style <id> --heritage <palette>` (or `--brand`,
`--image`) keeps the style's structure and takes every colour role from the source.

## 2. From Source to Tokens
### 2.1 From a photo, painting or scene
1. Downscale to about 200 px and convert pixels to OKLab.
2. k-means++ with `k = 5–8`; weight clusters by pixel count; rank by area.
3. Keep nature's order: the largest, least saturated clusters become `--bg` / `--surface` (sky,
   ground, wall); the middle ones become text and neutrals; the smallest, most saturated cluster is the
   accent (the flower, the tile, the robe).
4. Push the text colour to OKLCH `L ≤ .25` (light mode) and the page to `L ≥ .95`, then solve contrast,
   never by eye.

`scripts/image_palette.py photo.png --format report` does all four steps (standard library for PNG,
Pillow for other formats; `--k 5–8`, `--seed` for a repeatable result), lists each cluster with its area
and role, completes the light and dark tokens the same way as §2.2, and `--format palette` prints an
entry you can add to `data/heritage-palettes.json`. Export straight from a picture with
`export_tokens.py --style <style> --image photo.png --mode light|dark --format compose` (or
`export_design_md.py --image`). A very small gold area may merge into a larger cluster; raise `--k`
to keep it.

### 2.2 From an era, region or mood
`scripts/heritage_palette.py <id>` completes a palette from `data/heritage-palettes.json` into the
design-craft token set (`--bg … --accent-ink`, status colours, a dark theme, plus `--accent-2` and
`--ornament`). A source colour that fails is darkened (lightened in dark mode) with its hue kept,
and the report lists each change. Export it like any style:
`scripts/export_tokens.py --style <style> --heritage <id> --mode light|dark --format compose`
(also `flutter`, `qss`, `swiftui`, `tailwind4`, `dtcg`, `css`) and
`scripts/export_design_md.py --heritage <id>` (no style needed; add `--style <style> --take type,shape`
to borrow only those parts of a catalogue style, never its product copy).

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
- Ready palettes for all eight biomes (`desert`, `mediterranean`, `rainforest`, `savanna`, `arctic`,
  `reef`, `alpine`, `volcanic`) and four seasons (`spring`, `summer`, `autumn`, `winter`) are in §4.
- **Structural colour** (butterfly, peacock, opal iridescence) is for brand moments only and never
  carries meaning.

## 4. The 36 Palettes (computed)
Light theme ratios are WCAG 2 against `--bg`; accent-fill ratios are the label on the fill; dark ink is
against the dark `--bg`, a tinted near-black inside the dark-canvas bound of `02 §3` (a source's saturated
dark, such as Bauhaus Prussian blue `#12355B`, is a field for one band or panel). Every row passes `validate_ui.check_contrast` in both themes. Regenerate after
any change: `python3 scripts/heritage_palette.py <id> --format report`. See all of them side by side,
with sample screens in light and dark, Arabic and English: https://amrsh007.github.io/design-craft/palettes.html (built in the
repository by `scripts/palette_gallery.py` through `build_showcase.py`).

| id | Source | bg / ink | accent fill (label) | accent-2 text | ornament (text on it) | dark bg / ink | 60/30/10 |
|---|---|---|---|---|---|---|---|
| `sand-sky` | Sand & Sky · رمل وسماء | `#F6F1E7` / `#22252A` 13.66 | `#2D6A8E` (5.89) | `#974D0E` 5.51 | `#D9A441` (8.59) | `#141E30` / `#F0EBE1` 14.05 | fits |
| `desert` | Desert · الصحراء | `#F6EEDF` / `#261E17` 14.22 | `#9A4A17` (6.24) | `#256593` 5.42 | `#D8B26A` (9.65) | `#1E1A16` / `#F2EADB` 14.46 | fits |
| `mediterranean` | Mediterranean · المتوسط | `#FAFCFC` / `#1A212C` 15.71 | `#1D5D9B` (6.79) | `#A8482B` 5.62 | `#8A8F3C` (5.59) | `#0F1C2B` / `#EAEBEB` 14.40 | fits |
| `rainforest` | Rainforest · الغابة المطيرة | `#EEF3EC` / `#14231B` 14.52 | `#1E6B3F` (6.50) | `#A8324A` 5.80 | `#E8B923` (10.48) | `#0C1A12` / `#E8EDE6` 15.09 | fits |
| `savanna` | Savanna · السافانا | `#F5EEDB` / `#262014` 13.96 | `#4D6B2A` (6.08) | `#7A4A26` 6.40 | `#D2A84A` (8.68) | `#1E1912` / `#F2EBD8` 14.67 | fits |
| `arctic` | Arctic · القطب الشمالي | `#F3F7FA` / `#16212B` 15.15 | `#1F5F8B` (6.84) | `#3E5468` 7.29 | `#A9D3E8` (12.11) | `#0E1621` / `#E8ECEF` 15.30 | fits |
| `reef` | Coral reef · الشعاب المرجانية | `#F1F8F7` / `#0E2326` 15.16 | `#0B6E73` (6.01) | `#B4473A` 5.00 | `#F08A73` (7.90) | `#0A1E26` / `#E6EDEC` 14.42 | fits |
| `alpine` | Alpine · جبال الألب | `#F5F7F6` / `#1B2023` 15.28 | `#2B5E45` (7.53) | `#2C5F86` 6.32 | `#C79A3E` (7.47) | `#121A17` / `#EAECEB` 14.92 | fits |
| `volcanic` | Volcanic · البركاني | `#EFEFEE` / `#1B1A1C` 15.07 | `#9C2F1C` (7.40) | `#3F4B57` 7.75 | `#E2C632` (11.37) | `#161517` / `#EBEBEA` 15.26 | fits |
| `trust-calm` | Trust & Calm · ثقة وهدوء | `#F5F7FA` / `#1F2430` 14.46 | `#1F5FA8` (6.44) | `#0F766E` 5.10 | `#1F5FA8` (6.44) | `#1A1D24` / `#E9EBEE` 14.12 | fits |
| `spring` | Spring · الربيع | `#F6F9F1` / `#1A261D` 14.74 | `#2F6E3A` (6.15) | `#A8436A` 5.37 | `#F3C6D3` (12.72) | `#141C16` / `#E9ECE5` 14.57 | fits |
| `summer` | Summer · الصيف | `#FFF8EC` / `#1F1A14` 16.36 | `#0B5FB0` (6.41) | `#B8321E` 5.66 | `#FFC22E` (11.97) | `#0E1A2A` / `#F1EADE` 14.64 | fits |
| `autumn` | Autumn · الخريف | `#F8F1E6` / `#2A1E16` 14.44 | `#A0341E` (6.99) | `#8A5A12` 5.27 | `#D99A2B` (7.92) | `#1E1612` / `#F1EADF` 14.91 | fits |
| `winter` | Winter · الشتاء | `#F2F4F7` / `#1A2029` 14.86 | `#2A5285` (7.94) | `#2F5E4E` 6.73 | `#B7C7D9` (11.21) | `#10151D` / `#E9EBEE` 15.33 | fits |
| `prehistoric-caves` | Prehistoric caves · رسوم الكهوف | `#EDE3D1` / `#1F1A17` 13.55 | `#8E2B1E` (8.35) | `#A94823` 4.54 | `#C8962E` (7.23) | `#221D1A` / `#F4EAD8` 13.99 | fits |
| `mesopotamia-levant` | Mesopotamia & Levant · بلاد الرافدين والشام | `#E9DCC3` / `#1E1B18` 12.64 | `#26428B` (9.40) | `#AB3922` 4.64 | `#D4A63A` (8.57) | `#151E30` / `#F7EAD0` 13.99 | fits |
| `ancient-egypt` | Ancient Egypt · مصر القديمة | `#EFE4C8` / `#1C1A17` 13.73 | `#1F4FA0` (7.82) | `#A8322A` 5.26 | `#E3B23C` (9.84) | `#0D202F` / `#F6EBCE` 13.99 | fits |
| `greco-roman-byzantine` | Greece, Rome & Byzantium · اليونان وروما وبيزنطة | `#F3F3F1` / `#1A1714` 16.06 | `#9E2B25` (7.43) | `#1F3A93` 9.07 | `#C9A44C` (8.18) | `#161C2F` / `#EBEBE9` 14.17 | fits |
| `safavid-persia` | Safavid Persia · فارس الصفوية | `#F5EEDC` / `#1E1B18` 14.81 | `#1B3F8B` (9.86) | `#B23A24` 5.15 | `#E0C060` (10.93) | `#0A111F` / `#F2EBD9` 15.87 | fits |
| `ottoman-iznik` | Ottoman Iznik · إزنيق العثمانية | `#F7F9FA` / `#1A2230` 15.12 | `#1F3C88` (10.19) | `#B5332A` 5.73 | `#C9A227` (7.98) | `#121826` / `#E9EBEC` 14.83 | breaks on purpose |
| `najd-asir` | Najd & Asir · نجد وعسير | `#FAF7F0` / `#1B1A1A` 16.23 | `#2A5DA8` (6.50) | `#B23B2E` 5.52 | `#E8B931` (10.50) | `#09121F` / `#EEEBE4` 15.78 | breaks on purpose |
| `india` | India · الهند | `#FBF6EC` / `#1C1A17` 16.12 | `#26306B` (12.23) | `#C52F1C` 5.13 | `#E3A72F` (9.05) | `#0E111D` / `#F0EBE1` 15.83 | fits |
| `china` | China · الصين | `#F3EBDD` / `#1F1B18` 14.44 | `#B02E1C` (6.45) | `#1E3F8A` 8.32 | `#E8B623` (10.25) | `#1D0C09` / `#F2EADC` 15.85 | fits |
| `japan-korea` | Japan & Korea · اليابان وكوريا | `#F4EFE4` / `#22201E` 14.16 | `#1F3A5F` (11.48) | `#B33A24` 5.16 | `#C9A24A` (8.05) | `#0C121A` / `#F0EBE0` 15.81 | fits |
| `sub-saharan-africa` | Sub-Saharan Africa · أفريقيا جنوب الصحراء | `#EFE6D6` / `#231B15` 13.69 | `#1E2F57` (13.13) | `#991E16` 6.65 | `#E0A526` (8.81) | `#0D111A` / `#F3EADA` 15.82 | breaks on purpose |
| `mesoamerica-andes` | Mesoamerica & Andes · أمريكا الوسطى والأنديز | `#F1E7D6` / `#1D1A1A` 14.11 | `#1F6F86` (5.71) | `#A3153A` 6.29 | `#73B7C7` (8.58) | `#071418` / `#F4EAD9` 15.70 | fits |
| `europe-medieval-baroque` | Medieval to Baroque Europe · أوروبا الوسيطة والباروك | `#F4EDE0` / `#2B221B` 13.39 | `#1E2F6B` (12.54) | `#A8302A` 5.78 | `#B8892A` (6.12) | `#141210` / `#F1EADD` 15.62 | fits |
| `bauhaus-modern` | Modern & Bauhaus · الحداثة والباوهاوس | `#F6F6F4` / `#111111` 17.45 | `#1F4E9C` (7.99) | `#B8231A` 5.89 | `#F7C600` (11.99) | `#111F30` / `#EBEBE9` 13.93 | breaks on purpose |
| `contemporary-digital` | Contemporary & digital · المعاصر والرقمي | `#F4F5F7` / `#1C1B1F` 15.70 | `#002FA7` (10.69) | `#B3261E` 5.99 | `#F6A21E` (9.30) | `#0B0B0F` / `#EAEBED` 16.47 | fits |
| `damascus-umayyad` | Umayyad Damascus · دمشق الأموية | `#F2F1EE` / `#1E1C1A` 15.04 | `#2F6B4F` (6.29) | `#23477A` 8.25 | `#C9A23F` (8.02) | `#1C1B19` / `#ECEBE8` 14.44 | fits |
| `andalusia-alhambra` | Al-Andalus: Alhambra · الأندلس: قصر الحمراء | `#F5EEDD` / `#2A1F17` 13.89 | `#23508F` (8.03) | `#3D6B3A` 5.40 | `#C9922E` (7.02) | `#21180F` / `#F2EBDA` 14.70 | fits |
| `mamluk-cairo` | Mamluk Cairo · القاهرة المملوكية | `#F2EADB` / `#1F1B17` 14.31 | `#1E3F7A` (10.26) | `#A3302A` 5.83 | `#C79A3A` (7.46) | `#141A2B` / `#F2EADB` 14.49 | fits |
| `ottoman-istanbul` | Ottoman Istanbul (court) · إسطنبول العثمانية (البلاط) | `#F6F7F7` / `#1E1D22` 15.60 | `#9B1B30` (8.10) | `#1F5A7A` 6.98 | `#C8A045` (7.88) | `#1A1417` / `#EAEBEB` 15.20 | fits |
| `maghreb-zellige` | Maghreb zellige · الزليج المغربي | `#FAFAF8` / `#1C2321` 15.32 | `#1F6B4E` (6.42) | `#24489A` 8.14 | `#D59B32` (7.88) | `#10201B` / `#EBEBE9` 14.14 | breaks on purpose |
| `sanaa-yemen` | Sana'a tower houses · بيوت صنعاء البرجية | `#F7F3EC` / `#2A1D17` 14.76 | `#8F3B24` (7.45) | `#2A5C9A` 6.13 | `#E0A526` (8.81) | `#22160F` / `#EFEBE4` 14.86 | breaks on purpose |
| `gulf-modern` | Modern Gulf · الخليج المعاصر | `#F5F0E6` / `#192123` 14.41 | `#0F5E63` (7.50) | `#3F6B35` 5.49 | `#BF9B4E` (7.37) | `#0F1E21` / `#F0EBE1` 14.39 | fits |

Source changes made by the solver (hue kept): Sand & Sky accent text `#2D6A8E → #29678A` on the
limestone surface and `--accent-2` `#9A4F12 → #974D0E`; cave ochre `#B5532F → #A94823`; carnelian
`#B3412A → #AB3922`; sindoor `#C8321F → #C52F1C`; Chinese ink wash `#6B6560 → #66605C`; bogolan brown
`#5C4A3B → #5A4839` and Africa ochre red `#A3291F → #991E16`. The rest, including all 19 places,
biomes and seasons added later, pass as found.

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
- **Umayyad Damascus:** ablaq black-and-white stripes as dividers; mosaic green for action, deep blue second, gold tesserae only behind dark text.
- **Al-Andalus (Alhambra):** carved-stucco ivory grounds, cedar-brown text, tile cobalt for action; garden green and ochre in dado-like borders.
- **Mamluk Cairo:** ablaq stone bands, enamelled-glass blue for action, red for one emphasis, gilt as thin ornament lines.
- **Ottoman Istanbul (court):** marble grounds, kaftan crimson for the one action, Bosphorus blue for links, gold for seals; errors need an icon and words.
- **Maghreb zellige:** white plaster, glazed green for action, cobalt second; honey and terracotta in star-pattern bands (breaks 60/30/10 in those bands).
- **Sana'a:** gypsum-white trim on burnt brick; brick red for action; qamariya glass colours only inside small arched panels (dense on purpose).
- **Modern Gulf:** sand and pearl grounds, deep sea teal for action, date-palm green second, gold in hairlines only.
- **Biomes and seasons:** each keeps its landscape's order: the calmest hue as ground, the strongest as the one action (`--format report` gives the line for each).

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
