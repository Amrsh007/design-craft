# Eval results — with vs without design-craft

Run on **2026-12-16** against design-craft **v1.7.0** (commit `faf0a3e`), using the fixed
briefs in [`briefs.json`](briefs.json) unchanged, scored with
`python3 evals/run_eval.py --with runs/with --without runs/without`.

## Headline

| | Average score | FAILs | WARNs |
|---|---|---|---|
| **With design-craft** | **99.5 / 100** | 0 | 1 |
| Without (control) | 68.8 / 100 | 6 | 40 |
| **Difference** | **+30.8 points** | | |

Score per brief = 100 − 15 × FAIL − 4 × WARN, from `scripts/validate_ui.py` (28 rules).

## Per brief

| Brief | Lang | With skill | Without | Δ |
|---|---|---|---|---|
| saas-landing | en | 100 (0F 0W) | 88 (0F 3W) | +12 |
| clinic-booking | ar | 100 (0F 0W) | 80 (0F 5W) | +20 |
| ops-dashboard | en | 100 (0F 0W) | 69 (1F 4W) | +31 |
| grocery-checkout | ar | 96 (0F 1W) | 50 (2F 5W) | +46 |
| settings-panel | en | 100 (0F 0W) | 53 (1F 8W) | +47 |
| news-reader | ar | 100 (0F 0W) | 76 (0F 6W) | +24 |
| onboarding-fitness | en | 100 (0F 0W) | 73 (1F 3W) | +27 |
| desktop-files | en | 100 (0F 0W) | 61 (1F 6W) | +39 |

Arabic briefs averaged 98.7 with the skill vs 68.7 without; English briefs 100 vs 68.8.
Arabic pages are audited against all 28 rules (English against 23), so the Arabic scores
include the extra RTL checks (logical properties, Arabic letter-spacing, mirroring scope).

The single remaining WARN with the skill is DC-012 (tap targets) on grocery-checkout:
28px radio/checkbox glyphs inside full 56px tappable rows, so the effective target
exceeds 44px. One DC-012 finding on desktop-files was silenced in-code with a stated
reason (dense pointer-first desktop window, 32–36px controls, full keyboard paths).

## What the control group got wrong

Most frequent rule breaks without the skill, out of 8 pages:

- **DC-007 hover guard — 8/8.** Every control page put hover styles outside
  `@media (hover: hover)`, so they stick on touch devices.
- **DC-008 token discipline — 7/8.** Raw hex values scattered outside token blocks.
- **DC-012 tap targets — 6/8.** Interactive elements under 44px.
- **DC-010 emoji icons — 5/8.** Emoji used as interface icons.
- **DC-001 reduced motion, DC-011 WCAG contrast — 4/8 each.** The FAILs came from
  these two: missing `prefers-reduced-motion` fallbacks and token pairs below AA.
- **DC-014 / DC-015 (RTL logical properties, Arabic letter-spacing) — 2 of 3 Arabic
  pages each.** The control's Arabic pages set `lang`/`dir` correctly but used physical
  left/right properties and tracking on connected Arabic letters.

## Method

- Same model (Muse Spark) on both sides, one independent agent per page, 16 pages total.
- **With skill:** the agent read `SKILL.md`, loaded only the references relevant to its
  brief (including the Arabic RTL reference for the Arabic briefs), built the page, then
  ran `scripts/validate_ui.py` and fixed findings — the skill's intended audit loop.
- **Without skill:** the agent received only the brief and was barred from opening this
  repository, reading any skill/reference files, or running any validator. It was told to
  do its genuinely good normal work, not to lower quality.
- Neither side saw the other side's output. Identical constraints both sides: one
  self-contained `index.html`, inline CSS/JS, no external resources, working interactivity.
- Raw machine-readable output: [`results-2026-12-16.json`](results-2026-12-16.json).

## Limits — read before quoting the +30.8

- **The score is the skill's own validator.** It counts rule breaks (contrast, tap
  targets, RTL properties, token discipline…), not taste, hierarchy, or copy quality.
  A page can score 100 and still be ugly; the control pages were complete and functional.
- **One run per brief (n = 8), one model.** No repeats, so run-to-run variance is unknown.
  A different model, or the same model on another day, will land elsewhere.
- **The with-skill side includes the audit loop.** Part of the gap is the validator
  catching and fixing issues after the first draft — which is the workflow the skill
  prescribes, but it is not "the prompt alone".
- **Cost:** with-skill pages averaged ~44 KB vs ~33 KB for the control, and took an
  extra audit-and-fix pass. The skill trades output size and steps for rule compliance.
- **Shared context:** both teams were spawned from one parent conversation that knew the
  skill exists; the control team was barred from the repo, references, validator and
  checklist, but a fully blind replication would use a fresh session per page.

## Reproduce

```bash
# build runs/with/<brief-id>/index.html and runs/without/<brief-id>/index.html
# from evals/briefs.json, then:
python3 evals/run_eval.py --with runs/with --without runs/without --json report.json
```
