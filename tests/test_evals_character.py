"""Character and activation evals (ROADMAP-v2 D4)."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import activation_eval  # noqa: E402
import character_eval  # noqa: E402

FIX = ROOT / "tests" / "fixtures"


class Character(unittest.TestCase):
    def test_proxy_sheet_and_score(self):
        briefs = json.loads((ROOT / "evals" / "briefs.json").read_text(encoding="utf-8"))["briefs"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for b in briefs[:2]:
                for side, src in (("with", "signature-good.html"), ("without", "slop-landing.html")):
                    (tmp / side / b["id"]).mkdir(parents=True)
                    shutil.copy(FIX / src, tmp / side / b["id"] / "index.html")
            result = character_eval.proxy(tmp / "with", tmp / "without", [b["id"] for b in briefs[:2]])
            self.assertGreater(result["with_mean_signature"], result["without_mean_signature"])
            key = character_eval.sheet(tmp / "with", tmp / "without", briefs[:2], tmp / "out", seed=1)
            self.assertTrue((tmp / "out" / "judge.html").exists())
            marks = {bid: {"character": next(k for k, v in sides.items() if v == "with")} for bid, sides in key.items()}
            self.assertEqual(character_eval.score(key, marks)["with_preferred"], "2 of 2")


class Activation(unittest.TestCase):
    def test_scoring(self):
        perfect = {c["id"]: c["activate"] for c in activation_eval.CASES}
        self.assertEqual(activation_eval.score(perfect)["accuracy"], 1.0)
        self.assertGreaterEqual(activation_eval.score(activation_eval.baseline())["accuracy"], 0.8)


if __name__ == "__main__":
    unittest.main()
