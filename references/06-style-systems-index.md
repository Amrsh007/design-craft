# 06 — Style Systems Index (35 Original Systems)

The 35 design systems that power the showcase (https://amrsh007.github.io/design-craft/) and `scripts/generate_design_board.py`. Every system is an original
direction written for this skill: its own name, palette, open-licensed fonts and layout rules. Full tokens and
engineering specs live in `references/catalog-data.json`; pass an ID to the board generator with `--styles`.

Every palette meets WCAG AA: accent vs accent text `>= 4.5:1`, muted text vs background `>= 4.5:1`, ink vs background `>= 7:1`.

| Style ID | Name | Best For | Mode | Palette (Bg / Surface / Ink / Accent) | Typography | Radius & Motion |
|---|---|---|---|---|---|---|
| `ember-paper` | Ember Paper · ورق الجمر | Mobile Apps, Websites, Icons & Brand | Light | `#FCFBF8` / `#F4F1EC` / `#17140F` / `#C8472A` | `Manrope` | Card `16px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `prism-bento` | Prism Bento · بينتو المنشور | Websites, Dashboards, Icons & Brand | Light | `#FFFFFF` / `#F6F6FA` / `#121218` / `#5B3FD6` | `Sora` + `Inter` | Card `28px`, button `999px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `quiet-ledger` | Quiet Ledger · الدفتر الهادئ | Dashboards, Mobile Apps, Websites | Light | `#F3F1EC` / `#FFFFFF` / `#1A1A1E` / `#2F5D8A` | `Schibsted Grotesk` + `Inter` | Card `22px`, button `999px`, `cubic-bezier(0.2, 0.7, 0.2, 1)` |
| `sky-pulse` | Sky Pulse · نبض السماء | Mobile Apps, Dashboards | Light | `#E6F2FB` / `#F8FBFE` / `#0B1B2B` / `#1D6FD1` | `Figtree` | Card `24px`, button `999px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `tactile-noir` | Tactile Noir · اللمس الداكن | Components, Desktop, Motion | Dark | `#050505` / `#161616` / `#F5F5F5` / `#F5A524` | `Onest` | Card `20px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `keyline-shell` | Keyline Shell · هيكل الخطوط الدقيقة | Components, Desktop, Dashboards | Dark | `#0E1014` / `#171A21` / `#F3F4F6` / `#2BB3C8` | `IBM Plex Sans` | Card `14px`, button `8px`, `cubic-bezier(0.2, 0.8, 0.2, 1)` |
| `orbit-launch` | Orbit Launch · إطلاق المدار | Websites, Motion | Light | `#F4F4F6` / `#FFFFFF` / `#0B0B0F` / `#0E7C66` | `Instrument Sans` | Card `24px`, button `999px`, `cubic-bezier(0.65, 0, 0.35, 1)` |
| `crimson-cart` | Crimson Cart · سلة القرمز | Websites, Mobile Apps | Light | `#FFFFFF` / `#F6F6F7` / `#111113` / `#C81E3A` | `Bricolage Grotesque` + `Inter` | Card `32px`, button `26px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `tidewater-night` | Tidewater Night · ليل المدّ | Mobile Apps, Icons & Brand | Dark | `#0A1424` / `#16202F` / `#F2F6FA` / `#6FC2B0` | `Fraunces` + `Inter` | Card `24px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `rust-and-paper` | Rust & Paper · صدأ وورق | Websites, Icons & Brand | Light | `#F1ECE2` / `#FFFFFF` / `#1C1A17` / `#9A3412` | `Archivo` + `Newsreader` | Card `14px`, button `7px`, `cubic-bezier(0.2, 0.8, 0.2, 1)` |
| `obsidian-flare` | Obsidian Flare · وهج السبج | Dashboards, Websites, Desktop | Dark | `#060606` / `#0F1011` / `#F2F2F0` / `#FF6B4A` | `Inter Tight` + `Inter` | Card `24px`, button `999px`, `cubic-bezier(0.76, 0, 0.24, 1)` |
| `frost-glass` | Frost Glass · الزجاج المصقع | Components, Dashboards, Mobile Apps | Light | `#F3F4F7` / `rgba(255,255,255,0.78)` / `#1C1D22` / `#C2255C` | `Urbanist` + `Plus Jakarta Sans` | Card `22px`, button `14px`, `cubic-bezier(0.3, 0.8, 0.3, 1)` |
| `deep-ink-shader` | Deep Ink Shader · ظلال الحبر العميق | Motion, Websites, Desktop | Dark | `#060504` / `#0F0C0A` / `#F3ECE3` / `#D98E5A` | `Unbounded` + `JetBrains Mono` | Card `16px`, button `4px`, `cubic-bezier(0.2, 0.7, 0.1, 1)` |
| `swiss-rulebook` | Swiss Rulebook · دفتر القواعد السويسري | Components, Websites, Desktop | Light | `#FFFFFF` / `#F8F8F8` / `#1F1F24` / `#C8231B` | `Public Sans` + `IBM Plex Mono` | Card `4px`, button `4px`, `cubic-bezier(0.4, 0, 0.2, 1)` |
| `iris-console` | Iris Console · السوسن الليلي | Desktop, Dashboards, Components | Dark | `#0B0C10` / `#14161C` / `#ECEDEF` / `#8B7CF6` | `Geist` | Card `12px`, button `6px`, `cubic-bezier(0.2, 0.8, 0.2, 1)` |
| `harbor-service` | Harbor Service · خدمة المرفأ | Mobile Apps, Icons & Brand | Light | `#EEF6FA` / `#FFFFFF` / `#0B2545` / `#13A89E` | `Lexend` | Card `20px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `mono-glyph` | Mono Glyph · الحرف الأحادي | Icons & Brand | Light | `#ECECEC` / `#FFFFFF` / `#151515` / `#7A1F2B` | `Red Hat Display` + `Red Hat Text` | Card `5px`, button `3px`, `cubic-bezier(0.77, 0, 0.175, 1)` |
| `zero-chroma` | Zero Chroma · بلا ألوان | Websites, Dashboards, Desktop | Light | `#FFFFFF` / `#F5F5F5` / `#0A0A0A` / `#111111` | `Space Grotesk` + `Space Mono` | Card `20px`, button `10px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `pocket-cards` | Pocket Cards · بطاقات الجيب | Mobile Apps, Components | Light | `#F6F7F9` / `#FFFFFF` / `#10141C` / `#B4236A` | System UI | Card `22px`, button `14px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `choreo-dark` | Choreo Dark · كوريغرافيا داكنة | Motion, Components, Mobile Apps | Dark | `#0A0B0F` / `#14161F` / `#F4F6FC` / `#A3E635` | `Plus Jakarta Sans` + `Inter` | Card `20px`, button `12px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `soft-bevel` | Soft Bevel · الحواف الناعمة | Mobile Apps, Components, Icons & Brand | Light | `#F4F2ED` / `#FFFDF9` / `#181715` / `#6E56CF` | `Nunito` | Card `24px`, button `16px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `midnight-launch` | Midnight Launch · إطلاق منتصف الليل | Websites, Dashboards, Motion | Dark | `#090A0D` / `#12141A` / `#F3F4F6` / `#F472B6` | `Albert Sans` | Card `24px`, button `999px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `arabic-rtl-fintech` | Arabic RTL Sovereign Fintech · النظام العربي RTL للبنوك الرقمية والمنصات المالية | Mobile Apps, Dashboards, Websites | Dark | `#070B0E` / `#10171D` / `#F1F5F9` / `#10B981` | `IBM Plex Sans Arabic` | Card `20px`, button `12px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `icon-brand-grid` | Optical Icon & Brand Grid System · نظام الشبكة البصرية للأيقونات والشعارات والهويات | Icons & Brand, Components | Light | `#F8F8F7` / `#FFFFFF` / `#121212` / `#0F766E` | `Plus Jakarta Sans` + `IBM Plex Mono` | Card `18px`, button `10px`, `cubic-bezier(0.2, 0.8, 0.2, 1)` |
| `rail-grid` | Rail Grid · شبكة القضبان | Websites, Desktop, Components | Light | `#F6F6F4` / `#FDFDFC` / `#212223` / `#1D4ED8` | `Inter` | Card `12px`, button `8px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `meadow-grid` | Meadow Grid · شبكة المرج | Dashboards, Websites | Light | `#FBFAF3` / `#F4F2E8` / `#0F2A1E` / `#F2C230` | `Albert Sans` + `Work Sans` | Card `14px`, button `8px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `pine-voyage` | Pine Voyage · رحلة الصنوبر | Websites, Motion | Dark | `#0B1713` / `#16281F` / `#F1F0E7` / `#D9A441` | `Newsreader` + `DM Sans` | Card `0px`, button `0px`, `cubic-bezier(0.2, 0.7, 0.15, 1)` |
| `plain-press` | Plain Press · المطبعة البسيطة | Icons & Brand, Websites, Motion | Light | `#F7F7F2` / `#FFFFFF` / `#000000` / `#000000` | `Instrument Sans` + `Instrument Serif` | Card `0px`, button `0px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `rose-glass` | Rose Glass · الزجاج الوردي | Mobile Apps, Components | Dark | `#141417` / `#1F2026` / `#F6F6F8` / `#F0A6CA` | `Urbanist` + `system-ui` | Card `24px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `warm-obsidian` | Warm Obsidian · السبج الدافئ | Mobile Apps, Dashboards, Icons & Brand | Dark | `#1C1815` / `#26211D` / `#F8F5F0` / `#3FB68B` | `Bricolage Grotesque` + `Geist` | Card `20px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `catalog-mono` | Catalog Mono · الكتالوج الأحادي | Websites, Components | Light | `#FFFFFF` / `#F4F4F4` / `#0A0A0A` / `#1E1E1E` | `Work Sans` | Card `12px`, button `10px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `italic-agency` | Italic Agency · وكالة الخط المائل | Websites, Icons & Brand | Light | `#FFFFFF` / `#F4F4F5` / `#0A0B12` / `#B42318` | `Instrument Serif` + `Geist` | Card `12px`, button `8px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `terminal-noir` | Terminal Noir · الطرفية الداكنة | Desktop, Websites, Motion | Dark | `#0D0D12` / `#14141B` / `#EFEFF2` / `#E8E6DF` | `JetBrains Mono` | Card `0px`, button `0px`, `cubic-bezier(0.16, 1, 0.3, 1)` |
| `clear-forms` | Clear Forms · نماذج واضحة | Components, Dashboards, Mobile Apps | Light | `#F5F6F7` / `#FFFFFF` / `#111827` / `#0B7285` | `Source Sans 3` | Card `16px`, button `999px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
| `olive-checkout` | Olive Checkout · دفع الزيتون | Mobile Apps, Websites | Light | `#FAF9F6` / `#FFFFFF` / `#151A14` / `#556B2F` | `Literata` + `Inter` | Card `14px`, button `8px`, `cubic-bezier(0.22, 1, 0.36, 1)` |
