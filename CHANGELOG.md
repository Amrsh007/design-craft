# Changelog

## Unreleased

- **SwiftUI exports built on a Mac:** `tests/swiftui-macos` is a Swift package, and `scripts/swiftui_check.py` fills it with the same 107 themes in SwiftUI. A new CI job (`swiftui-macos`, on a GitHub macOS runner) builds it for macOS with warnings treated as errors, runs XCTest that draws a sample card with each theme through `ImageRenderer`, and builds it for iOS with `xcodebuild`. The package targets macOS 14, iOS 17 and tvOS 17, the versions that `Animation.smooth` / `.snappy` need.
- **Compose exports built as an Android app:** `tests/android-compose` is a small Jetpack Compose app, and `scripts/compose_check.py` fills it with every Compose theme the exporter makes (35 styles, and 36 heritage palettes in light and dark: 107 themes), each in its own package, plus a screen that renders a sample card with each one. A new CI job (`android-compose`) builds it with `assembleDebug` on every push and pull request, with Kotlin warnings treated as errors, and keeps the APK for 14 days. `export_tokens.py --format compose` takes `--package` for the file's Kotlin package line.
- **Palette source, step 1 of the workflow:** `references/17-palette-sources.md` picks where the colours come from (a natural scene, an era or region, an artwork, a mood), turns a photo into roles with k-means in OKLab, and adds local colour meanings, sacred imagery to leave alone and colour psychology with its limits. 17 palettes from prehistoric caves to Iznik, Najd and Bauhaus live in `data/heritage-palettes.json`.
- **Heritage palette tool:** `scripts/heritage_palette.py` completes a palette into the design-craft token set (plus `--accent-2` and `--ornament`), solves every text pair for WCAG and APCA in light and dark (lightness moved, hue kept, every change reported) and checks a planned colour mix with `--mix`. `export_tokens.py` and `export_design_md.py` take `--heritage <id>`, so the palettes export to all 8 formats.
- **Heritage proportion and ornament:** `references/18-heritage-proportion-ornament.md` gives proportion systems, layout archetypes (four quadrants, bands, field and border, strips, ma), icon languages, Islamic geometric construction on the 24 grid, texture and heritage motion moments.
- **Arabic size, measured:** Arabic is now set `1.05–1.20×` its Latin partner (was `1.05–1.15×`), starting at `1.10×` and tuned per font pair by matching Arabic body height to the Latin x-height. `scripts/arabic_size.py` reads `data/arabic-font-metrics.json` (16 Google Fonts pairs measured with fontTools) or measures your own files.
- **Motion per platform:** `references/03-motion-states-a11y.md` has one table per platform: Material 3 easing, springs and durations for Android and TV, SwiftUI springs for Apple, CSS curves for the web. Flutter and Compose exports add Material 3 easing; SwiftUI exports use `.smooth` and `.snappy`, with the style's curve kept as `brand`.
- **60/30/10 is a starting point:** new rule `DC-029` warns (never fails) when one region holds more than about 3 accent-filled elements; chart marks don't count, and a deliberate break takes `dc-ignore DC-029: <reason>`.
- **Arabic size check:** new rule `DC-030` warns when a declared Arabic scale (`:lang(ar)`, `[dir=rtl]`, `--ar-scale`) leaves `1.05–1.20`. The auditor now has 30 rules.
- **More palettes:** 19 more in `data/heritage-palettes.json` (36 in all): Umayyad Damascus, the Alhambra, Mamluk Cairo, Ottoman Istanbul, Maghreb zellige, Sana'a and the modern Gulf; eight biomes (desert, Mediterranean, rainforest, savanna, arctic, reef, alpine, volcanic); and four seasons. Every one passes in light and dark with its source colours unchanged.
- **Palette from a picture:** `scripts/image_palette.py` reads a PNG with the standard library (other formats through Pillow), clusters it with k-means++ in OKLab, gives roles by area and chroma, solves contrast in both themes and prints CSS, JSON, a report or a palette entry. `export_tokens.py` and `export_design_md.py` take `--image`.
- **Islamic geometry generator:** `scripts/geometry_svg.py` draws {n/k} stars for 6, 8, 10 and 12 points on the 24 grid and seamless tiles (4.8.8, 3.12.12 and 6.6.6 tilings) as SVG or a data-URI CSS rule; tile opacity outside 5–8% warns. Examples in `icons/geometry/`.
- **Gallery fixes from a real-browser check:** the contrast table now spans the card, so the dark column and the AA/AAA labels no longer hide behind a scrollbar (labels drop under the ratio below 560 px); each palette's rule line and 60/30/10 reason are in Arabic too (`rule_ar`, `breaks_60_30_10_ar`); the ornament strip shows only when a palette names an ornament colour; Arabic table headers use the UI font, since the mono face has no Arabic letters.
- **Gallery in the navigation:** every showcase page now has a Heritage Palettes tab (with the live palette count) next to Design Intelligence, and the gallery marks itself as the current page.
- **Palette gallery:** `showcase/palettes.html`, built by `scripts/palette_gallery.py`, shows every palette with its tokens, contrast and a sample screen in light and dark, Arabic and English, with filters by kind.
- **Fixes:** `heritage_palette.py` now loads on Python 3.10; Flutter exports declare radii as `double`, so `flutter analyze` passes; SwiftUI exports note that `.smooth` / `.snappy` need iOS 17.
- **Golden ratio is an option:** the default UI type scale is `1.25`; `1.618` is for large display headings and marks, and a golden content split is one choice among the heritage ratios.

