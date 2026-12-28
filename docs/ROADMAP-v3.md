# Design Craft — Roadmap v3: one look per page, one product per template

Analysis of the live site on Dec 28, 2026, after v2 (PRs #36 to #52), and the plan that follows from it.
The goal stays the same: standards and geometry that give every design its own character.

## What the analysis found

### 1. The 35 templates share one product
The signature step (#52) changed each demo's first group, but the words and structures around it are shared:
- 17 English phrases appear on 10 demos or more, 7 of them on all 35.
- All 20 website demos open with the same headline ("Interfaces engineered with optical precision.") and the
  same three items (Concentric Nesting, Single Accent Discipline, Calibrated Easing).
- All dashboard demos open with "Revenue & Operations" and the same three figures and invoice table.
- All mobile demos show the same balance or readiness card, the same activity list and the same checkout.
- The five page names are fixed per architecture (Home, Features, Case Study, Pricing, Specs).
So a travel campaign (Pine Voyage), a marketplace (Catalog Mono) and a launch site (Orbit Launch) read as the
same product in different colours. This is the main reason the templates still look generated.

### 2. The site pages share one layout
Home, the 8 category hubs, the 12 intelligence pages, the 11 library pages and the reports all follow one
composition: big serif title, a lead paragraph, the dashed rule, a row of tabs, then a grid of equal cards.
The Damascus identity (#41) gave the site colour and type, but not a different structure per section.
- The 8 hubs are one page with a different filter.
- The reports page is 118 identical cards of text and tables; nothing shows the sites themselves.

### 3. The 118 real sites are hidden
The site database (118 sites, 104 measured from packages or live CSS, 14 sectors) is the most original asset
in the project, yet it appears only as tables and text. Nothing on the home page shows what these sites look
like, and no page lets you compare them visually.

### 4. What already works
Validator (36 rules), signature declarations for every system, heritage palettes and geometry, the Arabic-first
demos, the colour study and the generator. These stay; the work below builds on them.

## Plan

| # | Item | What changes |
|---|---|---|
| V1 | **Real sites page** | New `showcase/sites.html`: every measured site drawn as a specimen in its own measured colours, type and radius, grouped by sector, with its score and a link to its report. A band on the home page leads to it. |
| V2 | **One product per template** | Each of the 35 systems gets its own brief in `catalog-data.json`: product, audience, page names, headline and the items each page shows. The demo builder uses the brief; no copy shared across systems except the specs page. New rule DC-037 flags copy repeated across many demos. |
| V3 | **One layout per section** | Home, hubs, intelligence, library, study, Arabic hub and reports each get a composition that fits what they hold (phones in a strip, sites in browser frames, reports as a ranked ledger), instead of the shared title, tabs and card grid. |
| V4 | **Deliverable templates** | `templates/` deliverables gain the Signature section and the analysis structure used here. |
| V5 | **Visual check** | After each merge, open the live pages and compare them against this list. |

Order: V1 and V2 first (largest gain), then V3, then V4. Each item is its own PR.

## Status
Started Dec 28, 2026.
