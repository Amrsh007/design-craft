# Site database report

Built from the JSON shards by `python3 scripts/sitedb.py report`. Do not edit by hand.

## Coverage

- Sites: 118 in 14 sectors
- Measured design tokens: 104 (57 from locked npm design-system packages, 47 from live browser stylesheets)
- Home page structure read only: 12
- Listed with sources only (page blocked or inaccessible): 2

| Sector | Sites | Measured | Page read | Listed only | Median text contrast |
|---|---|---|---|---|---|
| Sports | 9 | 7 | 1 | 1 | 18.17 |
| Media and news | 10 | 10 | 0 | 0 | 16.1 |
| Health and medicine | 11 | 8 | 3 | 0 | 18.51 |
| Industry and manufacturing | 10 | 8 | 2 | 0 | 19.04 |
| Engineering and architecture | 8 | 7 | 0 | 1 | 15.52 |
| Science and physics | 9 | 8 | 1 | 0 | 15.47 |
| Geology and earth sciences | 8 | 7 | 1 | 0 | 16.55 |
| Astronomy and space | 8 | 8 | 0 | 0 | 15.46 |
| Technology and software | 9 | 9 | 0 | 0 | 18.1 |
| Finance and banking | 8 | 7 | 1 | 0 | 14.75 |
| Education | 6 | 6 | 0 | 0 | 11.43 |
| Government and public services | 12 | 12 | 0 | 0 | 16.35 |
| Commerce and services | 3 | 3 | 0 | 0 | 17.58 |
| Culture and heritage | 7 | 4 | 3 | 0 | 13.85 |

## Scores (measured sites)

Points are out of what could be checked from tokens (`checked`), never out of 100: visual quality, UX and performance need a live review and are left Unavailable. Compare sites with similar checked points.