- **Colours for app icons, logos and TV banners:** `references/16-icon-banner-color.md` gives nine rules for a quiet, premium look, the measurements and experiments behind them, the platform rules for Android TV banners and tvOS icons, and when to leave the rules. The rules are marked as design-craft's own conclusions; nothing in the evidence proves that a colour causes a feeling of luxury.
- **Measured icon data:** `data/icon-colors.json` holds the figures from 100 app-store icons in four groups, 14 coloured pairs and 48 TV banners. Numbers only, no pictures. `sitedb.py validate` checks its schema and recomputes every OKLCH and contrast value from the hex pair.
- **Pair checker:** `scripts/icon_colors.py` checks a ground, a logo colour and the logo's further tones against the rules. Only contrast under 3:1 fails; the rest warns. `--list` prints the measured pairs, for study.
- **Research notes:** `references/15-research-notes.md` gains a table on colour pairs and brand status that says for each source whether it was read whole, as a summary or as an abstract, and names the sources that could not be opened.
- **Clearer colour advice:** `references/02-color-type-darkmode.md` now says why opposite hues are no reason to pick an accent and that its rule against pure black and white is about reading surfaces, not icon tiles. The app-icon examples use a ground that passes the new rules.

## 1.7.0

- **Live browser & CSS site measurements (57 → 104 of 118 sites measured):** added `scripts/dbkit/measure_live.py` and opened previously unmeasured / script-rendered sites in the browser to measure real colour palettes, WCAG contrast, typography (including Arabic fonts such as `Al Jazeera New` and `DIN Next LT Arabic`), spacing, border radii, shadows, motion, breakpoints, and accessibility signals for 47 additional sites — including Al Jazeera Arabic (`aljazeera-net`), Apple, Stripe, Revolut, Tesla, SpaceX, Windy, The New York Times, ClinicalTrials.gov, Webb Space Telescope, Louvre, Museum of Islamic Art Qatar, British Museum, WHO, Pfizer, ESPN, Formula 1, NBA, Premier League, USAGov, MIT, Coursera, CERN, arXiv, NASA, and ESA. Unreached `registry` sites dropped from 8 to 2 (`Foster + Partners` Cloudflare 403 and `Olympics` Akamai 403, honestly recorded with zero bypass).
- **Redesigned 6-pillar Showcase & Complete Overview Catalog (`showcase/index.html`):** replaced the 12-tab clipping navigation strip with 6 clear top-level pillars (`Overview & Catalog`, `Style Systems (35)`, `Arabic-First (4)`, `Pattern Library (11)`, `Design Intelligence (118)`, `Generator`) plus category sub-tabs on `systems.html` and the 7 category pages. `Overview` now surfaces every feature in one visual directory, embeds the interactive Multi-Page Design Generator (`#generator`) directly on the page, features the 4 Arabic-first products, adds category filter chips for the 35 systems, and includes a complete quick-reference component map.
- **Unified Arabic-First Product Demos (`showcase/arabic/index.html`):** matched the exact card, filter bar, engineering spec line, swatch, and 4-button action layout (`Open Live Demo`, `Tab`, `CSS`, `JSON`) of the Style Systems tabs, removed the redundant sub-tab strip, upgraded Dukkan store product artwork icons, fixed bilingual landmark labels, and synced live iframe previews across language and light/dark toggles.
- **Intelligence & preview polish:** added `npm` vs `Live browser CSS` source filters on `intelligence/systems.html`, displayed measured colour strips on `reports.html`, fixed horizontal overflow clipping the `Confidence` column on report cards, fixed `#anchor` scroll offset under the sticky header, eliminated generator preview tab clipping, and updated `SKILL.md`, `README.md`, `platforms/cursor-rule.mdc`, and `references/13-site-database.md`.

## 1.6.0

