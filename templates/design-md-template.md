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
rounded:
  card: "<outer radius, e.g. 16px>"
  inner: "<card radius minus padding, at least 4px>"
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
  python3 scripts/export_design_md.py --style <id> --out DESIGN.md

Fill every <...> from the chosen style system or the project's own brand, never from another
project's palette. Keep the YAML front matter above at the very top and the ## sections in this order; the
format is checked by `npx @google/design.md lint DESIGN.md`. Delete this comment when done.
-->

## Overview

<Two or three sentences: who it is for, the feeling, light or dark, Arabic/RTL needs.>

## Colors

- **primary (<value>):** the only accent; primary action, selection, focus ring.
- **muted (<value>):** secondary text; never for body copy.
- Contrast: body text >= 4.5:1, UI borders and focus rings >= 3:1, in light and dark.

## Typography

<Families, the scale above, tabular numerals for prices and tables, Arabic fallback family.>

## Layout

<Grid unit, columns and gutters, container width, breakpoints, minimum tap target.>

## Elevation & Depth

<Shadow values, or hairlines instead of shadows.>

## Shapes

<Radii and the concentric rule: inner radius = outer radius - padding, never below 4px.>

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
