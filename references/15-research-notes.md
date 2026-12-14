# 15. Research notes: what the papers and the less famous sources say

Read when a decision rests on colour for data, Arabic reading, line length or tap targets, and a
rule of thumb is not enough. Every source below was opened and read for this file (dates are when
it was read, December 2026). Each line says what the source shows, how strong that is, and what
design-craft does with it. Where sources disagree, both sides are given.

| Source | Kind | What it shows | Strength |
|---|---|---|---|
| Crameri, Shephard and Heron, *The misuse of colour in science communication*, Nature Communications 11:5444, 2020 ([doi](https://doi.org/10.1038/s41467-020-19160-7)) | Peer-reviewed paper | Rainbow and jet maps have uneven lightness, so they invent edges and hide others; use perceptually uniform maps; avoid red and green at similar lightness; the map should read in greyscale; always show a colour bar | Verified, review of evidence |
| Ware, Stone and Albers Szafir, *Rainbow Colormaps Are Not All Bad*, IEEE CG&A, shown at IEEE VIS 2024 ([page](https://ieeevis.org/year/2024/program/paper_v-cga-10128890.html)) | Peer-reviewed counterpoint | Well-made rainbows can help when the task is reading exact values against a "colour ruler" or spotting global patterns; classic rainbows with erratic lightness are still a problem | Verified, argument with examples |
| Okabe and Ito, *Color Universal Design* ([jfly](https://jfly.uni-koeln.de/color)) | Niche academic site, written by two colour-blind scientists | Never carry meaning by colour alone; label lines directly instead of a legend; magenta and green instead of red and green; alternate warm and cool hues; test with colour-blind readers, since simulators are not enough | Verified, practice guide |
| Chahine, *Reading Arabic: legibility studies for the Arabic script*, PhD thesis, Leiden University, 2012 ([page](https://www.universiteitleiden.nl/en/research/research-output/humanities/reading-arabic-legibility-studies-for-the-arabic-script)) | Thesis, eye tracking with 72 readers in Beirut | More complex word shapes lower legibility; short vowels slow reading but cut regressions | Verified, experiment |
| Namoun and Alkhodre, *Towards usability guidelines for the design of effective Arabic websites*, 2019 ([arXiv](https://arxiv.org/abs/2011.02933)) | Paper, inspection of 73 Saudi sites | Paragraph text was mostly 12–16 px, often too small; many sites mix several fonts on one page; the earlier lab studies disagree on the best Arabic size (14 pt vs 18 pt) and on whether the typeface matters | Verified, observation, no reader testing |
| W3C, *Understanding SC 2.5.8 Target Size (Minimum)*, WCAG 2.2 ([w3.org](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)) | Standard | AA: 24 × 24 CSS px, or a 24 px circle around a smaller target that touches no other; exceptions for inline links, browser controls, an equivalent control, and essential cases; 44 × 44 is the enhanced level | Verified, normative |
| Butterick, *Practical Typography: line length* ([page](https://practicaltypography.com/line-length.html)) | Independent typography book on the web | 45–90 characters per line, spaces included; on the web, fit two to three alphabets on a line | Verified, expert practice |
| Peña, *Calculating line length: an arithmetic approach*, Visible Language 50(1) ([pdf](https://journals.uc.edu/index.php/vl/article/download/5917/4781/7594)) | Small design-research journal | Summarises Dyson and Kipping: readers found 55-character lines (about 68–70 with spaces) easier on screen than 25 or 100; Bringhurst's 45–75 with 66 as the ideal; novice readers suit shorter lines | Verified, review, the cited study measured preference, not speed |

## What design-craft does with it

- **Data colour:** sequential data gets a perceptually uniform ramp that reads in greyscale; red
  and green are never the only difference; series are named on the chart. A rainbow is allowed
  only when the task is reading exact values off a ruler-like legend, and then with even lightness
  steps. The science gallery (`showcase/intelligence/galleries.html#science`) uses Okabe–Ito
  colours with a name on every line; `references/02-color-type-darkmode.md` carries the rule.
- **Arabic text:** `references/07-arabic-rtl.md` already sets Arabic 1.05–1.15× the Latin size of
  the same role; on a 16 px Latin body that lands near 17–18 px, which is where the lab studies
  meet. Keep one Arabic family per page, and use vowel marks only where they remove real doubt,
  since they cost reading time. The research does not settle one ideal size, so this is a floor,
  not a law.
- **Line length:** keep `max-width: 65ch` for reading text (45–75 characters, as in
  `references/02`); shorter for beginners and children.
- **Targets:** 24 px is the AA floor the auditor can check; design-craft aims for 44 px on primary
  actions and anything used on the move.

## How the sources were found

Systematically first: the standards and the most cited papers on each question. Then sideways:
the counter-argument to each (Ware and colleagues against the anti-rainbow consensus), small
journals and single-author sites (Visible Language, jfly, Practical Typography), and theses that
rarely reach design blogs (Leiden). Only public pages were read: no logins, no paywalls, nothing
behind a block. Forum threads were read for leads but are not cited, because a thread is not
evidence.

---

## بالعربية باختصار

مصادر قرأناها فعلاً، من أشهرها إلى أقلها شهرة: ورقة Nature Communications عن سوء استخدام الألوان
في العلم (لا تستخدم خريطة قوس قزح، واستخدم تدرجاً منتظماً يُقرأ بالرمادي)، ورقة معاكسة من IEEE
تقول إن قوس قزح مفيد أحياناً لقراءة القيم بدقة، موقع Okabe وIto (لا تعتمد على اللون وحده)، أطروحة
دكتوراه من جامعة لايدن عن مقروئية الحرف العربي بتتبع العين (تعقيد شكل الكلمة يقلل المقروئية،
والتشكيل يبطئ القراءة لكنه يقلل الرجوع)، دراسة لـ73 موقعاً سعودياً (النص غالباً صغير، والدراسات
المخبرية مختلفة على المقاس الأفضل)، معيار W3C لحجم الهدف (24 بكسل كحد أدنى و44 للمستوى الأعلى)،
وطول السطر (45 إلى 90 حرفاً). لم ندخل إلى أي مصدر مغلق أو محجوب، والمنتديات استُخدمت لإيجاد
الخيوط فقط ولم نستشهد بها.
