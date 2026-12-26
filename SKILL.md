---
name: design-craft
description: UI/UX design engineering for apps, websites, desktop, dashboards, icons, TV banners and brands, with palettes from nature and eras, Arabic RTL, 35 multi-page systems, 118 reference sites and WCAG/RTL auditing. Skip trivial edits unless invoked via /design-craft.
---

# Design Craft

## Priority & Escape Hatch
- **Priority:** `Direct user request > Project rules and tokens (DESIGN.md, theme files) > This skill`.
- **Escape Hatch:** If the user wants speed, deliver directly.

## Activation & Language Gate
- Auto-activates on full designs or explicit **redesigns** in any domain; skip isolated tweaks unless called via `/design-craft`.
- **Language:** Match the user's language. Ask *Arabic, English, or Bilingual?* only when unclear.
- **With `vibe-kit`:** this skill owns visual design; vibe-kit owns engineering and store review.

## 6-Step Design Workflow
1. **Palette Source:** One origin (nature, era, region, artwork, mood) for every colour (`scripts/heritage_palette.py`, `scripts/image_palette.py`).
2. **Frame:** Read `PRODUCT.md` (with dials); state user, primary action, worst-case state. Ask once. Named sector: `scripts/sector_brief.py`.
3. **Explore Visually:** For redesigns or style choice only, build a 4-direction board with `scripts/generate_design_board.py` (search: `scripts/query_styles.py`).
4. **Lock Tokens:** Reuse `DESIGN.md` or theme tokens (`scripts/extract_tokens.py`); else define semantic tokens (`scripts/palette.py`, modular type, `4/8pt` spacing, concentric radii, motion) and export via `scripts/export_design_md.py` or `scripts/export_tokens.py` (8 formats). Never scatter raw hex.
5. **Build Core + Stress:** Design **Home + Busiest Screen** across every state (focus, loading, empty, error, offline, dark, RTL).
6. **Audit:** Run De-AI checklist and `scripts/validate_ui.py` (30 rules).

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
| Apps, web, desktop, dashboards, print | `references/05-domains-apps-web-desktop-icons.md` |
| 35 systems (175 live pages) | `references/06-style-systems-index.md`, `references/catalog-data.json` |
| Arabic RTL (4 native demos) | `references/07-arabic-rtl.md` |
| 277 Lucide icons; app-icon, logo, TV-banner colours | `references/08-icon-system.md`, `references/16-icon-banner-color.md` |
| Platforms, TV; style dials; native CSS | `references/10-platform-conventions.md`, `references/11-style-dials.md`, `references/12-modern-css.md` |
| 118 sites (104 measured) | `references/13-site-database.md`, `references/14-sector-intelligence.md`, `references/15-research-notes.md` |
| 11 pattern pages | `references/09-patterns-screens.md`, `showcase/library/` |
| 12 commands, templates | `commands/`, `templates/` |
