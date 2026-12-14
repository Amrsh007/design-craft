---
description: Load worst-case Arabic and English data into the UI, find what breaks, and fix it.
argument-hint: "[file or folder]"
---

# Stress

1. Read `<skill-dir>/templates/stress-data.json`. It holds worst-case values in both languages: very long
   and very short names, long unbroken words, mixed Arabic/Latin runs, large and negative numbers, empty
   values, many items and zero items.
2. For `$ARGUMENTS` (or the UI changed in this session), swap the sample data for each case in turn, in
   Arabic (`dir="rtl"`) and in English, at 360 px and at the widest layout.
3. Note every break: overflow, clipped text, wrapped buttons, misordered bidi text, numbers that lose
   alignment, layouts that collapse with zero items or explode with many.
4. Fix each with the general rule, not a one-off: `min-width: 0` on flex children, `overflow-wrap: anywhere`
   on user text, line clamps with a full-text tooltip, `<bdi>` around mixed runs, tabular figures, an empty
   state, pagination or virtualisation for long lists.
5. Keep the sample data swap out of the final files unless the user asks to keep a stress fixture.
   Report each break and its fix in one line.
