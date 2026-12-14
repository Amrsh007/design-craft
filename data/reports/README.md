# Site database report

Built from the JSON shards by `python3 scripts/sitedb.py report`. Do not edit by hand.

## Coverage

- Sites: 100 in 14 sectors
- Measured from a published design-system package: 46
- Home page structure read as text: 46
- Listed with sources only (page could not be read): 8

| Sector | Sites | Measured | Page read | Listed only | Median text contrast |
|---|---|---|---|---|---|
| Sports | 8 | 0 | 7 | 1 | n/a |
| Media and news | 10 | 7 | 2 | 1 | 13.95 |
| Health and medicine | 10 | 3 | 6 | 1 | 15.12 |
| Industry and manufacturing | 10 | 6 | 3 | 1 | 20.02 |
| Engineering and architecture | 8 | 4 | 3 | 1 | 15.0 |
| Science and physics | 8 | 1 | 7 | 0 | 21.0 |
| Geology and earth sciences | 8 | 2 | 5 | 1 | 17.2 |
| Astronomy and space | 8 | 2 | 4 | 2 | 14.35 |
| Technology and software | 9 | 8 | 1 | 0 | 18.3 |
| Finance and banking | 8 | 3 | 5 | 0 | 5.75 |
| Education | 6 | 4 | 2 | 0 | 7.05 |
| Government and public services | 3 | 3 | 0 | 0 | 15.48 |
| Commerce and services | 3 | 3 | 0 | 0 | 17.58 |
| Culture and heritage | 1 | 0 | 1 | 0 | n/a |

## Scores (measured sites)

Points are out of what could be checked from tokens (`checked`), never out of 100: visual quality, UX and performance need a live review and are left Unavailable. Compare sites with similar checked points.

