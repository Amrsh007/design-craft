#!/usr/bin/env python3
"""
PostToolUse hook for coding agents: audit an HTML or CSS file right after the agent writes or edits it.

Reads the hook payload on stdin, runs scripts/validate_ui.py on `tool_input.file_path` and, when the
file has findings, exits with code 2 so the agent sees them and can fix them in the same turn.
Any other file, or a clean file, exits 0 silently. Set DC_HOOK_LEVEL=fail to report failures only.

hooks/hooks.json is a template, not a live install: the agent runs the command from the user's project
folder, so a relative path would not find this file. `python3 scripts/install_hooks.py` prints the block with
this folder's real path, `--write SETTINGS.json` adds it to an agent's settings file and `--in-place` fills in
hooks/hooks.json (hooks/README.md).
"""

import json
import os
import sys
sys.dont_write_bytecode = True  # the scripts import each other; keep __pycache__ out of the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

UI_SUFFIXES = {".html", ".htm", ".css"}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    tool_input = payload.get("tool_input") or {}
    file_path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not file_path or Path(file_path).suffix.lower() not in UI_SUFFIXES:
        return 0
    path = Path(file_path)
    if not path.is_absolute() and payload.get("cwd"):
        path = Path(payload["cwd"]) / path
    if not path.exists():
        return 0

    import validate_ui  # imported late so non-UI edits stay fast

    levels = {"FAIL"} if os.environ.get("DC_HOOK_LEVEL", "").lower() == "fail" else {"FAIL", "WARN"}
    findings = [it for it in validate_ui.audit_ui_file(path) if it["level"] in levels]
    if not findings:
        return 0
    lines = [f"design-craft found {len(findings)} issue(s) in {path.name}:"]
    for it in findings:
        lines.append(f"- [{it['level']}] {it.get('id', '')} {it['check']}: {it['detail']}")
    lines.append("Fix them, or add `<!-- dc-ignore DC-xxx: reason -->` when a finding is intended.")
    print("\n".join(lines), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
