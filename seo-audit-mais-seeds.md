# SEO Audit: mais-seeds.com (8 Dec 2026)

**Scope:** full site audit. I crawled all 329 URLs in the XML sitemap (Ukrainian, Russian, English and Czech sections) and checked each page's status code, title, meta description, H1s, canonical tag, structured data, image alt text, word count and response time.
**Limits:** the Ahrefs and Similarweb connectors didn't connect in this session, so this audit has no search volumes, current rankings or backlink data. The network policy also blocked competitor sites, so the competitor section is a qualitative comparison only.

---

## Executive summary

mais-seeds.com has real assets. It's a Ukrainian corn breeder and seed producer with its own hybrids (the ДМС line), and it has deep agronomy pages on silage, fertilisers and predecessors (500–1,300 words each). The site also has a working sitemap, Yoast-style schema, and hreflang tags on the homepage. The technical and on-page layers have **critical issues** that likely hold back much of that value:

1. **Every URL returns a 307 redirect to `?v=3079c07e29da`.** This happens on all 313 live pages, with both a browser and a Googlebot user agent. The canonical tag points back to the clean URL, which sends search engines a redirect loop of mixed signals.
2. **The hybrid catalogue is split three ways and most of the copies are thin.** Most hybrids exist as `/дмс-епос/`, `/dms-epos/` and `/product/dms-epos/`. Two of the three copies have 24–90 words and no H1. That causes keyword cannibalisation and wastes crawl budget.
3. **Basic on-page hygiene is missing at scale.** 153 of 314 pages have no H1, 101 have no meta description, and 277 have titles over 60 characters. The price page still targets the "2025-2026" season even though the 2026-2027 buying season is under way.

**Overall: needs work, with critical issues.** Fixing items 1–3 is mostly configuration and cleanup work, not new content, and it should unlock the most ranking upside.

---

## Keyword opportunity table

*Difficulty and opportunity are my estimates from looking at the search results, not tool data. In the Ukrainian market, Corteva/Pioneer, Bayer/DEKALB, Syngenta, Limagrain and RAGT dominate the head terms. "Current ranking" is unknown because no SEO tool was connected.*