- **Unified showcase shell and theme (`scripts/showcase_shell.py`):** every page across `showcase/`, `showcase/arabic/index.html`, `showcase/library/` (11 pages) and `showcase/intelligence/` (12 pages) now shares one architectural theme (`#F6F6F4` / `#0E0E10` surfaces, `#1F7A6D` / `#4FC3B0` accent, `[DC]` frosted header, dashed drafting rails, 2-column hero and stat strip) and syncs language (`dc-lang` / `?lang=`) and theme (`dc-theme` / `?theme=`) without flash.
- **Scrollable primary and secondary tab bars:** horizontal tab strips (`nav.cat-bar`, `nav.sub-bar` and demo `.page-tabs`) now scroll smoothly with the mouse wheel, click-and-drag, `‹` / `›` 44px step buttons, keyboard arrows and touch swipe, with edge fade masks and automatic active-tab centring in both LTR and RTL.
- **Live Arabic-first showcase hub and RTL polish:** `showcase/arabic/index.html` now renders live scaled `<iframe>` previews, modal inspection, `<bdi dir="ltr">` hex swatches and RTL audit rules; fixed duplicate `هـ` in Hijri runtime dates and localized comparison enums.
- **Validator and mobile field zoom fix:** `DC-028` now also catches `<16px` field text declared through CSS `font:` shorthand; fixed `.search-input` and `.field` across the showcase and all 35 multi-page demos so every page scores 100/100 under `--strict`; removed vendor-specific plugin artifacts and added a permanent hygiene rule.
- **Review fixes:** BBC's type families were missed (template literals) and its colour harmony was claimed with no colours; both fixed, and `sitedb.py validate` now rejects labels that have no measurement behind them (#25).
- **18 more sites (118 in all):** 11 newly measured design systems from less obvious public sources: GC Design System (Canada), DSFR (France), the Scottish Government, GOV.IE, Nav and Skatteetaten (Norway), British Columbia, the UK Office for National Statistics, the World Food Programme, the DHIS2 health platform and Decathlon's open Vitamin system. USAGov and six museums and libraries, including the Museum of Islamic Art in Doha and the Bibliotheca Alexandrina, have their home page structure (#27).
- **Sharper measurement:** colours kept as separate channel variables now resolve; status colours are the strong hue, not a pale tint, grey text or a token named for another hue; page background and borders skip status tokens; a measured site with an unread page no longer stops the report; showcase counts come from the data (#27).
- **Research notes:** `references/15-research-notes.md` cites eight sources read for it, from a Nature Communications paper and WCAG 2.2 to a Leiden PhD thesis on Arabic legibility, with where they disagree and what design-craft does with each (#28).
- **Cross-sector ideas:** `sector_brief.py --remix culture,sports` or `--seed 7` adds three patterns that real sites in other sectors use and the chosen sector does not, repeatable by seed (#28).

## 1.5.0

- **Site design database:** 100 real websites in 14 sectors with sources and Arabic and English notes; tokens measured from 46 published design-system packages pinned by version and sha512; home page structure for 46 more; 8 recorded as unavailable with the reason. Every value carries `Verified`, `Measured`, `Inferred` or `Unavailable`, and scores count only the points that could be checked. JSON Schemas, a SQLite index and `scripts/sitedb.py` with validate, search, compare, rank, sector, icons, export, report, measure and link checks, checked in CI (#21).
- **Icons by subject area:** 109 more Lucide icons (277 in all) and 18 subject areas with Arabic and English names; `icons.py list --domain` and `icons.py domains`; a subject filter in the icon gallery (#22).
- **Sector brief:** `scripts/sector_brief.py` turns a request into sector references, shared measured traits, guidance and three original directions kept at least 20° from every reference accent, with an HTML preview that passes the auditor (#22).
- **Optional captures:** `scripts/capture_site.py` (Playwright if installed) reads robots.txt first and writes only to the ignored `local-captures/` (#22).
- **Design intelligence pages:** 12 pages in `showcase/intelligence/` cover 17 sections: directory, industries, design systems, colour, type, geometry, components, icons, motion, six galleries, a comparison tool and 100 site reports (#23).
- **Docs:** `references/13-site-database.md`, `references/14-sector-intelligence.md`, README sections in English and Arabic.

## 1.4.0

- **Native overlays:** the showcase viewer and the demo spec drawer are native `<dialog>` elements, and a new pattern page shows a confirm dialog, a `popover` menu, a side sheet and a `<details>` accordion with no library (#13).
- **Dark theme extraction:** `extract_tokens.py` reads `prefers-color-scheme`, `[data-theme]`, `.dark` and `light-dark()` colours as a separate dark theme (#14).
- **Brand colour exports:** `export_tokens.py` and `export_design_md.py` take `--brand` and `--mode light|dark` and build the colours with `palette.py` (#16, #18).
- **Six new validator rules:**
  - DC-023: full-height panels use `dvh` (#15).
  - DC-024 to DC-027: field labels, heading order, image `alt` and dialog names (#17).
  - DC-028: field text is 16px or more on phones (#19).

## 1.3.0

- Dark-mode secondary text contrast lifted, and quiet text tokens checked (#9).
- Contrast is checked per theme, and modern colour syntax is read (#10).
- `palette.py` builds checked light and dark tokens from one brand colour (#11).
- Native CSS reference: what the browser now does without a script (#12).

## 1.2.0

- Validator score and APCA contrast note (#5).
- Token extraction, with the `brief` and `extract` commands (#6).
- Platform conventions, a TV pattern page and three new commands (#7).
- Style dials for density, motion and character (#8).

## 1.1.0

- Measured accessibility checks, font loading and board rules (#1).
- DESIGN.md export, CI, token precedence and store-review screens (#2).
- Arabic and RTL reference, Lucide icons with RTL flags, RTL checks and four Arabic-first demos (#3).
- Icons, validator tooling, platform exports, pattern library, review commands and evals (#4).
