# 13 — Site design database

A database of 118 real websites in 14 sectors, built so design decisions can lean on what real
products ship instead of memory. Load this file when a task needs references from a sector, a
comparison with existing sites, or the database tools.

## What is in it
| Folder | Holds | Confidence |
|---|---|---|
| `data/sites/<sector>/<id>.json` | Name, URL, sector, subsector, country, languages, patterns, why it was picked, its public design system, analysis depth | Verified (sources) / Inferred (why picked) |
| `data/measurements/<id>.json` | Colours, roles, contrast, type families and sizes, scale ratio, spacing, radius, shadow, motion, breakpoints of 104 sites (57 npm locked + 47 live browser CSS) | Measured; roles and labels Inferred |
| `data/pages/<id>.json` | Home page navigation, sections, features and languages of 72 sites, read via live browser or web fetch | Verified, or Unavailable with the reason |
| `data/sources/` | Which npm packages were measured, file globs, scale rules, and `packages.lock.json` (version, tarball, sha512, licence) | Verified |
| `data/taxonomy.json`, `data/sectors.json` | Sectors, depths, confidence labels, page types, geometry and density rules, 18 icon subject areas; guidance per sector | design-craft's own rules (Inferred) |
| `data/schema/` | JSON Schemas for sites, measurements, pages and local captures | |
| `data/reports/` | Coverage and score tables per sector, generated | |
| `data/icon-colors.json` | Not sites: ground and logo colours of real app icons and TV banners, used by `16-icon-banner-color.md` and `scripts/icon_colors.py`. `sitedb.py validate` recomputes every value from its hex pair | Measured |

### Depth, plainly
- **Measured (104):** **57** sites publish their design system on npm (downloaded at a locked sha512 version; only text files are parsed; no code runs), and **47** more sites (including Al Jazeera Arabic, Apple, Stripe, Tesla, SpaceX, Windy, NYTimes, ClinicalTrials.gov, Webb Telescope, Louvre, MIA Qatar, British Museum, WHO, ESPN, Formula 1, NBA, Premier League, USAGov, MIT, CERN, NASA, and ESA) were inspected via live browser session and measured from their public CSS stylesheets (recorded with sha256 digests). Only numbers and our own descriptions are kept.
- **Page structure (12):** the home page structure (menus, section headings, features, language options) is verified, while CSS token files could not be fetched without bypassing site protections.
- **Registry (2):** blocked by server anti-bot walls (`Foster + Partners` Cloudflare 403 and `Olympics` Akamai 403). The record keeps its sources and states the live-browser block plainly. Nothing was guessed and no block or CAPTCHA was bypassed.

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
قاعدة بيانات لـ118 موقعاً حقيقياً في 14 قطاعاً: **104 مواقع مقيسة** (57 من حزم أنظمة تصميمها المنشورة على npm بنسخ مقفلة + 47 من ملفات CSS الحية للمواقع عبر المتصفح بما فيها الجزيرة نت وApple وStripe وTesla وSpaceX وWindy وNYTimes وWHO وNASA وLouvre وMIA Qatar وESPN وFormula 1 وNBA)، و12 موقعاً ببنية الصفحة الرئيسية فقط، وموقعان محجوبان بحماية خادم (`Foster + Partners` و`Olympics`) فسُجّلا "غير متاح" مع السبب دون تخمين أو تجاوز. لكل قيمة درجة ثقة: موثّق، مقيس، مستنتج، غير متاح. الأداة `scripts/sitedb.py` تفحص وتبحث وتقارن وترتب وتصدّر. المراجع للدراسة فقط، ولا يُنسخ منها لون أو خط أو شعار أو صورة.