| Site | Sector | Earned | Checked | % of checked | Colour | Type | Layout | A11y |
|---|---|---|---|---|---|---|---|---|
| Atlassian | technology | 32.0 | 32 | 100.0 | 3.0/3 | 10.0/10 | 10.0/10 | n/a |
| BBC | media | 24.0 | 24 | 100.0 | n/a | 8.0/8 | 12.0/12 | n/a |
| Autodesk | engineering | 38.8 | 39 | 99.5 | 8.0/8 | 10.0/10 | 9.8/10 | 3.0/3 |
| Elastic | technology | 44.5 | 45 | 98.9 | 7.5/8 | 10.0/10 | 12.0/12 | 3.0/3 |
| Pinterest | media | 39.3 | 40 | 98.2 | 10.0/10 | 9.5/10 | 9.8/10 | 3.0/3 |
| Microsoft | technology | 38.0 | 40 | 95.0 | 6.0/8 | 10.0/10 | 10.0/10 | 3.0/3 |
| SEB | finance | 36.8 | 39 | 94.4 | 3.0/3 | 10.0/10 | 11.8/12 | n/a |
| Astro UX Design System | space | 38.2 | 41 | 93.2 | 8.5/10 | 10.0/10 | 9.7/10 | 3.0/3 |
| BBC News Arabic | media | 33.2 | 36 | 92.2 | 5.2/8 | 9.0/9 | 12.0/12 | 3.0/3 |
| The Guardian | media | 26.7 | 29 | 92.1 | 1.0/3 | 10.0/10 | 11.7/12 | n/a |
| Wikipedia | education | 39.9 | 44 | 90.7 | 4.0/4 | 10.0/10 | 7.9/12 | n/a |
| Mapbox | earth-science | 13.5 | 15 | 90.0 | 1.5/3 | 9.0/9 | n/a | n/a |
| Instructure (Canvas LMS) | education | 33.2 | 37 | 89.7 | 3.5/4 | 10.0/10 | 12.0/12 | n/a |
| The Washington Post | media | 28.5 | 32 | 89.1 | 1.5/3 | 10.0/10 | 10.0/10 | n/a |
| Kiwi.com | commerce | 35.5 | 41 | 86.6 | 1.0/3 | 10.0/10 | 12.0/12 | n/a |
| IBM | technology | 44.1 | 51 | 86.5 | 9.0/10 | 10.0/10 | 8.1/12 | 8.0/8 |
| European Commission | government | 46.0 | 55 | 83.6 | 5.2/8 | 9.0/9 | 11.8/12 | 4.0/8 |
| VA.gov | health | 46.8 | 56 | 83.6 | 10.0/10 | 10.0/10 | 11.8/12 | 3.0/8 |
| eBay | commerce | 50.7 | 61 | 83.1 | 10.0/10 | 9.7/10 | 12.0/12 | 3.0/8 |
| Nature | science | 45.8 | 56 | 81.8 | 10.0/10 | 9.5/10 | 11.8/12 | 3.0/8 |
| Esri | earth-science | 40.8 | 50 | 81.6 | 8.0/8 | 10.0/10 | 9.8/10 | 3.0/8 |
| GitHub | technology | 49.7 | 61 | 81.5 | 6.7/8 | 10.0/10 | 12.0/12 | 3.0/8 |
| Siemens | industry | 44.7 | 55 | 81.3 | 10.0/10 | 2.0/2 | 12.0/12 | 5.0/8 |
| Porsche | industry | 39.4 | 50 | 78.8 | 4.0/4 | 7.0/8 | 8.4/12 | 2.0/5 |
| Volvo Cars | industry | 39.0 | 50 | 78.0 | 8.8/10 | 6.7/10 | 10.0/10 | 5.0/8 |
| Adobe | technology | 23.2 | 30 | 77.3 | 1.5/3 | 9.0/9 | 4.7/10 | n/a |
| Deutsche Telekom | commerce | 40.2 | 52 | 77.3 | 4.0/4 | 10.0/10 | 8.2/12 | 0.0/5 |
| Ubuntu | technology | 33.0 | 44 | 75.0 | 8.0/8 | 8.0/8 | 2.0/2 | 4.0/8 |
| NHS website | health | 40.2 | 54 | 74.4 | 7.5/8 | 9.2/10 | 12.0/12 | 3.0/8 |
| Deutsche Bahn | industry | 32.8 | 45 | 72.9 | 2.5/3 | 9.3/10 | 10.0/10 | 0.0/5 |
| Bentley Systems | engineering | 36.7 | 51 | 72.0 | 9.5/10 | 8.0/8 | 9.2/10 | 3.0/8 |
| edX | education | 43.9 | 61 | 72.0 | 10.0/10 | 8.5/10 | 6.4/12 | 3.0/8 |
| Khan Academy | education | 38.7 | 54 | 71.7 | 7.2/8 | 9.0/10 | 5.5/12 | 3.0/8 |
| HashiCorp | technology | 37.6 | 53 | 70.9 | 7.5/8 | 9.5/10 | 4.6/10 | 4.0/8 |
| Equinor | industry | 33.7 | 48 | 70.2 | 10.0/10 | 10.0/10 | 4.7/10 | 3.0/8 |
| HealthCare.gov | health | 29.2 | 43 | 67.9 | 3.5/4 | 10.0/10 | 10.0/10 | 0.0/5 |
| Swiss Post | industry | 38.0 | 56 | 67.9 | 8.5/10 | 10.0/10 | 5.8/12 | 3.0/8 |
| Procore | engineering | 34.4 | 51 | 67.5 | 4.0/7 | 9.0/9 | 9.7/10 | 4.0/8 |
| UAE Government portal | government | 36.0 | 55 | 65.5 | 8.0/8 | 8.0/10 | 4.7/10 | 3.0/8 |
| NASA Jet Propulsion Laboratory | space | 30.0 | 46 | 65.2 | 2.5/3 | 9.0/9 | 10.0/10 | 0.0/5 |
| GOV.UK | government | 31.2 | 48 | 65.0 | 6.0/8 | 9.7/10 | 6.5/12 | 3.0/8 |
| Financial Times | media | 20.0 | 31 | 64.5 | 1.0/3 | 9.0/9 | 10.0/10 | 0.0/5 |
| J.P. Morgan | finance | 34.0 | 54 | 63.0 | 4.2/7 | 10.0/10 | 4.8/10 | 3.0/8 |
| Wise | finance | 20.8 | 35 | 59.4 | 1.5/3 | 10.0/10 | 6.3/10 | 0.0/5 |
| Trimble | engineering | 13.0 | 22 | 59.1 | 10.0/10 | n/a | n/a | 3.0/8 |
| The Economist | media | 17.0 | 30 | 56.7 | 0.0/3 | 2.0/2 | 11.0/12 | 0.0/5 |

## Not reached

- Windy (https://www.windy.com/): stored copy had no navigation, headings or features (script-rendered app); nothing useful returned
- Foster + Partners (https://www.fosterandpartners.com/): stored copy is a 404 Page not found page
- ClinicalTrials.gov (https://clinicaltrials.gov/): blocked: bot check page (Checking your browser - reCAPTCHA) returned instead of content
- Tesla (https://www.tesla.com/): stored copy had no navigation, headings or features (only page title and a browser-upgrade notice)
- The New York Times (https://www.nytimes.com/): WebFetch error SITE_BLOCKED (access to this website has been blocked)
- SpaceX (https://www.spacex.com/): stored copy had only page metadata, no navigation, headings or features
- Webb Space Telescope (https://webbtelescope.org/): WebFetch error ROBOTS_UNREACHABLE (robots.txt could not be read, page not fetched)
- Olympics (https://www.olympics.com/): not fetched: robots_disallowed at the site

## How to read the confidence labels

- Measured: computed from package files downloaded from the npm registry and checked against their sha512 integrity.
- Verified: read directly from the named source (package metadata, or the home page text on the date given).
- Inferred: a judgement from names or patterns (colour roles, style descriptors, sector guidance).
- Unavailable: not read; the reason is recorded.
