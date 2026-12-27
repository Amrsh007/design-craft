#!/usr/bin/env python3
"""
Activation eval: does the skill load when it should, and stay out of trivial edits?

  python3 evals/activation_eval.py --results recorded.json   # {"a01": true, "n01": false, ...}
  python3 evals/activation_eval.py --baseline                # word overlap with SKILL.md's description

--baseline never calls a model: it flags a prompt as activating when it shares design words with the
skill description, as a floor to compare a real agent's recorded results against.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "activation.json").read_text(encoding="utf-8"))["cases"]
DESIGN_AR = {"صمّم", "صمم", "تصميم", "أيقونة", "بانر", "واجهة", "ألوان", "لوحة", "اعمل"}


def description_words() -> set[str]:
    text = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
    desc = re.search(r"^description:\s*(.+)$", text, re.M).group(1).lower()
    return {w for w in re.findall(r"[a-z]{4,}", desc)} | {"design", "redesign", "palette", "colour", "icon", "screen", "screens", "page"}


def baseline() -> dict:
    words = description_words()
    out = {}
    for c in CASES:
        tokens = set(re.findall(r"[a-z]{4,}", c["prompt"].lower())) | set(c["prompt"].split())
        out[c["id"]] = bool(tokens & words or tokens & DESIGN_AR) and not re.search(r"\b\d+px\b|rename|margin", c["prompt"], re.I)
    return out


def score(results: dict) -> dict:
    tp = sum(1 for c in CASES if c["activate"] and results.get(c["id"]))
    fn = [c["id"] for c in CASES if c["activate"] and not results.get(c["id"])]
    fp = [c["id"] for c in CASES if not c["activate"] and results.get(c["id"])]
    should = sum(1 for c in CASES if c["activate"])
    return {"recall": f"{tp} of {should}", "missed": fn, "false_activations": fp,
            "accuracy": round(1 - (len(fn) + len(fp)) / len(CASES), 2)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Score skill activation on fixed prompts")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--results", type=Path)
    group.add_argument("--baseline", action="store_true")
    args = ap.parse_args(argv)
    results = baseline() if args.baseline else json.loads(args.results.read_text(encoding="utf-8"))
    print(json.dumps(score(results), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
