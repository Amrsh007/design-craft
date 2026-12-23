# 05 — Domain Rules: Apps, Web, Desktop, Dashboards, Icons & Brand

Design standards for every medium: mobile, web, dashboards, desktop software, icons, brand and print.

## 1. Mobile Apps (iOS & Android)
- **Viewport & Margins:** Fluid across `360–440pt`, `16px` horizontal screen padding, respect Safe Areas (`env(safe-area-inset-*)`).
- **Native Respect:** On iOS, use the system font + `Dynamic Type` (`relativeTo` text styles + `@ScaledMetric`) + the system symbol set (`outline` inactive, `.fill` active); on Android, the platform symbol set + `48dp` targets.
- **Navigation:** Bottom tab bar `≤ 5` items with clear labels (or icon + active pill); inputs `≥ 16px` font size to prevent auto-zoom; use Bottom Sheets (`15% / 50% / 92%`) instead of centered desktop modals.
- **First-Run & App Store:** Show value ("aha" moment) before paywall/signup; request permissions in context (not cold launch); App Store screenshots unified at `1320×2868` with consistent brand tokens.
- **Screens that store review looks at (design them, don't leave them to engineering):**
  - **Permission primer:** shown right before the feature needs it; one plain sentence on what the user gets, and exactly **one neutral button** (`Continue` / `Next`) that leads to the system dialog. No `Allow`, `Not now`, `Skip` or close `X` on the primer, and it can't be swiped away. Design the state after `Don't Allow` too: the feature stays usable and a quiet link to Settings appears only when the user tries it again.
  - **Paywall:** the **full billed price** (`$39.99/year`) is the most prominent price; any per-month breakdown is smaller. Show renewal terms, a working **Restore Purchases**, and Terms and Privacy links on the paywall itself. One primary button, and a clear way to close.
  - **Empty states:** a visual cue, one sentence on the benefit, and **one primary action** that creates the first item or loads a sample. Never a bare "No items yet".
  - **Account deletion:** if users can create an account, Settings has a visible **Delete account** entry with a clear confirmation step (destructive colour, what gets deleted, what happens to an active subscription). Google Play also asks for a web page where users can request deletion; give it the same wording.

## 2. Websites & Landing Pages
- **Hero Discipline:** Specific outcome headline (`clamp(36px, 6vw, 72px)`, `line-height: 0.95–1.1`, `tracking: -0.03em`) + 1 primary CTA + 1 quiet secondary link + real product visual (not stock blobs).
- **Section Rhythm:** `padding-block: 56px → 88px → 112–128px` across breakpoints; container `max-width: 1200–1280px`.
- **Pricing & Checkout:** Highlight 1 recommended plan, show dollar savings, 1-click annual toggle, clear trust proof, zero dark patterns (no fake countdowns or hidden fees).
- **Editorial / Cinematic Motion:** Use `animation-timeline: view()` or IntersectionObserver reveals (`opacity 0→1 + translateY 16–24px`, `0.6–0.85s cubic-bezier(.16,1,.3,1)`); pause offscreen videos.

## 3. SaaS Dashboards & Data Visualization
- **Visual Hierarchy:** 1 Hero KPI (large, `tabular-nums`, optional sparkline) + 3 secondary metrics; avoid equal-sized card walls.
- **Dense Productivity Mode:** `13–14px` body, `32–40px` compact rows, `1px` hairline borders (`rgba(255,255,255,.08)` dark / `#E8E8EC` light), single semantic accent, `≤ 150ms` transitions, `⌘K` command palette + discoverable keyboard shortcuts.
- **Data Tables:** Row heights `36 / 48 / 60px`; right-align (or `text-align: end`) numeric columns with `tabular-nums`; sticky header; on mobile (`< 640px`) **restructure into stacked cards**, never shrink into unreadable horizontal squints.
- **Charts That Don't Lie:** Start bar axes at `0`, avoid pie charts for `> 3–4` slices (use horizontal bars), use colorblind-safe palettes + direct data labels.

## 4. Desktop Software (Windows Fluent/WinUI, macOS AppKit, Cross-Platform Electron/Qt)
- **Window & Shell Architecture:** Respect native titlebar/window controls (`32–40px` top chrome), collapsible sidebar (`220–280px`, persists width & state), split-pane draggable handles (`Handles are UI` — clear hit area + subtle visual grip + double-click reset).
- **Density & Pointer Precision:** Support tighter desktop rhythm (`4px` grid, `32–36px` toolbar buttons, `28–32px` list rows) while keeping clear hover/focus/selection states (`selected` vs `focused` vs `active`).
- **Power-User Ergonomics:** Full keyboard navigation (`Tab`, arrow keys, `Enter`, `Esc`), `Ctrl/⌘K` command bar, right-click context menus (`Rename / Duplicate / Delete` separated by dividers), multi-select (`Shift`/`Ctrl` click + bulk action bar), non-blocking status bar & inline editing.
- **Multi-Window & Persistence:** Restore window geometry, sidebar state, open tabs, and scroll position on relaunch.

## 5. Icons, App Icons & Logos
Full icon rules, the bundled Lucide set and the app-icon kit: `08-icon-system.md`. Colours of an app icon, a logo or a TV banner: `16-icon-banner-color.md`, checked by `scripts/icon_colors.py`.
- **UI Icon Systems:** Pick one open-source icon library; lock uniform **bounding box** (`16 / 20 / 24px`) and uniform **stroke weight** (`1.5px` or `2px`) matching adjacent text weight; apply `1–3px` optical centering for asymmetric glyphs.
- **App Icons (iOS/Android/Desktop):**
  - Design on a `1024×1024` master grid with safe inner zone (`~68–76%`) so OS squircle/circle masks never clip the mark.
  - Test at `16px`, `32px`, `60px`, and on Light, Dark, and Tinted/Monochrome OS home screens.
  - NEVER use a stock system or library icon as your app icon or brand logo: it cannot be distinctive.
- **Logos & Brand Identity:**
  - Design in **pure black & white first**; test inverted on pure black.
  - **10% Minimum Stroke Rule:** Thinnest stroke ≥ `10%` of mark height so it survives favicon/small sizes.
  - Define clear **Protected Space** (e.g., height of logo symbol or `x`-height) and lockups (Horizontal, Stacked, Icon-only).
  - **Print & Production:** Convert brand specs to `CMYK` + `Pantone (PMS)` alongside `RGB/Hex`; include `3mm` bleed and explicit dielines for packaging; use ISO 216 (`A4/A5`) or US Letter (`612×792pt`).
