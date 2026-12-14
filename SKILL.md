---
name: design-craft
description: UI/UX design engineering for apps, websites, desktop software, dashboards, icons and brands, Arabic RTL included. Use for new designs and explicit redesigns. Skip trivial edits (one size, color, margin or copy fix) unless invoked via /design-craft.
---

# Design Craft

## Priority & Escape Hatch
- **Priority:** `Direct user request > Project rules and tokens (DESIGN.md, theme files) > This skill`.
- **Escape Hatch:** If the user wants speed, output the deliverable directly.

## Activation & Language Gate
- Auto-activates on full design or explicit **redesign** tasks in any domain.
- Skip small isolated tweaks unless called via `/design-craft`.
- **Language:** Match the user's language. Ask *Arabic, English, or Bilingual?* only when unclear.
- **With `vibe-kit`:** this skill owns visual design; vibe-kit owns engineering and store review.

## 5-Step Design Workflow
1. **Frame:** Read `PRODUCT.md` (with dials) if present; state user, one primary action, worst-case state. Ask at most once. Named field: `scripts/sector_brief.py`.
2. **Explore Visually:** For redesigns or style choice only, generate a 4-direction board with `scripts/generate_design_board.py` (search: `scripts/query_styles.py`).
3. **Lock Tokens:** Reuse `DESIGN.md` or theme tokens (existing CSS: `scripts/extract_tokens.py`); otherwise define semantic tokens (brand palette: `scripts/palette.py`, modular type scale, `4/8pt` spacing, concentric radii, motion curves) and export with `scripts/export_design_md.py` or `scripts/export_tokens.py` (Flutter, Qt, Compose, SwiftUI, Tailwind). Never scatter raw hex.
4. **Build Core + Stress:** Design **Home + Busiest Screen** with every state (focus, loading, empty, error, offline, dark, RTL).
5. **Audit:** Run the De-AI checklist and `scripts/validate_ui.py`.

## Environment Modes
- **Tool-enabled:** Deliver code first, then run `python3 <skill-dir>/scripts/validate_ui.py`.
- **Tool-less:** Deliver a self-contained HTML/CSS preview.

## Progressive Disclosure (load only when needed)
| Need | File |
|---|---|
| Optical math, radii, grids | `references/01-geometry-optical-math.md` |
| Color, OKLCH, WCAG, dark mode, type | `references/02-color-type-darkmode.md` |
| Motion, states, touch & a11y | `references/03-motion-states-a11y.md` |
| De-AI checklist, P0–P2 audit | `references/04-de-ai-audit-checklist.md` |
| Apps, Web, Desktop, Dashboards, Icons, Print | `references/05-domains-apps-web-desktop-icons.md` |
| 35 style systems (tokens & specs) | `references/06-style-systems-index.md`, `references/catalog-data.json` |
| Arabic & RTL | `references/07-arabic-rtl.md` |
| Icons: sizes, RTL, Lucide, app icons | `references/08-icon-system.md` |
| Platform targets, desktop, TV | `references/10-platform-conventions.md` |
| Style dials; native CSS | `references/11-style-dials.md`, `references/12-modern-css.md` |
| Sector references | `references/13-site-database.md`, `references/14-sector-intelligence.md`, `references/15-research-notes.md` |
| States, screens, landing, charts, frames | `references/09-patterns-screens.md`, `showcase/library/` |
| Commands, templates | `commands/`, `templates/` |
