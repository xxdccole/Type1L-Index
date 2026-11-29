# Daily pass 2026-11-28 — handoff

- Zone: America/Chicago. Start state: live repo main (the 2026-11-27 bundle as published; box working files compared against it before the run: 0 differences) with lastUpdated 2026-11-27, 5,663 resources (R1–R5664, R428 retired), review list 146 leads, open queue 0.
- Result: **5,929 resources, 59 topics**, lastUpdated 2026-11-28, new IDs **R5665–R5930** (266 records). R428 stays retired. No corrections to R1–R5664 (apply28.py asserts the records are byte-identical). Review list: **122 leads**. Candidate statuses: promoted 5,571, matched-verified 24, rejected 159, retry 122, open 0. Nothing was pushed or published by this run; no price refresh was run.

## Step 1 — retry list first (146 leads at start; 0 flagged promotable)
- All 146 retried. Routes re-run: OpenAlex locations, DOI registries, direct re-read with PDF text, handle.net, Wayback availability/CDX, DOAJ, DSpace 7, NVA, DiVA, theses.fr, CiNii, NDL/DNB/BnF, Open Library, Crossref search, Google Books, OpenAlex alternative versions, J-STAGE, Internet Archive, DataCite, Semantic Scholar and Europe PMC (aggregators only; recorded, not counted as inspection). New routes today (retry_d.py): URL variants of the lead address, OpenAIRE, Unpaywall, HAL API, Zenodo, Library of Congress, OSTI, Crossref year-window search. Also the **WebFetch public-page reader**, a tool that runs on a separate network from the box and reads public pages only (no login, no paywall bypass); it opened pages the box cannot (ksdot.gov answers 403 to the box).
- **34 promoted (R5665–R5698), 0 matched to existing records, 1 rejected, 111 remain** (lastTried 2026-11-28, attempts +1, URLs and log appended).
  - 18 KDOT documents (15 prequalified-product lists PQL 1–… and 3 special provisions; text read via WebFetch, opening text only; the page footer of PQL 3.2 reads "3.3" and two document identifiers in titles were not visible in the fetched text — noted in the records' evidence/edition).
  - 8 J-GLOBAL records, 3 Finnish Theseus theses (Läpäisevä betoni; Metropolia ja vähähiilinen betoni; Vähähiilinen betoni voimalinjaelementtien tuotannossa), 1 UFPR thesis (Garcia 2007) — all via WebFetch.
  - 2 via the usual routes: a Wayback copy of a PDF from dep.uem.br and the DergiPark page of the Turkish foam-concrete paper.
  - Via the new routes: 1 OSTI record (Schluter thesis report 1987 — same title as the lead, which lists four authors and a TRR venue; recorded as the OSTI thesis and flagged in the evidence as possibly a related but different document) and 1 HAL record (BLPC 1997 porous concrete wearing courses).
  - Rejected (1): "Tarjouslaskentatyökalu PainavaPinta Oy:lle" — an Excel bid-calculation tool for a contractor's concrete and formwork work (estimating process, no materials content). It is `rejected` in candidates.jsonl with the reason.
  - Not openable by any legitimate route (stay on the list): TRID (HTTP 500 from the box and from WebFetch), CNKI/CQVIP (403 or only the site shell), DOAJ/HAL pages (403), Polish BazTech (yadda) pages with no content, a withdrawn PolyU thesis, unregistered DOIs.
## Step 2 — open queue
0 candidates at start; nothing to process.
## Step 3 — discovery
- OpenAlex harvest: 176 queries (21 exact repeats of earlier queries skipped), 4,851 hits, 3,913 new after dedupe against index/candidates/retry list (938 duplicates); the shared free OpenAlex quota throttled with intermittent HTTP 429, so queries were cached and retried with backoff (no API key or account created). 271 rows listed; 28 excluded at screening (reasons in research/pass-2026-11-28/select.py); **243 leads checked: 232 promoted (R5699–R5930), 11 added to the review list, 0 rejected, 0 open.**
- Focus (next least-covered topics per ledger rotation): apps, mix, field, supply, intl, microcracking, mass, cross-supply-region, cross-failure-repair, binder-portland, concrete-fibers, scm-flyash, concrete-hpc, cross-construction, guides. Historical searches (period filters up to 1950–1980), 14 language sweeps (ar, de, es, fa, fr, id, it, ja, pl, pt, ru, tr, vi, zh), current awareness (16 queries, 2026-09-01 to 2026-11-28; 36 records dated 2026 or later).
- Citation chase: backward from 1741 index records (3,774 references listed, 3,652 fetched; 43 records added) and forward from 35 records (17 added).
- Retry-list additions (11) with full retry fields: no-DOI items whose pages did not open: 3 CQVIP Chinese cement-clinker papers, 3 TRID/ResearchGate records (Australian-standard shear/torsion design 1987, Al2O3 nanoparticles 2010, Design and Control of Concrete Mixtures 16th ed.), 3 Polish/Spanish repository pages answering 403, and 2 pages that returned HTTP 200 without a usable record (Australian shrinkage test review 2005, crack-risk restraint factors 2003); each was also tried through CiNii, Open Library, Wayback, BnF/NDL and the other alternative routes.
- Counts (266 records): access doi_metadata 113, abstract_metadata 94, landing_page_inspected 45, catalog_metadata 14. Types: Thesis 13, Paper 199, Approved list 15, Specification 3, Conference paper 4, Review paper 12, Book chapter 2, Preprint 1, Book 12, Standard catalogue record 1, Report 4. Languages: en 235, fr 4, pt 5, fi 3, tr 3, ja 3, de 4, ar 1, es 2, id 3, it 1, pl 1, ru 1 (non-English records carry title-level English glosses; glosses.json, glossT.json). No-DOI records 61; dated 2026 or later 36. Top topics by additions: cross-mechanics 67, concrete-structural 39, concrete-hpc 33, cross-durability 30, cross-chemistry 30, scm-flyash 30, cross-construction 30, concrete-fibers 29, cross-mix 28, cross-environment-cost 25, binder-portland 23, dot 18, cross-tests-codes 16.
- Notable additions: 18 KDOT PQL/special-provision documents (Kansas), Powers/Abrams-era mix sources (The Strength of Concrete 1923; The Design of Concrete Mixes 1940), prestressed-concrete design books (1955–1982), alite hydration kinetics, ITZ reviews 1995–2024, fire-spalling reviews, mass-concrete early-age cracking, curing-compound studies and the ASTM C309-19 catalogue record, EN 197-1:2011 and Australian AS 3600 sources, NEHRP and PCA guides.
- Review list: research/review-retry.md/.jsonl regenerated by mkmd.py: **122 leads** (111 carried over, 11 new). Page https://xxdccole.github.io/Type1L-Index/review/.
- Ledger: pass record pass-2026-11-28 (queries with runDate, repositories, periods, languages, citations followed, gaps, nextSteps); globalNextQueue rotated (focus topics to the end). Next rotation head: news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone, cross-durability, concrete-polymer-refractory, concrete-scc, concrete-architectural, concrete-pavement-pervious, concrete-precast-insitu-print.

## Corrections
None to R1–R5664. Record-level fixes applied to new records before IDs were assigned (topic and type fixes, English glosses, future-date notes) are in build.py, overrides.json and glosses.json.

## Validation (fresh clone of main + working files, /tmp/t1l-v28; nothing pushed by this run)
Fresh clone of main (HEAD f5fddd4 "Build site") + working files:
- `python3 scripts/build.py --validate`: valid: 5929 resources, 59 topics, 66 undated.
- `python3 scripts/build.py`: built index.html, 59 topic pages, sitemap.xml, llms.txt, 3 feeds (as of 2026-11-28). `python3 scripts/check_site.py`: checked 60 pages and 4 extra pages; site check passed. The build regenerates added-dates.json, index.html, topics/*, review/index.html, feeds, sitemap.xml, llms.txt and the footer date in reactions/ and calculator/: commit those too (the publisher's own build step).
- Bundle sha256 is in publish-2026-11-28.tar.gz.sha256.

## Files to publish — bundle /workspace/publish-1128/publish-2026-11-28.tar.gz (extracts to `stage/`)
| bundle path | repo path |
|---|---|
| stage/data/site-data.json | data/site-data.json |
| stage/data/resource-notes.json | data/resource-notes.json |
| stage/research/index.md | research/index.md |
| stage/research/research-ledger.json | research/research-ledger.json |
| stage/research/candidates.jsonl | research/candidates.jsonl |
| stage/research/verified-sources.jsonl | research/verified-sources.jsonl |
| stage/research/review-retry.md | research/review-retry.md |
| stage/research/review-retry.jsonl | research/review-retry.jsonl |
| stage/research/DAILY-2026-11-28-HANDOFF.md | research/DAILY-2026-11-28-HANDOFF.md |
| stage/research/pass-2026-11-28/ (scripts, apply-summary.json, search-log.json, verified-r5665-r5930.json, listing.txt, select.py, overrides.json, glosses.json, page-d1128.json, page/make_edit_ops.py, page/edit-ops.json, page/edit-ops-all-from-nov25.json, d1128 block, stage_validate.sh, kdot-webfetch.json, webfetch-retry.json, retry-c.json, retry-d.json) | research/pass-2026-11-28/ |

Raw dumps excluded: api-hits*, new-hits*, all-hits, selected*, ev/, landing/, plan.json, oa-retry.json, cache-urls.jsonl, logs, page/canvas-*.
Must NOT be overwritten (repo-only): data/prices.json, data/dot-qpl.json, data/reactions.json, prices/, dot-qpl/, reactions/, calculator/, js/, scripts/, research/prices-*, research/reactions*, research/make_reactions.py, header nav, README/ENGINEERING_LOG. The bundle contains only the paths above.
Expected live checks: first new R5665, last R5930, 5,929 resources, 59 topics, lastUpdated 2026-11-28, R428 absent, review page "122 leads", reactions/, calculator/, prices/ and dot-qpl/ still load.

## Private Page patch
No Page read/edit tool (ReadCanvas/EditCanvas) was available in this run, so **the Page was NOT edited**. Ops: `research/pass-2026-11-28/page/edit-ops.json` (17 ordered {step, old_string, new_string} for Nov 28; anchors on the Nov 27 text). If the Page still stops at Nov 25 use `edit-ops-all-from-nov25.json` (the 42 Nov 26/27 ops followed by the 17 Nov 28 ops). Regenerate against a fresh ReadCanvas source with `python3 research/pass-2026-11-28/page/make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]`; it exits loudly if any anchor does not match exactly once. Dry run against pass-2026-11-27/page/canvas-2026-11-27-proposed.tsx: all 17 anchors matched once and all 266 new IDs are present. AXIS takes are added only for topics that carry one (skipped list printed by the script).
