#!/usr/bin/env python3
"""
Character eval: is the output alive and distinct, or generic? Two parts, neither calls a model.

1. Automated proxy (always runs): for each brief, scripts/signature_check.py scores both builds for
   visible signature decisions and closeness to generic templates, and the swap test compares the
   with-skill builds across briefs (if every brief got the same structure, the skill produced a template).
2. Blind judgement sheet: writes judge.html with each brief's two builds side by side as A and B in a
   random order, and a rubric (character, distance from AI slop, fit to the brief). A person or a model
   marks it; key.json holds which side was which and is opened only after judging.

    python3 evals/character_eval.py --with runs/with --without runs/without --out runs/character
    python3 evals/character_eval.py --score runs/character/key.json --marks marks.json
"""

from __future__ import annotations

import argparse
import html
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import signature_check  # noqa: E402

RUBRIC = [
    ("character", "Has its own character: a proportion, a layout, type and ornament that belong to this brief"),
    ("not_slop", "Free of AI defaults: no identical icon cards, hero stat strip, eyebrows everywhere, default fonts"),
    ("fit", "Fits the brief's audience and language (Arabic briefs read as Arabic-first, not translated)"),
]


def page_of(folder: Path) -> Path | None:
    for name in ("index.html", "index.htm"):
        if (folder / name).exists():
            return folder / name
    found = sorted(folder.glob("*.html"))
    return found[0] if found else None


def proxy(with_dir: Path, without_dir: Path, briefs: list[str]) -> dict:
    rows, with_shapes = [], []
    for bid in briefs:
        row = {"brief": bid}
        for side, root in (("with", with_dir), ("without", without_dir)):
            page = page_of(root / bid)
            if page is None:
                row[side] = None
                continue
            fp = signature_check.fingerprint(page)
            ok, _ = signature_check.verdict(fp)
            row[side] = {"signature": fp["signature_score"], "generic": fp["generic_similarity"], "ok": ok}
            if side == "with":
                with_shapes.append(fp["shapes"])
        rows.append(row)
    same = sum(1 for i, a in enumerate(with_shapes) for b in with_shapes[i + 1:] if a == b and a)
    pairs = len(with_shapes) * (len(with_shapes) - 1) // 2
    scored = [r for r in rows if r.get("with") and r.get("without")]
    return {
        "rows": rows,
        "with_mean_signature": round(sum(r["with"]["signature"] for r in scored) / len(scored), 2) if scored else None,
        "without_mean_signature": round(sum(r["without"]["signature"] for r in scored) / len(scored), 2) if scored else None,
        "with_identical_structures": f"{same} of {pairs} brief pairs",
    }


def sheet(with_dir: Path, without_dir: Path, briefs: list[dict], out: Path, seed: int) -> dict:
    rng = random.Random(seed)
    key, blocks = {}, []
    for b in briefs:
        a_side = rng.choice(["with", "without"])
        b_side = "without" if a_side == "with" else "with"
        key[b["id"]] = {"A": a_side, "B": b_side}
        frames = []
        for label, side in (("A", a_side), ("B", b_side)):
            page = page_of((with_dir if side == "with" else without_dir) / b["id"])
            src = html.escape(str(page.resolve().as_uri())) if page else ""
            frames.append(f'<figure><figcaption>{label}</figcaption><iframe src="{src}" title="{label}" loading="lazy"></iframe></figure>')
        questions = "".join(f"<li>{html.escape(text)}: A / B / same</li>" for _, text in RUBRIC)
        blocks.append(f'<section><h2>{html.escape(b["id"])}</h2><p>{html.escape(b.get("brief", ""))}</p>'
                      f'<div class="pair">{"".join(frames)}</div><ol>{questions}</ol></section>')
    out.mkdir(parents=True, exist_ok=True)
    (out / "judge.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Blind character judgement</title>'
        '<style>body{font:16px/1.5 Georgia,serif;margin:2rem}section{margin-block:3rem}'
        '.pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem}iframe{inline-size:100%;block-size:70vh;border:1px solid #888}'
        '</style></head><body><h1>Blind character judgement</h1><p>Mark each question A, B or same. Do not open key.json until done.</p>'
        + "".join(blocks) + "</body></html>", encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    return key


def score(key: dict, marks: dict) -> dict:
    """marks: {brief: {"character": "A"|"B"|"same", ...}} -> share of answers that prefer the with-skill build."""
    wins = total = 0
    per = {name: [0, 0] for name, _ in RUBRIC}
    for bid, answers in marks.items():
        for q, pick in answers.items():
            if pick not in ("A", "B") or bid not in key:
                continue
            total += 1
            win = key[bid][pick] == "with"
            wins += win
            per.setdefault(q, [0, 0])
            per[q][0] += win
            per[q][1] += 1
    return {"with_preferred": f"{wins} of {total}", "by_question": {q: f"{w} of {t}" for q, (w, t) in per.items() if t}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Character eval: signature proxy and a blind judgement sheet")
    ap.add_argument("--with", dest="with_dir", type=Path)
    ap.add_argument("--without", dest="without_dir", type=Path)
    ap.add_argument("--out", type=Path, default=Path("runs/character"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--score", type=Path, help="key.json from an earlier run")
    ap.add_argument("--marks", type=Path, help="The judge's answers as JSON")
    args = ap.parse_args(argv)
    if args.score:
        print(json.dumps(score(json.loads(args.score.read_text()), json.loads(args.marks.read_text())), indent=2))
        return 0
    if not (args.with_dir and args.without_dir):
        ap.error("--with and --without are required (or --score with --marks)")
    briefs = json.loads((HERE / "briefs.json").read_text(encoding="utf-8"))["briefs"]
    result = proxy(args.with_dir, args.without_dir, [b["id"] for b in briefs])
    sheet(args.with_dir, args.without_dir, briefs, args.out, args.seed)
    (args.out / "proxy.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    print(f"Blind sheet: {args.out / 'judge.html'} (key in key.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
