# 13 — Site design database

A database of 118 real websites in 14 sectors, built so design decisions can lean on what real
products ship instead of memory. Load this file when a task needs references from a sector, a
comparison with existing sites, or the database tools.

## What is in it
| Folder | Holds | Confidence |
|---|---|---|
| `data/sites/<sector>/<id>.json` | Name, URL, sector, subsector, country, languages, patterns, why it was picked, its public design system, analysis depth | Verified (sources) / Inferred (why picked) |
| `data/measurements/<id>.json` | Colours, roles, contrast, type families and sizes, scale ratio, spacing, radius, shadow, motion, breakpoints of 57 sites | Measured; roles and labels Inferred |
| `data/pages/<id>.json` | Home page navigation, sections, features and languages of 54 sites, read as text | Verified, or Unavailable with the reason |
| `data/sources/` | Which npm packages were measured, file globs, scale rules, and `packages.lock.json` (version, tarball, sha512, licence) | Verified |
| `data/taxonomy.json`, `data/sectors.json` | Sectors, depths, confidence labels, page types, geometry and density rules, 18 icon subject areas; guidance per sector | design-craft's own rules (Inferred) |
| `data/schema/` | JSON Schemas for sites, measurements, pages and local captures | |
| `data/reports/` | Coverage and score tables per sector, generated | |

### Depth, plainly
- **Measured (57):** the site publishes its design system on npm. The exact version is downloaded,
  its sha512 checked against the lock file, and only text files (CSS, SCSS, JS, JSON) are parsed.
  No code runs. Only numbers and our own descriptions are kept.
- **Page structure (53):** the home page was read as text through a web fetch. Labels only (menus,
  section titles, features); no CSS, so no colours or sizes. 11 measured sites also have their home
  page read, which feeds their information-architecture score; one page came back empty and says so.
- **Registry (8):** the page could not be read (blocked, robots.txt, a CAPTCHA, or built only by
  scripts). The record keeps its sources and says why. Nothing was guessed and no block was bypassed.

### Confidence labels
`Verified` read from a public source with its link · `Measured` computed from published files at a
locked version · `Inferred` a judgement built on measured values (colour roles, geometry, density,
temperature, harmony) · `Unavailable` not reached, so not guessed.

## Scores
Weights out of 100: visual 15, layout 12, colour 10, type 10, UX and navigation 12, components 10,
responsive 8, accessibility 8, motion 5, information architecture 5, performance 5
(`scripts/dbkit/rank.py`). Visual quality, UX and navigation, and performance need a live review,
so they are always `Unavailable`. A site's score is **earned out of checked points**, never out of
100 (`overall_100` stays empty). Compare sites with a similar number of checked points: a page-
structure site is checked on a few information-architecture points only (up to 5), a measured one
on 15 to 61. `sitedb.py rank` lists measured sites only.

## Tools (`scripts/sitedb.py`, standard library only)
```bash
python3 scripts/sitedb.py validate                 # schemas, files, links within the domain, duplicates
python3 scripts/sitedb.py build                    # SQLite index in data/build/ (ignored by git)
python3 scripts/sitedb.py search --sector health --geometry soft
python3 scripts/sitedb.py search --color "#0B64DD"  # nearest measured colour (OKLab)
python3 scripts/sitedb.py search --brief "تطبيق مواعيد مستشفى"   # sector from Arabic or English words
python3 scripts/sitedb.py search --rtl --theme dark --json
python3 scripts/sitedb.py show nhs                 # one site with sources and scores
python3 scripts/sitedb.py compare nhs va-gov
python3 scripts/sitedb.py rank --sector finance
python3 scripts/sitedb.py sector space             # guidance + measured traits + references
python3 scripts/sitedb.py icons تلسكوب --domain astronomy
python3 scripts/sitedb.py export ibm --format css  # reference tokens, for study only
python3 scripts/sitedb.py report                   # rewrite data/reports/
python3 scripts/sitedb.py measure --site nhs       # re-measure from the locked package
python3 scripts/sitedb.py measure --update         # move to the latest versions, rewrite the lock
python3 scripts/sitedb.py check-links --online     # optional: HEAD every site URL
```
Filters for `search`: `--sector --subsector --pattern --depth --color --font --geometry
--density --theme --rtl --motion --temperature --country --language`.

## Adding or updating a site
1. Add `data/sites/<sector>/<id>.json` (copy a neighbour; keep `rationale_en` and `rationale_ar` in
   your own words and give evidence URLs).
2. If it publishes a design system on npm, add its packages to `data/sources/design-systems.json`
   and run `python3 scripts/sitedb.py measure --site <id> --update`.
3. Otherwise read the home page as text and add `data/pages/<id>.json`, or record `Unavailable`
   with the reason.
4. `python3 scripts/sitedb.py validate && python3 scripts/sitedb.py report`, then run the tests.

## Rules
- Store numbers, URLs and our own descriptions only. Never commit screenshots, logos, icons, fonts
  or images from other sites. `scripts/capture_site.py` (optional Playwright) writes to the ignored
  `local-captures/` folder and reads robots.txt first.
- No log-ins, no CAPTCHA solving, no proxies, caches or mirrors to get round a block. Record it.
- References are for study. A design built with this skill never copies a site's colours, fonts,
  logo or pictures; `scripts/sector_brief.py` keeps every brand hue at least 20° from the
  references' accents.

## بالعربية
قاعدة بيانات لـ118 موقعاً حقيقياً في 14 قطاعاً. 57 موقعاً قِيست من حزم أنظمة تصميمها المنشورة بنسخ مقفلة
(ألوان، خطوط، مسافات، زوايا، حركة، نقاط توقف)، و53 قُرئت بنية صفحتها الرئيسية نصاً، و8 لم نصل إليها
فسُجّلت "غير متاحة" مع السبب دون تخمين. لكل قيمة درجة ثقة: موثّق، مقيس، مستنتج، غير متاح. الدرجات
تُحسب من النقاط التي أمكن فحصها فقط، والجودة البصرية وتجربة التنقل والأداء غير متاحة لأنها تحتاج مراجعة
حية. الأداة `scripts/sitedb.py` تفحص وتبحث وتقارن وترتب وتصدّر. المراجع للدراسة فقط، ولا يُنسخ منها
لون أو خط أو شعار أو صورة.
