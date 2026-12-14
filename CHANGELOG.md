# Changelog

## Unreleased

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
