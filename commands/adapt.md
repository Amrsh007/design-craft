---
description: Carry a design to another platform or size (iOS, Android, Windows, macOS, web, TV) using that platform's own conventions.
argument-hint: "[file or screen] to [platform or size]"
---

# Adapt

Move `$ARGUMENTS` to the named platform without copying the old layout across.

1. Read `references/10-platform-conventions.md` for the target: target sizes, navigation pattern, safe areas,
   window size classes, keyboard or remote input. Keep the tokens; change only what the platform changes.
2. Rebuild navigation for the target (tab bar, navigation rail, sidebar, menu bar, TV side navigation),
   not a shrunken or stretched copy. Keep the one primary action in the same place in the flow.
3. Check input: touch targets, pointer density with a stated floor, full keyboard paths on desktop,
   D-pad paths and one visible focus on TV. Arabic layouts flip their navigation and focus order together.
4. Run `audit` on the result. A target smaller than 44px is allowed only with the platform's floor and a
   `dc-ignore DC-012: reason` comment.

State the platform assumption in one line if the user did not name one, and go on.
