---
name: design-craft
description: UI/UX design engineering for apps, websites, desktop software, dashboards, icons and brands, Arabic RTL included. Use for new designs and explicit redesigns. Skip trivial edits (one size, color, margin or copy fix) unless invoked via /design-craft.
---

# Design Craft

## Priority & Escape Hatch
- **Priority:** `Direct user request > Project rules and tokens (DESIGN.md, theme files) > This skill`.
- **Escape Hatch:** If the user wants speed or brevity, skip exploration and output the deliverable.

## Activation & Language Gate
- Auto-activates on full design or explicit **redesign** tasks in any domain (apps, websites, desktop, dashboards, components, icons, branding).
- Skip small isolated tweaks unless called via `/design-craft`.
- **Language:** Match the user's language. Ask *Arabic, English, or Bilingual?* only when unclear.
- **With `vibe-kit`:** this skill owns visual design; vibe-kit owns engineering and store review.

## 5-Step Design Workflow
1. **Frame:** State target user, single primary action, and worst-case state.
2. **Explore Visually:** On redesigns or style selection only, generate a comparison board (4 directions by default) with `scripts/generate_design_board.py` or browse `showcase/index.html`.
3. **Lock Tokens:** Reuse the project's `DESIGN.md` or theme tokens if present; otherwise define semantic tokens (`60/30/10` tinted palette, modular type scale, `4/8pt` spacing, concentric radii, motion curves) and export them with `scripts/export_design_md.py`. Never scatter raw hex values.
4. **Build Core + Stress:** Design **Home + Busiest Screen** with all states (hover, active, focus-visible, loading, empty, error, offline, dark, responsive, RTL).
5. **Audit:** Run the De-AI checklist and deterministic check (`scripts/validate_ui.py`).

## Environment Modes
- **Tool-enabled:** Deliver the requested code/spec first, build a board only for step 2, and verify with `validate_ui.py`. Run scripts from this skill's folder: `python3 <skill-dir>/scripts/<name>.py`.
- **Tool-less (any chat model):** Start with the ready deliverable and a self-contained HTML/CSS preview.

## Progressive Disclosure (load only when needed)
| Need | File |
|---|---|
| Optical math, concentric radius, grids, RTL | `references/01-geometry-optical-math.md` |
| Color, OKLCH, WCAG, dark mode, type | `references/02-color-type-darkmode.md` |
| Motion, states, touch & a11y | `references/03-motion-states-a11y.md` |
| De-AI checklist, P0–P2 audit | `references/04-de-ai-audit-checklist.md` |
| Apps, Web, Desktop, Dashboards, Icons, Print | `references/05-domains-apps-web-desktop-icons.md` |
| 35 original style systems (tokens & specs) | `references/06-style-systems-index.md`, `references/catalog-data.json` |
| Bilingual output templates | `templates/design-deliverable-ar.md`, `-en.md` |
| `DESIGN.md` export | `scripts/export_design_md.py`, `templates/design-md-template.md` |
| HTML showcase & redesign generator | `scripts/build_showcase.py`, `scripts/generate_design_board.py` |
