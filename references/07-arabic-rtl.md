# 07 — Arabic & RTL Product Design

Load this for any Arabic or bilingual UI. `01 §5` gives the geometry basics; this file covers the
rest: direction setup, mixed-direction text, digits and dates, Arabic type, what to mirror, forms,
copy and the stress data to test with.

## 1. Direction Setup
- Root: `<html lang="ar" dir="rtl">`. Both attributes, always: `dir` drives layout, `lang` drives
  font fallback, hyphenation, screen-reader voice and `:lang(ar)` rules.
- Mixed pages: put `lang="en"` (and `dir="ltr"` only when the block is a whole LTR paragraph) on the
  English parts; don't switch the page direction for one sentence.
- User-generated text (names, comments, search queries, chat) gets `dir="auto"` so each entry takes
  the direction of its first strong character.
- Never hard-code `left`/`right`. Logical equivalents follow `dir` for free:

| Physical | Logical |
|---|---|
| `margin-left` / `padding-right` | `margin-inline-start` / `padding-inline-end` |
| `left: 0` / `right: 0` | `inset-inline-start: 0` / `inset-inline-end: 0` |
| `text-align: left` | `text-align: start` |
| `border-left` | `border-inline-start` |
| `border-top-left-radius` | `border-start-start-radius` |
| `float: left` | `float: inline-start` |

- Flex and grid already follow `dir`: `flex-direction: row` starts on the right in RTL. Don't add
  `row-reverse` for Arabic.
- Never mirror a container with `transform: scaleX(-1)`: it mirrors the glyphs too. Mirror only
  individual direction icons (§6).
- Motion with a direction: drive the sign from a token so one rule serves both directions.

```css
:root { --dir: 1; }
[dir="rtl"] { --dir: -1; }
.sheet-enter { transform: translateX(calc(var(--dir) * 24px)); }
```

## 2. Mixed-Direction Text (Bidi)
Arabic sentences constantly hold LTR runs: numbers, prices, phone numbers, emails, codes, product
names. Without isolation the Unicode bidi algorithm reorders the punctuation around them.
- Wrap every inserted LTR value in `<bdi>` (or a span with `unicode-bidi: isolate`). This matters most
  for values joined by `-`, `/`, `+`, `:` or parentheses: `<bdi>+966 55 123 4567</bdi>`,
  `<bdi>INV-2026/0142</bdi>`, `<bdi>user@example.com</bdi>`.
- Template strings: isolate the variable, not the sentence. `تم إرسال الرمز إلى <bdi>{phone}</bdi>`.
- Plain-text contexts (notifications, `<title>`, `aria-label`) can't hold tags: use the Unicode
  isolates `U+2068 FSI … U+2069 PDI` around the value.
- Arabic punctuation inside Arabic text: comma `،`, semicolon `؛`, question mark `؟`. Keep Latin
  punctuation inside English runs. Quotation marks: `«…»` or `"…"`, one style per product.
- Prices: amount then currency in Arabic copy (`<bdi>1,250.00</bdi> ر.س`) or the ISO code (`SAR`);
  match the market's convention and use one form across the product.

## 3. Digits, Numbers, Dates
- **Digit system:** Western digits (`0–9`) are the norm in most Arabic apps and in Maghreb markets;
  Arabic-Indic digits (`٠–٩`) are common in print, government and religious content in the Gulf,
  Egypt and the Levant. Persian/Urdu use the Eastern set (`۰–۹`) — never mix it into Arabic. Pick one
  system per product and keep it in tables, charts and inputs alike.
- Let the platform format: `new Intl.NumberFormat('ar-SA')` gives Arabic-Indic digits; force Western
  digits with the `-u-nu-latn` extension (`'ar-SA-u-nu-latn'`). Inputs must accept both systems and
  normalise to Western digits before validation and storage.
- Separators follow the locale: Arabic-Indic numbers use `٬` (thousands) and `٫` (decimal).
- `font-variant-numeric: tabular-nums` for prices, balances, timers and table columns; check that
  the chosen Arabic font ships tabular figures for the digit set you show.
- **Calendars:** Saudi government, religious and many Gulf products need Hijri dates, often next to
  Gregorian. Use `Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura', { dateStyle: 'long' })`. Label
  which calendar a date uses when both appear (`هـ` / `م`).
- Week start and weekend vary by country (Saturday or Sunday start; Friday–Saturday weekend in most
  of the Gulf). Read it from the locale or a setting, never hard-code Monday.
- **Plurals:** Arabic has six plural forms (zero, one, two, few 3–10, many 11–99, other). Use
  `Intl.PluralRules('ar')` and translation keys per form; never build `"5 " + "رسائل"` by hand.

