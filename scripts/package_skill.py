#!/usr/bin/env python3
"""
Build the light skill package: what an agent needs at run time, without the full showcase site, tests,
evals or build caches.

  python3 scripts/package_skill.py                  # writes dist/design-craft-skill.zip
  python3 scripts/package_skill.py --out my.zip --check

Kept: SKILL.md, LICENSE, references/, scripts/ (with dbkit), icons/, templates/, commands/,
platforms/, hooks/, the data files the scripts read at run time, and showcase/library/ (the pattern
pages SKILL.md points to, under 1 MB; their links to the rest of the site go to the live site). Left out:
the rest of showcase/ (about 8 MB, live at https://amrsh007.github.io/design-craft/), data/build and data/pages (site-database build
output), tests/, evals/, docs/. The repository README (screenshots, local showcase paths) is replaced
by a short package README.
--check unpacks the zip into a temporary folder, runs the core tools there and runs
`validate_ui.py --skill` on the unpacked copy, which must score 100.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP_DIRS = ["references", "scripts", "icons", "templates", "commands", "platforms", "hooks"]
KEEP_FILES = ["SKILL.md", "LICENSE"]
KEEP_SHOWCASE = ["library"]
LIVE_SITE = "https://amrsh007.github.io/design-craft/"
REPO = "https://github.com/Amrsh007/design-craft"
PACKAGE_README = f"""# design-craft (skill package)

Start with `SKILL.md`. This package holds what an agent needs at run time: references, scripts, icons,
templates, commands, platform rules, hooks (`hooks/README.md`), the data the scripts read and the pattern
pages in `showcase/library/`.

- Full showcase (35 systems, palettes, site reports): {LIVE_SITE}
- Source, tests and the full README: {REPO}
- Check this copy: `python3 scripts/validate_ui.py --skill`
"""
KEEP_DATA = ["heritage-palettes.json", "arabic-font-metrics.json", "icon-colors.json", "sectors.json",
             "taxonomy.json", "sites", "measurements", "schema", "sources"]
SKIP_PARTS = {"__pycache__", ".cache", ".pytest_cache"}
LIMIT_MB = 8


def files() -> list[Path]:
    out = [ROOT / f for f in KEEP_FILES if (ROOT / f).exists()]
    roots = ([ROOT / d for d in KEEP_DIRS] + [ROOT / "data" / d for d in KEEP_DATA]
             + [ROOT / "showcase" / d for d in KEEP_SHOWCASE])
    for r in roots:
        if r.is_file():
            out.append(r)
        elif r.is_dir():
            out += [p for p in sorted(r.rglob("*")) if p.is_file() and not SKIP_PARTS & set(p.parts)
                    and p.suffix != ".pyc"]
    return out


def build(out: Path) -> tuple[int, float]:
    out.parent.mkdir(parents=True, exist_ok=True)
    chosen = files()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in chosen:
            name = str(Path("design-craft") / p.relative_to(ROOT))
            if p.suffix == ".html" and "showcase" in p.relative_to(ROOT).parts:
                z.writestr(name, live_links(p.read_text(encoding="utf-8")))
            else:
                z.write(p, name)
        z.writestr("design-craft/README.md", PACKAGE_README)
    return len(chosen) + 1, out.stat().st_size / 1_000_000


def live_links(page: str) -> str:
    """Point a library page's links to site pages left out of the package (`../x.html`) at the live site."""
    return re.sub(r'(["\'])\.\./', lambda m: m.group(1) + LIVE_SITE, page)


def check(out: Path) -> list[str]:
    """Run the core tools from the unpacked package; return the commands that failed."""
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(out) as z:
            z.extractall(tmp)
        skill = Path(tmp) / "design-craft"
        fixture = skill / "probe.html"
        fixture.write_text('<!doctype html><html lang="en"><head><style>:root{--bg:#fff;--ink:#111}'
                           'a:focus-visible{outline:2px solid var(--ink)}</style></head><body><h1>x</h1></body></html>',
                           encoding="utf-8")
        commands = [
            ["scripts/heritage_palette.py", "damascus-umayyad"],
            ["scripts/geometry_svg.py", "star", "--points", "8"],
            ["scripts/export_design_md.py", "--style", "ember-paper", "--heritage", "ottoman-iznik"],
            ["scripts/export_tokens.py", "--help"],
            ["scripts/signature_check.py", str(fixture)],
            ["scripts/validate_ui.py", "--ui", str(fixture)],
            ["scripts/arabic_size.py", "--help"],
            ["scripts/sector_brief.py", "a banking app"],
        ]
        ok_codes = {"signature_check.py": (0, 1), "validate_ui.py": (0, 1)}
        for cmd in commands:
            run = subprocess.run([sys.executable, *cmd], cwd=skill, capture_output=True, text=True)
            allowed = ok_codes.get(Path(cmd[0]).name, (0,))
            if run.returncode not in allowed or "Traceback" in run.stderr:
                failed.append(" ".join(cmd) + f" -> {run.returncode}: {run.stderr.strip()[-200:]}")
        run = subprocess.run([sys.executable, "scripts/validate_ui.py", "--skill"], cwd=skill,
                             capture_output=True, text=True)
        if "score 100/100" not in run.stdout:
            bad = [line.strip() for line in run.stdout.splitlines() if "[FAIL]" in line or "[WARN]" in line]
            failed.append("scripts/validate_ui.py --skill -> " + ("; ".join(bad) or run.stdout.strip()[-200:]))
    return failed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the light design-craft skill package")
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / "design-craft-skill.zip")
    parser.add_argument("--check", action="store_true", help="Run the core tools from the unpacked package")
    args = parser.parse_args(argv)
    count, mb = build(args.out)
    print(f"Wrote {args.out} ({count} files, {mb:.1f} MB; limit {LIMIT_MB} MB)")
    if mb > LIMIT_MB:
        print(f"Package is over {LIMIT_MB} MB", file=sys.stderr)
        return 1
    if args.check:
        failed = check(args.out)
        for f in failed:
            print(f"FAIL {f}", file=sys.stderr)
        if failed:
            return 1
        print("Core tools run from the package.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
