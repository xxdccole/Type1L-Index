# Daily pass 2026-12-02 — handoff

- Zone: America/Chicago. Start state: live repo main (xxdccole/Type1L-Index, HEAD 80a459e "Build site") and the box both at lastUpdated 2026-12-01, 6,749 resources, 59 topics, R1–R6750 (R428 retired), review list 115 leads, open queue 0. Backup of the pre-pass working files: /workspace/backup-pre-1202/.
- Result: **R6751–R7036 (286 records)** — 4 from the review/retry list (R6751–R6754) and 282 discovery records (R6755–R7036). Final: **7,035 resources, 59 topics**, lastUpdated 2026-12-02. R428 stays retired. No corrections to R1–R6750 (apply02.py asserts those records are byte-identical; re-checked against the backup: resources, resource-notes, verified-sources prefix, earlier whatsNew/changeLog/gaps/keyIssues and topic resourceIds prefixes all unchanged). Review list: **111 leads**. Candidate statuses: {"promoted": 6677, "matched-verified": 24, "rejected": 159, "retry": 111}. This run pushed, published and sent nothing. The Page was not edited, because no canvas read/edit tool was available to this run (see below). No price refresh.

## Step 1 — retry list first (115 leads)
- All 115 were retried on 2026-12-02. retry_c (direct re-read, Wayback CDX, OpenAlex versions, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window) and retry_e (DOAJ API, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author) all finished this time. A new route set, retry_g, also ran: the OpenAlex `title.search` filter, a Crossref bibliographic search limited to the lead's venue, and the Semantic Scholar title-match endpoint. retry_f had no applicable targets and was not re-run. WebFetch spot checks: TRID View/2489961 returned HTTP 504 (it also timed out from the box), and hdl.handle.net/10068/666217 timed out (HTTP 500 from the box). CQVIP article URLs now redirect to the CQVIP home page, which returns HTTP 200 but no record content.
- **4 promoted, 0 matched, 0 rejected, 111 remain** (lastTried 2026-12-02, attempts +1, URLs and log appended):
  - R6751 李刊 et al. (2020), "纳米SiO 2 改性聚合物水泥基复合材料早期微观结构及性能", Acta Materiae Compositae Sinica (DOI 10.13801/j.cnki.fhclxb.20200218.002). The DOI is registered at doi.org (handle response 1) with the Chinese registration agency and has no Crossref or DataCite record. Its CHNDOI resolution page was read, showing the title, six authors and a registration date of 2020-09-21. A Semantic Scholar match gives the same DOI. The record carries an English gloss of the title.
  - R6752 and R6753: two Universidad Central del Ecuador theses on pervious concrete (2025: permeable pavers to NTE INEN 3040; 2016: pervious mix design from three gradings). The UCE DSpace host could not be reached from 2026-11-26 to 2026-12-01; it answered again today, and retry_c and retry_d both read the record pages (authors, tutor, date, type, Spanish abstract).
  - R6754 Stark (1982), "Longtime Study of Concrete Durability in Sulfate Soils", ACI SP-77, pp. 21–40. Semantic Scholar confirmed the listed ACI DOI, 10.14359/6418. That DOI is still not registered at doi.org, so the public ACI International Concrete Abstracts Portal page was read instead (title, author, SP-77 pages, date and abstract) and serves as the link. The full text is paywalled and was not opened.
- Still not openable: TRID (33 leads), CQVIP (28), yadda/BazTech (12), hdl.handle.net (8), CNKI (4), ResearchGate (3), plus other repositories. Nothing was rejected: none of these leads was shown to be off-topic, a duplicate, retracted or not real.

## Step 2 — open queue
0 candidates at start; nothing to process.

