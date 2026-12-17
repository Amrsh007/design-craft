# Evals

A fixed set of eight briefs (three in Arabic) for checking that design-craft actually improves output.

1. For each brief in `briefs.json`, build the UI twice from the same prompt: once with design-craft installed
   and once without it. Save the results as `runs/with/<id>/` and `runs/without/<id>/` (HTML and CSS).
2. Score both: `python3 evals/run_eval.py --with runs/with --without runs/without --json report.json`
3. Read the pages too. The score only counts validator rule breaks (15 points per FAIL, 4 per WARN); it does
   not measure taste, hierarchy or copy. Use `commands/critique.md` for that.

Keep the briefs unchanged between runs so results stay comparable, and keep `runs/` out of the repository.

Latest results (2026-12-16, v1.7.0): [RESULTS.md](RESULTS.md).
