"""The generator offers every heritage palette and an image as the colour source (ROADMAP-v2 W3)."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class GeneratorSources(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / "showcase" / "generator.html").read_text(encoding="utf-8")

    def test_every_heritage_palette_is_a_source(self):
        ids = {p["id"] for p in json.loads((ROOT / "data" / "heritage-palettes.json").read_text(encoding="utf-8"))["palettes"]}
        select = re.search(r'<select id="gSource".*?</select>', self.page, re.S).group(0)
        offered = set(re.findall(r'<option value="([\w-]+)"', select))
        self.assertTrue(ids <= offered, ids - offered)
        self.assertIn('value="image"', select)
        self.assertIn('id="gImage"', self.page)

    def test_embedded_palettes_carry_both_themes(self):
        data = json.loads(re.search(r"const HERITAGE = (\[.*?\]);\n", self.page, re.S).group(1))
        for p in data:
            for mode in ("light", "dark"):
                with self.subTest(palette=p["id"], mode=mode):
                    self.assertEqual(set(p[mode]), {"--bg", "--surface", "--ink", "--muted", "--line", "--accent", "--accent-ink"})


if __name__ == "__main__":
    unittest.main()
