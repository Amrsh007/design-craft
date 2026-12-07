# Professional Design Deliverable Template (English)

> Always lead with the ready-to-use deliverable (code / spec / interactive HTML board) first, followed by this concise engineering summary.

## 1) Framing & Visual Direction
- **Target User:** [Who uses this screen/product?]
- **Single Primary Action:** [One explicit action verb]
- **Worst-Case State:** [Offline / 40+ char overflow / 360px viewport / empty data]
- **Selected Direction:** [Style ID from `showcase/` or bespoke blend]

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
