---
name: design-craft
description: Design or redesign UI with character, not AI sameness - apps, websites, dashboards, desktop, TV, icons, landing pages, design systems, tokens, palettes from nature or heritage, Arabic RTL, accessibility audits. Skip trivial edits unless invoked via /design-craft.
---

# Design Craft

## Priority & Escape Hatch
- **Priority:** `Direct user request > Project rules and tokens (DESIGN.md, theme files) > This skill`.
- **Escape Hatch:** If the user wants speed, deliver directly.

## Activation & Language Gate
- Auto-activates on full designs or explicit **redesigns** in any domain; skip isolated tweaks unless called via `/design-craft`.
- **Language:** Match the user's language. Ask *Arabic, English, or Bilingual?* only when unclear.
- **With `vibe-kit`:** this skill owns visual design; vibe-kit owns engineering and store review.

## 8-Step Design Workflow
1. **Frame:** Read `PRODUCT.md` (with dials); state user, primary action, worst-case state. Ask once; working alone, write assumptions in `PRODUCT.md`. Named sector: `scripts/sector_brief.py`.
2. **Reuse Project Tokens:** If `DESIGN.md` or theme files exist, extract them (`scripts/extract_tokens.py`) and keep the brand; skip step 3.
3. **Palette Source (no project tokens only):** One origin (nature, era, region, artwork, mood) for every colour. An image the user gives comes first (`scripts/image_palette.py`), else `scripts/heritage_palette.py`. Precedence: user's brand > chosen source > sector hues, reference only (`references/17 §1`).
4. **Explore Visually:** For redesigns or style choice only, build a 4-direction board with `scripts/generate_design_board.py` (search: `scripts/query_styles.py`).
5. **Signature (required):** Declare at least 3 decisions under `## Signature` in `DESIGN.md`: proportion system, heritage layout pattern instead of a card grid, type pairing with a reason, plus one geometric motif and one motion moment when they fit. Each names where it shows (`references/19-signature.md`).
6. **Lock Tokens:** Define semantic tokens (`scripts/palette.py`, modular type, spacing from the proportion, concentric radii, motion) and export via `scripts/export_design_md.py` or `scripts/export_tokens.py` (7 token formats, plus DESIGN.md). Never scatter raw hex.
7. **Build Core + Stress:** Design **Home + Busiest Screen** across every state (focus, loading, empty, error, offline, dark, RTL).
8. **Audit:** Run the De-AI checklist, `scripts/validate_ui.py` (38 rules) and `scripts/signature_check.py` (swap test: another source must change more than colours).

## Quick Start (one screen)
`scripts/sector_brief.py "<brief>"` → `scripts/heritage_palette.py <id> --format css` → `DESIGN.md` `## Signature` → build every state → `scripts/validate_ui.py --ui page.html` → `scripts/signature_check.py page.html`.

## Environment Modes
- **Tool-enabled:** Deliver code first, then run `python3 <skill-dir>/scripts/validate_ui.py`.
- **Tool-less:** Deliver a self-contained HTML/CSS preview.

## Progressive Disclosure (load when needed)
| Need | File |
|---|---|
| Optical math, radii, grids | `references/01-geometry-optical-math.md` |
| Color, OKLCH, WCAG, dark mode, type; palette sources, heritage layout | `references/02-color-type-darkmode.md`, `references/17-palette-sources.md`, `references/18-heritage-proportion-ornament.md` |
| Motion, states, touch & a11y | `references/03-motion-states-a11y.md` |
| De-AI checklist, P0–P2 audit | `references/04-de-ai-audit-checklist.md` |
| Signature step, anti-sameness rules, swap test | `references/19-signature.md` |
| Apps, web, desktop, dashboards, print | `references/05-domains-apps-web-desktop-icons.md` |
| 35 systems (175 pages, live site in README) | `references/06-style-systems-index.md`, `references/catalog-data.json` |
| Arabic RTL (4 native demos) | `references/07-arabic-rtl.md` |
| 277 Lucide icons; app-icon, logo, TV-banner colours | `references/08-icon-system.md`, `references/16-icon-banner-color.md` |
| Platforms, TV; style dials; native CSS | `references/10-platform-conventions.md`, `references/11-style-dials.md`, `references/12-modern-css.md` |
| 118 sites (104 measured) | `references/13-site-database.md`, `references/14-sector-intelligence.md`, `references/15-research-notes.md` |
| 11 pattern pages | `references/09-patterns-screens.md`, `showcase/library/` |
| 12 commands, templates | `commands/`, `templates/` |