| Keyword (UA) | Translation | Est. difficulty | Opportunity | Intent | Recommended content type |
|---|---|---|---|---|---|
| ціна насіння кукурудзи 2027 | corn seed price 2027 | Moderate | High | Transactional | Update the existing price page (/nasinnia-kukurudzy-tsina/) to the 2026-2027 season |
| насіння кукурудзи українського виробництва | Ukrainian-made corn seed | Moderate | High | Commercial | Homepage / "why Ukrainian breeding" landing page |
| гібрид кукурудзи ДМС [назва] | corn hybrid DMS [name] | Easy | High | Navigational/transactional | One consolidated product page per hybrid |
| ранньостиглі гібриди кукурудзи ФАО 150-199 | early-maturity corn hybrids FAO 150-199 | Moderate | High | Commercial | FAO-group category page (rebuild the 404'd group pages) |
| середньоранні гібриди кукурудзи ФАО 200-299 | mid-early corn hybrids FAO 200-299 | Moderate | High | Commercial | FAO-group category page |
| середньостиглі гібриди кукурудзи ФАО 300-399 | mid-season corn hybrids FAO 300-399 | Moderate | High | Commercial | FAO-group category page |
| посухостійкі гібриди кукурудзи | drought-tolerant corn hybrids | Hard | High | Commercial | Landing page plus filter in the catalogue |
| гібриди кукурудзи для степу / півдня України | corn hybrids for the steppe / southern Ukraine | Moderate | High | Commercial | Regional landing pages (Steppe, Forest-Steppe, Polissia) |
| кукурудза на силос гібриди | silage corn hybrids | Moderate | Medium | Commercial | Already strong (1,266 words); add H1, FAQ and product links |
| купити насіння кукурудзи [область] | buy corn seed [region] | Easy | Medium | Transactional | Dealer/distributor pages per region |
| густота посіву кукурудзи | corn planting density | Moderate | Medium | Informational | Guide with a density-by-FAO table |
| норма висіву кукурудзи на гектар | corn seeding rate per hectare | Moderate | Medium | Informational | Calculator plus guide |
| коли сіяти кукурудзу | when to plant corn | Moderate | Medium | Informational | Seasonal guide with soil-temperature thresholds |
| кращі попередники для кукурудзи | best predecessor crops for corn | Easy | Medium | Informational | Refresh the existing page (350 words) and add an H1 |
| добрива для кукурудзи норми | corn fertiliser rates | Moderate | Medium | Informational | Refresh the existing page (508 words) |
| гербіциди для кукурудзи | herbicides for corn | Hard | Medium | Informational | Crop-protection guide |
| хвороби кукурудзи фото | corn diseases with photos | Moderate | Medium | Informational | Image-rich disease guide |
| врожайність гібридів кукурудзи 2026 | corn hybrid yields 2026 | Easy | Medium | Commercial | Annual demo-field results page |
| порівняння гібридів кукурудзи | corn hybrid comparison | Easy | Medium | Commercial | Hybrid comparison tool / table |
| що таке ФАО кукурудзи | what corn FAO means | Easy | Low | Informational | Glossary entry that links to the FAO pages |
| як відрізнити підробку насіння кукурудзи | how to spot counterfeit corn seed | Easy | Low | Informational | Upgrade the "check your seed" page (/pereviryty-nasinnia/) |
| насіння соняшнику українське | Ukrainian sunflower seed | Hard | Low | Commercial | Fix the sunflower category (currently in Russian) |
| corn seeds Ukraine / maize hybrids Ukraine (EN) | (already English) | Moderate | Medium | Commercial | Build out /en/ (only 7 pages, and the /en/ homepage title is in Ukrainian) |
| osivo kukuřice (CS) | corn seed (Czech) | Moderate | Low | Commercial | Grow the /cs/ section if the Czech market is a priority |

---

## On-page issues table

| Page | Issue | Severity | Recommended fix |
|---|---|---|---|
| All pages | 307 redirect to `?v=3079c07e29da` (header `x-redirect-by: WordPress`) | **Critical** | Find the plugin or theme code that adds `?v=` (a cache-busting, anti-bot or "version" plugin) and disable it for HTML requests. Clean URLs must return 200. Confirm with the Google Search Console (GSC) URL Inspection live test. |
| Hybrid pages (`/дмс-*`, `/dms-*`, `/product/*`) | 2–3 URLs per hybrid, e.g. `/дмс-епос/`, `/dms-epos/`, `/product/dms-epos/` | **Critical** | Keep `/product/<hybrid>/` as the single page. 301-redirect the other copies to it and remove them from the sitemap. |
| ~30 legacy hybrid pages (`/dms-lokus/`, `/dms-stiker/` …) | 24–90 words, no H1, no meta description | High | Redirect them to the product page (see above). |
| 12 sitemap URLs (`/srednerannie-gibridy-…/`, `/srednespelye-…/` …) | 404 errors listed in the sitemap; 3 more are 301 redirects | High | Remove them from the sitemap. 301-redirect each one to the matching product page or FAO category. |
| Sitemap | Includes `/cart-3/`, `/checkout/`, `/my-account-3/`, `/shop-4/`, `/en/cart-4/`, `/en/cart-5/`, `/en/checkout-5/` and others | High | Exclude WooCommerce system pages from the sitemap, set them to noindex, and delete the duplicate `-2/-3/-4` copies. |
| 153 pages, including `/katalog-gibrydiv-kukurudzy/` and all `/technologiia-vyroshchuvannia/*` pages | No H1 | High | Add one keyword-led H1 per page. The theme probably styles the title as a `div`. |
| `/product/dms-efes/`, `/dms-epos/`, `/dms-oniks/` and others (20 pages) | 2 H1s. The second H1 carries a `data-path-to-node` attribute, a sign of text pasted from an AI chat tool. | Medium | Change the description H1s to H2s and strip the pasted markup. |
| `/product/*` | No `Product`/`Offer` schema; price shows "Дізнайтеся ціну" ("find out the price") or 0 | High | Add Product schema (name, brand, description, image, additionalProperty for FAO). Show a price or `priceSpecification` where possible. |
| 101 pages | No meta description | High | Write unique 140–160-character descriptions, starting with the hybrids and the catalogue. |
| 277 pages | Title over 60 characters because of the site-wide suffix "⋆ насіння кукурудзи в Україні. Насіння гібридів кукурудзи…" ("⋆ corn seed in Ukraine. Corn hybrid seed…") | Medium | Change the suffix to "| Маїс" ("| Mais"). Pattern for hybrids: "ДМС Епос (ФАО 210) – насіння кукурудзи | Маїс" ("DMS Epos (FAO 210) – corn seed | Mais"). |
| `/nasinnia-kukurudzy-tsina/` | 164-character title that still says "сезон 2025-2026" ("2025-2026 season") | High | Update it to 2026-2027 and keep the title under 60 characters. |
| `/en/` | Title is in Ukrainian; only 7 English pages | Medium | Translate the titles and meta descriptions; expand the EN catalogue. |
| `/dms-3111/`, `/katalog…/semena-podsolnechnika/` and others | Russian-language content in the Ukrainian section (lang=uk) | Medium | Translate the content or move it to `/ru/`, and fix the hreflang tags. |
| `/dms-praim-magyar/` | Hungarian page with no language section or hreflang | Low | Move it into a proper `/hu/` locale or noindex it. |
| Homepage | 3 of 3 content images have empty alt text; 527 of 2,628 images site-wide lack alt text | Medium | Write descriptive alt text, e.g. "демополе гібриду ДМС … " ("demo field of the DMS … hybrid"). Rename Cyrillic file names such as `поле.jpg` ("field.jpg") to Latin. |
| Homepage | 2 H1s ("Насіння гібридів кукурудзи Маїс" / "ВИРОБНИЦТВО НАСІННЯ") ("Mais corn hybrid seed" / "SEED PRODUCTION"); only 304 words | Medium | Keep one H1. Add 300–500 words on breeding, the FAO range and regions. |
| Homepage | og:image is a 175×184 GIF logo while `twitter:card` is set to summary_large_image | Low | Use a 1200×630 JPG/WebP social image. |
| UA pages under `/technologiia-vyroshchuvannia/` | Russian transliterated slugs (`udobreniya-gibridov-kukuruzy`) | Low | Leave them; changing the URLs isn't worth the risk. Fix this only on new pages. |

---

## Content gap recommendations

| Topic | Why it matters | Format | Priority | Effort |
|---|---|---|---|---|
| FAO maturity-group category pages (150–199, 200–299, 300–399, 400+) | Corteva/Pioneer and DEKALB structure their whole catalogues this way. Mais had these pages, but they now return 404. | Category landing pages with a hybrid table | High | Moderate |
| Hybrid selection by region (Steppe, Forest-Steppe, Polissia) | High commercial intent; uses Mais's network of about 100 demo locations | Landing pages plus map | High | Substantial |
| Annual demo-field / yield results 2026 | Fresh, link-worthy, own data. Only 3 posts in 2025 and 3 in 2026 (most of the 112 posts are from 2020–21). | Results hub + PDF | High | Moderate |
| Hybrid comparison / selector | Supports the consideration stage; competitors offer filters | Interactive table / filter | Medium | Substantial |
| Planting density and seeding-rate guide | Evergreen informational demand that links naturally to the hybrid pages | Guide + calculator | Medium | Moderate |
| Corn diseases and pests guide | Image-search and People Also Ask potential | Pillar guide | Medium | Substantial |
| Counterfeit seed / authenticity check | Counterfeit corn seed is a current industry concern in Ukraine (Ukragroconsult 2026); Mais already has `/pereviryty-nasinnia/` | Upgrade the existing page with an FAQ | Medium | Quick win |
| FAQ: delivery, payment, minimum order, batch certificates | Decision stage; eligible for FAQ schema | FAQ section on the price page | Medium | Quick win |
| English B2B pages (export, licensing, distribution) | /en/ has only 7 pages; the .com domain suggests export ambitions | Landing pages | Low–Medium | Moderate |

**Topic cluster to build:** pillar page "Технологія вирощування кукурудзи" ("Corn growing technology") → spokes: tillage, predecessors, fertilisers, density, sowing dates, crop care, diseases, silage, harvest. The spokes mostly exist already but have no H1s and weak cross-links. Each spoke should link to 2–3 matching hybrids.

---

## Technical SEO checklist

| Check | Status | Details |
|---|---|---|
| HTTPS | Pass | HTTP → HTTPS 301 redirect works. |
| HSTS | Warning | `max-age=300` (5 minutes) is too short; raise it to at least 31536000 once HTTPS is stable. |
| Status codes / redirects | **Fail** | All 313 live URLs go through a 307 to `?v=…`; the sitemap lists 12 URLs that return 404 and 3 that return 301. |
| Canonical tags | Warning | Canonicals point to the clean URL, which itself redirects, so the signal conflicts. |
| robots.txt | Warning | Mostly sensible. The `Host:` line is obsolete. It blocks `/wp-json/`, which is fine, but confirm that no CSS/JS needed for rendering is blocked. |
| XML sitemap | **Fail** | 329 URLs, including cart/checkout/account pages, 404s and thin duplicate hybrid pages. |
| Indexation / duplicates | **Fail** | Hybrids are duplicated across 3 URL patterns; there are duplicate cart pages; 32 duplicate titles. |
| Structured data | Warning | WebSite, Organization, Breadcrumb and Article markup are present. Product/Offer, FAQ and LocalBusiness markup are missing. |
| hreflang | Warning | Present on the homepage (uk/en/ru/cs) but missing on product pages; some UA pages contain Russian or Hungarian content. |
| Mobile viewport | Pass | `width=device-width` is set. |
| Speed (server) | **Fail** | Average HTML response is 3.2 s; 130 of 329 URLs took over 3 s and the slowest took 21 s. The `no-store` cache headers mean no page caching is in effect. |
| Speed (assets) | Warning | Autoptimize is active (6 CSS files, 5 external scripts). Homepage hero image is about 67 KB (fine). Facebook pixel and Google Ads tags load in the head. |
| Thin content | **Fail** | 179 of 314 pages have under 300 words, mostly duplicate hybrid pages and system pages. |
| Content freshness | Warning | 85 of 112 posts are from 2020–21; the price page still references the 2025-2026 season. |
| Image alt text | Warning | 527 images have no alt text. |

---

## Competitor comparison summary (qualitative)

*No SEO-tool data was available and the competitor domains were blocked from this environment, so the table below is based on search results only.*

| Dimension | mais-seeds.com | Corteva/Pioneer UA (Competitor A) | Bayer DEKALB UA (Competitor B) | Winner |
|---|---|---|---|---|
| Keyword footprint | Brand and hybrid names, plus some agronomy terms | Dominates the head terms "гібриди кукурудзи" ("corn hybrids") and FAO groups | Strong on catalogue and brand terms | A |
| Content depth | Good agronomy pages; thin product pages | FAO-group and technology-segment pages (monoculture, AQUAmax drought-tolerant line, food grade) | Downloadable catalogue PDFs | A |
| Publishing frequency | About 3 posts a year since 2024 | Regular season articles ("2026 hybrids") | Annual catalogue | A |
| Backlink signals | Unknown (needs Ahrefs) | Global domain, high authority | Global domain, high authority | A/B |
| Technical | Critical redirect and duplication issues | Corporate CMS, clean structure | Corporate CMS | A/B |
| SERP features | No mais-seeds.com result surfaced in the US-based search tool for a branded query (inconclusive) | Owns multiple results per query | Present | A |
| **Mais's edge** | Ukrainian breeder, regional demo fields, price transparency, Nova Poshta delivery | — | — | Mais (for differentiation) |

**Takeaway:** Mais can't outspend the multinationals on head terms. It can win long-tail and regional queries ("гібрид для степу ФАО 250", "hybrid for the steppe FAO 250"), searches for its own hybrid names, and price- and "Ukrainian-made"-intent searches, but only once the technical layer is clean.

---

## Prioritized action plan

### Quick wins (this week)

| # | Action | Impact | Effort | Dependencies |
|---|---|---|---|---|
| 1 | Find and disable the code behind the `?v=3079c07e29da` 307 redirect. Check with `curl -I` that clean URLs return 200, then run the GSC URL Inspection live test. | High | 1–3 h | Developer or WP admin access |
| 2 | Remove cart, checkout, my-account, shop-N and the 404 URLs from the sitemap; noindex the WooCommerce system pages. | High | 1 h | Yoast/RankMath settings |
| 3 | Update the price page to the 2026-2027 season (title under 60 characters, H1, meta description). | High | 1 h | Current prices |
| 4 | Replace the long site-wide title suffix with "| Маїс" ("| Mais"). | Medium | 15 min | SEO plugin |
| 5 | Add H1s to the catalogue page and the 8 agronomy pages; turn the duplicate H1s on product pages into H2s. | Medium | 2 h | Theme template |
| 6 | Raise HSTS max-age; replace the og:image. | Low | 30 min | — |
| 7 | Write alt text for the homepage and product images. | Low | 1–2 h | — |

### Strategic investments (this quarter)

| # | Action | Impact | Effort | Dependencies |
|---|---|---|---|---|
| 1 | **Consolidate the hybrid catalogue:** one `/product/<hybrid>/` page per hybrid with an FAO, yield and zone table, 300+ unique words, 301 redirects from every legacy URL, and Product schema. | High | Multi-day | Action 1 above; a redirect map |
| 2 | **Rebuild the FAO maturity-group category pages** at the old URLs (or 301 the old URLs to new ones). | High | 2–3 days | #1 |
| 3 | **Fix server response time:** enable page caching (the current `no-store` headers prevent it) and review hosting; target HTML response under 800 ms. | High | 1–2 days | Hosting access |
| 4 | **Regional hybrid-selection pages** that use demo-field data. | High | Multi-day | Agronomy team input |
| 5 | **Agronomy topic cluster:** refresh the 8 existing guides, add guides on density, sowing dates and diseases, and cross-link them to the hybrid pages. | Medium | Ongoing (2 posts/month) | Content owner |
| 6 | **Annual results hub** (yields by region, 2026) for link building with agro media (Latifundist, AgroPortal, Superagronom, Kurkul). | Medium | Moderate | Field data |
| 7 | **Language cleanup:** translate Russian-language pages in the UA section, add hreflang to product pages, expand /en/. | Medium | Multi-day | Translation |
| 8 | Connect Ahrefs/Semrush and GSC to measure rankings before and after the fixes. | Medium | 1 h | Connector network access |

---

### Sources
- [Corteva Ukraine corn hybrids catalogue](https://www.corteva.com/ua/products-and-solutions/pioneer-products/corn.html)
- [Corteva: 2026 Pioneer corn hybrids article](https://www.corteva.com/ua/press-publications/pioneer-corn-2026-hybrids-agronom-article.html)
- [Ukragroconsult: Ukraine seed market 2026 (PDF)](https://ukragroconsult.com/wp-content/uploads/2026/04/ukrayina-nasinnya.pdf)
- [Bayer DEKALB 2026 catalogue (PDF)](https://www.cropscience.bayer.ua/-/media/Bayer%20CropScience/Ukraine/Publications/Manuals/WEBCatalogueCORNSUNFLOWERDEKALB.pdf)
- Site crawl of mais-seeds.com, 8 Dec 2026