## 4. Arabic Typography
- **Visual size:** at the same `font-size`, Arabic letter bodies look smaller than Latin x-height.
  Set Arabic `1.05–1.20×` the Latin size of the same role. Start at `1.10×`, then tune per font pair
  by matching heights: `Latin x-height ÷ Arabic body height` (heh, meem, waw, sad, seen), kept inside
  the range. `scripts/arabic_size.py --arabic Cairo --latin Inter` reads the measured table
  (`data/arabic-font-metrics.json`); `--measure ar.ttf la.ttf` measures your own files. Apply it once
  (`--format css` prints this): on an Arabic page `html:lang(ar) { font-size: calc(100% * var(--ar-scale)); }`
  with type sized in `rem`; for an Arabic block inside a Latin page
  `:lang(ar):not(html):not(:lang(ar) *) { font-size: calc(1em * var(--ar-scale)); }` with type inside it in `em`.
  Never scale on bare `:lang(ar)` or `[lang="ar"]` in `em`/`%`: it matches every nested element, so the
  scale compounds (about `2×` four levels down). `validate_ui.py` warns on that pattern and when a
  declared scale leaves the range (`DC-030`).

  | Arabic + Latin (Google Fonts, measured 2026-12-25) | Scale |
  |---|---|
  | Cairo + Inter | `1.09×` |
  | Almarai + its own Latin | `1.09×` |
  | Tajawal, Alexandria, Cairo with their own Latin | `1.05×` (measured `1.00–1.03`) |
  | Readex Pro + Lexend | `1.20×` (measured `1.199`) |
  | IBM Plex Sans Arabic + IBM Plex Sans, Noto Sans Arabic + Noto Sans, Noto Naskh Arabic + Noto Serif, Amiri + EB Garamond, Vazirmatn, Rubik | `1.20×` (measured `1.22–1.54`, capped) |

  The cap is design-craft's choice, not a measured threshold: dots, harakat and tall ascenders already
  fill the Arabic line, so matching body height in full overshoots on screen. Trust the eye on the real
  pair when the cap and the page disagree.
- **Line height:** body `1.65–1.8`; headings `1.3–1.45`. Arabic ascenders, descenders and diacritics
  clip at the `1.05–1.2` heading line height used for Latin.
- **No tracking, no caps, no italic:** `letter-spacing` breaks the joins between connected letters;
  Arabic has no case, so eyebrows and `text-transform: uppercase` don't translate; synthetic italic
  slants the script wrongly. Emphasise with weight, size or colour.
- **No stretched justification:** `text-align: justify` stretches spaces or adds kashida unevenly on
  screen. Use `text-align: start`. Never insert tatweel (`ـ`) characters to stretch words.
- **Diacritics (tashkeel):** show them only where meaning needs them (Quran, poetry, teaching,
  ambiguous names); add `0.1–0.2` to the line height when they appear. Quran text needs a font
  built for it (for example `Amiri Quran`), never a UI sans.
- **Line length:** `45–70` characters; Arabic words are shorter on average, so `60ch` reads long.
- **Weights:** many Arabic families get muddy below `400` and blotchy above `700` at small sizes.
  Body `400`, emphasis `500–600`; keep `300` for `20px+` display text only.

### Open-licensed Arabic families (all SIL OFL 1.1 on Google Fonts; recheck the licence file before bundling)
| Family | Character | Latin partner | Good for |
|---|---|---|---|
| IBM Plex Sans Arabic | Neutral, technical, many weights | IBM Plex Sans | SaaS, fintech, dashboards |
| Noto Sans Arabic / Noto Kufi Arabic | Plain, wide script coverage | Noto Sans | Government, multilingual products |
| Noto Naskh Arabic | Classic book Naskh | Noto Serif | Long reading, articles |
| Readex Pro | Rounded, friendly, variable | (built-in Latin) | Consumer apps, onboarding |
| Tajawal | Light geometric | (built-in Latin) | Marketing, light UI |
| Cairo | Compact, contemporary Kufi | (built-in Latin) | Dense mobile UI, commerce |
| Almarai | Plain, high legibility | Inter | Banking, forms |
| El Messiri | Display, calligraphic accents | Fraunces | Headlines, brands |
| Amiri | Traditional Naskh serif | Amiri (Latin) | Religious, literary, certificates |

Pair one Arabic family with one Latin family of similar stroke contrast and x-height; give both the
same weight scale. Font stack example:
`font-family: "IBM Plex Sans Arabic", "IBM Plex Sans", system-ui, "Segoe UI", Tahoma, sans-serif;`

## 5. What Mirrors in RTL
| Mirror | Keep as is |
|---|---|
| Reading order of nav, tabs, breadcrumbs, steppers | Phone numbers, codes, emails, URLs, math |
| Back/next arrows, chevrons, carousels, swipe direction | Media play/pause/seek, video and audio progress |
| Sidebar side, drawer edge, sheet entry direction | Clocks, timers, circular refresh arrows |
| Progress bars, sliders, hold-to-confirm sweep | Logos, product photos, maps, real objects |
| Text alignment, list bullets, form label side | Checkmarks, search magnifier, `+`/`×` |
| Toggle switch "on" side | Keyboard shortcut keys (`Ctrl+K`), charts' numeric values |

