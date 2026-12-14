---
description: Write or update PRODUCT.md from what the project already shows, asking only for what is missing.
argument-hint: "[product name or folder]"
---

# Brief

Fill `PRODUCT.md` for `$ARGUMENTS` (or the current project) using `templates/product-md-template.md`.

1. Read before asking: an existing `PRODUCT.md` or `DESIGN.md`, the README, the main screens and any copy.
   Fill every line you can from them and mark each filled line with where it came from.
2. Ask the user only about lines that change the design and that nothing answers: usually the main user,
   the one primary action and the worst case. Put them in one message with your best guess beside each,
   so a reply of "yes" is enough. Ask once.
3. Write `PRODUCT.md` next to `DESIGN.md` (or at the project root). Leave a line empty rather than invent it,
   and never invent numbers, customers or quotes for "Proof we can show".

End with the three lines the next design step will lean on most: user, primary action, worst case.