## Step 3 — discovery
- OpenAlex `title.search` filter (sorted by citations; current awareness sorted by date), research/pass-2026-12-02/disc02.py. 87 queries were run and 23 exact repeats of earlier queries were skipped (pass-2026-12-01/prior-queries-all.json). The queries covered the 15 rotation topics: cross-failure-repair, cross-supply-region, news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone, cross-durability, concrete-polymer-refractory, concrete-scc and concrete-architectural. They included 11 historical period windows (1900–2003), 8 language-filtered queries (de, es, fr, it, nl, pl, pt, tr) and 6 current-awareness queries (2026-11-25 onward). The citation chase ran forward from 8 records (11 kept) and backward from the references of new hits (12 kept). 330 hits remained after deduplication against the index and candidates (DOI and normalised title).
- Screening: all 330 titles were hand-screened, and 48 were excluded. 47 were off-topic homonyms: limestone geology, caves, palaeontology and quarry blasting; plant frost injury and soil frost heave; "admixture" in genetics and mineralogy; ion and gas hydration chemistry; dental cements; "concrete" in the sense of aesthetics or art; finance and HR papers on cement firms; general electrochemistry; MgO–C refractories; water-treatment media. The 48th was a repository duplicate. Reasons are in pass-2026-12-02/screen-excl.json. The other 282 were verified the same day at Crossref (DataCite as fallback) plus doi.org registration (verify02.py, verify02b.py), and all were promoted. Three special cases:
  - R6986, DAfStb-Heft 665 (2026): Crossref has only the series title, with the subtitle in a separate field. The full title was checked by hand.
  - R7012: the DOI is registered with KISTI, so the Techno-Press article page it resolves to was read instead.
  - R7003, a Polish heritage-conservation paper: its DOI is unregistered, so the article PDF on Library of Science (bibliotekanauki.pl) was read.
- **Leads: 282 checked, 282 promoted (R6755–R7036), 0 to the review list, 0 rejected, 0 open.**
- Counts for the 286 Dec 2 records:
  - Access: {"doi_metadata": 194, "landing_page_inspected": 4, "abstract_metadata": 88}.
  - Types: {"Paper": 253, "Thesis": 6, "Conference paper": 1, "Book chapter": 6, "Review paper": 14, "Standard": 2, "Book": 3, "Report": 1}.
  - Languages: {"zh": 1, "es": 6, "en": 259, "de": 4, "fr": 4, "pt": 4, "tr": 4, "pl": 4}. The non-English records carry English title glosses, except the two Ecuadorian theses, the Polish heritage paper and one Spanish record with its own English title, which are described from their own text.
  - Dated 2026: 12. Dated before 1970: 14.
  - Top topics: strength 56, concrete-structural 52, cross-durability 49, cross-mix 45, cross-failure-repair 44, cross-tests-codes 30, cross-supply-region 29, cross-environment-cost 29, concrete-fibers 28, cross-mechanics 26, concrete-polymer-refractory 23, concrete-scc 21.
- Topic assignment: each record gets its query topic plus topics derived from title keywords (apply02.py KW table, extended for the new rotation topics). Abstract snippets come from Crossref, or from OpenAlex where Crossref had none. Records without abstracts get a "Paper in <journal> (<year>); content beyond bibliographic metadata not reviewed" line. The ASTM flexural-strength test method (R6965) is listed by Crossref and OpenAlex with the placeholder date 1900, so its date is left unknown.
- Notable additions:
  - Everett (1961), the thermodynamics of frost damage to porous solids (R6957).
  - Bažant's B3 creep/shrinkage model justification (1995, R6888) and concrete under multiaxial stress (1969–2006).
  - Early ACI shear and diagonal-tension papers (1951–1965) and the ACI crack-repair guide paper (1984, R6976).
  - Historical US cement-industry sources: the USGS "Portland cement materials and industry in the United States" (1913, R6979), the Lehigh cement belt geology and history (1908, R6980) and Loescher's "Imperfect Collusion in the Cement Industry" (1959, R6978).
  - Cement-market structure papers (Brazil, US, Africa) and EU ETS carbon-rent and carbon-leakage studies.
  - China cement net-zero pathways and calcium-looping CO2 capture.
  - The DAfStb booklet 665 on performance-based durability acceptance testing (2026, R6986).
  - Limestone filler, LC3 and carboaluminate papers.
  - Polymer, epoxy and latex-modified concretes and calcium aluminate castables.
  - SCC formwork pressure and rheology.
  - Turkish seismic-code comparisons for RC buildings.
