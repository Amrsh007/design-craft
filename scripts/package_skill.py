#!/usr/bin/env python3
"""
Build the light skill package: what an agent needs at run time, without the showcase site, tests,
evals or build caches.

  python3 scripts/package_skill.py                  # writes dist/design-craft-skill.zip
  python3 scripts/package_skill.py --out my.zip --check

Kept: SKILL.md, LICENSE, references/, scripts/ (with dbkit), icons/, templates/, commands/,
platforms/, hooks/, and the data files the scripts read at run time. Left out: showcase/ (the site,
about 8 MB), data/build and data/pages (site-database build output), tests/, evals/, docs/.
--check unpacks the zip into a temporary folder and runs the core tools there.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP_DIRS = ["references", "scripts", "icons", "templates", "commands", "platforms", "hooks"]
KEEP_FILES = ["SKILL.md", "LICENSE", "README.md"]
KEEP_DATA = ["heritage-palettes.json", "arabic-font-metrics.json", "icon-colors.json", "sectors.json",
             "taxonomy.json", "sites", "measurements", "schema", "sources"]
SKIP_PARTS = {"__pycache__", ".cache", ".pytest_cache"}
LIMIT_MB = 8


def files() -> list[Path]:
    out = [ROOT / f for f in KEEP_FILES if (ROOT / f).exists()]
    roots = [ROOT / d for d in KEEP_DIRS] + [ROOT / "data" / d for d in KEEP_DATA]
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
            z.write(p, Path("design-craft") / p.relative_to(ROOT))
    return len(chosen), out.stat().st_size / 1_000_000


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
