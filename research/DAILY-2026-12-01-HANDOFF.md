# Daily pass 2026-12-01 — handoff (combined Nov 30 + Dec 1 publish)

- Zone: America/Chicago. Start state: live repo main (xxdccole/Type1L-Index, HEAD c418fc9 "Build site") and the box both at lastUpdated 2026-11-29, 6,170 resources, 59 topics, R1–R6171 (R428 retired), review list 127 leads, open queue 0. Backup of the pre-pass working files: /workspace/backup-pre-1201/ (post-Nov-30 snapshot in /workspace/backup-pre-1201/post1130/).
- The Nov 30 pass (research/pass-2026-11-30/) had stopped before applying. Its plan.json was inspected and re-checked (research/pass-2026-12-01/recheck30.py: all 215 DOIs still registered; ROSA P and DOAJ spot checks unchanged) and applied unchanged by apply30.py: **R6172–R6470 (299 records)**, review list 127 → 117. See DAILY-2026-11-30-HANDOFF.md.
- Then the Dec 1 pass (research/pass-2026-12-01/apply01.py): **R6471–R6750 (280 records)**. Combined bundle: **579 new records, R6172–R6750**. Final: **6,749 resources, 59 topics**, lastUpdated 2026-12-01. R428 stays retired. No corrections to R1–R6470 (both apply scripts assert the records are byte-identical). Review list: **115 leads**. Candidate statuses: promoted 6391, matched-verified 24, rejected 159, retry 115, open 0. Nothing was pushed, published or sent by this run; the Page was not edited; no price refresh.

