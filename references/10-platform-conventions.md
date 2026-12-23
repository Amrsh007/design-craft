# 10 · Platform Conventions

Design once in tokens, then meet each platform where its people already are. This file holds the numbers
that differ by platform; everything else (contrast, states, RTL) stays as in files 02, 03 and 07.
Figures were checked against each platform's own guidance in December 2026.

## Target sizes at a glance

| Platform | Default target | Floor | Source |
|---|---|---|---|
| iOS, iPadOS | `44×44 pt` | `28×28 pt` | Apple HIG, Accessibility |
| watchOS | `44×44 pt` | `28×28 pt` | Apple HIG, Accessibility |
| macOS | `28×28 pt` | `20×20 pt` | Apple HIG, Accessibility |
| visionOS | `60×60 pt` | `28×28 pt` | Apple HIG, Accessibility |
| tvOS | `66×66 pt` | `56×56 pt` | Apple HIG, Accessibility |
| Android (Material) | `48×48 dp` | — | Material accessibility |
| Windows (WinUI) | `40×40 epx` (7.5 mm) | — | Windows touch target guidance |
| Web | `44×44 px` (this skill, WCAG 2.5.5 AAA) | `24×24 px` (WCAG 2.2 AA 2.5.8) | WCAG 2.2 |

- The floor is for dense, pointer-first surfaces only. A target under the default needs a reason
  (`dc-ignore DC-012: …`), never a habit.
- Spacing counts as much as size: about `12 pt` around controls that have a visible bezel, about `24 pt`
  around ones that do not (Apple HIG). A small icon can keep its visual size and grow its hit area with padding.
- Apple's default text sizes: iOS `17 pt` (minimum `11`), macOS `13 pt` (minimum `10`), tvOS `29 pt`
  (minimum `23`), visionOS `17 pt`, watchOS `16 pt`. Support Dynamic Type up to at least 200%.

## iOS and iPadOS
- Respect safe areas; never put a primary action under the home indicator or in the notch band.
- Tab bar for 3–5 top-level destinations; a sidebar on iPad when the window is wide.
- Swipe back from the leading edge must keep working, so avoid edge gestures of your own there.
- Sheets before full-screen modals for short tasks; a destructive action asks once and offers undo where possible.

## Android (Material 3)
- Window width classes: compact `< 600dp`, medium `600–839dp`, expanded `840–1199dp`, large `1200–1599dp`,
  extra-large `≥ 1600dp`. Height: compact `< 480dp`, medium `480–899dp`, expanded `≥ 900dp`.
- Navigation follows the class: bottom navigation bar on compact, navigation rail on medium and up,
  a persistent drawer only when there is room for labels.
- Draw edge to edge and pad content with the system bar insets; support predictive back.
- Type in `sp`, layout in `dp`, on a 4/8dp grid.

## Windows (WinUI, Fluent)
- Touch targets around `40×40 epx`; mouse-first panes may be denser, but keep anything used often at that size.
- Spacing from the Windows guidance: `8 epx` between buttons and between a control and its header,
  `12 epx` between a control and its label and between cards, `16 epx` from a surface edge to its text,
  `48 epx` indent for controls inside an expander.
- Keyboard first: every command reachable by Tab, arrow keys inside groups, accelerators shown in menus and tooltips.

## macOS
- Pointer density is normal here (`28 pt` default target), but keep the hit area at least `20 pt`.
- Menu bar holds every command; toolbars and context menus repeat the common ones, never replace the menu.
- Standard shortcuts (⌘N, ⌘S, ⌘W, ⌘,) are not yours to reuse for something else.

## Web
- `44×44 px` targets, `24×24 px` as the absolute floor (WCAG 2.2 AA), inputs at `16px` or more so mobile
  browsers do not zoom.
- Breakpoints come from the content, not from device lists; test at `360px` and at `200%` zoom.
- Focus must stay visible and not hidden behind sticky headers (WCAG 2.2 2.4.11).

## TV (Android TV, Google TV, tvOS)
TV is read from about three metres and driven by a remote: there is no pointer and no touch.

- **Canvas:** design at `960×540 dp` (Android TV's MDPI); assets aim at 1080p. tvOS default target `66×66 pt`.
- **Safe margins:** keep text and controls inside a `5%` inset, about `48dp` on the sides and `27dp`
  (rounded to `24dp` or `28dp`) top and bottom. Most current TVs no longer overscan, but the margin still reads well.
- **Grid:** 12 columns of `52dp` with `20dp` gutters on the 960dp canvas.
- **Focus is the whole interface.** Exactly one element is focused at a time; show it with a scale of
  about `1.05×` (`1.025×` for large cards, `1.1×` for small ones) plus a glow or outline, never colour alone.
  Keep a pressed state while the remote button is held.
- **D-pad paths:** every row and column must be reachable with arrow keys alone, focus must never jump
  somewhere unexpected, and Back always returns to where the person came from.
- **Layout:** horizontal rows of cards under a short header; a side navigation that expands on focus.
  Avoid long text, dense tables and anything that needs typing; offer voice or a phone for search.
- **Type:** large and plain (tvOS body default `29 pt`); avoid thin weights.
- **Launcher banner:** Android TV shows a 16:9 banner (`320×180px` at xhdpi) with the app's name in the image, one per
  language; tvOS uses a layered icon (`800×480px`). Colours, sizes and safe zone: `16-icon-banner-color.md §4`.

## Arabic on every platform
Mirroring, digits and bidi follow `07-arabic-rtl.md` on all platforms. On TV and Android, check that the
side navigation and the focus order flip together; on Windows and macOS, check menus and shortcuts read
in the right order.
