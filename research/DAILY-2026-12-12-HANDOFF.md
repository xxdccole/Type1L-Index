# Daily pass 2026-12-12 — handoff (America/Chicago)

Built on the box. Before the run the working files matched live main byte-for-byte (main HEAD 4a9f038, "Recheck DOT qualified-product links on 2026-12-11"; the commits after the Dec 11 data commit 8ddce10 — e11b52a and 4a9f038 — touch only prices and DOT qualified-product files, so no rebase was needed). No other batch was writing Dec 12 files. Nothing was pushed, the private Page was not edited, and no messages were sent.

## Counts
- Resources: 8,303 → 8,572 (R1–R8573; R428 retired). New IDs R8305–R8573 (269 records). R1–R8304 unchanged (no corrections).
- Retry list: 75 at start → 14 promoted (R8305–R8318), 0 rejected, 0 new → 61 remain (all lastTried 2026-12-12, attempts +1). The automatic retry routes (retry_c/d/e/g/h, OpenAlex skipped) found nothing new; all 14 promotions came from hand-checked alternative public records (prom12.py; evidence pages in pass-2026-12-12/ev-pages/).
- Open queue: 0 at start; nothing to process.
- Discovery: 278 harvested hits on the 15 rotation-head topics; 23 screened out (screen-excl-new.json: off-topic homonyms, book reviews, a retraction notice, occupational-medicine and legal items); 255 checked → 255 promoted (R8319–R8573). 0 to the review list, 0 rejected as duplicates, 0 open. Forward chase 11 kept, backward chase 12 kept.
- Evidence levels: {"landing_page_inspected": 3, "open_full_text_inspected": 7, "abstract_metadata": 65, "doi_metadata": 194}.
- Languages: {"en": 246, "es": 7, "de": 5, "fr": 5, "pt": 3, "id": 3}. Dated 2026: 28.
- Rotation topics: concrete-heavyweight, binder-white-masonry, concrete-mass-rcc, scm-natural, binder-international, binder-blended, guides, apps, mix, field, supply, intl, microcracking, mass, binder-portland.