## Step 1 — retry list first (117 leads after Nov 30)
- All 117 retried on 2026-12-01. retry_e (DOAJ API by article id, Open Library search + editions + Internet Archive metadata, K-REx and KU ScholarWorks DSpace 7 discover, Crossref bibliographic + author search) ran over the whole list; retry_f (KB URN → DiVA MODS, HAL by id) had no applicable targets. retry_c and retry_d (direct re-read/Wayback CDX/OpenAlex versions/national libraries; URL variants/OpenAIRE/Unpaywall/HAL/Zenodo/LoC/OSTI) were started but did not finish inside their 25-minute cap and wrote no output (they ran in full on Nov 29 and Nov 30). WebFetch spot checks: TRID View/2489961 and view/1130497 → HTTP 500; hdl.handle.net/10068/666217 → timeout. A web search for the Kansas KSU-25-1 lead.
- **2 promoted, 0 matched, 0 rejected, 115 remain** (lastTried 2026-12-01, attempts +1, URLs and log appended):
  - R6471 Kong & Du (2015) "Interfacial interaction of aggregate-cement paste in concrete", J. Wuhan Univ. Technol.-Mater. Sci. Ed. (DOI 10.1007/s11595-015-1111-z): the CQVIP lead was listed under the misspelt title "Interracial…"; Crossref bibliographic search found it; authors, journal and year match.
  - R6472 Rommel, Karimah & Widyaningsih (2019), Indonesian Prosiding SENTRA paper on foam concrete with palm (ijuk) fibre: Wayback copy (2023-10-03) of the UMM record page re-read from the box (a Nov 30 retry_c run had found it after that day's plan was built). Its listed DOI is not registered, so the archived record page is the link.
- KSU-25-1 (Type IL strand bond) stays on the list: a web-search snippet of the TRID record names the same PIs and title as R6467 (K-State MS report, added Nov 30), but the TRID record itself could not be opened (HTTP 500) and R6467 names no project number, so they were not matched. This is noted in the lead's retryReason.
- Still not openable: TRID (34 leads), CQVIP (29), yadda/BazTech (12), hdl.handle.net (8), CNKI (4), ResearchGate (3), Ecuadorian and other repositories. Nothing rejected: none were shown off-topic, duplicate, retracted or not real.

## Step 2 — open queue
0 candidates at start; nothing to process.

## Step 3 — discovery
- OpenAlex anonymous `search=` answered HTTP 429, so all queries used the `title.search` filter (sorted by citations; current awareness sorted by date). 101 queries were run, 2 exact repeats of earlier queries were skipped (prior-queries-all.json). The queries covered the next 15 rotation topics: binder-international, binder-blended, guides, apps, mix, field, supply, intl, microcracking, mass, binder-portland, concrete-fibers, scm-flyash, concrete-hpc, cross-construction. They included 10 historical period windows (1900–1990), 8 language-filtered queries (de, es, fr, id, it, pt, tr) and 6 current-awareness queries (2026-11-15 onward). The citation chase ran forward from 6 records and backward from the references of new hits (up to 400 references listed). 382 hits remained after deduplication against the index and candidates (DOI and normalised title).
- Screening: 105 hits were excluded as off-topic homonyms. Examples: geology/diagenesis "cement", occupational health in cement plants, finance papers on cement firms, dental/bone cement, soil stabilisation, composite laminates, fly-ash trace-element chemistry and "concrete" in the mathematical sense. The 12 backward-chase hits were all excluded (mostly finance papers). The other 277 hits were hand-screened in two tranches, verified the same day and promoted. Verification used Crossref, or DataCite for 5 and JaLC for 1, plus doi.org registration. One Turkish article whose OpenAlex DOI is unregistered was verified on its DergiPark record page instead. One extra lead turned up in the KSU-25-1 web search: a 2026 DFI/ADSC report on strand-to-grout bond with Type IL grouts of varying limestone content (R6750). Its PDF was read from the box.
- **Leads: 278 checked, 278 promoted (R6473–R6750), 0 to the review list, 0 rejected, 0 open.**
- Counts (280 Dec 1 records): access {'doi_metadata': 173, 'landing_page_inspected': 3, 'abstract_metadata': 104}. Types: {'Paper': 251, 'Conference paper': 1, 'Book': 5, 'Review paper': 7, 'Standard': 1, 'Repository deposit (Zenodo)': 1, 'Thesis': 5, 'Unpublished document (DataCite type Other)': 1, 'Book chapter': 5, 'Repository deposit (TU Dortmund)': 1, 'Preprint': 1, 'Report': 1}. Languages: {'en': 261, 'id': 2, 'es': 3, 'pt': 2, 'fr': 5, 'de': 4, 'ko': 2, 'tr': 1}; 19 records carry a non-English language tag: 14 have English glosses of the title, R6472 is described from its English abstract, and 4 already have English titles (2 ko, 2 es). 17 records are dated 2026. Top topics: strength 51, field 42, concrete-fibers 41, scm-flyash 37, concrete-hpc 37, cross-durability 32, microcracking 27, binder-blended 24, apps 23, mix 23, mass 21.
- Topic assignment: each record gets its query topic plus keyword-derived topics (apply01.py KW table). Abstract snippets come from Crossref, or from OpenAlex where Crossref had none. Records without abstracts get a "Paper in <journal> (<year>); content beyond bibliographic metadata not reviewed" line.
- Notable: 1949 German "Talsperrenbeton" chapters on lean mass concrete; Japanese low-heat cement and mass-concrete thermal-cracking papers (1989–2020, including the AIJ recommendations revision); EPFL theses on crack control (1987, 1995); early Portland-cement compound hydration and XRD papers (1927–1945); portland blast-furnace slag cement and ASR papers (1950–1960); retempering of ready-mixed concrete (1973, 1976, 2006); UHPC shrinkage, bond and fatigue papers; steel/PVA/cellulose fibre papers; fly ash and geopolymer durability papers; cement plant energy, location and EU ETS papers; the Type IL strand-bond report (R6750).
- Review list: research/review-retry.md/.jsonl regenerated by pass-2026-12-01/mkmd.py: **115 leads**. Page: https://xxdccole.github.io/Type1L-Index/review/.
- Ledger: pass record pass-2026-12-01 added (apiQueries with runDate, skipped repeats, repositories, periods, languages, citations, triage, gaps, nextSteps). globalNextQueue rotated. Next rotation head: cross-failure-repair, cross-supply-region, news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone, cross-durability, concrete-polymer-refractory, concrete-scc, concrete-architectural.

## Corrections
None to R1–R6470.

## Validation (fresh clone of main HEAD c418fc9 "Build site" + working files, /tmp/t1l-v01; nothing pushed by this run; script research/pass-2026-12-01/stage_validate.sh)
- `python3 scripts/build.py --validate`: valid: 6749 resources, 59 topics, 66 undated.
- `python3 scripts/build.py`: built index.html, 59 topic pages, sitemap.xml, llms.txt, 3 feeds (as of 2026-12-01). `python3 scripts/check_site.py`: checked 60 pages and 4 extra pages; site check passed. The built review page shows "115 leads".
- Bundle sha256 is in /workspace/publish-1201/publish-2026-12-01.tar.gz.sha256.

## Files to publish
Bundle: /workspace/publish-1201/publish-2026-12-01.tar.gz (+ .sha256). It extracts to `stage/` and has the same path set as the Nov 29 bundle:
- stage/data/{site-data.json,resource-notes.json}
- stage/research/{index.md,research-ledger.json,candidates.jsonl,verified-sources.jsonl,review-retry.md,review-retry.jsonl,DAILY-2026-11-30-HANDOFF.md,DAILY-2026-12-01-HANDOFF.md}
- stage/research/pass-2026-11-30/ and stage/research/pass-2026-12-01/

Raw dumps are excluded: api-hits, new-hits, all-hits, selected, cache-urls, cache01, hits01, verify01*, ev/, landing/, plan.json, logs and page canvases. The Nov 30 ROSA P evidence texts are kept as ev-rosap/. The bundle must not overwrite repo-only files: data/prices.json, data/dot-qpl.json, data/reactions.json, prices/, dot-qpl/, reactions/, calculator/, js/, scripts/, research/prices-*, research/reactions*, header nav, README/ENGINEERING_LOG.

The publisher's build step regenerates these, and they must be committed too: added-dates.json, index.html, topics/*, review/index.html, feeds, sitemap.xml, llms.txt and footer dates.

Expected live checks:
- first new ID R6172, last R6750
- 6,749 resources, 59 topics
- lastUpdated 2026-12-01
- R428 absent
- review page "115 leads"
- reactions/, calculator/, prices/ and dot-qpl/ still load

## Private Page patch
The Page currently contains everything through R6171/D1129; its source is research/pass-2026-11-29/page/canvas-2026-11-29-proposed.tsx. The ops file research/pass-2026-12-01/page/edit-ops.json holds ordered {step, old_string, new_string} entries: Nov 30 (D1130/DAILY1130) first, then Dec 1 (D1201/DAILY1201). The proposed full text is in page/canvas-2026-12-01-proposed.tsx. To regenerate against a fresh ReadCanvas source, run `python3 research/pass-2026-12-01/page/make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]`.
