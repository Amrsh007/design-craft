<div align="center">

# Design Craft (`design-craft`)

**A complete UI/UX design engineering skill for AI agents — with 35 original multi-page design systems (175 live pages), 4 native Arabic-first product demos, an interactive 4-page design generator, an 11-page pattern library, 277 RTL-aware Lucide icons, 8 export formats (7 token formats from `export_tokens.py`: CSS, W3C DTCG, Tailwind 4, Flutter, Qt QSS, Compose, SwiftUI; plus `DESIGN.md` from `export_design_md.py`), a design intelligence database of 118 real websites across 14 sectors (104 measured from locked npm packages and live browser stylesheets), 12 workflow commands, 36 palettes traced to nature, seasons, eras and regions, a photo-to-palette tool, an Islamic geometry SVG generator, and a deterministic 38-rule UI auditor with a signature step against AI sameness.**

[**Live Showcase & Complete Catalog**](https://amrsh007.github.io/design-craft/) · [English](#why-design-craft) · [Screenshots](#visual-showcase) · [Installation](#installation) · [العربية](#arabic)

`35 systems · 175 pages` · `4 Arabic-first apps` · `11 pattern pages` · `277 icons` · `118 sites (104 measured)` · `12 commands` · `36 heritage palettes` · `36 audit rules` · `8 export formats` · `English LTR + Arabic RTL` · `MIT License`

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/showcase-hero-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/showcase-hero-light.png" />
  <img src="docs/screenshots/showcase-hero-light.png" alt="The design-craft Style Library in light and dark themes" width="100%" />
</picture>

<sub><em>The <code>design-craft</code> Style Library, built with the skill's own rules. <a href="https://amrsh007.github.io/design-craft/">Open the live showcase</a> or <code>showcase/index.html</code> locally.</em></sub>

</div>

---

> **Original work.** Every design system, token set, demo page, screenshot and script in this repository was written for `design-craft`. Fonts named in the systems are open-licensed families or the platform's own system font. The open-licensed ones load from the Google Fonts CDN with `display=swap`, so offline pages fall back to the system fonts in each stack. No external images, videos or media are used. The site database in `data/` keeps only URLs, our own descriptions and numbers measured from locked npm design-system packages (pinned by version, sha512 and licence in `data/sources/packages.lock.json`) and live browser stylesheets (recorded with sha256 digests and retrieval dates); it stores no third-party screenshots, logos, icons, fonts or images.

---

## Visual Showcase

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/screenshots/generator.png" alt="Multi-Page Design Generator and Token Exporter" width="100%" />
      <br />
      <strong>Multi-Page Design Generator &amp; Token Exporter</strong><br />
      <sub>Build a 4-page navigable starter from any of the 35 systems and export it as HTML, CSS <code>:root</code> tokens, a Tailwind config or design-token JSON.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/screenshots/demo-mobile-app.png" alt="Sky Pulse, a multi-page mobile app system" width="100%" />
      <br />
      <strong>Multi-Page Mobile App Systems (5 Live Screens)</strong><br />
      <sub>Home, Explore, Analytics, Checkout and Specs, with 44px tap targets, one accent colour, concentric radii and WCAG AA contrast.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/screenshots/demo-arabic-rtl.png" alt="Arabic RTL fintech multi-page system" width="100%" />
      <br />
      <strong>First-Class Arabic RTL &amp; English LTR</strong><br />
      <sub>Every page switches fully between Arabic and English, with logical CSS (<code>margin-inline</code>, <code>inset-inline</code>), a live spec drawer and tabular numerals.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/screenshots/showcase-hero-dark.png" alt="The Style Library in dark mode" width="100%" />
      <br />
      <strong>Light &amp; Dark by Tokens</strong><br />
      <sub>Each system ships semantic tokens for its mode; the hub pages and demos switch themes without a single raw colour outside <code>:root</code>.</sub>
    </td>
  </tr>
</table>

---

## How It Works

```mermaid
flowchart LR
    U[User UI Request] --> G{SKILL.md Gate<br/>350 words}
    G -->|Trivial CSS / Copy Edit| S[Fast Skip<br/>0 Extra Files Read]
    G -->|New UI or Full Redesign| D[Load Domain Rules +<br/>Optical Math & Tokens]
    D --> B[Generate HTML Direction Board<br/>scripts/generate_design_board.py]
    B --> I[Build Multi-Page UI<br/>RTL/LTR · Light/Dark · States]
    I --> V[Deterministic Audit Gate<br/>scripts/validate_ui.py]
    V -->|0 Hex Leaks · 0 AI Slop| R[Production-Ready Output]
```

---

## Why `design-craft`?

Most AI design skills are one long prompt of style opinions. `design-craft` keeps a small core in context and loads its detailed rules only when a task needs them, then checks the result with a script:

| Capability | Typical prompt-only skill | `design-craft` |
|---|---|---|
| **Core context cost** | 1,500–4,000+ words every turn | **`350`-word** core + **`38`-word** activation gate + an explicit skip rule |
| **Live interactive systems** | Text descriptions only | **35 multi-page HTML systems (`175` live pages)** |
| **Concrete rules** | Adjectives ("clean", "modern") | Concentric radii, 4/8pt grids, 60/30/10 palettes, motion timings, tap targets, WCAG contrast |
| **Pre-code exploration** | Jumps straight into one UI | **HTML redesign direction board** ranked against the product brief |
| **Deterministic verification** | None | **`scripts/validate_ui.py`** catches raw hex leaks, emoji icons, missing focus/motion/hover guards, WCAG contrast failures in the colour tokens, checked per theme (`[data-theme]`, `.dark`, `prefers-color-scheme` and `light-dark()`, in hex, rgb, hsl or oklch), quiet text tokens like `--faint` included when they colour text (with an APCA `Lc` note for the weakest text pair), and the colour each text element actually gets against its nearest background, tap targets under 44px (physical or logical sizes, `var()` tokens and padding read; screen-reader-only helpers skipped), and on Arabic pages physical left/right properties, tracking or caps on Arabic text and mirrored containers |
| **Bilingual RTL/LTR** | English only or broken RTL | **English LTR and Arabic RTL** on every page and demo, plus an Arabic reference (bidi isolation, digits, Hijri dates, Arabic fonts, mirroring, forms) and 4 Arabic-first demos |
| **Icons** | Emoji or "use any icon library" | **277 Lucide icons (ISC)** in 18 subject areas with Arabic keywords and an RTL mirror flag per icon, plus `scripts/icons.py`; colour rules for app icons, logos and TV banners drawn from 100 measured icons, with a checker (`scripts/icon_colors.py`) |
| **Exports** | Copy-paste snippets | **CSS `:root`, W3C design tokens, Tailwind 4 `@theme`, Flutter `ThemeData`, Qt/PySide6 QSS, Jetpack Compose, SwiftUI, `DESIGN.md`, multi-page HTML** |
| **Patterns** | Generic advice | **Pattern library:** six screen states, nine common screens, 12 landing shapes, device frames, a store-screenshot template, charts, desktop density and a TV screen with arrow-key focus, Arabic first, plus platform targets for iOS, Android, Windows, macOS, web and TV, and three style dials (density, motion, character) that map to tokens |
| **Workflow** | One prompt | **Twelve commands** (brief, extract, adapt, clarify, heuristic, critique, audit, polish, harden, stress, quieter, bolder), a check after every HTML/CSS edit, a GitHub Action with SARIF output, and fixed eval briefs |

---

## Installation

`design-craft` is model-agnostic: any agent that can read files uses `SKILL.md` and loads `references/` on demand, and any chat model can run it from a system prompt.

| Platform | Setup |
|---|---|
| **Agent skills CLI** | `npx skills add Amrsh007/design-craft` |
| **Light package** | `python3 scripts/package_skill.py` writes `dist/design-craft-skill.zip` (about 1.3 MB): only what an agent needs at run time, with the pattern pages (`showcase/library/`) but without the rest of the showcase site, tests or build caches; `--check` runs the core tools and `validate_ui.py --skill` (score 100) from the unpacked copy |
| **Antigravity** | Copy this folder to `~/.gemini/config/skills/design-craft` |
| **OpenAI Codex** | Copy this folder to `~/.codex/skills/design-craft` |
| **Cursor** | Copy `platforms/cursor-rule.mdc` to `.cursor/rules/design-craft.mdc` |
| **ChatGPT / Gemini** | Paste `platforms/system-prompt-en.md` or `platforms/system-prompt-ar.md` into the custom instructions |
| **Any other agent or model** | Point it at `SKILL.md` in this folder, or paste a system prompt from `platforms/` |

---

## Quick CLI Commands

```bash
# 1) Generate an HTML redesign direction board
#    (--brief ranks the 35 systems for the product; --styles pins exact system IDs)
python3 scripts/generate_design_board.py --title "Sample Wallet" --brief "Arabic personal finance wallet" --category apps --lang en --out board.html

# 2) Audit any generated HTML/CSS file against the design-craft guardrails
python3 scripts/validate_ui.py --ui board.html

# 3) Audit the skill, the showcase pages, the 35 demos and the Arabic demos
python3 scripts/validate_ui.py --all

# 4) Rebuild the showcase (8 category pages, the generator, the 35 demos and the Arabic demos)
python3 scripts/build_showcase.py

# 5) Export a palette or a chosen style as DESIGN.md for coding agents (light and dark together)
python3 scripts/export_design_md.py --list
python3 scripts/export_design_md.py --heritage mamluk-cairo --lang ar --out DESIGN.md
python3 scripts/export_design_md.py --style ember-paper --out DESIGN.md
python3 scripts/export_design_md.py --brand "#1F7A6D" --style ember-paper --take type,shape --out DESIGN.md
# optional, needs npm and a network: npx @google/design.md lint DESIGN.md

# 6) Find an icon (English or Arabic) and print inline SVG with the RTL class
python3 scripts/icons.py search cart
python3 scripts/icons.py svg shopping-cart --size 20 --label "السلة"

# 7) Export a style's tokens for another platform
#    (flutter, qss, compose, swiftui, tailwind4, dtcg, css)
python3 scripts/export_tokens.py --style ember-paper --format flutter --out lib/theme.dart
python3 scripts/export_tokens.py --style ember-paper --format qss --out app.qss
# ...or keep a style's type, radii and motion but use your own brand colour, one file per mode
python3 scripts/export_tokens.py --style ember-paper --brand "#1F7A6D" --mode dark --format flutter --out lib/theme_dark.dart
# ...Compose into your app's package; CI builds every Compose export in a real Android app
python3 scripts/export_tokens.py --style ember-paper --format compose --package com.example.app.ui.theme --out app/src/main/java/com/example/app/ui/theme/Theme.kt
python3 scripts/compose_check.py && gradle -p tests/android-compose assembleDebug   # JDK 17 + Android SDK 35
# ...and SwiftUI: CI builds every SwiftUI export for macOS and iOS and draws each one in a test
python3 scripts/swiftui_check.py && swift test --package-path tests/swiftui-macos  # macOS 14 + Xcode 16

# 8) Search the 35 styles in Arabic or English, or draw three at random
python3 scripts/query_styles.py "متجر هادئ"
python3 scripts/query_styles.py --random 3 --seed 7

# 9) Make favicons, a maskable icon and a web manifest from one SVG
python3 scripts/app_icon_kit.py --svg logo.svg --bg "#043342" --out icons/ --name "My App"

# 10) CI-friendly audit output, and rule-by-rule docs
python3 scripts/validate_ui.py --ui src/ --format sarif --output design.sarif --strict
python3 scripts/validate_ui.py --rules

# 11) Start a redesign from the styles a product already has: roles, drift, off-grid spacing,
#     and the dark theme's roles kept apart (prefers-color-scheme, data-theme, .dark, light-dark())
python3 scripts/extract_tokens.py src/styles/
python3 scripts/extract_tokens.py src/ --format design-md --out DESIGN.md

# 12) No palette yet: light and dark tokens from one brand colour, every text pair solved for
#     WCAG and APCA (hue kept, only lightness moved), then checked by the validator
python3 scripts/palette.py "#1F7A6D"
python3 scripts/palette.py "oklch(0.55 0.15 250)" --scheme media --format report

# 12b) A palette traced to nature, an era or a region: completed into tokens, every pair solved,
#      then exported like any style; check a planned colour mix (60/30/10 only warns)
python3 scripts/heritage_palette.py --list
python3 scripts/heritage_palette.py ottoman-iznik --format report
python3 scripts/heritage_palette.py sand-sky --mix 50,30,20
python3 scripts/export_tokens.py --style ember-paper --heritage ottoman-iznik --mode dark --format compose

# 12b+) From a photo or painting (PNG with the standard library; other formats need Pillow)
python3 scripts/image_palette.py photo.png --format report
python3 scripts/export_tokens.py --style ember-paper --image photo.png --mode light --format flutter

# 12b++) Islamic geometric stars (24 grid) and seamless background tiles (5-8% opacity)
python3 scripts/geometry_svg.py star --points 8 --out star-8.svg
python3 scripts/geometry_svg.py tile --points 12 --lattice hex --color "#1F3C88" --opacity 0.06 --format css

# 12c) How much larger to set Arabic than its Latin partner (1.05-1.20, default 1.10)
python3 scripts/arabic_size.py --list
python3 scripts/arabic_size.py --arabic Cairo --latin Inter
python3 scripts/arabic_size.py --measure Cairo.ttf Inter.ttf   # needs fontTools

# 13) Real-site references: search, compare and rank the site database
python3 scripts/sitedb.py validate
python3 scripts/sitedb.py search --sector health --geometry soft
python3 scripts/sitedb.py search --brief "تطبيق مواعيد مستشفى"
python3 scripts/sitedb.py compare nhs va-gov
python3 scripts/sitedb.py sector space

# 14) From a request to three original directions, using the sector's measured references
python3 scripts/sector_brief.py "hospital appointment booking app"
python3 scripts/sector_brief.py "تطبيق لنادي كرة قدم" --lang ar --html brief.html

# 15) Icons by subject area (18 areas, Arabic and English names)
python3 scripts/icons.py domains
python3 scripts/icons.py list --domain medical

# 16) Check the ground and logo colours of an app icon, a logo or a TV banner
python3 scripts/icon_colors.py "#043342" "#EAF4F8"
python3 scripts/icon_colors.py "#0B0B0D" "#C9A866" --tone "#947943"   # a gold logo with a darker fold
python3 scripts/icon_colors.py --list                                 # the measured pairs, for study
```

A finding you mean to keep can be silenced in the file with a reason, for example
`<!-- dc-ignore DC-012: desktop pointer density -->`. An ignore without a reason is not honoured.
Every report ends with a 0–100 score (100 minus 15 per failure and 4 per warning), and `--format json`
adds it per file, so a pull request can show whether a change made the UI better or worse.

When the skill is installed elsewhere, run the scripts from its folder, e.g. `python3 ~/.gemini/config/skills/design-craft/scripts/validate_ui.py --all` (on Windows use `py`). Python 3.10 or newer, standard library only. Two steps use an optional package when it is installed: PNG sizes in `app_icon_kit.py` (`cairosvg`) and the in-browser check `render_check.py` (Playwright). Without them those steps are skipped, never required.

---

## Pattern Library, Commands and CI

- **Pattern library** (`showcase/library/`, rules in `references/09-patterns-screens.md`): screen states, common screens (sign-in, onboarding, paywall, settings, data table, form, command palette, notifications, checkout), 12 landing-page shapes, device frames, a 1320×2868 store-screenshot template with `?export=ar|en`, colour-blind-safe charts, desktop patterns, native overlays (`<dialog>`, `popover` and `<details>` with no library), a TV screen you can drive with the arrow keys (rules in `references/10-platform-conventions.md`) and the icon gallery.
- **Style dials** (`references/11-style-dials.md`): density, motion and character from 0 to 100 in `PRODUCT.md`, each mapped to the exact tokens it changes, so "calmer" or "bolder" becomes a checkable change.
- **Native CSS first** (`references/12-modern-css.md`): what the browser now does without a script (container queries, `:has()`, `<dialog>`, popovers, anchor positioning, view transitions, scroll-driven animation, `field-sizing`), each with its Baseline status from December 2026 and a fallback.
- **Review commands** (`commands/`): `brief` writes `PRODUCT.md` from what the project shows, `extract` turns existing CSS into draft tokens, light and dark (`scripts/extract_tokens.py`), `adapt` carries a design to another platform, `clarify` rewrites UI copy in Arabic and English, `heuristic` walks Nielsen's ten heuristics, `critique` scores five axes, `audit` lists P0–P2, `polish`, `harden`, `stress` (worst-case Arabic and English data from `templates/stress-data.json`), `quieter` and `bolder`. They read `PRODUCT.md` first (`templates/product-md-template.md`).
- **After-edit check** (`hooks/`): in agents that support edit hooks, every HTML or CSS file the agent writes is audited and the findings go straight back to it. `hooks/hooks.json` is a template, because the agent runs the command from your project folder: `python3 scripts/install_hooks.py` fills in this folder's absolute path (print, `--write SETTINGS.json` or `--in-place`; see `hooks/README.md`).
- **GitHub Action** (`action.yml`):

```yaml
- uses: actions/checkout@v4
- uses: Amrsh007/design-craft@main
  with:
    path: src
    strict: "true"
```

- **Evals** (`evals/`): eight fixed briefs, three in Arabic, and `run_eval.py`, which scores output built with and without the skill using the validator.

---

## Site Design Database and Design Intelligence

- **118 real websites in 14 sectors** (`data/sites/`): sports, media, health, industry, engineering, science, earth science, space, technology, finance, education, government, commerce and culture, each with sources, a reason it was picked in Arabic and English, and its public design system when it has one.
- **How deep each one goes, said plainly:** **104 are measured** (**57** from their published npm design-system packages at a locked sha512 version + **47** measured directly from their live browser stylesheets with sha256 digests, including Al Jazeera Arabic, Apple, Stripe, Revolut, Tesla, SpaceX, Windy, NYTimes, ClinicalTrials.gov, Webb Telescope, Louvre, Museum of Islamic Art Qatar, British Museum, WHO, ESPN, Formula 1, NBA, Premier League, USAGov, MIT, CERN, arXiv, NASA, and ESA); **12** have their home page structure verified only; and **2** remain blocked by server anti-bot walls (`Foster + Partners` Cloudflare 403 and `Olympics` Akamai 403) and say so plainly. Nothing was guessed and no block or CAPTCHA was bypassed.
- **Confidence on every value:** `Verified`, `Measured`, `Inferred` or `Unavailable`. Scores use the weights from the brief, but visual quality, UX and performance need a live review, so a site is scored only on the points that could be checked and never gets a made-up total out of 100.
- **`scripts/sitedb.py`** (standard library): `validate`, `build` (SQLite index), `search` with 14 filters and nearest-colour search, `show`, `compare`, `rank`, `sector`, `icons`, `export`, `report`, `measure` and `check-links`. Method and limits: [`references/13-site-database.md`](references/13-site-database.md).
- **`scripts/sector_brief.py`**: reads a request in Arabic or English, picks the sector, lists the best references, sums up what their measured systems share, and builds three original directions whose brand hues stay at least 20° away from every reference accent, with light and dark tokens that pass the auditor. Add `--remix culture,sports` to borrow patterns that real sites in other sectors use and this one does not, or `--seed 7` to pick the donor sectors at random, repeatably. Workflow: [`references/14-sector-intelligence.md`](references/14-sector-intelligence.md).
- **Redesigned 6-Pillar Showcase & Design Intelligence (`showcase/`):** `index.html` is a complete master catalog and directory linking every system, Arabic-first demo, pattern page, icon gallery, intelligence explorer, CLI tool and embedded Multi-Page Generator; `showcase/intelligence/` adds 12 static pages (directory, 14 industries, measured systems filterable by `npm` vs `Live browser CSS`, colour/type/geometry/component/motion explorers, 6 original sector galleries, side-by-side compare, and 118 site reports).
- **Palette sources** (`references/17-palette-sources.md`, `references/18-heritage-proportion-ornament.md`): step 1 of the workflow picks where the colours come from (a natural scene, an era or region, an artwork, a mood). 36 palettes (prehistoric caves to Iznik, Umayyad Damascus, the Alhambra, Mamluk Cairo, zellige, Sana'a, Najd, the modern Gulf and Bauhaus, plus eight biomes and four seasons) live in `data/heritage-palettes.json` and side by side in `showcase/palettes.html`; `scripts/image_palette.py` builds one from a photo; `scripts/heritage_palette.py` completes each into the full token set with every pair solved for WCAG and APCA (hue kept) and exports it to all 8 formats through `export_tokens.py --heritage`. Also: local colour meanings, sacred imagery to leave alone, heritage proportions and layouts, Islamic geometric construction with a star and tile generator (`scripts/geometry_svg.py`, examples in `icons/geometry/`) and texture. 60/30/10 is a starting point: `DC-029` and `--mix` only warn.
- **Arabic size from measured fonts** (`scripts/arabic_size.py`, `data/arabic-font-metrics.json`): Arabic is set 1.05–1.20× its Latin partner, starting at 1.10× and tuned per pair by matching Arabic body height to the Latin x-height, measured for 16 Google Fonts pairs; `DC-030` warns when a declared scale leaves the range or a bare `:lang(ar)` rule in `em` compounds it per nesting level.
- **Icon, logo and TV-banner colours** (`references/16-icon-banner-color.md`): nine rules for a quiet, premium look, drawn from 100 measured app-store icons, 48 TV banners (`data/icon-colors.json`, numbers only) and published experiments on colour pairs. The rules are marked as our conclusions, with the limits of the evidence and the cases where a product should leave them.
- **Optional local captures:** `scripts/capture_site.py` uses Playwright when it is installed, reads robots.txt first and writes only to the ignored `local-captures/` folder.

---

## Pairing with `vibe-kit`

[`vibe-kit`](https://github.com/Amrsh007/vibe-kit) is a companion skill for app engineering, security, AI cost, store review and launch. With both installed, `design-craft` owns visual design and exports the chosen style as `DESIGN.md`; `vibe-kit` reads that file and keeps only its store-review UI gates and motion limits.

---

<details>
<summary><strong>Repository Structure</strong></summary>

```text
design-craft/
├── SKILL.md                             # 350-word core + 38-word activation description
├── CHANGELOG.md                         # Release history
├── action.yml                           # Reusable GitHub Action with SARIF 2.1.0 output
├── docs/screenshots/                    # Screenshots of the showcase and demos
├── references/
│   ├── 01-geometry-optical-math.md      # Concentric radii, 4/8pt grids, optical offsets, RTL basics
│   ├── 02-color-type-darkmode.md        # 60/30/10, tinted neutrals, OKLCH, WCAG, typography
│   ├── 03-motion-states-a11y.md         # Curves, springs, full state matrix, touch & a11y
│   ├── 04-de-ai-audit-checklist.md      # AI-slop telltales, P0–P2 audit, stress tests
│   ├── 05-domains-apps-web-desktop-icons.md
│   ├── 06-style-systems-index.md        # Index of the 35 original style systems
│   ├── 07-arabic-rtl.md                 # Bidi, digits, Hijri dates, Arabic type, mirroring, forms, stress data
│   ├── 08-icon-system.md                # Icon sizes, optical alignment, RTL mirroring, app icon kits
│   ├── 09-patterns-screens.md           # Screen states, 9 common screens, 12 landing shapes, charts
│   ├── 10-platform-conventions.md       # iOS, Android, Windows, macOS, web and TV conventions
│   ├── 11-style-dials.md                # Density, motion and character dials (0–100) mapped to tokens
│   ├── 12-modern-css.md                 # Native browser UI & CSS features with Baseline support and fallbacks
│   ├── 13-site-database.md              # The site database: method, confidence, scores, sitedb commands
│   ├── 14-sector-intelligence.md        # From a request to sector references and original directions
│   ├── 15-research-notes.md             # Papers and niche sources on data colour, colour pairs, Arabic reading, line length, targets
│   ├── 16-icon-banner-color.md          # Colours for app icons, logos and TV banners: rules, measurements, research, limits
│   ├── 17-palette-sources.md            # Palettes from nature, eras, regions, artwork and mood; meaning; 17 computed palettes
│   ├── 18-heritage-proportion-ornament.md # Heritage proportions, layout archetypes, icon languages, geometric ornament, texture
│   └── catalog-data.json                # Tokens and engineering specs of the 35 systems
├── showcase/                            # Static HTML showcase, 6-pillar navigation & unified theme
│   ├── index.html                       # Master Overview & Complete Catalog Hub + embedded Generator
│   ├── systems.html + 7 category pages  # All 35 Style Systems with category sub-tabs
│   ├── generator.html                   # Standalone 4-page design generator & token exporter
│   ├── demos/*.html                     # 35 multi-page interactive systems (175 live pages)
│   ├── arabic/*.html                    # Unified Arabic-first gallery + 4 native RTL demos
│   ├── library/*.html                   # 11 pattern library pages: states, screens, landing, frames, TV, 277 icons
│   └── intelligence/*.html              # 12 design intelligence pages: 118 sites (104 measured), explorers, reports
├── data/
│   ├── sites/<sector>/*.json            # 118 sites with sources and analysis depth
│   ├── measurements/*.json              # Tokens measured for 104 sites (57 npm locked + 47 live browser CSS)
│   ├── pages/*.json                     # Home page structure of 72 sites (live-browser verified or block noted)
│   ├── sources/                         # Measured packages and their lock file (version, sha512, licence)
│   ├── schema/*.schema.json             # JSON Schemas for sites, measurements, pages and captures
│   ├── taxonomy.json, sectors.json      # Sectors, confidence labels, 18 icon subject areas, sector guidance
│   ├── icon-colors.json                 # Ground and logo colours measured on real app icons and TV banners
│   └── reports/                         # Generated coverage and score tables
├── icons/
│   ├── lucide/*.svg                     # 277 Lucide icons (ISC licence in LICENSE-lucide.txt)
│   └── manifest.json                    # Category, subject areas, EN/AR keywords and RTL mirror flag per icon
├── commands/                            # 12 focused review & workflow commands (brief, extract, adapt, audit…)
├── hooks/                               # Post-edit HTML/CSS validator hook (install: scripts/install_hooks.py)
├── evals/                               # 8 fixed bilingual briefs and A/B eval runner
├── scripts/
│   ├── build_showcase.py + showcase_shell.py # Unified showcase shell, scrollable tabs and page builder
│   ├── full_demos.py                    # Writes the 35 multi-page demos
│   ├── arabic_demos.py                  # Writes the Arabic-first hub and 4 product demos
│   ├── library_pages.py + library_patterns.py # Writes showcase/library/
│   ├── intelligence_pages.py            # Writes showcase/intelligence/
│   ├── icons.py + app_icon_kit.py       # Icon search, inline SVG, favicons & maskable app icon kit
│   ├── icon_colors.py                   # Checks an icon, logo or TV-banner colour pair against reference 16
│   ├── palette.py + extract_tokens.py   # WCAG/APCA palette solver & CSS light/dark token extractor
│   ├── heritage_palette.py              # Heritage palettes (data/heritage-palettes.json) to checked tokens, 60/30/10 mix check
│   ├── image_palette.py                 # Photo or painting to a checked palette (OKLab k-means++, area-ranked roles)
│   ├── geometry_svg.py                  # Islamic geometric stars (6/8/10/12) on the 24 grid and seamless tiles
│   ├── palette_gallery.py               # Writes showcase/palettes.html: every palette, light and dark, Arabic and English
│   ├── arabic_size.py                   # Arabic-to-Latin size from measured letter heights (data/arabic-font-metrics.json)
│   ├── export_tokens.py + export_design_md.py # Multi-platform token & DESIGN.md exporters
│   ├── query_styles.py + generate_design_board.py # Style search & redesign direction boards
│   ├── sitedb.py + dbkit/               # Site database: validate, search, compare, rank, measure, report
│   ├── sector_brief.py                  # Sector references, remix patterns and three original directions
│   ├── capture_site.py + render_check.py # Optional Playwright local captures & browser audit
│   ├── font_links.py                    # Google Fonts links for the generated pages; CLI: families in, <link> tags out
│   └── validate_ui.py                   # Deterministic 38-rule UI + skill + hygiene auditor
├── templates/                           # Bilingual deliverable templates, PRODUCT.md, DESIGN.md & stress data
├── platforms/                           # Cursor rule + tool-less ChatGPT/Gemini system prompts
└── .github/workflows/
    ├── validate.yml                     # Validator, unit tests, sitedb, showcase freshness & DESIGN.md lint
    └── pages.yml                        # Deploys showcase/ to GitHub Pages on every push to main
```

</details>

---

<div id="arabic" dir="rtl">

## نبذة بالعربية (`design-craft`)

مهارة لهندسة تصميم الواجهات تعمل مع أي نموذج أو وكيل ذكاء اصطناعي: وكلاء البرمجة (`Antigravity`, `Codex`, `Cursor` وغيرها) ومنصات الدردشة (`ChatGPT`, `Gemini` وغيرها)، وكل ما فيها عمل أصلي مكتوب لها (**رخصة MIT**).

**المعرض المباشر:** [https://amrsh007.github.io/design-craft/](https://amrsh007.github.io/design-craft/)

- **نواة خفيفة (`SKILL.md`):** `350` كلمة فقط، تتفعّل تلقائياً لمهام التصميم الكامل وإعادة التصميم وتتخطّى التعديلات الصغيرة، مع دعم كامل للعربية (`RTL`) والإنجليزية (`LTR`).
- **35 نظام تصميم أصلي متعدد الصفحات (`175` صفحة تفاعلية):** تطبيقات الجوال والمواقع ولوحات التحكم وبرامج سطح المكتب والمكوّنات والهويات والأيقونات والحركة، مع تصدير فوري لمتغيرات `CSS` ورموز التصميم `JSON` وإعدادات `Tailwind`.
- **أدوات حتمية:** مولّد لوحات مقارنة لإعادة التصميم (`scripts/generate_design_board.py`) وسكربت فحص للواجهات (`scripts/validate_ui.py`) يكشف الألوان الخام خارج `:root` وأيقونات الإيموجي وغياب حالات التركيز وتقليل الحركة، ويقيس تباين ألوان الـ tokens حسب WCAG وأهداف اللمس الأصغر من 44px.
- **مرجع عربي كامل (`references/07-arabic-rtl.md`):** عزل الأرقام والرموز اللاتينية داخل النص العربي، الأرقام الغربية والهندية، التاريخ الهجري، الخطوط العربية المفتوحة ونسب أحجامها، ما يُعكس وما لا يُعكس، النماذج والبحث، وبيانات اختبار عربية. والفاحص يكشف تلقائياً `left`/`right` وتباعد الأحرف والأحرف الكبيرة على النص العربي.
- **4 نماذج عربية أولاً (`showcase/arabic/`):** لوحة تحكم اشتراكات، خدمة حكومية لتجديد الهوية، متجر، وتطبيق مواقيت صلاة وأذكار بالأرقام الهندية.
- **معرض مُعاد تصميمه بـ6 أقسام واضحة وفهرس شامل (`showcase/`):** صفحة `Overview` (`index.html`) تعرض الآن خريطة مرئية لكل محتويات المهارة (الأنظمة الـ35، النماذج العربية الـ4، مكتبة الأنماط والـ277 أيقونة، ذكاء التصميم لـ118 موقعاً، الأوامر الـ12 والفاحص، وجدول الفهرس الكامل) بالإضافة إلى **مولّد التصاميم مدمجاً مباشرة داخل الصفحة** (ومتاحاً بملء الشاشة). وتبويب النماذج العربية (`showcase/arabic/`) يطابق تنسيق باقي التبويبات بالكامل (شريط بحث وتصفية، بطاقات معاينة حيّة، وأزرار معاينة وتبويب وCSS وJSON).
- **قاعدة بيانات تصميم لـ118 موقعاً حقيقياً في 14 قطاعاً (`data/`):** **104 مواقع مقيسة بالكامل** (57 من حزم أنظمة تصميمها على npm بنسخ مقفلة + 47 من ملفات CSS الحية للمواقع بعد فتحها بالمتصفح بما فيها **الجزيرة نت** وApple وStripe وRevolut وTesla وSpaceX وWindy وNYTimes وClinicalTrials وWebb وLouvre وMIA Qatar وBritish Museum وWHO وESPN وFormula 1 وNBA وPremier League وUSAGov وMIT وCERN)، و12 موقعاً ببنية الصفحة الرئيسية فقط، وموقعان محجوبان بحماية خادم (`Foster + Partners` و`Olympics`) وموثّقان بصدق دون تجاوز. الأداة `scripts/sitedb.py` تبحث وتقارن وترتب (`references/13-site-database.md`).
- **موجز القطاع (`scripts/sector_brief.py`):** تكتب طلبك بالعربية أو الإنجليزية فيحدد القطاع ويختار المراجع ويلخّص ما تشترك فيه، ثم يبني ثلاثة اتجاهات أصلية بألوان بعيدة عن ألوان المراجع وناجحة في الفحص (`references/14-sector-intelligence.md`). ومع `--remix` أو `--seed` يقترح أنماطاً من قطاعات أخرى لم يستخدمها قطاعك، مع المواقع التي تستخدمها. وملف `references/15-research-notes.md` يجمع أبحاثاً ومصادر أقل شهرة عن ألوان البيانات والقراءة العربية وطول السطر وحجم الأزرار. وصفحات `showcase/intelligence/` تعرض الدليل والمستكشفات والمعارض والتقارير.
- **أيقونات:** `277` أيقونة من `Lucide` في 18 مجالاً (رخصة `ISC`) بكلمات بحث عربية وإنجليزية وعلامة لكل أيقونة تقول هل تُعكس في الواجهة العربية، مع `scripts/icons.py`.
- **ألوان الأيقونة والشعار وبانر التلفاز (`references/16-icon-banner-color.md`):** تسع قواعد لمظهر هادئ وفاخر، مستنتجة من قياس 100 أيقونة حقيقية و48 بانر تلفاز ومن تجارب منشورة عن أزواج الألوان، مع حدود الدليل ومتى تخالف القواعد، وأداة فحص (`scripts/icon_colors.py`). القواعد استنتاجنا، ولا تثبت أن لوناً معيناً يسبب الإحساس بالفخامة.
- **تصدير `DESIGN.md`:** يحوّل النمط المختار إلى ملف `DESIGN.md` بصيغة Google القابلة للفحص (`scripts/export_design_md.py`) ليبقى مرجع الرموز ثابتاً بين الجلسات، ومع `--brand` و`--mode` تُبنى ألوانه من لون علامتك للوضع الفاتح أو الداكن.
- **مكتبة أنماط (`showcase/library/`):** حالات الشاشة الست، شاشات شائعة (دخول، تعريف، اشتراك، إعدادات، جدول، نموذج، لوحة أوامر، إشعارات، دفع)، 12 شكلاً لصفحات الهبوط، إطارات أجهزة، قالب لقطات متجر بمقاس 1320×2868، رسوم بيانية بألوان آمنة لعمى الألوان، أنماط سطح المكتب، نوافذ وقوائم أصلية بـ dialog وpopover وdetails دون مكتبة، وشاشة تلفاز تتنقل فيها بالأسهم مع مقاسات كل منصة في `references/10-platform-conventions.md`.
- **مفاتيح الأسلوب:** الكثافة والحركة والشخصية من 0 إلى 100 في `PRODUCT.md`، وكل قيمة تقابلها رموز محددة (`references/11-style-dials.md`).
- **CSS الحديث أولاً:** مرجع لما يفعله المتصفح اليوم دون JavaScript (استعلامات الحاويات و`:has()` و`<dialog>` والنوافذ المنبثقة وتثبيت العناصر وانتقالات الصفحات والحركة المرتبطة بالتمرير)، مع حالة الدعم في ديسمبر 2026 وبديل لكل ميزة (`references/12-modern-css.md`).
- **مصدر الباليت من الطبيعة والحقب والمناطق (`references/17-palette-sources.md`):** الخطوة الأولى في سير العمل: تختار مصدراً واحداً للألوان (مشهد طبيعي، حقبة أو منطقة، عمل فني، مزاج). 36 باليتاً من رسوم الكهوف إلى إزنيق ودمشق الأموية والحمراء والقاهرة المملوكية والزليج وصنعاء ونجد والخليج والباوهاوس، مع ثماني بيئات طبيعية وأربعة فصول، ومعرض يعرضها كلها (`showcase/palettes.html`) وأداة تستخرج الباليت من صورة (`scripts/image_palette.py`)، يكملها `scripts/heritage_palette.py` إلى رموز كاملة ناجحة في WCAG و APCA وتُصدَّر لكل المنصات بـ `--heritage`، مع معاني الألوان المحلية والنسب والتخطيطات التراثية وبناء الأيقونات بالهندسة الإسلامية مع مولّد نجوم وأنماط SVG (`scripts/geometry_svg.py`) (`references/18-heritage-proportion-ornament.md`). قاعدة 60/30/10 نقطة بداية والفاحص يحذّر فقط.
- **حجم الخط العربي من قياس الخطوط (`scripts/arabic_size.py`):** العربي أكبر من اللاتيني بين `1.05×` و`1.20×`، يبدأ من `1.10×` ويُضبط لكل زوج خطوط بمطابقة ارتفاع جسم الحرف العربي مع x-height اللاتيني، مقيس لـ16 زوجاً من Google Fonts.
- **لوحة ألوان من لون واحد (`scripts/palette.py`):** تعطيه لون العلامة فيبني tokens كاملة للوضعين الفاتح والداكن، وكل زوج نص فيها ناجح في WCAG و APCA مع الحفاظ على درجة اللون.
- **تصدير الرموز لمنصات أخرى (`scripts/export_tokens.py`):** `Flutter` و`Qt/PySide6 QSS` و`Jetpack Compose` و`SwiftUI` و`Tailwind 4` ورموز W3C، ومع `--brand` يأخذ ألوانك من لون علامتك للوضعين، ومع `--heritage` من باليت تراثي. وحركة كل منصة من مرجعها: Material 3 لأندرويد والتلفاز ونوابض لـ iOS. ومع `--package` يأخذ ملف Compose اسم حزمة تطبيقك، وفحص GitHub يبني كل ثيمات Compose (35 نمطاً و36 باليتاً بالفاتح والداكن) داخل تطبيق أندرويد حقيقي (`tests/android-compose`)، ويبني نفس الثيمات بـ SwiftUI على جهاز macOS لـ macOS وiOS ويرسم كل ثيم باختبار (`tests/swiftui-macos`).
- **أوامر مراجعة (`commands/`):** كتابة `PRODUCT.md`، استخراج الألوان والمسافات من CSS الموجود كمسودة رموز (مع ألوان الوضع الداكن على حدة)، نقل التصميم إلى منصة أخرى، تحسين نصوص الواجهة، مراجعة بمبادئ نيلسن العشرة، نقد بخمسة محاور، فحص، تلميع، تقوية الحالات، اختبار ببيانات عربية وإنجليزية صعبة، تهدئة، وجرأة أكثر.
- **فحص بعد كل تعديل وفي CI:** في الوكلاء التي تدعم ذلك يُفحص كل ملف HTML أو CSS بعد كتابته، و`action.yml` يشغّل الفحص على GitHub مع مخرجات SARIF، ولكل قاعدة رقم يمكن تجاهله بسبب مكتوب.
- **العمل مع [`vibe-kit`](https://github.com/Amrsh007/vibe-kit):** عند تثبيت المهارتين تتولى `design-craft` التصميم البصري، وتتولى `vibe-kit` الهندسة ومراجعة المتاجر والإطلاق.

</div>

---

## Changelog

What changed in each version is in [CHANGELOG.md](./CHANGELOG.md). The current version is 1.7.0.

## License

[MIT](./LICENSE)
