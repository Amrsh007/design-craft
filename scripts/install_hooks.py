#!/usr/bin/env python3
"""
Install the after-edit hook (hooks/validate_on_edit.py) with this folder's real path.

The agent runs a hook command from the user's project folder, so the command needs the absolute path of
the hook script. hooks/hooks.json ships with a placeholder path; this script fills it in for you.

  python3 scripts/install_hooks.py                        # print the hook block with the real path
  python3 scripts/install_hooks.py --write SETTINGS.json  # add it to an agent's settings file (other keys kept)
  python3 scripts/install_hooks.py --in-place             # rewrite hooks/hooks.json itself with the real path

Running it again replaces the design-craft hook instead of adding a second copy.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "hooks" / "validate_on_edit.py"
MANIFEST = ROOT / "hooks" / "hooks.json"
MATCHER = "Write|Edit|MultiEdit"
TIMEOUT = 20


def quote(arg: str) -> str:
    if os.name == "nt":
        return f'"{arg}"' if any(c in arg for c in ' &()^%!') else arg
    return shlex.quote(arg)


def command(python: str = sys.executable) -> str:
    """The hook command: this Python and the hook script, both as absolute paths."""
    return f"{quote(python)} {quote(str(HOOK))}"


def entry(python: str = sys.executable) -> dict:
    return {"matcher": MATCHER, "hooks": [{"type": "command", "command": command(python), "timeout": TIMEOUT}]}


def is_ours(item: dict) -> bool:
    return any("validate_on_edit.py" in str(h.get("command", "")) for h in item.get("hooks", []))


def merge(settings: dict, python: str = sys.executable) -> dict:
    """Add (or replace) the design-craft PostToolUse hook in a settings object; other keys stay."""
    hooks = settings.setdefault("hooks", {})
    post = [item for item in hooks.get("PostToolUse", []) if not is_ours(item)]
    post.append(entry(python))
    hooks["PostToolUse"] = post
    return settings


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Install the design-craft after-edit hook with its real path")
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--write", type=Path, metavar="SETTINGS",
                       help="Add the hook to this JSON settings file (created if missing; other keys kept)")
    where.add_argument("--in-place", action="store_true", help="Rewrite hooks/hooks.json with the real path")
    parser.add_argument("--python", default=sys.executable,
                        help="Python the hook runs with (default: the one running this script)")
    args = parser.parse_args(argv)

    if args.write:
        current = {}
        if args.write.exists() and args.write.read_text(encoding="utf-8").strip():
            try:
                current = json.loads(args.write.read_text(encoding="utf-8"))
            except json.JSONDecodeError as err:
                print(f"{args.write} is not valid JSON ({err}); nothing written", file=sys.stderr)
                return 1
        write_json(args.write, merge(current, args.python))
        print(f"Added the after-edit hook to {args.write}: {command(args.python)}")
        return 0
    if args.in_place:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        manifest["description"] = "Filled in by scripts/install_hooks.py; run it again if this folder moves."
        write_json(MANIFEST, merge(manifest, args.python))
        print(f"Updated {MANIFEST}: {command(args.python)}")
        return 0
    print(json.dumps(merge({}, args.python), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
