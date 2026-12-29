# After-edit hook

`validate_on_edit.py` audits an HTML or CSS file right after a coding agent writes or edits it. It reads the
hook payload on stdin, runs `scripts/validate_ui.py` on the file and, when there are findings, exits with code 2
so the agent sees them and fixes them in the same turn. Other files and clean files exit 0 silently.
Set `DC_HOOK_LEVEL=fail` to report failures only.

## Install

The agent runs the hook command from your project folder, so the command needs the absolute path of this
folder. `hooks.json` ships with a placeholder (`/absolute/path/to/design-craft/...`); let the installer fill it in
instead of editing it by hand:

```bash
python3 scripts/install_hooks.py                        # print the block with the real path, to paste
python3 scripts/install_hooks.py --write SETTINGS.json  # add it to your agent's project settings file
python3 scripts/install_hooks.py --in-place             # fill in hooks/hooks.json here, for agents that load it
```

`--write` keeps every other key in the settings file and creates the file when it is missing. Running the
installer again replaces the design-craft hook rather than adding a second one. The command uses the Python
that ran the installer (`--python` picks another) and quotes paths with spaces. Move the skill folder, and
run the installer again.
