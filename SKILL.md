---
name: design-craft
description: UI/UX design engineering for apps, websites, desktop software, dashboards, icons and brands, Arabic RTL included. Use for new designs and explicit redesigns. Skip trivial edits (one size, color, margin or copy fix) unless invoked via /design-craft.
---

# Design Craft

## Priority & Escape Hatch
- **Priority:** `Direct user request > Project rules > This skill`.
- **Escape Hatch:** When the user asks for speed, quick drafts, or brief answers, skip exploration and output the ready deliverable immediately.

## Activation & Language Gate
- Auto-activates on full design or explicit **redesign** tasks across any domain (mobile apps, websites, desktop software, dashboards, UI components, icons, logos, branding).
- Skip small isolated edits (dimension/color/padding tweaks) unless explicitly called via `/design-craft`.
- **Language:** Match the user's language. Ask *Arabic, English, or Bilingual?* only when the request leaves it unclear.

## 5-Step Design Workflow
1. **Frame:** State target user, single primary action, and worst-case state.
2. **Explore Visually:** On redesigns or style selection only, generate a categorized HTML comparison board (4 directions by default) from the local library (`scripts/generate_design_board.py`) or browse `showcase/index.html`.
3. **Lock Tokens:** Define semantic CSS tokens first (`60/30/10` tinted palette, modular type scale, `4/8pt` spacing, concentric radii, motion curves). Never scatter raw hex values.
4. **Build Core + Stress:** Design **Home + Busiest Screen** with all states (`hover`, `active`, `focus-visible`, `loading`, `empty`, `error`, `offline`, `dark`, `responsive`, `RTL`).
5. **Audit:** Run the De-AI checklist and deterministic check (`scripts/validate_ui.py`).

## Environment Modes
- **Tool-enabled (any agent with file & shell tools):** Always deliver the requested code/spec first, generate an HTML board via `scripts/` only when step 2 applies, and verify with `validate_ui.py`.
- **Tool-less (any chat model):** Start directly with the ready deliverable and self-contained HTML/CSS preview.

## Progressive Disclosure (Load Only When Needed)
| Need | File |
|---|---|
| Optical math, concentric radius, grids, RTL | `references/01-geometry-optical-math.md` |
| Color systems, OKLCH, WCAG, Dark Mode, Type | `references/02-color-type-darkmode.md` |
| Motion timing, springs, states, touch & a11y | `references/03-motion-states-a11y.md` |
| De-AI checklist, P0–P2 audit, content stress | `references/04-de-ai-audit-checklist.md` |
| Apps, Web, Desktop, Dashboards, Icons, Print | `references/05-domains-apps-web-desktop-icons.md` |
| 35 original style systems (tokens & specs) | `references/06-style-systems-index.md`, `references/catalog-data.json` |
| Bilingual output templates | `templates/design-deliverable-ar.md`, `-en.md` |
| HTML showcase & redesign generator | `scripts/build_showcase.py`, `scripts/generate_design_board.py` |
