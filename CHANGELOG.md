# Changelog

## 1.4.0

- **Native overlays:** the showcase viewer and the demo spec drawer are native `<dialog>` elements, and a new pattern page shows a confirm dialog, a `popover` menu, a side sheet and a `<details>` accordion with no library (#13).
- **Dark theme extraction:** `extract_tokens.py` reads `prefers-color-scheme`, `[data-theme]`, `.dark` and `light-dark()` colours as a separate dark theme (#14).
- **Brand colour exports:** `export_tokens.py` and `export_design_md.py` take `--brand` and `--mode light|dark` and build the colours with `palette.py` (#16, #18).
- **Six new validator rules:**
  - DC-023: full-height panels use `dvh` (#15).
  - DC-024 to DC-027: field labels, heading order, image `alt` and dialog names (#17).
  - DC-028: field text is 16px or more on phones (#19).

## 1.3.0

- Dark-mode secondary text contrast lifted, and quiet text tokens checked (#9).
- Contrast is checked per theme, and modern colour syntax is read (#10).
- `palette.py` builds checked light and dark tokens from one brand colour (#11).
- Native CSS reference: what the browser now does without a script (#12).

## 1.2.0

- Validator score and APCA contrast note (#5).
- Token extraction, with the `brief` and `extract` commands (#6).
- Platform conventions, a TV pattern page and three new commands (#7).
- Style dials for density, motion and character (#8).

## 1.1.0

- Measured accessibility checks, font loading and board rules (#1).
- DESIGN.md export, CI, token precedence and store-review screens (#2).
- Arabic and RTL reference, Lucide icons with RTL flags, RTL checks and four Arabic-first demos (#3).
- Icons, validator tooling, platform exports, pattern library, review commands and evals (#4).
