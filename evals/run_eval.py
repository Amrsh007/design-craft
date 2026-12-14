#!/usr/bin/env python3
"""
Compare UI built with and without design-craft on the fixed briefs in briefs.json.

Produce the outputs first (any model or person), one folder per brief id:

    runs/with/<brief-id>/index.html      built with the skill installed
    runs/without/<brief-id>/index.html   built from the same brief without it

Then score them with the deterministic validator:

    python3 evals/run_eval.py --with runs/with --without runs/without [--json report.json]

Score per brief = 100 - 15 x FAIL - 4 x WARN (floored at 0). It measures rule breaks only, not taste: read
the pages too. This script never calls a model.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import validate_ui  # noqa: E402

FAIL_COST, WARN_COST = validate_ui.FAIL_COST, validate_ui.WARN_COST


def load_briefs() -> list[dict]:
    return json.loads((HERE / "briefs.json").read_text(encoding="utf-8"))["briefs"]


def score_folder(folder: Path) -> dict | None:
    if not folder.is_dir():
        return None
    files = validate_ui.collect_ui_paths([str(folder)])
    if not files:
        return None
    fails = warns = 0
    failed_ids: set[str] = set()
    for f in files:
        for issue in validate_ui.audit_ui_file(f):
            if issue["level"] == "FAIL":
                fails += 1
                failed_ids.add(issue.get("id", "?"))
            elif issue["level"] == "WARN":
                warns += 1
                failed_ids.add(issue.get("id", "?"))
    return {"files": len(files), "fail": fails, "warn": warns,
            "score": max(0, 100 - FAIL_COST * fails - WARN_COST * warns), "rules": sorted(failed_ids)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--with", dest="with_dir", required=True, help="Folder of outputs built with the skill")
    ap.add_argument("--without", dest="without_dir", required=True, help="Folder of outputs built without it")
    ap.add_argument("--json", help="Write the full report to this file")
    args = ap.parse_args(argv)

    rows = []
    for b in load_briefs():
        w = score_folder(Path(args.with_dir) / b["id"])
        wo = score_folder(Path(args.without_dir) / b["id"])
        rows.append({"id": b["id"], "lang": b["lang"], "with": w, "without": wo})

    def cell(r):
        return "  —  " if r is None else f"{r['score']:>3} ({r['fail']}F {r['warn']}W)"

    print(f"{'brief':<20} {'lang':<4} {'with skill':<16} {'without':<16}")
    for r in rows:
        print(f"{r['id']:<20} {r['lang']:<4} {cell(r['with']):<16} {cell(r['without']):<16}")
    paired = [r for r in rows if r["with"] and r["without"]]
    if paired:
        avg_w = sum(r["with"]["score"] for r in paired) / len(paired)
        avg_wo = sum(r["without"]["score"] for r in paired) / len(paired)
        print(f"\nAverage over {len(paired)} paired briefs: with {avg_w:.1f}, without {avg_wo:.1f}, "
              f"difference {avg_w - avg_wo:+.1f}")
    else:
        print("\nNo brief has both outputs yet.")
    missing = [r["id"] for r in rows if not (r["with"] and r["without"])]
    if missing:
        print("Missing outputs: " + ", ".join(missing))
    if args.json:
        Path(args.json).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
