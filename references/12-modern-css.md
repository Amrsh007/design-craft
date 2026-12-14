# 12 · Modern CSS: Let the Browser Do It

Much of what used to need a JavaScript library is now one line of CSS or one HTML attribute. Native
features are faster, keyboard and screen-reader ready, and RTL-aware. Reach for them first, and only
add script for what they can't do.

Status comes from the web-features data that powers Baseline (package `web-features` 3.50.0,
December 2026). **Widely available** means safe everywhere for 30 months; **newly available** means
every current browser has it, so ship it with a fallback for older ones; **limited** means some
browsers lack it, so use it only as an extra. Refresh these lines before quoting them in another year.

## Widely available: use freely

| Job | Feature | Note |
|---|---|---|
| Components that respond to their slot, not the screen | `container-type: inline-size` + `@container (width > 30rem)` | Cards in a sidebar and in a grid stop needing two classes. |
| Style a parent from its children | `:has()` | `.field:has(:invalid)`, `form:has(:focus-visible)`, `body:has(dialog[open])`. |
| Modal dialogs | `<dialog>` + `showModal()` | Focus trap, Esc and the backdrop for free; pair with `inert` on what sits behind it if you build your own. |
| Colour maths | `oklch()`, `color-mix(in oklch, …)` | Hover and pressed shades from one token: `color-mix(in oklch, var(--accent), black 12%)`. |
| One stylesheet, two themes | `color-scheme: light dark` + `light-dark(#fff, #121212)` | `validate_ui.py` checks both sides. |
| Headings that don't leave one word alone | `text-wrap: balance` | Headings and short captions only; browsers balance just the first few lines. |
| Nesting | `.card { &:hover { … } }` | No preprocessor needed. |
| Rows that line up across cards | `grid-template-rows: subgrid` | Titles, prices and buttons align in a row of cards. |
| Springy or custom easing | `linear(…)` | Spring curves without a library; keep `prefers-reduced-motion` fallbacks. |
| Order between resets, libraries and components | `@layer reset, base, components, utilities;` | Ends specificity fights without `!important`. |
| Mobile height that ignores the address bar | `100dvh` / `100svh` | Never `100vh` alone for full-screen panels on phones; keep it only as the line before `100dvh` (DC-023). |
| Breakpoints that read like maths | `@media (600px <= width < 840px)` | |
| RTL for free | `margin-inline-start`, `inset-inline-end`, `border-start-start-radius` | See file 07. |

## Newly available: use with a fallback

| Job | Feature | Since | Fallback |
|---|---|---|---|
| Menus, pickers and hints on the top layer | `popover` attribute, `popovertarget` | Jan 2025 | Light dismiss and Esc come free; older browsers show nothing, so keep a script path for critical menus. |
| Animate an element in from `display: none` | `@starting-style` + `transition-behavior: allow-discrete` | Aug 2024 | It just appears without the fade. |
| Page and state changes that morph | `document.startViewTransition()` (same page) | Oct 2025 | Run the update without the transition when the function is missing. |
| Animations between pages | `@view-transition { navigation: auto; }` | Dec 2026 | Normal navigation. |
| Tooltips and menus pinned to their button | anchor positioning: `anchor-name`, `position-anchor`, `position-area`, `position-try-fallbacks` | Dec 2026 | A fixed position under the trigger. Use logical areas (`block-end span-inline-end`) so RTL flips itself. |
| Reveal and progress effects on scroll | `animation-timeline: view()` / `scroll()` | Oct 2026 | Static content; wrap in `@supports (animation-timeline: view())` and `prefers-reduced-motion: no-preference`. |
| Text areas that grow with their text | `field-sizing: content` | Jun 2026 | A fixed `rows` value plus `resize: block`. |
| Exclusive accordion | `<details name="faq">` | Sep 2024 | Several panels can open at once. |
| Buttons that open dialogs or popovers with no script | `commandfor` + `command="show-modal"` | Dec 2025 | A click handler. |
| Hover and border shades derived from a token | relative colour: `oklch(from var(--accent) calc(l - 0.08) c h)` | Sep 2024 | A second token. |
| Readable label on any fill | `contrast-color(var(--accent))` | Apr 2026 | It picks only black or white, and not always the one APCA prefers: still verify with `scripts/palette.py`. |
| Component variants from a custom property | `@container style(--variant: compact)` | May 2026 | A class. |
| Styles that stop at a boundary | `@scope (.card) to (.card-body)` | Mar 2026 | Plain descendant selectors. |
| Trim the space above caps and below the baseline | `text-box: trim-both cap alphabetic` | Aug 2026 | Optical padding by hand (file 01). Check Arabic, which has no cap height. |
| Skip rendering of long off-screen lists | `content-visibility: auto` + `contain-intrinsic-size` | Sep 2025 | Renders everything. |
| No layout jump when a scrollbar appears | `scrollbar-gutter: stable` | Dec 2024 | A small shift. |

## Limited: only as an extra

- `text-wrap: pretty` (no Firefox yet): better paragraph endings; harmless where unsupported.
- `interpolate-size: allow-keywords` and `calc-size()` (Chromium only): animate to `height: auto`. Otherwise use a
  `grid-template-rows: 0fr → 1fr` transition.
- Customisable `<select>` with `appearance: base-select` (Chromium and Safari 27): style the real select;
  others keep the native one, which is fine.
- `if()`, `reading-flow`, interest invokers and `hidden="until-found"`: not in every engine yet; don't build on them.

## Rules of thumb

1. Native first: `<dialog>`, `popover`, `<details>` and form controls already handle focus, Esc and screen readers.
   Rebuilding them is where most accessibility bugs come from.
2. Feature-test with `@supports` (CSS) or `'startViewTransition' in document` (script), never by browser name.
3. Every motion feature above still sits behind `prefers-reduced-motion` (file 03).
4. Check the logical form first: anchor positions, insets, margins and radii all have `inline`/`block` versions,
   and those make Arabic layouts correct without a second stylesheet.
