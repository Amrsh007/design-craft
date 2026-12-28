---
version: "alpha"
name: "<Product or style name>"
description: "<One sentence: mood, audience, the one accent>"
colors:
  background: "<canvas color>"
  surface: "<cards, sheets, inputs>"
  ink: "<headings and body text>"
  muted: "<labels and metadata, still >= 4.5:1 on background>"
  line: "<1px dividers and borders>"
  primary: "<the one accent>"
  on-primary: "<text on the accent, >= 4.5:1>"
  # The other mode, when the palette has one: the same roles with a -dark (or -light) suffix.
  background-dark: "<dark canvas>"
  ink-dark: "<text on the dark canvas>"
  primary-dark: "<the accent in dark mode>"
typography:
  display:
    fontFamily: "<display family>"
    fontSize: "<largest size, e.g. 56px>"
    lineHeight: 1.06
    letterSpacing: "-0.03em"
  h1:
    fontFamily: "<display family>"
    fontSize: "<e.g. 36px>"
    lineHeight: 1.15
  body:
    fontFamily: "<body family>"
    fontSize: "<15-17px>"
    lineHeight: 1.55
  caption:
    fontFamily: "<body family>"
    fontSize: "<12-13px>"
    lineHeight: 1.4
  # Arabic pages: an Arabic family paired with the Latin one (references/07 §4), sized by
  # scripts/arabic_size.py (1.05-1.20x the Latin size of the same role).
  body-ar:
    fontFamily: "<Arabic body family, e.g. IBM Plex Sans Arabic>"
    fontSize: "<Latin body size x the Arabic scale>"
    lineHeight: 1.75
rounded:
  card: "<outer radius, e.g. 16px>"
  inner: "<card radius minus the inset, at least 4px; the Shapes section uses these same numbers>"
  button: "<e.g. 999px or 8px>"
spacing:
  base: 8px
  card-padding: "<e.g. 16px>"
  tap-target: 44px
motion:
  hover:
    duration: 140ms
    timingFunction: "cubic-bezier(0.22, 1, 0.36, 1)"
  transition:
    duration: 220ms
    timingFunction: "cubic-bezier(0.22, 1, 0.36, 1)"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.button}"
    height: 44px
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
  divider:
    backgroundColor: "{colors.line}"
    height: 1px
---

<!--
DESIGN.md template (design-craft)

Use this when no script can run. With file and shell tools, export a filled file instead:
  python3 scripts/export_design_md.py --heritage <palette-id> --out DESIGN.md   (add --lang ar for Arabic)
  python3 scripts/export_design_md.py --style <id> --out DESIGN.md

Fill every <...> from the chosen palette, style system or the project's own brand, never from another
project's palette or product description. Keep the YAML front matter above at the very top and the ## sections
in this order. Google's checker (`npx @google/design.md lint DESIGN.md`) is optional: it needs npm and a
network, and design-craft does not ship or run it. Delete this comment when done.
-->

## Overview

<Two or three sentences: who it is for, the feeling, light or dark, Arabic/RTL needs.>

## Colors

- **primary (<value>):** the only accent; primary action, selection, focus ring.
- **muted (<value>):** secondary text; never for body copy.
- Contrast: body text >= 4.5:1, UI borders and focus rings >= 3:1, in light and dark.

## Typography

<Families, the scale above, tabular numerals for prices and tables. Arabic pages: the Arabic family and its
Latin pair, the Arabic size scale, line height 1.75, no letter-spacing, capitals or italic.>

## Layout

<Grid unit, columns and gutters, container width, breakpoints, minimum tap target.>

## Elevation & Depth

<Shadow values, or hairlines instead of shadows.>

## Shapes

<Radii and the concentric rule with the same numbers as `rounded:` above: inner radius = max(4px, card radius - inset).>

## Motion & Micro-interaction

- Animate `transform` and `opacity` only, never `transition: all`.
- Honour `prefers-reduced-motion` (and Low Power Mode on iOS) with an instant crossfade.

## Signature

Source: <the one palette origin>
- Proportion: <one ratio and what it sizes>
- Layout: <one heritage layout and the screen where it replaces a card grid>
- Type: <faces and why they belong to the source>
- Motif: <one star or tile and its one place, or none>
- Motion: <the one animated moment and its curve>

At least three filled lines are required (validate_ui.py DC-031; references/19-signature.md).

## Components

<Buttons, cards, inputs, lists; every state: hover, active, focus-visible, disabled, loading, empty, error, RTL.>

## Do's and Don'ts

- **Do** reference tokens by name; never scatter raw hex values.
- **Don't** add a second accent or mix icon libraries.