- Review list: research/review-retry.md/.jsonl regenerated by pass-2026-12-02/mkmd.py: **111 leads**. Page: https://xxdccole.github.io/Type1L-Index/review/.
- Ledger: pass record pass-2026-12-02 added (apiQueries with runDate, skipped repeats, repositories, periods, languages, citations, triage, gaps, nextSteps). globalNextQueue rotated. Next rotation head: concrete-pavement-pervious, concrete-precast-insitu-print, concrete-circular, concrete-repair-grout-overlay, standards, dot, carbon, fresh, strength, durability, scm, pavement, scm-clay, concrete-heavyweight, binder-white-masonry.

## Corrections
None to R1–R6750.

## Validation (fresh clone of main HEAD 80a459e "Build site" + working files, /tmp/t1l-v02; nothing pushed by this run; script research/pass-2026-12-02/stage_validate.sh)
- `python3 scripts/build.py --validate`: valid: 7035 resources, 59 topics, 67 undated.
- `python3 scripts/build.py`: built index.html, 59 topic pages, sitemap.xml, llms.txt and 3 feeds (as of 2026-12-02).
- `python3 scripts/check_site.py`: checked 60 pages and 5 extra pages; site check passed.
- The built review page shows "111 leads".
- Bundle sha256 is in /workspace/publish-1202/publish-2026-12-02.tar.gz.sha256.

## Files to publish
Bundle: /workspace/publish-1202/publish-2026-12-02.tar.gz (+ .sha256). It extracts to `stage/` and has the same layout as the Dec 1 bundle. The Dec 1 files are already live, so only the Dec 2 handoff and pass folder are included:
- stage/data/{site-data.json,resource-notes.json}
- stage/research/{index.md,research-ledger.json,candidates.jsonl,verified-sources.jsonl,review-retry.md,review-retry.jsonl,DAILY-2026-12-02-HANDOFF.md}
- stage/research/pass-2026-12-02/ (scripts, retry-c/d/e/g results, screen-excl.json, verified-r6751-r7036.json, page-d1202.json, page/ ops, and ev-pages/ evidence for the 6 record-page, registry-page and PDF verifications)

Raw dumps are excluded: cache02, hits02, verify02*, screen.txt, ev/, logs and the page canvases. The bundle must not overwrite repo-only files: data/prices.json, data/dot-qpl.json, data/reactions.json, prices/, dot-qpl/, reactions/, calculator/, gradation/, js/, scripts/, research/prices-*, research/reactions*, the header nav, README and ENGINEERING_LOG.

The publisher's build step regenerates these, and they must be committed too: added-dates.json, index.html, topics/*, review/index.html, feeds, sitemap.xml, llms.txt and footer dates. The footer dates also appear on calculator/, dot-qpl/, gradation/, prices/ and reactions/ pages, and the build changes only that footer line there.

Expected live checks:
- first new ID R6751, last R7036
- 7,035 resources, 59 topics
- lastUpdated 2026-12-02
- R428 absent
- review page "111 leads"
- R6751–R6754 present (the retry-list promotions)
- reactions/, calculator/, prices/, dot-qpl/ and gradation/ still load

## Private Page patch
This run could not read or edit the Page (canvas aa726421-3b9d-47e1-bf26-700f350c5345): no ReadCanvas or EditCanvas tool was available to it. It is still unknown whether the Nov 30 (D1130) and Dec 1 (D1201) edits were ever applied; the Dec 1 handoff said they had not been applied at that time.

pass-2026-12-02/page/make_edit_ops.py detects this from a fresh ReadCanvas source and emits the ops in order: Nov 30 → Dec 1 → Dec 2, skipping any stage whose DAILY constant is already present. Two pre-built op sets come from dry runs:
- page/if-dec1-applied/edit-ops.json: 10 Dec 2 ops on top of pass-2026-12-01/page/canvas-2026-12-01-proposed.tsx.
- page/if-neither-applied/edit-ops.json: 42 ops (22 Nov 30 + 10 Dec 1 + 10 Dec 2) on top of pass-2026-11-29/page/canvas-2026-11-29-proposed.tsx. Its first 32 ops are identical to pass-2026-12-01/page/edit-ops.json.

Both dry runs end in the same final text (page/*/canvas-2026-12-02-proposed.tsx, kept on the box only). To regenerate against the live Page, run `python3 research/pass-2026-12-02/page/make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]`.