| Site | Sector | Earned | Checked | % of checked | Colour | Type | Layout | A11y |
|---|---|---|---|---|---|---|---|---|
| Atlassian | technology | 32.0 | 32 | 100.0 | 3.0/3 | 10.0/10 | 10.0/10 | n/a |
| BBC | media | 25.0 | 25 | 100.0 | n/a | 9.0/9 | 12.0/12 | n/a |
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
| CERN | science | 60.4 | 68 | 88.8 | 9.0/10 | 10.0/10 | 7.4/12 | 7.0/8 |
| DHIS2 | health | 18.5 | 21 | 88.1 | 0.5/3 | n/a | 10.0/10 | n/a |
| The Nobel Prize | science | 59.7 | 68 | 87.8 | 9.0/10 | 10.0/10 | 7.7/12 | 7.0/8 |
| Revolut | finance | 59.7 | 68 | 87.8 | 8.0/10 | 10.0/10 | 7.7/12 | 8.0/8 |
| Premier League | sports | 57.0 | 65 | 87.7 | 7.2/10 | 10.0/10 | 11.8/12 | 7.0/8 |
| Nasdaq | finance | 59.2 | 68 | 87.1 | 10.0/10 | 10.0/10 | 7.2/12 | 6.0/8 |
| Tesla | industry | 57.5 | 66 | 87.1 | 7.2/10 | 10.0/10 | 7.3/12 | 8.0/8 |
| Al Jazeera Arabic | media | 59.0 | 68 | 86.8 | 9.5/10 | 9.0/10 | 6.5/12 | 8.0/8 |
| British Museum | culture | 58.9 | 68 | 86.6 | 9.0/10 | 10.0/10 | 6.9/12 | 7.0/8 |
| Kiwi.com | commerce | 35.5 | 41 | 86.6 | 1.0/3 | 10.0/10 | 12.0/12 | n/a |
| IBM | technology | 44.1 | 51 | 86.5 | 9.0/10 | 10.0/10 | 8.1/12 | 8.0/8 |
| arXiv | science | 58.5 | 68 | 86.0 | 10.0/10 | 9.0/10 | 7.5/12 | 8.0/8 |
| Stripe | finance | 58.4 | 68 | 85.9 | 9.0/10 | 10.0/10 | 6.4/12 | 7.0/8 |
| World Health Organization | health | 58.2 | 68 | 85.6 | 8.0/10 | 9.0/10 | 6.2/12 | 8.0/8 |
| NASA Earthdata | earth-science | 58.1 | 68 | 85.4 | 10.0/10 | 10.0/10 | 7.1/12 | 7.0/8 |
| Coursera | education | 57.7 | 68 | 84.9 | 8.7/10 | 10.0/10 | 7.0/12 | 8.0/8 |
| Arup | engineering | 57.6 | 68 | 84.7 | 6.8/10 | 10.0/10 | 6.8/12 | 7.0/8 |
| Canada.ca | government | 44.0 | 52 | 84.6 | 10.0/10 | 10.0/10 | 10.0/10 | 3.0/8 |
| Service-Public.fr | government | 22.0 | 26 | 84.6 | 2.0/3 | n/a | 2.0/2 | 5.0/5 |
| Strava | sports | 57.4 | 68 | 84.4 | 8.0/10 | 10.0/10 | 7.4/12 | 8.0/8 |
| Museum of Islamic Art | culture | 57.3 | 68 | 84.3 | 9.5/10 | 9.0/10 | 6.8/12 | 7.0/8 |
| LoL Esports | sports | 57.2 | 68 | 84.1 | 10.0/10 | 9.0/10 | 6.2/12 | 7.0/8 |
| NBA | sports | 57.1 | 68 | 84.0 | 8.0/10 | 10.0/10 | 7.1/12 | 7.0/8 |
| Maersk | industry | 55.4 | 66 | 83.9 | 9.0/10 | 10.0/10 | 6.4/12 | 7.0/8 |
| Nav | government | 49.5 | 59 | 83.9 | 10.0/10 | 9.7/10 | 11.8/12 | 3.0/8 |
| ClinicalTrials.gov | health | 57.0 | 68 | 83.8 | 9.2/10 | 9.0/10 | 7.8/12 | 6.0/8 |
| European Commission | government | 46.0 | 55 | 83.6 | 5.2/8 | 9.0/9 | 11.8/12 | 4.0/8 |
| VA.gov | health | 46.8 | 56 | 83.6 | 10.0/10 | 10.0/10 | 11.8/12 | 3.0/8 |
| eBay | commerce | 50.7 | 61 | 83.1 | 10.0/10 | 9.7/10 | 12.0/12 | 3.0/8 |
| Webb Space Telescope | space | 56.5 | 68 | 83.1 | 7.0/10 | 9.0/10 | 7.5/12 | 8.0/8 |
| Stellarium Web | space | 56.3 | 68 | 82.8 | 7.0/10 | 10.0/10 | 7.3/12 | 8.0/8 |
| European Space Agency | space | 55.9 | 68 | 82.2 | 8.5/10 | 10.0/10 | 6.1/12 | 8.0/8 |
| Cleveland Clinic | health | 55.7 | 68 | 81.9 | 7.0/10 | 10.0/10 | 7.7/12 | 7.0/8 |
| Formula 1 | sports | 55.7 | 68 | 81.9 | 8.0/10 | 10.0/10 | 7.7/12 | 5.0/8 |
| Esri | earth-science | 40.8 | 50 | 81.6 | 8.0/8 | 10.0/10 | 9.8/10 | 3.0/8 |
| GitHub | technology | 49.7 | 61 | 81.5 | 6.7/8 | 10.0/10 | 12.0/12 | 3.0/8 |
| Siemens | industry | 44.7 | 55 | 81.3 | 10.0/10 | 2.0/2 | 12.0/12 | 5.0/8 |
| AECOM | engineering | 55.1 | 68 | 81.0 | 7.8/10 | 9.0/10 | 6.3/12 | 8.0/8 |
| Nature | science | 45.3 | 56 | 80.9 | 9.5/10 | 9.5/10 | 11.8/12 | 3.0/8 |
| gov.ie | government | 41.9 | 52 | 80.6 | 4.0/4 | 10.0/10 | 11.9/12 | 0.0/5 |
| USGS | earth-science | 54.8 | 68 | 80.6 | 7.0/10 | 9.0/10 | 6.8/12 | 8.0/8 |
| Musée du Louvre | culture | 52.3 | 65 | 80.5 | 5.8/10 | 8.7/9 | 11.8/12 | 5.0/8 |
| Pfizer | health | 54.5 | 68 | 80.1 | 8.0/10 | 10.0/10 | 6.5/12 | 5.0/8 |
| The New York Times | media | 49.5 | 62 | 79.8 | 5.0/10 | 10.0/10 | 5.5/10 | 8.0/8 |
| Morningstar | finance | 47.4 | 60 | 79.0 | 7.0/10 | 10.0/10 | 4.4/10 | 7.0/8 |
| Porsche | industry | 39.4 | 50 | 78.8 | 4.0/4 | 7.0/8 | 8.4/12 | 2.0/5 |
| NASA | space | 53.3 | 68 | 78.4 | 7.0/10 | 9.0/10 | 7.3/12 | 6.0/8 |
| Volvo Cars | industry | 39.0 | 50 | 78.0 | 8.8/10 | 6.7/10 | 10.0/10 | 5.0/8 |
| Adobe | technology | 23.2 | 30 | 77.3 | 1.5/3 | 9.0/9 | 4.7/10 | n/a |
| Deutsche Telekom | commerce | 40.2 | 52 | 77.3 | 4.0/4 | 10.0/10 | 8.2/12 | 0.0/5 |
| Government of British Columbia | government | 34.7 | 45 | 77.1 | 3.0/3 | 9.7/10 | 10.0/10 | 0.0/5 |
| USAGov | government | 52.3 | 68 | 76.9 | 7.0/10 | 9.0/10 | 7.3/12 | 4.0/8 |
| Windy | earth-science | 47.7 | 62 | 76.9 | 8.2/10 | 10.0/10 | 4.5/10 | 6.0/8 |
| Rijksmuseum | culture | 50.5 | 66 | 76.5 | 6.0/10 | 9.7/10 | 6.8/12 | 5.0/8 |
| ESO | space | 51.8 | 68 | 76.2 | 5.8/10 | 10.0/10 | 7.0/12 | 5.0/8 |
| Met Office | earth-science | 50.0 | 66 | 75.8 | 7.8/10 | 9.0/10 | 6.2/12 | 5.0/8 |
| Skatteetaten | government | 32.5 | 43 | 75.6 | 6.5/7 | 9.0/9 | 10.0/10 | 3.0/8 |
| Decathlon | sports | 39.9 | 53 | 75.3 | 0.5/3 | 9.7/10 | 12.0/12 | 2.0/5 |
| Ubuntu | technology | 33.0 | 44 | 75.0 | 8.0/8 | 8.0/8 | 2.0/2 | 4.0/8 |
| Apple | technology | 48.6 | 65 | 74.8 | 7.3/10 | 10.0/10 | 6.3/12 | 5.0/8 |
| NPR | media | 49.4 | 66 | 74.8 | 9.0/10 | 10.0/10 | 6.4/12 | 3.0/8 |
| NIST | science | 50.7 | 68 | 74.6 | 8.0/10 | 9.0/10 | 7.7/12 | 4.0/8 |
| NHS website | health | 40.2 | 54 | 74.4 | 7.5/8 | 9.2/10 | 12.0/12 | 3.0/8 |
| Khan Academy | education | 39.5 | 54 | 73.1 | 8.0/8 | 9.0/10 | 5.5/12 | 3.0/8 |
| World Food Programme | government | 30.7 | 42 | 73.1 | 4.0/4 | 8.0/8 | 9.7/10 | 0.0/5 |
| Deutsche Bahn | industry | 32.8 | 45 | 72.9 | 2.5/3 | 9.3/10 | 10.0/10 | 0.0/5 |
| Bentley Systems | engineering | 36.7 | 51 | 72.0 | 9.5/10 | 8.0/8 | 9.2/10 | 3.0/8 |
| edX | education | 43.9 | 61 | 72.0 | 10.0/10 | 8.5/10 | 6.4/12 | 3.0/8 |
| ESPN | sports | 48.2 | 68 | 70.9 | 5.8/10 | 10.0/10 | 6.4/12 | 5.0/8 |
| HashiCorp | technology | 37.6 | 53 | 70.9 | 7.5/8 | 9.5/10 | 4.6/10 | 4.0/8 |
| Equinor | industry | 33.7 | 48 | 70.2 | 10.0/10 | 10.0/10 | 4.7/10 | 3.0/8 |
| MIT | education | 46.2 | 66 | 70.0 | 7.0/10 | 9.0/10 | 6.2/12 | 6.0/8 |
| Office for National Statistics | science | 34.6 | 50 | 69.2 | 7.5/8 | 3.7/4 | 8.4/12 | 3.0/8 |
| HealthCare.gov | health | 29.2 | 43 | 67.9 | 3.5/4 | 10.0/10 | 10.0/10 | 0.0/5 |
| Swiss Post | industry | 38.0 | 56 | 67.9 | 8.5/10 | 10.0/10 | 5.8/12 | 3.0/8 |
| Procore | engineering | 34.4 | 51 | 67.5 | 4.0/7 | 9.0/9 | 9.7/10 | 4.0/8 |
| mygov.scot | government | 26.3 | 39 | 67.4 | 8.0/8 | 3.7/7 | 9.6/10 | 3.0/8 |
| UAE Government portal | government | 36.0 | 55 | 65.5 | 8.0/8 | 8.0/10 | 4.7/10 | 3.0/8 |
| NASA Jet Propulsion Laboratory | space | 30.0 | 46 | 65.2 | 2.5/3 | 9.0/9 | 10.0/10 | 0.0/5 |
| BIG Bjarke Ingels Group | engineering | 44.2 | 68 | 65.0 | 5.8/10 | 10.0/10 | 6.2/12 | 4.0/8 |
| GOV.UK | government | 31.2 | 48 | 65.0 | 6.0/8 | 9.7/10 | 6.5/12 | 3.0/8 |
| Financial Times | media | 20.0 | 31 | 64.5 | 1.0/3 | 9.0/9 | 10.0/10 | 0.0/5 |
| Max Planck Society | science | 42.5 | 66 | 64.4 | 7.0/10 | 9.0/10 | 6.8/12 | 3.0/8 |
| National Weather Service | earth-science | 35.9 | 60 | 59.8 | 7.0/10 | 9.0/9 | 5.7/12 | 3.0/8 |
| J.P. Morgan | finance | 34.0 | 57 | 59.6 | 7.2/10 | 10.0/10 | 4.8/10 | 0.0/8 |
| Wise | finance | 20.8 | 35 | 59.4 | 1.5/3 | 10.0/10 | 6.3/10 | 0.0/5 |
| Trimble | engineering | 13.0 | 22 | 59.1 | 10.0/10 | n/a | n/a | 3.0/8 |
| The Economist | media | 17.0 | 30 | 56.7 | 0.0/3 | 2.0/2 | 11.0/12 | 0.0/5 |
| Wolfram|Alpha | science | 37.8 | 68 | 55.6 | 5.0/10 | 10.0/10 | 5.3/12 | 3.0/8 |
| SpaceX | space | 31.2 | 60 | 52.0 | 4.0/7 | 9.7/10 | 3.9/12 | 4.0/8 |

## Not reached

- Foster + Partners (https://www.fosterandpartners.com/): Live browser inspection (2026-12-15): Cloudflare challenge (HTTP 403, cf-mitigated: challenge) gated application scripts; challenge not bypassed.
- Olympics (https://www.olympics.com/): Live browser inspection (2026-12-15): Akamai EdgeSuite returned HTTP 403 Access Denied; block not bypassed.

## How to read the confidence labels

- Measured: computed from locked npm design-system packages (sha512 verified) or live browser stylesheets (sha256 recorded).
- Verified: read directly from the named source (package metadata, or the live home page DOM/text on the date given).
- Inferred: a judgement from names or patterns (colour roles, style descriptors, sector guidance).
- Unavailable: not read; the reason is recorded.
