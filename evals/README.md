# Evals

A fixed set of eight briefs (three in Arabic) for checking that design-craft actually improves output.

1. For each brief in `briefs.json`, build the UI twice from the same prompt: once with design-craft installed
   and once without it. Save the results as `runs/with/<id>/` and `runs/without/<id>/` (HTML and CSS).
2. Score both: `python3 evals/run_eval.py --with runs/with --without runs/without --json report.json`
3. Read the pages too. The score only counts validator rule breaks (15 points per FAIL, 4 per WARN); it does
   not measure taste, hierarchy or copy. Use `commands/critique.md` for that.

4. Character: `python3 evals/character_eval.py --with runs/with --without runs/without` scores both builds
   with the signature check (visible proportion, layout, motif, type, radius steps; closeness to generic
   templates) and writes `runs/character/judge.html`, a blind A/B sheet with a three-question rubric for
   a person or a model. Score the marks with `--score runs/character/key.json --marks marks.json`.
5. Activation: run each prompt in `activation.json` with the skill installed, record whether it loaded,
   and score with `python3 evals/activation_eval.py --results recorded.json` (`--baseline` gives a
   word-overlap floor without any model).

Keep the briefs unchanged between runs so results stay comparable, and keep `runs/` out of the repository.

Latest results (2026-12-16, v1.7.0): [RESULTS.md](RESULTS.md).
