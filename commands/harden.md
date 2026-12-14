---
description: Add the missing states, accessibility, RTL and failure handling so the UI survives real use.
argument-hint: "[file or folder]"
---

# Harden

For `$ARGUMENTS` (or the UI changed in this session):

1. List every data view and every action. For each, add what is missing of: empty, loading (skeleton after
   ~300 ms), error with retry, offline, success, disabled, and long-content overflow. Follow
   `references/09-patterns-screens.md` §1.
2. Forms: labels tied to inputs, `autocomplete`, `inputmode`, errors under the field with `aria-invalid`
   and `aria-describedby`, validation on blur.
3. Accessibility: 44px targets on touch, focus order, `aria-current` on navigation, live regions for async
   results, `prefers-reduced-motion`, contrast measured in both themes.
4. RTL: logical properties only, directional icons with `icon--mirror`, numbers and Latin runs in `<bdi>`,
   `dir="ltr"` on email, phone, code and URL fields (`references/07-arabic-rtl.md`).
5. Run `validate_ui.py --strict`. If `scripts/render_check.py` can run (Playwright installed), run it at 360
   and 1280 px in both themes; otherwise say it was skipped.
6. Report what you added as a short checklist.
