# Daily pass 2026-12-09 — handoff

- Zone: America/Chicago. Start state: live repo main and the box both at lastUpdated 2026-12-02, 7,035 resources, 59 topics, R1–R7036 (R428 retired), review list 111 leads, open queue 0. Backup of the pre-pass working files: /workspace/backup-pre-1209/.
- This pass **covers 2026-12-03 to 2026-12-09**. A 2026-12-03 run (research/pass-2026-12-03/) did its retries, an OpenAlex harvest (397 hits on the 15 rotation-head topics), hand screening and Crossref checks, but it was never applied or published and left no handoff. Dec 4–8 had no passes. Today its hits were re-verified at Crossref/doi.org and folded in; there are no separate Dec 3 records.
- Result: **R7037–R7740 (704 records)**: 17 from the review/retry list (R7037–R7053) and 687 discovery records (R7054–R7740; 358 from the Dec 3 harvest, 329 from today's). Final: **7,739 resources, 59 topics**, lastUpdated 2026-12-09. R428 stays retired. No corrections to R1–R7036 (apply09.py asserts that they are byte-identical). It was also re-checked against the backup: resources, resource-notes, the verified-sources prefix, the earlier whatsNew/changeLog/gaps entries, keyIssues and the topic resourceIds prefixes are all unchanged. Review list: **94 leads**. Candidate statuses: {"promoted": 7381, "matched-verified": 24, "rejected": 214, "retry": 94}. This run pushed, published and sent nothing, launched no cloud agents and did not edit the Page.

## New constraint found today: OpenAlex metering
OpenAlex now meters anonymous use. The response headers show 1,000 credits per day, a list or search query costs 10 credits, and the reset time is about 11.7 h away. The retry scripts used up most of the budget in the first minutes, so all OpenAlex calls in the retry routes were then turned off (`NOOA=1`). Those routes had found nothing for these leads on Dec 2 and Dec 3. Today's topical, historical and language discovery moved to the Crossref works API (disc09c.py). OpenAlex was kept for current awareness and the forward chase only. 525 credits were left at the end of the run. No API key or account was created.

## Step 1 — retry list first (111 leads)
- All 111 were retried on 2026-12-09 with retry_c (direct re-read, Wayback CDX, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite, Europe PMC), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_g (Crossref container-title, Semantic Scholar match) and retry_h (the BazTech record path, SUDOC SRU, Wikidata). OpenAlex was skipped throughout.
  - retry_g ran twice. The first run got Semantic Scholar answers for 108 leads and no candidates. The second run's retry-g.json is the one used: Semantic Scholar answered HTTP 429 for 78 leads, logged once each with `S2ONCE=1`, and again gave no candidates.
  - WebFetch spot checks: TRID View/352975 returned HTTP 500, and hdl.handle.net/10068/666217 timed out.
- **17 promoted, 0 rejected, 94 remain** (lastTried 2026-12-09, attempts +1, URLs and log appended). All 17 record pages were first found by the Dec 3 retry_h and re-read from the box today (evidence: pass-2026-12-09/ev-pages/; parsed into baztech-parsed.json and sudoc-parsed.json; records built by prom09.py):
  - **12 Polish papers, R7038–R7046 and R7051–R7053 (BazTech).** Each was read on its record page under the `/baztech/element/` path of the Yadda host. That path is served to identified research clients, so no bot check was bypassed; the old `/yadda/element/` URL answers a bot check. Topics: roller-compacted concrete for local roads, ordinary vs self-compacting concrete costs, recycled-aggregate concrete, Polish CEM II/B-V, CEM II/B-M (V-W), CEM V/A (S-V) LH and CEM II/B-S cements, slag cement in the Zimna Wódka–Ujazd road, core testing under EN 13791, sanitary-ceramic waste aggregate, reinforcement corrosion risk, and water-reducing admixtures. Descriptions come from the English abstracts where the record has one (one is from a Polish abstract); the rest are English title glosses.
  - **5 French doctoral theses (SUDOC public records):**
    - R7037 Michel 2008, INSA Lyon: slag cement accelerated by CSA.
    - R7047 Méducin 2001, Paris 6: hydrated silicate phases at high pressure and temperature.
    - R7048 Viallis-Terrisse 2000, Bourgogne: C-S-H and alkali chlorides.
    - R7049 Peysson 2005, INSA Lyon: waste stabilisation with CSA.
    - R7050 Mounanga 2003, Nantes: very-early-age cement pastes.
- Still not openable: TRID, CQVIP, CNKI, hdl.handle.net/OpenGrey, ResearchGate and some Latin American repositories. Nothing was rejected: none of these leads was shown to be off-topic, a duplicate, retracted or not real.

## Step 2 — open queue
0 candidates at start; nothing to process. Open queue after the pass: 0.

## Step 3 — discovery
- **Dec 3 harvest (folded in).** pass-2026-12-03/disc03.py ran 113 OpenAlex title.search queries; 9 repeats were skipped. Topics: concrete-pavement-pervious, concrete-precast-insitu-print, concrete-circular, concrete-repair-grout-overlay, standards, dot, carbon, fresh, strength, durability, scm, pavement, scm-clay, concrete-heavyweight and binder-white-masonry. The run included:
  - 15 historical windows (1900–2000);
  - 12 language-filtered queries (es, de, fr, pt, it, tr, pl, nl);
  - 9 current-awareness queries (2026-12-01 onward);
  - a forward chase (13 kept) and a backward chase (12 kept).
  - After dedupe it had 397 hits. The Dec 3 hand screening excluded 38, mostly asphalt concrete, bone and dental cement, statistics and ML methods, and stormwater; reasons are in pass-2026-12-09/dec03/screen-excl.json. Today one more was excluded: hit 326, a duplicate "48. Ulmen" event notice (gl03.py). The remaining 358 were re-verified at Crossref/doi.org today (verify09-dec03.json), with two manual checks (special09.json):
    - Gopalakrishnan et al. 2015, IJPRT, R7128: the DOI is registered with Airiti and has no Crossref record, so the Airiti Library article page was read.
    - Arendts 1969, Iowa State thesis: Crossref redirects the DOI OpenAlex lists to 10.31274/rtd-180814-901, which was used instead.
- **Today's harvest (disc09c.py)** covered the next 15 rotation topics: concrete-mass-rcc, scm-natural, binder-international, binder-blended, guides, apps, mix, field, supply, intl, microcracking, mass, binder-portland, concrete-fibers and scm-flyash. The query plan is in queries09.py and included no repeats (14 earlier repeats were skipped).
  - 112 Crossref query.bibliographic searches. Each took 40 rows sorted by relevance, kept only titles containing every significant query word, ranked them by Crossref citation count and kept up to 4.
  - These included 15 historical windows from 1880–1930 to 1970–2000 and 14 non-English query terms (fr, es, de, it, pl, pt, tr, nl). Crossref has no language filter.
  - 9 OpenAlex current-awareness queries (2026-12-01 onward).
  - Forward chase via OpenAlex `cites:` (8 seeds, 15 kept). Backward chase: DOIs referenced by at least 2 of the new hits, taken from Crossref reference lists (12 kept).
  - 345 hits after dedupe against the index, candidates and the Dec 3 list. All 345 titles were hand-screened and 16 excluded (screen-excl-new.json): bone and dental cement, cement-plant worker health, ion "heat of hydration" chemistry, mass timber and building thermal mass, dam hydraulics and rock foundations, fly-ash trace-element geochemistry, glass-ceramics, and food science. The other 329 were verified the same day at Crossref plus doi.org (verify09.py, verify09b.py; transient Crossref failures were re-run until all resolved).
- **Leads: 687 checked, 687 promoted (R7054–R7740), 0 to the review list, 0 rejected as duplicates, 0 open.** 55 hits in all were excluded at screening. They were recorded as rejected candidates with reasons, so later passes do not re-harvest them.
- Counts for all 704 Dec 9 records:
  - Access: {"abstract_metadata": 223, "doi_metadata": 475, "landing_page_inspected": 6}. All 17 retry records and R7128 were read on record pages; the 6 counted as landing_page_inspected are the ones whose page has no abstract.
  - Types: {"Paper": 595, "Review paper": 31, "Thesis": 21, "Book chapter": 19, "Standard": 13, "Report": 9, "Conference paper": 9, "Book": 7}.
  - Languages: {"en": 632, "fr": 18, "de": 17, "pl": 12, "pt": 12, "es": 8, "tr": 4, "it": 1}. Non-English records carry English title glosses (gl03.py, gl09.py), except the BazTech and SUDOC records with abstracts.
  - Dated 2026: 55. Dated before 1970: 65. Four ASTM practices have Crossref's placeholder year 1900, so their dates are left unknown.
  - Top topics: strength 116, cross-durability 102, cross-mix 74, concrete-structural 62, concrete-fibers 62, scm-flyash 61, concrete-circular 57, concrete-precast-insitu-print 52, scm-natural 49, binder-portland 48.
- Topic assignment: each record gets its query topic, then title-keyword topics; the KWX table in apply09_kw.py comes first for the new rotation topics, then the Dec 2 KW table, up to 5 topics. Citation-chase hits get keyword topics first and fall back to the seed topic.
- Notable additions:
  - Rankin & Wright's 1911 Carnegie Geophysical Laboratory report on the CaO–Al2O3–SiO2 system and the constitution of Portland clinker (R7688).
  - Two USGS sources: "Cement materials and industry of the United States" (1905, R7644) and "Our mineral supplies — Portland cement" (1919).
  - Mass Concrete Research for Hoover Dam (1933, R7615).
  - The Parker Dam alkali–aggregate cracking paper (1941, R7613).
  - 1920s ASTM pavement specifications and early "Proportioning Concrete" papers (1906–1925).
  - German trass monographs (1909, 1961) and supersulfated slag cement (1953).
  - DIN EN 197-1 (2011 and 2018 editions) and DIN EN 13791.
  - RILEM TC 162-TDF σ-ε design (R7732) and FRC in fib Model Code 2010 (R7739).
  - French RCC dam papers and the Diamond 2000 mercury-porosimetry paper (R7729).
  - Canadian seismic-code papers.
  - The EU CBAM and cement-imports study (R7535).
- Review list: research/review-retry.md/.jsonl regenerated by pass-2026-12-09/mkmd.py: **94 leads**. Page: https://xxdccole.github.io/Type1L-Index/review/.
- Ledger: pass record pass-2026-12-09 added. It holds the apiQueries for both runs, each tagged with its runDate, plus the skipped repeats, repositories, periods, languages, citations, triage, gaps and nextSteps. All 30 focus topics were moved to the end of globalNextQueue. Next rotation head: concrete-hpc, cross-construction, cross-failure-repair, cross-supply-region, news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone, cross-durability, concrete-polymer-refractory. prior-queries-all.json now includes the Dec 3 and Dec 9 queries.

## Corrections
None to R1–R7036.

## Validation
See "Validation" at the end of this file.

## Files to publish
Bundle: /workspace/publish-1209/publish-2026-12-09.tar.gz (+ .sha256). It extracts to `stage/` and has the same layout as the Dec 2 bundle:
- stage/data/{site-data.json,resource-notes.json}
- stage/research/{index.md,research-ledger.json,candidates.jsonl,verified-sources.jsonl,review-retry.md,review-retry.jsonl,DAILY-2026-12-09-HANDOFF.md}
- stage/research/pass-2026-12-09/ contains:
  - scripts, retry-c/d/e/g/h results, baztech/sudoc parsed evidence, special09.json, screen-excl-new.json, gl03.py and gl09.py, queries09.py, verified-r7037-r7740.json, page-d1209.json and apply-summary.json;
  - page/ (make_edit_ops.py, edit-ops.json, d1209-block.ts and if-dec2-not-applied/edit-ops.json);
  - ev-pages/ (the 17 BazTech/SUDOC record pages and the Airiti page);
  - dec03/ (disc03.py, retry_h.py, verify03.py and the Dec 3 screen-excl.json).

Raw dumps are excluded: cache09*.jsonl, hits09new.json, verify09-*.json, screen09.txt, ev/, logs, prior-queries-dec03.json and the page canvases. pass-2026-12-03/ itself is not shipped. The bundle must not overwrite repo-only files: data/prices.json, data/dot-qpl.json, data/reactions.json, prices/, dot-qpl/, reactions/, calculator/, gradation/, js/, scripts/, research/prices-*, research/reactions*, the header nav, README and ENGINEERING_LOG.

The publisher's build step regenerates these, and they must be committed too: added-dates.json, index.html, topics/*, review/index.html, feeds, sitemap.xml, llms.txt and footer dates. The footer dates also appear on calculator/, dot-qpl/, gradation/, prices/ and reactions/ pages, and the build changes only that footer line there.

Expected live checks:
- first new ID R7037, last R7740
- 7,739 resources, 59 topics
- lastUpdated 2026-12-09
- R428 absent
- review page "94 leads"
- R7037–R7053 present (the retry-list promotions)
- reactions/, calculator/, prices/, dot-qpl/ and gradation/ still load

## Private Page patch
No ReadCanvas or EditCanvas tool was available to this run, so the Page (canvas aa726421-3b9d-47e1-bf26-700f350c5345) was neither read nor edited. The ops were built against the Dec 2 dry-run result, pass-2026-12-02/page/if-dec1-applied/canvas-2026-12-02-proposed.tsx, which should equal the live Page if the Dec 2 ops were applied as generated.
- page/edit-ops.json has **13 Dec 9 ops**: 5 D1209 block inserts before AXIS, the RES push, the topic loop, the scope line, the evidence callout, the what's-new caption and row, the change-log row and the gaps row.
- The proposed final text is page/canvas-2026-12-09-proposed.tsx, kept on the box only.
- page/if-dec2-not-applied/edit-ops.json has 23 ops (10 Dec 2 + 13 Dec 9), built from pass-2026-12-02/page/live-1202.tsx, for the case where Dec 2 was never applied. Both paths end in identical text.
- To regenerate from a fresh read, run `python3 research/pass-2026-12-09/page/make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]`. It requires DAILY1202 in the source, or prepends the Dec 2 ops automatically, and it fails loudly if any anchor is missing or ambiguous.

## Validation (fresh clone of main HEAD 4b8d82d "Build site" + working files, /tmp/t1l-v09; nothing pushed by this run; script research/pass-2026-12-09/stage_validate.sh)
- Main's data/site-data.json, research/review-retry.jsonl and data/resource-notes.json at HEAD 4b8d82d are identical to the pre-pass backup, so the live state was exactly the Dec 2 state.
- `python3 scripts/build.py --validate`: valid: 7739 resources, 59 topics, 79 undated.
- `python3 scripts/build.py`: built index.html, 59 topic pages, sitemap.xml, llms.txt and 3 feeds (as of 2026-12-09).
- `python3 scripts/check_site.py`: checked 60 pages and 5 extra pages; site check passed.
- The built review page reads "94 qualified leads".
- Bundle sha256 is in /workspace/publish-1209/publish-2026-12-09.tar.gz.sha256.
