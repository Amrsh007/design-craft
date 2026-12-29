# 14 — Sector intelligence: from a request to original directions

Load this file when a request names a field (a hospital, a club, an observatory, a factory, a
bank, a ministry) and you need to know what works there before drawing anything.

## The flow
`scripts/sector_brief.py` runs the steps in order and prints each result:

1. **Understand the sector.** Arabic or English words pick it (`مستشفى`, `نادي`, `مرصد`, `مصنع`,
   `hospital`, `league`, `telescope`, `factory`, `invoice`, `delivery`...), or pass `--sector`. Words
   match whole, never inside a longer word (`art` is not found in `chart`, `طبي` not in `تطبيق`);
   Arabic prefixes (`و ف ب ل ال لل بال`) and endings (`ة ات ي ية ين ون`) are cut from the request, and
   English plurals and `-ing`/`-er` forms are read as the base word. The sector with the most distinct
   matched words wins; a tie goes to the first in `SECTOR_PRIORITY` (`scripts/dbkit/search.py`:
   specific fields first, `commerce` and `technology` last). The brief names the runner-up and says
   when a tie decided it. With no sector word it falls back to a general brief with no references and
   says so; `--sector` still chooses one. `logistics` (delivery, shipping, couriers, fleet, drivers,
   `توصيل`, `شحن`, `سائق`) is a brief-only sector: the database files its sites under Industry, so its
   references are the sites whose subsector is shipping or logistics (Maersk, Swiss Post), and the
   brief says so.
2. **Find references.** The best analysed sites in that sector: measured first, then by the share
   of checked points they earn.
3. **Compare.** What the measured references share: geometry, density, light or dark, median
   radius, body size, type-scale ratio, spacing grid (4 or 8 px, or none when most references have
   no single grid; steps under 4 px do not decide it, and 2 px is never reported as a grid because
   any list of even numbers sits on it), common UI families, accent families.
4. **Read the sector guidance** (`data/sectors.json`): goals, the components it needs, colour, type,
   motion, accessibility, what to avoid, icon subject areas.
5. **Build tokens.** Three original directions: *sector norm*, *calmer and airier*, *bolder and
   denser*. Each brand hue comes from the sector's hue list and moves until it is at least 20°
   from every reference accent; `palette.py` solves it into light and dark tokens that pass WCAG AA
   and the validator. These hues are a reference, not the palette: the user's brand and a chosen
   palette source come first (`17 §1`); a direction's colours are used only when the user picks it.
6. **Pick icons** from the sector's subject areas (`icons.py list --domain medical`), after any
   `icons_first` the sector lists; an icon whose main area is a subject the sector does not list
   (radiation is physics) is skipped.
7. **Build and audit** as in the main workflow: Home and the busiest screen with every state, then
   `validate_ui.py`.

```bash
python3 scripts/sector_brief.py "hospital appointment booking app"
python3 scripts/sector_brief.py "تطبيق لنادي كرة قدم ونتائج المباريات" --lang ar --html brief.html
python3 scripts/sector_brief.py "observatory dashboard" --sector space --json
python3 scripts/sector_brief.py "tax filing service" --sector government --remix culture,sports
python3 scripts/sector_brief.py "clinic booking" --seed 7
```

### Thinking outside the sector
A brief that only studies its own sector tends to rebuild what that sector already has. `--remix`
names donor sectors and `--seed` picks two at random (the same seed always gives the same answer).
Either one adds three patterns that real sites in the donor sectors use and no site in this sector
does, each with the sites it was seen on and a question to ask of the product. Two come from the
patterns donors share most; the third is a random wild card. A tax service that borrows a museum's
"exhibitions" or a sports site's "live scores" may end up with a filing-season timeline or a live
queue counter. The ideas are prompts (`Inferred`), never findings, and the sites are for study only.

The HTML preview passes the UI audit in Arabic (RTL) and English (LTR). Then carry the chosen
direction on with `generate_design_board.py` (style systems), `export_tokens.py` (Flutter, Qt,
Compose, SwiftUI, Tailwind) or `export_design_md.py`.

## Sector notes that change decisions
A short digest of `data/sectors.json` (design-craft's own guidance, `Inferred`):
| Sector | What matters most | Watch out for |
|---|---|---|
| Health | Low-chroma neutrals, one blue or teal accent; red only for urgency | Red as a brand colour; stock-photo heroes above the task |
| Engineering | Neutral greys, one functional accent; units always shown | Gradients over drawings; hairlines as the only separators |
| Sports | Live state first (score, minute, fixtures); team colours as small accents | Carousels that hide live scores; tiny tables on mobile |
| Science | Quiet neutrals so figures carry colour; colour-blind-safe palettes | Rainbow colour maps; text set in images |
| Space | Dark surfaces that are not pure black; a fixed severity scale | Pure black with pure white small text; star fields behind body text |
| Earth science | Perceptual scales for maps; alerts fixed by severity | Jet or rainbow maps; information shown only on a map |
| Media | Reading comfort; section colours as small keys | Autoplay video with sound; late ads that shift the layout |
| Finance | Calm base, one accent; never red and green alone for up and down | Hidden fees; dark patterns in consent |
| Industry | Strong neutrals; status colours mapped to standards | Video-only product pages; thin low-contrast type over photos |
| Logistics | Where each order or vehicle is now and what is late; status fixed by meaning, with a label | A map as the only view; red and green alone for on time and late |
| Government | Restrained palette; strong focus; colour never the only signal | Marketing language; requirements hidden until after Start |

Measured figures per sector are in `data/reports/README.md`; the full guidance is in
`data/sectors.json`; the showcase pages are at https://amrsh007.github.io/design-craft/intelligence/ (directory, systems,
colours, type, geometry, motion, components, galleries, comparison and one report per site).

## Originality
References are for study. Never reuse a reference's logo, pictures, fonts, exact palette or page
layout. The brief's directions are design-craft's own (`Inferred`), and the galleries at
https://amrsh007.github.io/design-craft/intelligence/galleries.html are original samples drawn with those palettes.

## بالعربية
`scripts/sector_brief.py` يحوّل طلباً عادياً بالعربية أو الإنجليزية إلى موجز تصميم: يحدد القطاع، يختار
المواقع المرجعية، يلخّص ما تشترك فيه أنظمتها المقيسة، يضيف إرشاد القطاع، ثم يبني ثلاثة اتجاهات أصلية
بألوان مفحوصة للوضعين الفاتح والداكن، بعيدة 20 درجة على الأقل عن ألوان المراجع، مع أيقونات القطاع.
المعاينة HTML تنجح في الفحص بالعربية والإنجليزية.
ولكي لا يعيد الموجز ما في القطاع نفسه، أضف `--remix culture,sports` لتسمية قطاعات تستعير منها، أو `--seed 7`
لاختيار قطاعين عشوائياً (البذرة نفسها تعطي النتيجة نفسها). يضيف ثلاثة أنماط تستخدمها مواقع حقيقية هناك ولا
يستخدمها قطاعك، مع أسماء المواقع وسؤال تطرحه على منتجك. اثنان من الأكثر شيوعاً والثالث عشوائي. هذه أفكار
للتفكير (مقترحة)، لا نتائج قياس.
