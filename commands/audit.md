---
description: Run the deterministic validator and the De-AI checklist, then report findings by priority. Read-only.
argument-hint: "[file or folder]"
---

# Audit

1. Run `python3 <skill-dir>/scripts/validate_ui.py --ui $ARGUMENTS --format text` (use the changed UI files
   when no path is given). Add `--strict` if the user asked for a release gate.
2. Walk `references/04-de-ai-audit-checklist.md` for what the script cannot see: copy, imagery, hierarchy.
3. Report as three lists, P0 (blocks release: contrast, tap targets under 24px, broken RTL, missing focus),
   P1 (visible quality: states, rhythm, tokens) and P2 (polish). Each line: rule id if any, file and
   selector, the fix in one sentence.
4. If a finding is intentional, show the exact `dc-ignore DC-xxx: reason` comment to add instead of a fix.

Change nothing. End with the one command that would fix the most: usually `harden` or `polish`.
