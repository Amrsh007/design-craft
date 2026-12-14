---
description: Review a flow against Nielsen's ten usability heuristics and list the problems by severity. Read-only.
argument-hint: "[flow, screens or URL]"
---

# Heuristic

Walk `$ARGUMENTS` as its main user would (from `PRODUCT.md` if present), one task at a time. Change nothing.

Check each screen against the ten heuristics:
1. Visibility of system status
2. Match between the system and the real world
3. User control and freedom (undo, cancel, back)
4. Consistency and standards (including the platform's, see `references/10-platform-conventions.md`)
5. Error prevention
6. Recognition rather than recall
7. Flexibility and efficiency of use
8. Aesthetic and minimalist design
9. Help users recognise, diagnose and recover from errors
10. Help and documentation

Report each problem on one line: severity 0–4 (4 blocks the task), heuristic number, screen and element,
what the user runs into, and the fix in one sentence. Sort by severity, then end with the three fixes that
would help the most. Do not invent research findings or user quotes.
