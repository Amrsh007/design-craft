# Changelog

## 1.6.0

- **Unified showcase shell and theme (`scripts/showcase_shell.py`):** every page across `showcase/`, `showcase/arabic/index.html`, `showcase/library/` (11 pages) and `showcase/intelligence/` (12 pages) now shares one architectural theme (`#F6F6F4` / `#0E0E10` surfaces, `#1F7A6D` / `#4FC3B0` accent, `[DC]` frosted header, dashed drafting rails, 2-column hero and stat strip) and syncs language (`dc-lang` / `?lang=`) and theme (`dc-theme` / `?theme=`) without flash.
- **Scrollable primary and secondary tab bars:** horizontal tab strips (`nav.cat-bar`, `nav.sub-bar` and demo `.page-tabs`) now scroll smoothly with the mouse wheel, click-and-drag, `‹` / `›` 44px step buttons, keyboard arrows, touch swipe and a thin scrollbar, with edge fade masks and automatic active-tab centring in both LTR and RTL.
- **Live Arabic-first showcase hub:** `showcase/arabic/index.html` now renders live scaled `<iframe>` previews, modal inspection, colour swatches and RTL audit rules, while the four Arabic product demos sync dark mode and include a top demo switcher HUD.
- **Validator and mobile field zoom fix:** `DC-028` now also catches `<16px` field text declared through CSS `font:` shorthand; fixed `.search-input` and `.field` across the showcase and all 35 multi-page demos so every page scores 100/100 under `--strict`.
- **Vendor-neutral package hygiene:** removed agent-specific plugin folders and environment variables, and added a permanent hygiene rule in `validate_ui.py`.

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