## Retry-list promotions
- R8305 — Alkali-activated slag (Cement- och betonginstitutet (CBI), Stockholm — CBI forskning 88:1, 1988; https://libris.kb.se/bib/809479)
- R8306 — Chloride Permeabilities of Rigid Concrete Bridge Deck Overlays (Transportation Research Board (Transportation Research Record 1234), 1989; https://onlinepubs.trb.org/Onlinepubs/trr/1989/1234/1234-004.pdf)
- R8307 — Performance of Bridge Deck Concrete Overlays (ASTM International (STP 1100, Extending the Life of Bridges), 1990; https://doi.org/10.1520/STP14544S)
- R8308 — Cracks in Latex-Modified Concrete Overlays—How They Get There, How Serious They Are, and What To Do About Them (Transportation Research Board (Transportation Research Record 1301), 1991; https://onlinepubs.trb.org/Onlinepubs/trr/1991/1301/1301-004.pdf)
- R8309 — Seismic Design and Performance of Precast Concrete Segmental Bridge Columns (University of California, San Diego, Department of Structural Engineering (Structural Systems Research Project report, for Caltrans), 2002; https://books.google.com/books?id=4bsLnw8nKOsC)
- R8310 — Drying Shrinkage Behavior of Recycled Aggregate Concrete (American Concrete Institute (Concrete International), 1996-11; https://www.concrete.org/publications/internationalconcreteabstractsportal.aspx?m=details&ID=9439)
- R8311 — The Properties of Recycled Concrete (American Concrete Institute (Concrete International), 1997-07; https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/54)
- R8312 — A 10-Year Report on Performance of Bonded Concrete Resurfacings (Highway Research Board (Highway Research Record 94), 1965; https://onlinepubs.trb.org/Onlinepubs/hrr/1965/94/94-004.pdf)
- R8313 — ODOT Experience with Silica-Fume Concrete (Transportation Research Board (Transportation Research Record 1204), 1988; https://onlinepubs.trb.org/Onlinepubs/trr/1988/1204/1204-005.pdf)
- R8314 — Tratamientos térmicos del hormigón (CSIC — Instituto Eduardo Torroja (Informes de la Construcción), 1967-09-30; https://doi.org/10.3989/ic.1967.v20.i193.3995)
- R8315 — Lime-Clay Mineral Reaction Products (Highway Research Board (Highway Research Record 29), 1963; https://onlinepubs.trb.org/Onlinepubs/hrr/1963/29/29-006.pdf)
- R8316 — Experimental Installation of a Concrete Bridge-Deck Overlay Containing Silica Fume (Transportation Research Board (Transportation Research Record 1204), 1988; https://onlinepubs.trb.org/Onlinepubs/trr/1988/1204/1204-006.pdf)
- R8317 — Silica Fume, Latex-Modified Portland Cement Mortars and Concretes (Transportation Research Board (Transportation Research Record 1301), 1991; https://onlinepubs.trb.org/Onlinepubs/trr/1991/1301/1301-003.pdf)
- R8318 — New concrete standards — getting started: an introductory guide to the new standards for concrete BS EN 206-1 and BS 8500 (Quarry Products Association with The Concrete Society (CS149), 2003; https://www.thenbs.com/publicationindex/documents/details?Pub=QPA&DocId=265755)

## Notes
- TRB onlinepubs (onlinepubs.trb.org) does not connect from the box, and TRID/RIP still fail (TLS failure from the box; HTTP 500 to WebFetch). The seven TRR/HRR promotions were read in TRB's own PDFs through Wayback Machine raw captures of the onlinepubs URLs (first-page text in ev-pages/*-p1.txt; the PDFs themselves are not shipped). The record URL is the onlinepubs URL.
- LIBRIS record HTML shows a bot check (Anubis); it was not bypassed. The public LIBRIS xsearch API (MARCXML) was used for R8305.
- Google Books API answered HTTP 429; the public Google Books record page was read through WebFetch for R8309.
- ACI International Concrete Abstracts Portal: record pages read for R8310/R8311; portal search results load client-side only and were not used, so two ACI-related leads stay on the list.
- R8318: NBS Publication Index record (QPA/Concrete Society CS149, ISBN 9781904482031); authors not given, left unknown.
- One TRID lead with an English title (Spanish original) was matched to the Spanish article (R8314) through abstract, author and year.
- OpenAlex anonymous metering (1,000 credits/day): retry routes ran with OpenAlex skipped; discovery topical/historical/language queries on Crossref (no repeated queries); OpenAlex only for current awareness (2026-12-10 onward, 10 queries) and the forward chase (8 seeds); Crossref backward chase.
- Theses without a date are left undated; ASTM standards with Crossref's placeholder dates have the date left unknown.
- Not bypassed: TRID/RIP, LIBRIS HTML bot check, paywalled publisher pages. Aggregator copies were not counted as inspection. No accounts or payments.
- Remaining 61 leads: mostly TRID-only records, CQVIP/CNKI, and repositories answering HTTP 403 or not at all.

## Private Page (for the routine)
Run research/pass-2026-12-12/page/make_edit_ops_v2.py against a fresh ReadCanvas source (compact encoding v2). Tag D1212; data ../page-d1212.json; the previous-day guard is K(8032, `; the already-applied guard is K(8305, `. Tested against pass-2026-12-11/page/canvas-2026-12-11-proposed.tsx (identical to page/live/canvas-2026-12-11-proposed.tsx): 9 ops (82 PUB appends, 2 row blocks R8305–R8454 and R8455–R8573, 6 prose ops), max new_string 20.3 KB, result 1,349,022 bytes; the generator's decode self-check passed, the result renders server-side and passes strict tsc. Re-running against the proposed output stops on the already-applied guard. The test output is page/edit-ops.json and page/canvas-2026-12-12-proposed.tsx (only valid if the live source equals the Dec 11 proposed file).
