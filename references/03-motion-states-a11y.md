# 03 — Motion Physics, Component States, Touch & Accessibility

## 1. Motion Timing & Response Thresholds
- **Response thresholds:** under `100ms` feels instant (Nielsen); keep system response under `400ms` to hold attention (the Doherty threshold); past about `1s` show progress, past `10s` show a percentage and a way to cancel.
- **Duration by Interaction & Product Type:**
  - Micro feedback (press, ripple, icon swap): `< 100ms` (`80–120ms`)
  - Hover & dense productivity tools: `80–150ms`
  - Standard enter (dropdown, tooltip, tab slide): `180–260ms ease-out`
  - Consumer app transitions, modals, drawers: `250–400ms`
  - Exit animations: `~40%` faster than enter (`120–160ms ease-in`)
  - List stagger: `30–60ms` per item (cap total stagger so lists don't drag)
- **Curves & Springs: one table per platform.** Each platform uses its own official motion, so one
  product feels native everywhere; a style's own curve (`catalog-data.json`) is for brand moments only.
  `export_tokens.py` writes these per format (Flutter and Compose: Material 3 easing; SwiftUI: springs).

  | Platform | Transitions | Enter / Exit | Springs | Durations |
  |---|---|---|---|---|
  | Android, Android TV (Material 3) | standard `cubic-bezier(0.2, 0, 0, 1)` | emphasized decelerate `(0.05, 0.7, 0.1, 1)` in; emphasized accelerate `(0.3, 0, 0.8, 0.15)` out; standard decelerate `(0, 0, 0, 1)`, accelerate `(0.3, 0, 1, 1)` | spatial damping `0.9`, stiffness `1400 / 700 / 300` (fast / default / slow); effects damping `1`, `3800 / 1600 / 800` | short `50–200ms`, medium `250–400ms`, long `450–600ms`, extra long `700–1000ms` |
  | iOS, iPadOS, tvOS (SwiftUI) | `.smooth` (spring, no bounce) | `.smooth` in and out; `.snappy` (small bounce) for direct manipulation | `.spring(duration:bounce:)`; `.bouncy` only for playful moments | a spring's duration, about `0.2–0.5s` |
  | Web (CSS) | the style's curve, else arrive below | arrive `cubic-bezier(0.16, 1, 0.3, 1)` or `(0.22, 1, 0.36, 1)`; switch / slide `(0.65, 0, 0.35, 1)` or `(0.76, 0, 0.24, 1)` | JS springs: crisp `stiffness 380, damping 34, mass 0.8`; elastic `500, 18, 0.6` (rarely; NEVER random bounce on generic cards) | the timings above |

  Material values: material-components-android `docs/theming/Motion.md`. Apple gives `.smooth` as a
  spring with no bounce and `.snappy` / `.bouncy` with more; it publishes the presets, not their
  internals, so name the preset rather than copying numbers.
  - Button Press Feedback: `:active { transform: scale(0.96); }` (web); platform press states on native.
- **Performance & Accessibility:**
  - Animate ONLY `transform` and `opacity` (zero layout shift). Never write `transition: all`: list the properties (`transition: transform 220ms, opacity 220ms`) so a later colour or size change can't start an unplanned animation.
  - Always honor `@media (prefers-reduced-motion: reduce)` — disable decorative motion or collapse to `≤ 160ms` opacity fade.
  - Treat Low Power Mode the same way on iOS (`ProcessInfo.processInfo.isLowPowerModeEnabled`): pause looping or ambient motion and keep only state-change feedback. In Flutter, `MediaQuery.of(context).disableAnimations` reports the OS reduce-motion setting.
  - **Changing numbers roll, they don't jump:** prices, counters and totals animate digit by digit (SwiftUI `.contentTransition(.numericText())`; on the web a short per-digit `translateY` + `opacity` swap) with `tabular-nums` so the width stays fixed.

## 2. Mandatory Screen & Component States
Every designed screen or interactive component must specify:
1. **Default / Hover / Active / Focus-Visible:**
   - Focus ring: `2px solid var(--accent)` + `outline-offset: 2–3px` + `≥ 3:1` contrast (only on `:focus-visible`).
   - Hover darken `10–15%`, pressed darken `20–30%` + `scale(0.96–0.97)`.
2. **Loading (Anti-Flicker Rule):**
   - `< 300ms`: Show nothing (avoid flash).
   - `300ms – 3s`: Content-aware **Skeleton** (keep visible at least `300–500ms` once shown).
   - `> 3s`: Determinate progress bar + status text; keep button label (`Saving…`) with inline spinner.
3. **Empty State:** Never leave a dead blank screen — include clear explanation + primary action CTA.
4. **Error State:** Explain *what happened* + *how to fix it*; bind via `aria-describedby` + `aria-invalid="true"`; move focus to the first invalid field on submit.
5. **Offline State:** Explicit banner/state + retry affordance (no silent failures).
6. **Optimistic UI & Undo (`Design for Regret`):**
   - For reversible actions (archive, like, delete item), update UI immediately and show an **Undo toast for 5s** instead of nagging `"Are you sure?"` dialogs.
   - For high-impact destructive actions, use explicit action verbs (`Delete Invoice`, never `OK` / `Yes`) or **Hold-to-confirm (`1–1.5s`)**.

## 3. Critical Interaction Patterns (Non-Obvious Details)
- **`Don't Disable, Explain`:** Native `disabled` removes buttons from `Tab` order, hides tooltips, and confuses screen readers. Keep the CTA interactive, validate on click, highlight missing fields, and use `aria-busy="true"` during submit. If visual disabled state is required, use `aria-disabled="true"` with explicit fill/text colors (NEVER `opacity: 0.5`).
- **`Touch Has No Hover`:**
  - Guard hover-only UI inside `@media (hover: hover) and (pointer: fine)`.
  - NEVER hide destructive buttons (close `×`, delete) or primary actions behind hover (a hover-only `×` can appear a split second before the click lands and cause accidental closes).
  - Minimum hit area: **`44×44pt`** (iOS/Web) and **`48×48dp`** (Android) with `≥ 8px` gap between targets — even when the visible icon is `20px`.
- **Every control has a name, and the outline is real:** a field gets `<label for>` or a wrapping `<label>` (a placeholder disappears on typing and is not a name; use `aria-label` only when no visible label fits, as in a search box with an icon); an `<img>` gets `alt` (`alt=""` for decoration); a `<dialog>` points `aria-labelledby` at its heading; headings go down one level at a time, and a card title that looks small is still the next level, sized with CSS. The validator checks these as DC-024 to DC-027.
- **Field text is 16px or more on phones:** iOS Safari zooms the whole page when a focused input, select or textarea is under 16px, and the user has to pinch back out. Keep fields at `16px` (or `1rem`) and put a smaller desktop size inside `@media (min-width: 768px)` if the layout needs it; never fix it with `maximum-scale=1`, which also blocks zoom for people who need it (DC-028).
- **Safe Triangle (Submenus):** Allow diagonal pointer movement toward open submenus without instant dismissal.
- **Scrollable Tabs:** Use edge fade mask (not ugly scrollbar) + mouse arrow buttons that stay `disabled` under cursor at the end (no accidental tab click) + `scroll-padding` so keyboard focus clears the fade.
- **Component Selection Rules:**
  - `Switch` = instant effect; `Checkbox` = requires form submit.
  - `Dropdown` = add search above `~10` items; `48px` row height; `overscroll-behavior: contain`.
  - `Toast` = max `3` stacked; info `~4s`, warning `~7s`, error stays until dismissed.
  - `Bottom Sheet` (mobile) = snap points `15% / 50% / 92%`, dismiss drag `> 50%`; becomes `320px–40%` drawer on desktop.
  - `Tooltip` = `300ms` delay on first hover, `0ms` for adjacent tooltips, `max-width: 300px`.
  - `OTP` = support 1-paste fill across all inputs, auto-advance, `16px+` font size.
  - `Autosave` = debounce `~800ms` after typing stops.
  - `Scroll Restoration` = Back navigation must return the user to their exact previous scroll offset.
