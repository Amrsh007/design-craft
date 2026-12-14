# 09 · Patterns, screens and presentation

Working examples of everything here live in `showcase/library/` (Arabic first, English on the language button,
light and dark). Copy the structure, then restyle it with the chosen system's tokens.

## 1. The six screen states

Design every data screen in all six before calling it done.

| State | Must have | Never |
| --- | --- | --- |
| Empty | What will appear here, one line on why it helps, one primary button that creates the first item | A blank area, or only "No data" |
| Loading | A skeleton shaped like the real content, shown after ~300 ms; a text fallback in `aria-live` | A lone spinner for more than 1 s, layout shift when data lands |
| Error | What happened in plain words, what fixes it, a retry button, and that the user's data is safe if true | Error codes alone, blame ("You did…"), a dead end |
| Offline | A banner, work that still functions, and what will sync later | Silently failing saves |
| Success | What is done, what happens next, a reference number to quote | Confetti instead of information |
| Permission primer | One benefit and one neutral "Continue" before the system dialog | Asking on first launch with no context |

Form errors sit under the field, start with the fix ("Finish the number: 9 digits after +966"), and use
`aria-invalid` plus `aria-describedby`. Validate on blur, not on every key.

## 2. Common screens: the hard part of each

| Screen | Get this right |
| --- | --- |
| Sign-in | Email and password fields are `dir="ltr"` even in Arabic; correct `autocomplete`; sign-up is a quiet link |
| Onboarding | One benefit per screen, a visible Skip, progress dots with `aria-current="step"`, three screens at most |
| Paywall | The full billed price is the largest price (not only the monthly equivalent); renewal terms, Restore, Terms and Privacy are visible |
| Settings | Short groups; switches apply at once (`role="switch"`, `aria-checked`); destructive rows in the danger colour, last |
| Data table | Numbers end-aligned in tabular figures; sticky header; units in the header, not in every cell |
| Command palette | Ctrl/⌘+K, results update as you type, arrow keys move, Enter runs; shortcuts stay LTR inside `<bdi>` |
| Notifications | Newest first; unread has a dot and a text label; one "Mark all read" |
| Checkout | Every line item, tax and shipping before the final total; the total repeats on the one pay button |

## 3. Landing-page shapes

Pick the shape from the argument the product needs. The library's `landing.html` shows each as a wireframe.

1. **Split hero, live product:** the product is understood from one screenshot.
2. **Product first:** a large screenshot above the fold, the headline under it; for visual tools.
3. **Problem → outcome ladder:** the pain, the change, the result with a real number.
4. **Single-column letter:** a founder's argument for a new category.
5. **Try it inline:** a small working tool in the hero, no sign-up.
6. **Proof grid:** tiles of different sizes, each one a real measurement.
7. **Old way vs. new way:** a two-column comparison opens the page.
8. **Use-case switcher:** a tab per audience; the screenshot changes.
9. **Three steps:** how it works, a screenshot per step.
10. **Gallery wall:** templates or portfolio; the work is the hero.
11. **Pricing first:** a tool whose price is the decision.
12. **Docs-style:** developer tools; a code sample in the hero and a sidebar.

Any proof on the page must be real (see DC-021). With nothing real yet, use the product itself as proof.

## 4. Device frames and store screenshots

- Frames are generic CSS shapes: a phone with an island, a phone with a punch-hole, windows with controls on
  the left or right, a browser. No logos, no trademarked device outlines, no copied store art.
- Window controls keep their operating-system order in an Arabic UI; only the content mirrors.
- Store screenshots: 1320×2868 for the 6.9-inch iPhone size; one benefit per shot; a headline near 110 px;
  the Arabic shot is laid out right-to-left, not translated over an English layout.
  `store-shot.html?export=ar` (or `=en`) shows one shot at full size for capture.
- Build store shots from the same tokens as the app so the store page and the product match.

## 5. Charts

- Bar axes start at zero. Line charts may start elsewhere, and say so on the axis.
- Label series directly on the line or bar; drop the legend when you can.
- More than four parts of a whole: horizontal bars, not a pie or donut.
- Values use tabular figures and end alignment; round to what the reader decides on.
- Colour: the Okabe–Ito set (`#0072B2 #E69F00 #009E73 #CC79A7 #56B4E9 #D55E00 #F0E442`) stays distinct for
  colour-blind readers. Never encode meaning in colour alone: add a label, position or pattern.
- Arabic: put the value axis on the start side (right) and keep one time direction across the product, as
  `07-arabic-rtl.md` §6 says. Keep numbers inside `<bdi>`.
- Give every SVG chart `role="img"` and an `aria-label` that states the takeaway, not only the title.

## 6. Desktop density

- Pointer UIs may use 28–32 px rows and 28–32 px toolbar buttons. Mark the choice in the file with
  `<!-- dc-ignore DC-012: desktop pointer density -->` (or the CSS comment form) so the validator records it.
- Go back to 44 px for touch screens and any control that also ships on tablets.
- A status bar shows counts and sync state and never blocks work.
- Context menus: icon, label, shortcut; dividers between groups; destructive items last in the danger colour.
- A sidebar uses `aria-current="page"` for the active item and collapses to icons, never to nothing.

## 7. Overlays: let the browser build them

Live versions are in `showcase/library/overlays.html`; support dates are in file 12.

| Need | Use | Get this right |
| --- | --- | --- |
| Stop and decide (confirm, delete) | `<dialog>` opened with `showModal()` or `command="show-modal"` | The safe button gets `autofocus`; a `<form method="dialog">` closes it and returns the button's `value`; focus goes back to the opener by itself |
| Menu, picker, hint | `popover` + `popovertarget` | No `z-index`; outside click and Esc close it; tie it to its button with `position-anchor` where supported and centre it otherwise |
| Filters or details from the edge | `<dialog>` styled as a side sheet | Enter from the inline end so it mirrors in Arabic; animate with `@starting-style`; stop the motion under reduced motion |
| Questions, long settings groups | `<details name="…">` | Same `name` makes an exclusive accordion; find-in-page still opens it |
| Toast | A `role="status"` region | Never a dialog or popover: it must not take focus, and important results also stay on the page |

A panel that hides with `transform` alone leaves its buttons in the tab order. Close it with `<dialog>` (closed
is `display: none`) or the `inert` attribute.
