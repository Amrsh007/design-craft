# Design Craft v2 roadmap: character, not AI slop

Source: the full review of Dec 26, 2026 (main `d6e5141`). Goal in the owner's words:
designs built on standards and geometry so they come out alive and with personality, not AI slop.

Rules for whoever continues this work:
- Work top to bottom. One branch and one PR per item (or small group). Never merge into main;
  the owner merges each PR himself.
- CI must be green before an item is ticked.
- After each item: tick it here (push to branch `roadmap-v2`, PR "Roadmap v2"), note branch + PR,
  and update the progress copy kept outside the repo (`design-craft-plan/PROGRESS.md`).
- Every new branch starts from the current `main`.

Legend: `[ ]` todo · `[~]` in progress · `[x]` done (PR open or merged)

## Phase 1 — Confirmed bugs (P1)
- [x] **B1** DC-005: regex `\b(99\.9%|10K\+)\b` never matches "10K+ users" / "99.9% uptime". Use lookarounds; add tests.
- [x] **B2** DC-028: also flag `maximum-scale=1` / `user-scalable=no` in the viewport meta (reference 03 already claims it).
- [x] **B3** Removing the focus outline (`outline:none|0`) with no `:focus-visible` replacement is a FAIL (WCAG 2.4.7), not a WARN.
- [x] **B4** The after-edit hook breaks outside this folder: `hooks.json` uses a relative path, and the docs claim a plugin install that does not exist.
- [x] **B5** DC-011 contrast only checks token pairs: also check literal colour/background pairs in CSS rules and inline `style`.
- [x] **B6** DC-012 tap targets: estimate size from padding + line-height/font-size when no explicit size is set.
- [x] **B7** `heritage_palette.py --list | head` raises BrokenPipe.

## Phase 2 — Signature step and anti-sameness (P0, the core goal)
- [x] **S1** Reorder the workflow: frame the product → reuse project tokens → only if none, choose a palette source → signature → lock tokens. Update SKILL.md, platforms/ prompts, cursor rule.
- [x] **S2** Mandatory **Signature** step: new `references/19-signature.md` + a `## Signature` section in DESIGN.md exports with 3–5 measurable decisions tied to the source: proportion system (ref 18), one geometric motif (`geometry_svg.py`) and where it lives, a heritage layout pattern instead of a card grid, a font pairing with a reason (not Inter by default), one motion moment.
- [x] **S3** Validator rule DC-031 "Signature declared": a DESIGN.md (when present) must carry the Signature section with at least 3 filled decisions.
- [x] **S4** Anti-sameness rules (WARN in apps, FAIL on landing/brand pages via `<meta name="dc-page" content="landing">`):
  - DC-032 three or more sibling cards with the same icon-box + title + paragraph structure;
  - DC-033 stat strip in the hero, or mono/uppercase eyebrows above more than half the headings;
  - DC-034 Inter or system-ui as the only typeface on a marketing page;
  - DC-035 one border-radius value on every element;
  - DC-036 the same demo figure repeated across pages (e.g. `$184,920`) — `--all` cross-file check.
- [x] **S5** `scripts/signature_check.py`: "swap the source" test (rebuild with another palette; if only colours change, the design is generic) + structural fingerprint compared with a small library of generic templates.
- [x] **S6** Diversify palette backgrounds: 30 of 36 are warm cream. Add cool, white and deep grounds; make `image_palette.py` the first source when an image exists.

## Phase 3 — The site practises what it preaches
- [x] **W1** Rebuild the showcase shell from a heritage palette (e.g. Umayyad Damascus or Alhambra) with a geometric motif and a characterful font pair; remove hero stat strips and eyebrows; replace the six-card directory with an editorial layout.
- [x] **W2** Palettes page: every palette shown in its own heritage layout and motif (bands for Mesopotamia, field-and-border + `tile-12-hex` for Iznik, ablaq for Damascus). Show APCA Lc next to WCAG; pairs under Lc 60 marked "large text only".
- [x] **W3** Colour card on the home page; heritage palettes and image source as options in the generator.
- [x] **W4** Study page: the 22-chapter colour study on the site.
- [~] **W5** Demos: unique content per system (no `$184,920` / "Sample X Co." reuse) and varied page shells, not the same top bar + pills + "5 Pages" badge.

## Phase 4 — Docs, packaging, evaluation (P2)
- [x] **D1** Fix stale numbers (7 export formats, 32 mirrored icons, Doherty 400ms / instant 100ms, version) and generate counts from one source.
- [x] **D2** SKILL.md word cap ~500 (or move explanation to a reference); description as trigger words, not counts.
- [ ] **D3** Light skill package (SKILL.md + references + scripts + needed data, a few MB); showcase and site data kept separately.
- [ ] **D4** New evals: blind visual judgement of "character / not AI slop" from screenshots, activation test, run on current version.
- [ ] **D5** Tests for `generate_design_board.py`; a dark mode for each of the 35 systems.
- [x] **D6** Note in commands/README that `$ARGUMENTS` commands need an agent CLI with slash commands.

## Merge order and where to resume
PRs #36 to #45 were merged into main on Dec 27, 2026.
Next items, in order: W3 part 2 (heritage palettes + image in the generator),
W5 part 2 (varied demo shells, arabic/store.html cards), D3, D4, D5.
Start new branches from main.

## Log
| Item | Branch | PR | Status |
|---|---|---|---|
| B1,B2,B3,B5,B6,B7 | `fix/validator-bugs` | #37 | merged Dec 27 |
| B4 | `fix/plugin-hook` | #38 | merged Dec 27; template + absolute path (vendor names banned by hygiene rule, so no plugin manifest) |
| S1,S2,S3,S4,S5,D2(cap) | `feat/signature-step` | #39 | merged Dec 27, built on #37 (merge #37 first); held on old site: DC-032 2 pages (W1), DC-036 demos (W5) |
| S6 | `feat/palette-grounds` | #40 | merged Dec 27, built on #39; cream grounds 30 -> 22 of 36 |
| W1 | `feat/site-shell-damascus` | #41 | merged Dec 27, built on #40; shell + home done, not seen in a browser yet; arabic/store.html cards still held |
| W5 | `feat/demo-content` | #42 | part 1: unique figures + clients (DC-036 passes); still open: varied demo shells, arabic/store.html cards |
| W2 | `feat/palettes-character` | #43 | merged Dec 27, built on #42; layouts + tiles + APCA |
| W3 | `feat/palettes-character` | #43 | part 1: colour band on home; still open: heritage palettes + image in the generator |
| D1,D6 | `docs/stale-numbers` | #44 | merged Dec 27, built on #43 |

| D2 | `docs/stale-numbers` | #44 | word cap 500 in #39; trigger-word description added to #44 |
| W4 | `feat/study-pages` | #45 | merged Dec 27, built on #44; 19 of 22 chapters (intro and last two not in the saved files) |
| W3 | `feat/generator-sources` | #46 | colour source select: system, 36 heritage palettes, or an image (read in the browser) |
