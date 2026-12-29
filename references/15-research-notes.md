# 15. Research notes: what the papers and the less famous sources say

Read when a decision rests on colour for data, colour pairs for icons and logos, Arabic reading, line
length or tap targets, and a rule of thumb is not enough. Every source in the first table was opened
and read for this file (dates are when it was read, December 2026); the table on icons, logos and TV
banners says for each source how it was read, because some were reached only as a summary or an
abstract. Each line says what the source shows, how strong that is, and what design-craft does with
it. Where sources disagree, both sides are given.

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
  steps. The science gallery (https://amrsh007.github.io/design-craft/intelligence/galleries.html#science) uses Okabe–Ito
  colours with a name on every line; `references/02-color-type-darkmode.md` carries the rule.
- **Arabic text:** `references/07-arabic-rtl.md` sets Arabic 1.05–1.20× the Latin size of the same
  role, starting at 1.10× and tuned per font pair from measured letter heights; on a 16 px Latin body
  that lands near 17–19 px, which is where the lab studies meet. Keep one Arabic family per page, and use vowel marks only where they remove real doubt,
  since they cost reading time. The research does not settle one ideal size, so this is a floor,
  not a law.
- **Line length:** keep `max-width: 65ch` for reading text (45–75 characters, as in
  `references/02`); shorter for beginners and children.
- **Targets:** 24 px is the AA floor the auditor can check; design-craft aims for 44 px on primary
  actions and anything used on the move.

## Colour for icons, logos and TV banners

The rules built on these sources are in `references/16-icon-banner-color.md`. "Whole" means the text was
read from start to end. "Summary" means a page reader's summary, so details may be missing. "Abstract"
means only the published abstract: its claim is reported, its method was not checked.

| Source | How it was read | What it shows | Strength |
|---|---|---|---|
| Schloss and Palmer, *Aesthetic response to color combinations*, Attention, Perception, & Psychophysics 73:551–571, 2011 ([doi](https://doi.org/10.3758/s13414-010-0027-0)) | Whole, except the online supplement | Liking of a pair rises with similar hue, cool colours and a difference in lightness; harmony explains 62.3% of liking; complementary pairs are not liked more; a logo-like figure looks best with lightness contrast on a cool ground; saturated red grounds were the most disliked. A pair that looks *similar* is not the same as one that is *liked*: lightness contrast lowers similarity but not harmony | Verified, four experiments, 48 people, 992 pairs |
| Palmer and Schloss, *Color Preference*, Encyclopedia of Color Science and Technology, 2015 ([pdf](https://sites.socsci.uci.edu/~kjameson/ECST/Palmer_Schloss_ColorPreference.pdf)) | Whole | Blue is liked most, olive and brown least; people like colours of things they like; saturated colours win as swatches and lose on objects; black, grey and white were chosen for a luxury sedan | Verified, review by the same authors |
| Zhou, Xiao, Yoon and Zhu, *The Color of Status*, Journal of Consumer Research 52(6):1232–1252, 2025 ([doi](https://doi.org/10.1093/jcr/ucaf029)) | Abstract | Less saturated product colours raise a luxury brand's perceived status, through a sense of heritage; weaker when the brand is recent, reversed when it presents itself as innovative | Seven studies by its abstract; method not checked |
| Wang, Wang, Mu and Sun, *What is the glamor of black-and-white?*, Journal of Consumer Behaviour 21(5):973–986, 2022 ([doi](https://doi.org/10.1002/cb.2030)) | Abstract | Black-and-white luxury ads are judged more luxurious than coloured ones | Three studies by its abstract; ads, not icons |
| Adam and Wen, *How visual complexity signals brand status*, Journal of the Academy of Marketing Science 54(5):1458–1484, 2026 ([doi](https://doi.org/10.1007/s11747-026-01178-w)) | Abstract | More hues, and hues less alike, lower perceived status; the effect of detailed edges is U-shaped | 400,000+ images and one experiment by its abstract |
| Ottosson, *A perceptual color space for image processing* (OKLab) ([page](https://bottosson.github.io/posts/oklab/)) and Evil Martians, *OKLCH in CSS* ([page](https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl)) | Summary | Why equal L looks equally light across hues, and how to lower chroma when a colour leaves sRGB | Practice; the space is not a model of taste |
| The Fashion Law, *A Primer on Color Trademarks*, 2026 ([page](https://www.thefashionlaw.com/indicators-of-source-a-primer-on-color-trademarks/)) | Whole | In US law one colour can be a trademark once buyers link it to the brand, through long, consistent and exclusive use | Trade press, not legal advice |
| Katerina Perez on signature colours of jewellery houses ([page](https://katerinaperez.com/articles/power-of-signature-colour-for-jewellery-brands)); Bentley on satin paint ([page](https://www.bentleymedia.com/en/newsitem/1590-bentley-expands-range-of-satin-paint-finishes-for-even-greater-personalisation-options)); Wikipedia on colour theory, harmony, Itten, British racing green, oxblood and lapis lazuli | Summary | Terms, history, and why houses keep one colour | Background only; no rule rests on them |
| Android, *TV app icon and banner guidelines* ([page](https://developer.android.com/design/ui/tv/guides/system/tv-app-icon-guidelines)) and Apple, *Human Interface Guidelines: App icons* ([page](https://developer.apple.com/design/human-interface-guidelines/app-icons)) | Whole | Banner and layer sizes, the name in the banner, safe zones, no black tile on watchOS | Verified, platform rules |
| W3C, *WCAG 2.2*, 1.4.3 and 1.4.11 ([w3.org](https://www.w3.org/TR/WCAG22/#contrast-minimum)) | The two criteria | Text that is part of a logo has no contrast requirement; interface graphics need 3:1 | Verified, normative |

**Not read, so not used:** the ESCP page on *The Color of Status* (403; the paper's abstract above was read
instead), Business of Fashion on owning a colour (403), Kolenda on greyscale luxury (429), a Journal du Luxe
article on house colours (404), and Yue and Xia on logo colour and brand status, 2026 (only its library
record was reachable). A search summary also pointed to a master's thesis from Hasselt that found high
saturation raising purchase intention in luxury ads. It could not be opened, and it points the other way.

**What design-craft does with it:**
- Pairs for icons and logos come from one hue family, or a neutral with one colour, and are separated by
  lightness. "Complementary" is never given as a reason.
- The advice on quiet, dark grounds is labelled as our conclusion. The experiments measure average liking of
  plain squares and the icon table shows what known houses choose; neither proves that a colour causes a
  feeling of luxury.
- For a brand that wants to look innovative, the quiet palette is optional, because the 2025 study reverses there.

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
وطول السطر (45 إلى 90 حرفاً).

وعن ألوان الأيقونات والشعارات وبانر التلفاز جدول منفصل يذكر كيف قُرئ كل مصدر: كاملاً أو ملخصاً أو ملخص
الورقة المنشور فقط. الخلاصة: الناس يفضلون لونين متقاربين في الصبغة ومختلفين في الإضاءة، والألوان المتقابلة
ليست مفضّلة أكثر، والأرضية الحمراء المشبعة هي الأقل قبولاً. والمصادر التي لم نستطع فتحها مذكورة بالاسم ولم
نستشهد بها. ولا شيء من هذا يثبت أن لوناً معيناً يسبب الإحساس بالفخامة.

لم ندخل إلى أي مصدر مغلق أو محجوب، والمنتديات استُخدمت لإيجاد
الخيوط فقط ولم نستشهد بها.
