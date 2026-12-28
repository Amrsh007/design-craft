# Professional Design Deliverable Template (English)

> Always lead with the ready-to-use deliverable (code / spec / interactive HTML board) first, followed by this concise engineering summary.

## 1) Framing & Visual Direction
- **Target User:** [Who uses this screen/product?]
- **Single Primary Action:** [One explicit action verb]
- **Worst-Case State:** [Offline / 40+ char overflow / 360px viewport / empty data]
- **Selected Direction:** [Style ID from `references/06-style-systems-index.md` (live: https://amrsh007.github.io/design-craft/systems.html) or bespoke blend]

## 1b) Signature (`references/19-signature.md`)
- **Source:** [The one origin of the palette: a landscape, era, region, artwork or photo]
- **Proportion:** [One ratio (2:3, 3:4, 1:2, 1:√2, golden) and what it sizes on screen]
- **Layout:** [One heritage layout (bands, registers, field + border, quadrants, strips, ma, medallion, tatami) and the screen where it replaces a card grid]
- **Type:** [Two faces, or one, and why they belong to the source]
- **Motif:** [One geometric star or tile and its single place, or "none"]
- **Motion:** [The one animated moment and its curve]
- **Product words:** [The product's own name, headline and records; no sentence shared with another design]

## 2) Semantic Design Tokens
```css
:root {
  /* 60 / 30 / 10 — Tinted neutrals + 1 accent */
  --bg: ...;
  --surface: ...;
  --ink: ...;
  --muted: ...;
  --line: ...;
  --accent: ...;
  --accent-ink: ...;

  /* 4/8pt spacing & concentric corners */
  --space-tight: 8px;
  --space-default: 16px;
  --space-section: 32px;
  --radius-outer: 16px;
  --radius-inner: max(calc(var(--radius-outer) - 6px), calc(var(--radius-outer) / 2));

  /* Motion */
  --ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-fast: 150ms;
  --dur-base: 240ms;
}
```

## 3) Mandatory States Checklist
- [ ] **Default / Hover / Active (`scale 0.96`) / Focus-Visible (`2px` + `2px` offset)**
- [ ] **Loading:** Content-aware skeleton (delayed `≥ 300ms` to prevent flash)
- [ ] **Empty:** Clear guidance + primary CTA
- [ ] **Error & Offline:** Explains what happened + how to fix + `aria-describedby`
- [ ] **Responsive & RTL:** Verified at `360px` and `1440px` using CSS logical properties
- [ ] **Reduced Motion:** Guarded with `@media (prefers-reduced-motion: reduce)`

## 4) De-AI Redesign Audit (`P0 / P1 / P2`)
| Severity | Issue Found | Applied Fix |
|---|---|---|
| **P0** | ... | ... |
| **P1** | ... | ... |
| **P2** | ... | ... |

## 5) Test and Analysis (for a review or a skill test)
| Check | Command or method | Result | Evidence |
|---|---|---|---|
| Validator | `python3 scripts/validate_ui.py --ui page.html` | score / 100 | WARN and FAIL lines |
| Signature and swap test | `python3 scripts/signature_check.py page.html --swap other.html` | n / 5 | changed parts |
| Contrast in both themes | WCAG 2 and APCA per text pair | pass / fail | lowest pair |
| Real use | A fresh agent builds one screen from a one-line brief | what it did | the page and its score |

**Strengths:** [What held up, with the evidence above]
**Weaknesses:** [What failed or was missing, each with its fix and priority P0 / P1 / P2]
