"""Smoke tests for the exporters, the style search and the icon kit. Run: python3 -m unittest discover -s tests"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import export_tokens  # noqa: E402
import extract_tokens  # noqa: E402
import palette  # noqa: E402
import validate_ui  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class Exporters(unittest.TestCase):
    def test_every_style_exports_to_every_format(self):
        systems = export_tokens.load_systems()
        self.assertEqual(len(systems), 35)
        for s in systems:
            data = export_tokens.gather(s)
            for fmt, writer in export_tokens.WRITERS.items():
                with self.subTest(style=s["id"], fmt=fmt):
                    out = writer(data)
                    self.assertGreater(len(out), 200)
                    self.assertNotIn("None", out)
                    if fmt == "dtcg":
                        tokens = json.loads(out)
                        self.assertEqual(tokens["color"]["accent"]["$type"], "color")

    def test_flutter_colours_are_argb(self):
        out = export_tokens.to_flutter(export_tokens.gather(export_tokens.load_systems()[0]))
        self.assertRegex(out, r"Color\(0x[0-9A-F]{8}\)")

    def test_brand_colour_replaces_the_style_colours(self):
        import palette
        base = export_tokens.gather(export_tokens.load_systems()[0])
        sets = palette.build("#1F7A6D")
        for mode in ("light", "dark"):
            d = export_tokens.with_brand(base, "#1F7A6D", mode)
            with self.subTest(mode=mode):
                self.assertEqual(d["mode"], mode)
                self.assertEqual(d["colors"]["accent"], palette.hexa(sets[mode]["accent"]))
                self.assertEqual(d["colors"]["background"], palette.hexa(sets[mode]["bg"]))
                self.assertEqual(d["type"], base["type"])  # type, radii and motion stay the style's
                for fmt, writer in export_tokens.WRITERS.items():
                    self.assertNotIn("None", writer(d), fmt)
                self.assertIn("darkTheme" if mode == "dark" else "theme:", export_tokens.to_flutter(d))
        out = run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--brand", "#1F7A6D", "--mode", "dark", "--format", "qss")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(palette.hexa(sets["dark"]["bg"]).upper(), out.stdout.upper())
        self.assertEqual(run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--mode", "dark").returncode, 2)
        self.assertEqual(run(SCRIPTS / "export_tokens.py", "--style", base["id"], "--brand", "nope").returncode, 2)

    def test_design_md_with_a_brand_colour(self):
        import palette
        sets = palette.build("#1F7A6D")
        out = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--brand", "#1F7A6D", "--mode", "dark")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(f'background: "{palette.hexa(sets["dark"]["bg"])}"', out.stdout)
        self.assertIn(f'primary: "{palette.hexa(sets["dark"]["accent"])}"', out.stdout)
        self.assertIn("**Mode:** dark", out.stdout)
        self.assertIn("**Brand colour:** #1F7A6D", out.stdout)
        plain = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper")
        self.assertNotIn("Brand colour", plain.stdout)
        other_mode = run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--mode", "dark")
        self.assertEqual(other_mode.returncode, 0, other_mode.stderr)  # built from the system's own accent
        self.assertIn("**Mode:** dark", other_mode.stdout)
        self.assertNotIn("Brand colour", other_mode.stdout)
        self.assertEqual(run(SCRIPTS / "export_design_md.py", "--style", "ember-paper", "--brand", "nope").returncode, 2)

    def test_translucent_line_keeps_alpha(self):
        self.assertEqual(export_tokens.argb_hex("rgba(255,255,255,0.10)"), "0x1AFFFFFF")
        self.assertEqual(export_tokens.css_hex("rgba(255,255,255,0.10)"), "#FFFFFF1A")


class ExtractTokens(unittest.TestCase):
    FIX = ROOT / "tests" / "fixtures" / "legacy-styles.html"

    def test_roles_from_usage(self):
        r = extract_tokens.analyse([str(self.FIX)])
        self.assertEqual(r["roles"]["--bg"], "#FAFAF7")
        self.assertEqual(r["roles"]["--ink"], "#1B1C1E")
        self.assertEqual(r["roles"]["--accent"], "#1F5D3A")
        self.assertEqual(r["roles"]["--surface"], "#FFFFFF")
        self.assertEqual(r["roles"]["--line"], "#E4E3DE")

    def test_drift_and_grid(self):
        r = extract_tokens.analyse([str(self.FIX)])
        accent = next(p for p in r["palette"] if p["hex"] == "#1F5D3A")
        self.assertIn("#1E5C39", accent["merged"])  # hover shade one step away is the same colour
        self.assertEqual(r["spacing_base"], 4)
        self.assertEqual(r["off_grid_spacing"], [6, 10, 18])
        self.assertEqual(r["type_ratio"], 1.333)

    def test_named_custom_properties_win(self):
        with tempfile.TemporaryDirectory() as tmp:
            css = Path(tmp) / "theme.css"
            css.write_text(":root{--primary:#7A2E8C;--background:#0E0F12;--text:#ECEDEE;--border:rgba(255,255,255,.1)}"
                           ".a{background:#FF0000;color:#00FF00}", encoding="utf-8")
            roles = extract_tokens.analyse([tmp])["roles"]
        self.assertEqual(roles["--accent"], "#7A2E8C")
        self.assertEqual(roles["--bg"], "#0E0F12")
        self.assertEqual(roles["--ink"], "#ECEDEE")
        self.assertEqual(roles["--line"], "rgba(255, 255, 255, 0.1)")

    def test_cli_formats(self):
        for fmt, marker in (("css", ":root {"), ("design-md", "name: Extracted draft"), ("text", "Colour roles")):
            with self.subTest(fmt=fmt):
                out = run(SCRIPTS / "extract_tokens.py", self.FIX, "--format", fmt)
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertIn(marker, out.stdout)
        data = json.loads(run(SCRIPTS / "extract_tokens.py", self.FIX, "--format", "json").stdout)
        self.assertEqual(data["files"], 1)

    def test_dark_theme_is_kept_apart(self):
        sheets = {
            "media": ":root{--bg:#FAFAF7;--text:#1B1C1E;--primary:#1F5D3A}"
                     "@media (prefers-color-scheme: dark){:root{--bg:#111214;--text:#ECEDEE;--primary:#7CC79A}}"
                     "@media (min-width: 600px){.card{background:#FFFFFF}}",
            "attribute": "body{background:#F7F7F5;color:#202124}.btn{background:#0B57D0;color:#FFFFFF}"
                         "[data-theme=\"dark\"] body{background:#121212;color:#E8E8E8}"
                         "[data-theme=\"dark\"] .btn{background:#A8C7FA;color:#062E6F}",
            "light-dark": ":root{color-scheme:light dark;--bg:light-dark(#FFFFFF,#0F1012);"
                          "--ink:light-dark(#111111,#EEEEEE);--accent:light-dark(oklch(0.5 0.15 250),oklch(0.75 0.12 250))}",
        }
        expect = {"media": ("#FAFAF7", "#111214", "#1B1C1E", "#ECEDEE"),
                  "attribute": ("#F7F7F5", "#121212", "#202124", "#E8E8E8"),
                  "light-dark": ("#FFFFFF", "#0F1012", "#111111", "#EEEEEE")}
        for how, css in sheets.items():
            with self.subTest(how=how), tempfile.TemporaryDirectory() as tmp:
                (Path(tmp) / "a.css").write_text(css, encoding="utf-8")
                r = extract_tokens.analyse([tmp])
                bg, dark_bg, ink, dark_ink = expect[how]
                self.assertEqual(r["dark_mechanism"], how)
                self.assertEqual((r["roles"]["--bg"], r["dark_roles"]["--bg"]), (bg, dark_bg))
                self.assertEqual((r["roles"]["--ink"], r["dark_roles"]["--ink"]), (ink, dark_ink))
                light = {p["hex"] for p in r["palette"]}
                self.assertNotIn(dark_bg, light)  # dark colours stay out of the light palette
                out = extract_tokens.to_css(r)
                self.assertIn({"media": "@media (prefers-color-scheme: dark)", "attribute": '[data-theme="dark"] {',
                               "light-dark": "@media (prefers-color-scheme: dark)"}[how], out)

    def test_no_dark_rules_means_no_dark_roles(self):
        r = extract_tokens.analyse([str(self.FIX)])
        self.assertEqual(r["dark_roles"], {})
        self.assertNotIn("dark", extract_tokens.to_css(r))


class Palette(unittest.TestCase):
    BRANDS = ["#1F7A6D", "#FACC15", "#7C3AED", "#E11D48", "#000000", "#FFFFFF",
              "oklch(0.55 0.15 250)", "hsl(30 90% 45%)", "rgb(0, 120, 255)"]

    def test_every_brand_gives_a_passing_set_in_every_scheme(self):
        for brand in self.BRANDS:
            sets = palette.build(brand)
            for scheme in ("attribute", "class", "media"):
                verdict = validate_ui.check_contrast(palette.to_css(sets, scheme))[0]
                self.assertEqual(verdict["level"], "PASS", f"{brand} {scheme}: {verdict['detail']}")

    def test_reading_text_and_button_labels_meet_apca(self):
        for brand in self.BRANDS:
            for theme, t in palette.build(brand).items():
                for ground in ("bg", "surface", "surface-2"):
                    self.assertGreaterEqual(abs(validate_ui.apca_lc(t["ink"], t[ground])), 90, f"{brand} {theme} ink")
                    self.assertGreaterEqual(abs(validate_ui.apca_lc(t["muted"], t[ground])), 63, f"{brand} {theme} muted")
                self.assertGreaterEqual(abs(validate_ui.apca_lc(t["accent-ink"], t["accent"])), 60, f"{brand} {theme} label")

    def test_brand_hue_is_kept(self):
        light = palette.build("#1F7A6D")["light"]
        self.assertEqual(palette.hexa(light["accent"]), "#1F7A6D")  # already passes, so left alone
        hue = palette.to_oklch((0x1F, 0x7A, 0x6D))[2]
        self.assertLess(abs(palette.to_oklch(light["accent-text"])[2] - hue), 4)

    def test_cli(self):
        out = run(SCRIPTS / "palette.py", "#2F5B8F", "--format", "json")
        self.assertEqual(out.returncode, 0, out.stderr)
        data = json.loads(out.stdout)
        self.assertEqual(sorted(data), ["dark", "light"])
        self.assertIn("--accent-ink", data["dark"])
        self.assertEqual(run(SCRIPTS / "palette.py", "not-a-colour").returncode, 2)


class StyleSearch(unittest.TestCase):
    def test_english_and_arabic_queries(self):
        self.assertIn("fintech", run(SCRIPTS / "query_styles.py", "bank").stdout)
        self.assertEqual(run(SCRIPTS / "query_styles.py", "بنك").returncode, 0)

    def test_random_draw_is_repeatable(self):
        a = run(SCRIPTS / "query_styles.py", "--random", "4", "--seed", "11", "--json").stdout
        b = run(SCRIPTS / "query_styles.py", "--random", "4", "--seed", "11", "--json").stdout
        self.assertEqual(a, b)
        self.assertEqual(len({x["id"] for x in json.loads(a)}), 4)


class IconKit(unittest.TestCase):
    def test_svg_kit_without_optional_png_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = run(SCRIPTS / "app_icon_kit.py", "--svg", ROOT / "icons" / "lucide" / "star.svg",
                      "--bg", "#1F5D3A", "--out", tmp, "--name", "Test")
            self.assertEqual(res.returncode, 0, res.stderr)
            for name in ("favicon.svg", "icon-maskable.svg", "site.webmanifest", "head-tags.html"):
                self.assertTrue((Path(tmp) / name).exists(), name)
            manifest = json.loads((Path(tmp) / "site.webmanifest").read_text(encoding="utf-8"))
            self.assertTrue(any(i.get("purpose") == "maskable" for i in manifest["icons"]))


class Hook(unittest.TestCase):
    def test_hook_reports_findings_with_exit_2(self):
        payload = json.dumps({"tool_input": {"file_path": str(ROOT / "tests" / "fixtures" / "bad-landing.html")}})
        res = subprocess.run([sys.executable, str(ROOT / "hooks" / "validate_on_edit.py")], input=payload,
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(res.returncode, 2)
        self.assertIn("DC-022", res.stderr)

    def test_hook_ignores_other_files(self):
        payload = json.dumps({"tool_input": {"file_path": str(ROOT / "README.md")}})
        res = subprocess.run([sys.executable, str(ROOT / "hooks" / "validate_on_edit.py")], input=payload,
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
