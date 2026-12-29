# 04 — De-AI Audit Checklist, P0–P2 Triage & Stress Tests

## 1. The 13 "AI-Generated Slop" Telltales (And Fixes)
| # | AI Slop Symptom | Mandatory Fix |
|---|---|---|
| 1 | Purple→blue gradients & decorative glowing hero blobs | Flat, deliberate single accent (`10%`); put color in the actual product UI |
| 2 | 3 identical feature cards (rounded icon box + heading + 2 lines) | Break symmetry with Bento (`2fr 1fr`), 1 hero metric + 3 secondary, or real product preview |
| 3 | Nested cards inside cards (`card > card > card`) | Flatten hierarchy with spacing, hairline `1px` borders, or subtle surface steps |
| 4 | Emoji used as UI icons (`🚀 ✨ 🔥`) | Single consistent open-source vector icon set with uniform stroke weight (the bundled Lucide subset in `icons/`, see `icons/README.md`) |
| 5 | Heavy uniform drop shadows (`16px` / `25%` black) on everything | Shadows ONLY on truly floating layers; 2-layer subtle elevation elsewhere |
| 6 | Multiple competing Primary buttons on one screen | Exactly **1 Primary CTA** per view; demote secondary actions to outline or text link |
| 7 | Generic copy & fake stats (`10K+ users`, `99.9%`, `Welcome back, Jordan`) | Specific outcome headline (fails competitor-swap test), real named proof, date ranges + sparklines |
| 8 | Pricing page with 3 glowing cards, 12 checkmarks each, `-17%` badge | Anchor 1 highlighted tier, 1 badge max, list only deltas (`Everything in Starter, plus…`), show dollar savings (`$98/yr`) |
| 9 | Mixed/unplanned typography (`ALL CAPS + italic serif + tiny mono` soup) | 1–2 font families, 2 weights (`400/600` or `400/700`), strict modular scale, sentence case headings |
| 10 | Decorative section numbers (`01. 02.`), eyebrows above every heading, arrows on every button | Strip non-functional ornament; keep numbers only for genuine sequential steps |
| 11 | Bouncy/springy entrance animations on every block | Smooth ease-out (`cubic-bezier(.16,1,.3,1)`), no bounce; fast & calm settling |
| 12 | Gray text on colored backgrounds or `opacity: 0.5` disabled buttons | Use dark/light high-contrast ink (`≥ 4.5:1`) and explicit semantic state tokens |
| 13 | Model default taste: the same look whatever the brief (warm cream background + serif display + terracotta accent, or Inter + slate + `rounded-2xl` on everything, or dark mode + neon accent) | Derive the palette, type and radius from the product, audience and brand before styling; if the result could ship for an unrelated product unchanged, pick a different direction from `06` or the board (`validate_ui.py` DC-038 warns on the three looks) |

## 2. P0 / P1 / P2 Redesign Audit Protocol
When auditing an existing UI before redesigning, classify every finding by severity:
- **P0 — Critical / Blocker:** Broken mobile layout (fixed `1440px` clipping at `< 640px`), contrast failure `< 4.5:1`, missing `loading/empty/error` states, unsafe destructive action without confirmation/undo, unreachable keyboard focus, tap targets `< 44px`, multiple conflicting primary CTAs.
- **P1 — High / Visual Hierarchy & Craft:** Inconsistent spacing off the `4/8pt` grid, nested radius mismatch, AI slop patterns (icon boxes, blobs, equal cards), unreadable line length (`> 75ch`), missing `tabular-nums`, hover-dependent touch actions.
- **P2 — Polish / Delight:** Optical alignment (`+8%` play icon, circle `+13%`), tinted neutrals (`~4%` brand hue), scroll-state restoration, micro-interaction curves, keyboard shortcut discoverability (`⌘K`).

## 3. Real-Content & Edge-Case Stress Test
Before finalizing any screen or component, test all 5 inputs:
1. **Empty:** Zero items / first-run user (must show guided Empty State).
2. **Minimal:** 1 character (`A`), `$0`, 1 row.
3. **Extreme Overflow:** 40+ character name + emoji (`Dr. Abdulrahman Al-Mansoori-Al-Harbi 🌟`), long unbroken URL, `12,849,300.50 SAR`.
4. **Accessibility Scale:** `200%` text zoom / iOS `Larger Accessibility Sizes` (rows may need to stack vertically; zero clipped text).
5. **Narrow & RTL:** `360px` viewport width + `dir="rtl"` Arabic mirror check.

## 4. Existing Project Tokens Come First
Before proposing tokens, look for the project's own: `DESIGN.md`, theme files (`tailwind.config.*`, `theme.ts`, `tokens.json`, `:root` CSS variables, `Color` assets, Flutter `ThemeData`). When they exist:
- Use them as-is and map any new need to the nearest existing token; don't add a parallel palette or a second accent.
- Propose a token change only when an audit finding needs it (for example a `< 4.5:1` pair), name the token, the old and new value, and the reason, and wait for the user's yes.
- A style system from this skill is a starting point for new products or explicit redesigns only; never paint it over an existing brand.

## 5. Verifiable Design Guardrails Formula
Replace vague words (`"make it premium"`) with measurable pass/fail assertions:
- *Pass when:* `0` raw hex colors outside `:root`; `0` emoji icons; spacing strictly in `{4,8,12,16,24,32,48}`; all tap targets `≥ 44px`; `1` primary CTA per screen; `prefers-reduced-motion` present; contrast `≥ 4.5:1`.
