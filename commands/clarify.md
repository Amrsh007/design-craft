---
description: Rewrite interface copy (labels, buttons, errors, empty states, confirmations) in plain Arabic and English.
argument-hint: "[file, folder or screen]"
---

# Clarify

Improve the words in `$ARGUMENTS`, not the layout.

1. List every piece of UI copy: buttons, labels, hints, errors, empty and success states, confirmations, toasts.
2. Rewrite each to these rules:
   - Buttons say what happens, verb first, two or three words: "Save draft", "احفظ المسودة". Never "OK" or "Submit".
   - Errors say what went wrong and how to fix it, without blame: "Card expired. Use another card."
   - Empty states say why it is empty and give the one next step.
   - A destructive confirmation names the thing and the result: "Delete 3 photos? This cannot be undone."
   - Arabic is written for Arabic readers, not translated word for word: Modern Standard Arabic that sounds
     natural, the same term for the same thing everywhere, Western or Arabic-Indic digits as the product uses.
   - No filler ("Please note", "Simply"), no exclamation marks in errors, no invented numbers or quotes.
3. Keep text that a layout depends on within about 30% of its old length, or flag the layout to check.

Show a before/after table, then apply the changes if the user asked for edits.