Charts: put the value axis on the start side (right in RTL) and keep one time direction across the
product. Time running right-to-left matches reading order; left-to-right matches many financial
sources. Pick one, label the axis, and never mix the two on one screen.

## 6. Icons in RTL
The bundled set (`icons/manifest.json`) flags each icon `"rtl": "mirror"` or `"keep"`. Flip only the
flagged ones with `[dir="rtl"] .icon--mirror { transform: scaleX(-1); }`; `scripts/icons.py svg`
adds the class for you.
- **Author in LTR terms:** "next" is `arrow-right` / `chevron-right` and "back" is `arrow-left`, even on an
  Arabic-only page. The mirror class turns them, so an RTL-drawn `chevron-left` for "next" ends up
  pointing backwards.
- **Mirror:** arrows and chevrons for back/next, send, reply, forward, undo/redo, list and checklist
  icons, sidebar panels, shopping cart, delivery truck, volume, megaphone, half star, log in/out.
- **Keep:** clocks and history, play/pause/skip, checkmarks, search, refresh, up/down arrows,
  currency and finance marks, calendars, logos, and anything showing a real object.
- A question-mark icon reads as Latin `?`; for Arabic-only products prefer a text label (`مساعدة`)
  or an info icon over a mirrored glyph.

## 7. Forms
- Labels sit on the start side or above; required marks and helper text follow the label's side.
- Force `dir="ltr"` on fields whose content is always LTR — email, URL, phone, IBAN, card number,
  verification code, password — and keep them aligned with the Arabic form:
  `[dir="rtl"] input[dir="ltr"] { text-align: right; }`. Keep their placeholders as LTR examples.
- Names: one "full name" field or four-part names (first, father, grandfather, family); allow
  `≥ 60` characters and don't reject `ال`, hyphens or spaces. `dir="auto"` on free-text fields.
- Search: normalise before matching — strip tashkeel and tatweel, and treat `أ إ آ ا` as one letter,
  `ة/ه` and `ى/ي` as matches. Show results with the user's original spelling.
- Validation messages in plain Arabic, one sentence, saying how to fix it: `أدخل رقم جوال من 9 أرقام
  يبدأ بـ 5` beats `المدخل غير صالح`.
- Phone inputs: country code outside the field or as a fixed LTR prefix; accept Arabic-Indic digits.

## 8. Arabic Copy
- Modern Standard Arabic for government, finance and health; a light, consistent dialect only where
  the brand voice is local and informal. Never mix the two on one screen.
- Write Arabic first or rewrite after translation; literal translations read stiff (`انقر هنا`,
  `مرحباً بعودتك` everywhere). Buttons are short verbs: `حفظ`, `متابعة`, `إرسال الطلب`, `إلغاء`.
- Address the user without forcing a gender where you can (verbal nouns, plural, `يُرجى`), or let
  them pick how to be addressed; don't default to masculine silently.
- Relative time uses the plural rules: `منذ دقيقة`, `منذ دقيقتين`, `منذ ٣ دقائق`, `منذ ١١ دقيقة`
  (`Intl.RelativeTimeFormat('ar')` handles it).

## 9. Arabic Stress Data
Run every Arabic screen with these before calling it done:
```text
Long name:        عبدالرحمن بن محمد بن عبدالعزيز آل سعود الحربي
Mixed sentence:   تم تحويل 12,849,300.50 ر.س إلى الحساب SA03 8000 0000 6080 1016 7519
Phone & email:    +966 55 123 4567 · support@example.com
Code in text:     رقم الطلب INV-2026/0142 (قيد المراجعة)
Arabic-Indic:     ١٢٬٨٤٩٬٣٠٠٫٥٠ — ٢٤ ساعة — ١٤٤٨/٠٦/٢٣ هـ
Diacritics:       وَإِذَا سَأَلَكَ عِبَادِي عَنِّي فَإِنِّي قَرِيبٌ
English inside:   تحديث iOS 18.2 متاح الآن على iPhone 15 Pro Max
Long unbroken:    https://example.com/ar/services/المعاملات/تجديد-الهوية?ref=2026
Single letter:    ب
Dialect mix test: ابغى أطلب — لازم يكون عندي حساب؟
```
Also: `360px` width, `200%` text zoom, dark mode, and the same screen in English to check both
directions share one layout.

## 10. Pass Conditions
- `<html>` has both `lang` and `dir`; English islands carry `lang="en"`.
- `0` physical `left`/`right` properties in component CSS (logical properties only).
- `0` `letter-spacing` or `text-transform: uppercase` on Arabic text; `0` `scaleX(-1)` on containers.
- Every inserted LTR value inside Arabic copy is isolated (`<bdi>` or `unicode-bidi: isolate`).
- One digit system per product; inputs accept both and normalise.
- Only `rtl: mirror` icons flip; play, clocks and checkmarks don't.
- Arabic line height `≥ 1.6` for body text; heading line height `≥ 1.25`.

`scripts/validate_ui.py` checks the first three automatically for any page with `lang="ar"` or
`dir="rtl"`.
