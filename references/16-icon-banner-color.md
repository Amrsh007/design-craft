# 16 — Colour for app icons, logos and TV banners

Load this file to choose or judge the colours of an app icon, a logo tile, a favicon or a TV launcher
banner. Shapes, sizes and the export kit are in `08-icon-system.md`; colour inside a screen is in
`02-color-type-darkmode.md`.

Three kinds of statement are kept apart here. **Measured** numbers were read off real icons on
2026-12-23 (`data/icon-colors.json`). **Research** says what published experiments found. The
**rules** are design-craft's own conclusions from both (`Inferred`): they describe a quiet, premium
look. Nothing here proves that a colour *causes* a feeling of luxury. The measured houses were famous
before their icons existed; the icons show what they choose, and the experiments show what people like
on average.

L, C and h are OKLCH (h in degrees). Contrast is the WCAG 2 ratio.

## 1. The rules (our conclusions, not quotes)
1. **One ground and one logo colour.** Steps inside the logo (a fold, a facet) keep one hue and move
   only in lightness.
2. **A coloured ground is dark and quiet:** L `.20–.34`, C `.06–.08`; teal may rise to L `.46`. Deep red
   is the exception: C `.17–.20`, and it carries a white logo.
3. **The logo on it is nearly neutral:** L `≥ .93`, C `≤ .025`, tinted with the ground's hue or plain white.
4. **Metal is a muted colour, not a yellow.** Gold: L `.68–.78`, C `.07–.10`, h `72–98`. Silver: about
   L `.71`, C `.01`. Put either on black or on a cool, nearly grey ground.
5. **Contrast:** aim for `6:1` or more on the logo's main tone. The darkest fold never drops under `3:1`;
   `4.5:1` is better.
6. **Prefer** blue, green, purple, deep red, black and white. **Avoid** olive, brown and orange grounds,
   and bright red under a coloured logo.
7. **Light grounds** are white or keep C `≤ .015`, with one dark colour at L `.20–.32`.
8. **TV banner:** the logo block is `60–75%` of the width, on one line, with empty space around it, in the
   same pair as the icon.
9. **Look before you choose:** at `48px`, on a dark and on a light wallpaper, and beside the other
   candidates. Two that look alike count as one.

## 2. How to use them
1. Pick the hue from the product and its audience, then lower L and C into the range of rule 2. Don't
   start from another brand's pair.
2. Check the pair, and every further tone inside the logo:

   ```bash
   python3 scripts/icon_colors.py "#043342" "#EAF4F8"
   python3 scripts/icon_colors.py "#0B0B0D" "#C9A866" --tone "#947943" --tone "#E3CC98"
   python3 scripts/icon_colors.py "oklch(0.28 0.07 300)" white --format json
   python3 scripts/icon_colors.py --list      # the measured pairs, for study
   ```

   Only contrast under `3:1` is a `FAIL`. Everything else is a `WARN`: a direction, not a law. The script
   also suggests a quiet version of a ground that is too bright, and names the closest measured pair so
   an accidental look-alike is seen early.
3. Draw three or four candidates whose hues really differ and do step 9 by eye. No script replaces it.
4. Export with `scripts/app_icon_kit.py` (`08-icon-system.md §6`), then use the same pair for the banner.

## 3. What real icons do (`Measured`)
100 app-store icons in four groups. "Flat" icons have one even ground colour. Method, limits and the 14
coloured pairs with their hex, L, C, h and contrast are in `data/icon-colors.json`.

| Group | Icons / flat | Ground C, median (75th pct.) | Logo C, median (75th pct.) | Contrast, median (25th–75th) | Logo share of the tile | Reach 4.5:1 |
|---|---|---|---|---|---|---|
| Luxury houses, cars, hotels | 24 / 23 | .00 (.06) | .00 (.00) | 15.9 (8.9–20.7) | 12% | 22 of 23 |
| Premium and video apps | 22 / 16 | .00 (.02) | .00 (.02) | 9.5 (4.7–17.7) | 15% | 13 of 16 |
| Apple Design Award 2026 | 22 / 11 | .03 (.04) | .04 (.07) | 6.2 (3.9–10.0) | 23% | 8 of 11 |
| Apple Design Award 2024–25 | 32 / 13 | .02 (.17) | .01 (.08) | 3.1 (2.4–6.4) | 28% | 5 of 13 |

- Plain black and white is the commonest single answer among the luxury icons. Thirteen names across the
  groups use nothing else.
- A luxury logo is small on its tile (about an eighth of the area) and its contrast is high. Award-winning
  apps fill more of the tile and accept less contrast. So award-winning and quiet are two different goals.
- The rules don't fit every measured icon. MUBI's ground is a vivid blue (C `.186`), and the Patek
  Philippe and Omega pairs sit just under `6:1`.

## 4. TV banners
**Measured** on 48 wide Apple TV icons (about 16:9), 32 of them with a flat ground:

| Flat banners | 25th pct. | Median | 75th pct. |
|---|---|---|---|
| Logo block, width of the banner | 47% | 63% | 71% |
| Logo block, height of the banner | 26% | 45% | 57% |
| Contrast | 3.9 | 8.2 | 13.0 |

24 of the 32 reach `4.5:1`, and 17 have a dark ground. Three layouts seen among them, each a different
shape (sizes from two or three examples each):
- **Name alone:** a low, wide block, width `75–83%`, height `13–25%`.
- **Sign beside the name:** width `71–72%`, height `28–37%`. This is the closest to rule 8.
- **Sign above the name:** width `58–63%`, height `57–63%`.

**Platform rules** (`Verified`, read December 2026):
- **Android TV / Google TV:** the launcher banner is 16:9, `320×180px` at xhdpi (`160×90` at mdpi up to
  `640×360` at xxxhdpi), and an adaptive two-layer banner is recommended. The app's **name must be in the
  image**, so ship one banner per language, Arabic included. No border and no extra or misleading text;
  keep the block inside the safe area. ([Android guidelines](https://developer.android.com/design/ui/tv/guides/system/tv-app-icon-guidelines))
- **tvOS:** a layered icon of two to five layers, drawn at `800×480px`; keep a safe zone, because focus
  moves and crops the layers, and put any text above the others.
  ([Apple HIG, App icons](https://developer.apple.com/design/human-interface-guidelines/app-icons))

## 5. What the research found
Mostly from one careful set of experiments (Schloss and Palmer, 2011: 48 people, 32 colours, 992
figure-on-ground pairs). Sources, how each was read and what could not be read: `15-research-notes.md`.

1. **Liking a pair** is highest when both colours share a hue, or nearly, and differ in **lightness**.
   Cool colours, similar hue and lightness contrast explain 53.5% of liking; rated harmony, the two
   single colours and lightness contrast together explain 80.8%.
2. **Harmony** alone explains 62.3% of liking. It rises with the same hue and with cooler, lighter and
   *less* saturated colours.
3. **Complementary pairs are not liked more.** Only orange with blue beat its neighbours in liking.
4. **The logo by itself** looks best with lightness contrast, on a cool ground, and when it is more
   saturated than the ground. Hue contrast helps mainly when lightness contrast is small; it makes the
   logo stand out, not the pair more harmonious.
5. **Which goes on top:** light on dark and warm on cool are preferred, but weakly (4% together).
6. **Grounds:** blue is liked most and orange least. Pairs on a **saturated red** ground were the most
   disliked of all.
7. **Single colours:** blue is liked most, dark yellow (olive) and dark orange (brown) least. Dark red
   and dark green are liked somewhat more than their light or muted versions.
8. **Objects are not swatches.** Saturated colours win as plain squares and lose on every object tested;
   for a luxury sedan people chose black, grey and white.

**Later studies on luxury, read as abstracts only:** less saturated product colour raised a luxury
brand's perceived status, but the effect *reversed* for a brand that presents itself as innovative
(2025); black-and-white luxury ads were judged more luxurious (2022); using more hues, and hues less
alike, lowered perceived status (2026). They agree with rules 1–3, and the first one also says when to leave them.

**Limits.** The 2011 study used plain squares, not logos; its participants were mostly US students and
residents; results are averages (one person's link between harmony and liking ran from −.03 to .75); and
layouts with the colours side by side were barely tested. Nothing we read tested app icons or
Arabic-speaking audiences.

**Why OKLCH:** equal L looks about equally light in every hue, so a tone ramp can hold h and move L. It
is not a model of taste, and contrast still has to be checked on its own. When a colour leaves sRGB,
lower C and keep L and h.

## 6. Where this meets the rest of design-craft
Each of these looks like a contradiction, and here is how it is settled:

| Elsewhere | Here | Settled |
|---|---|---|
| No pure black or white surfaces (`02 §1`, `§3`) | Many measured luxury icons are exactly that | `02` is about surfaces people read on. An icon tile holds no reading text, so pure black or white is fine. On watchOS avoid a black tile: it vanishes into the background (Apple HIG) |
| The accent is `60–100%` saturated (`02 §1`) | A coloured ground is quiet | An accent covers a few percent of a screen; a ground covers most of the tile. Keep the brand's hue and lower L and C for the tile |
| Icons need `3:1` (`08 §3`) | Aim for `6:1` | `3:1` is WCAG's floor for interface graphics; it sets none for lettering inside a logo. `6:1` is our aim, taken from the measurements |
| Design logos in black and white first (`05 §5`) | The same | They agree: a mark that works in black and white survives any ground |
| Apple: text in an icon only when essential | The TV banner must carry the name | Follow the platform: a mark alone on the app icon, the name on the banner |
| Brand hues stay `20°` from the references (`14`) | Real brand pairs are listed in the data | The list is for study. Several houses protect their colour, and US law can treat one colour as a trademark once buyers link it to a brand. Never reuse a pair |

## 7. When to leave the rules
- **The product is playful, young or openly innovative.** The award-winning icons and the 2025 study both
  point to more colour. Keep rule 1, the `3:1` floor and rule 9; drop the rest on purpose and say so.
- **The brand already owns a colour.** Its colour wins over rules 2 and 6. Adjust lightness for contrast
  before touching the hue.
- **The user asks for something else.** A direct request always comes first.

## بالعربية
**متى تفتح هذا الملف:** عند اختيار ألوان أيقونة تطبيق أو شعار أو بانر تلفاز، أو عند الحكم عليها.

**القواعد (استنتاجنا نحن، لا اقتباس):**
1. أرضية واحدة ولون واحد للشعار، ودرجات الشعار من نفس اللون وتختلف بالإضاءة فقط.
2. الأرضية الملونة غامقة وهادئة (L بين <bdi>.20</bdi> و<bdi>.34</bdi>، وC بين <bdi>.06</bdi> و<bdi>.08</bdi>). الأحمر العميق استثناء ويحمل شعاراً أبيض.
3. الشعار فوقها شبه محايد: أبيض، أو أبيض فيه لمسة من لون الأرضية.
4. الذهبي لون مطفأ وليس أصفر، ومكانه على الأسود أو على رمادي بارد.
5. التباين المستهدف <bdi>6:1</bdi> للدرجة الأساسية، ولا تنزل أغمق ثنية تحت <bdi>3:1</bdi>.
6. الأفضل: الأزرق والأخضر والبنفسجي والأحمر العميق والأسود والأبيض. تجنّب أرضية زيتية أو بنية أو برتقالية.
7. الأرضية الفاتحة بيضاء أو قريبة جداً من الأبيض، ومعها لون غامق واحد.
8. بانر التلفاز: كتلة الشعار بين <bdi>60%</bdi> و<bdi>75%</bdi> من العرض، على سطر واحد، وبنفس ألوان الأيقونة، واسم التطبيق داخل الصورة، ونسخة لكل لغة.
9. جرّب على <bdi>48px</bdi> وعلى خلفية غامقة وفاتحة وبجانب الخيارات الأخرى. خياران متشابهان يُحسبان خياراً واحداً.

**الفحص:** `scripts/icon_colors.py` يفحص الأرضية والشعار ودرجاته. الفشل فقط عند تباين تحت <bdi>3:1</bdi>، والباقي تنبيهات.

**الحدود:** لا تثبت الدراسة أن لوناً معيناً يسبب الإحساس بالفخامة. القياسات تقول ماذا تختار الدور المعروفة، والتجارب تقول ماذا يفضّل الناس في المتوسط، على مربعات ملونة ومع مشاركين أغلبهم من أمريكا. والأزواج المقيسة للدراسة فقط، فلا تنسخ ألوان علامة أخرى.
