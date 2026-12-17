# Daily pass 2026-12-17 — handoff (America/Chicago)

Built on the box. Before the run the working files matched live main (site-data.json, resource-notes.json, research/index.md, research-ledger.json, review-retry.md/.jsonl and the portable candidates/verified-sources files identical to raw main; live data/site-data.json had 8,834 resources, lastUpdated 2026-12-16; main HEAD 6da58cc, "Recheck DOT qualified-product links on 2026-12-16"), so no reconciliation was needed. A pre-change backup is at /workspace/backup-pre-1217. Nothing was pushed from the box, the private Page was not edited, and no messages were sent.

## Counts
- Resources: 8,834 → 9141 (R1–R9142; R428 retired). New IDs R8836–R9142 (307 records). R1–R8835 unchanged (no corrections).
- Retry list: 52 at start → 0 leads promoted, 0 rejected, 0 new → 52 remain (all lastTried 2026-12-17, attempts +1, URLs and notes appended). The automatic retry routes (retry_c/d/e/g/h, OpenAlex skipped) found nothing new, and the web searches and hand checks of alternative public records (prom17.py notes) found no inspectable record either.
- Open queue: 0 at start; nothing to process.
- Discovery: 322 harvested hits on the 15 rotation-head topics; 15 screened out (screen-excl-new.json); 307 checked → 307 promoted (R8836–R9142). 0 to the review list, 0 left open. Of the 15 screened out, 1 is a duplicate (hit 106, ICDCS 2014 conference version of the journal paper R7790) and 14 are off-topic or not sources. Forward chase 7 kept (5 added), backward chase 12 kept (12 added).
- Evidence levels: {"doi_metadata": 246, "abstract_metadata": 61}.
- Languages: {"en": 284, "es": 2, "de": 7, "pt": 6, "fr": 8}. Dated 2026: 26.
- Rotation topics: cross-durability, concrete-polymer-refractory, concrete-scc, concrete-architectural, concrete-pavement-pervious, concrete-precast-insitu-print, concrete-circular, concrete-repair-grout-overlay, standards, dot, carbon, fresh, strength, durability, scm. Next rotation head: pavement, scm-clay, concrete-heavyweight, binder-white-masonry, concrete-mass-rcc, scm-natural, binder-international, binder-blended, guides, apps, mix, field, supply, intl, microcracking.
- Candidate status: {"promoted": 8782, "matched-verified": 24, "rejected": 290, "retry": 52}. Topics: 59.

## Retry-list promotions
- none on 2026-12-17.

## Notes
- Why the 52 leads remain: mostly TRID-only records (TRID fails TLS from the box and answers HTTP 500 to WebFetch), Chinese-language CQVIP/CNKI records (CQVIP returns only its portal shell; CNKI redirects to a captcha page, not bypassed), and repositories or hosts answering HTTP 403 (ibn.idsi.md, acikerisim.ticaret.edu.tr, Gallica), login pages (jurnal.pnj.ac.id, K-REx bitstream), JavaScript-only apps (LIRIAS → KU Leuven Limo) or not connecting at all (old.jzjgxb.com, manu25.magtech.com.cn, hdl.handle.net). Lead 37 (Stratfull 1968, Materials Protection 7(3)): the Internet Archive March 1968 issue is an access-restricted lending item (HTTP 401; not bypassed). Lead 45 (Hasgül & Anagün 2005): the Istanbul Ticaret University PDFs show only the proceedings table of contents. Leads 49, 50, 51: related KDOT KS-12-3 already R4298, no published Duracem KSU-23-6 report found, and the strand-bond thesis already R6467.
- Defence dates from theses.fr were used for three French theses whose Crossref records give no date: R8851 (2024-11-13), R9093 (2021-12-01), R9104 (2020-09-30); evidence in pass-2026-12-17/ev-pages/theses-fr-dates.json. Spanish (UPV, riunet bot check) and other undated records stay as given by Crossref (the "approved" date where Crossref has one).
- Queries were checked against prior-queries-all.json; six exact topic/query/period repeats were replaced with new wording before the run. Current-awareness queries reuse topic terms with the new period 2026-12-16 onward.
- OpenAlex anonymous metering (1,000 credits/day): retry routes ran with OpenAlex skipped; topical, historical and language queries ran on Crossref (title-word match, citation-ranked, up to 3 per query; no language filter).
- New undated standards R8954 and R9021 carry the inherited description wording "Standard (unda)" (truncation of "undated" used since 2026-12-09); left as is for consistency.
- 24 new ACI records (ACI Journal Proceedings / Materials Journal / SP proceedings) and a few others carry no author in Crossref; authors stay unknown.

## Private Page (for the routine)
Run research/pass-2026-12-17/page/make_edit_ops_v2.py against a fresh ReadCanvas source (compact encoding v2) of canvas aa726421-3b9d-47e1-bf26-700f350c5345 after updating its CONFIG for D1217 (previous-day anchor K(8574, `, already-applied guard K(8836, `, data ../page-d1217.json). The CONFIG is already updated for D1217; the already-applied guard is automatic (stage_compact stops if the source already contains K(8836, `). Command: cd research/pass-2026-12-17/page && python3 make_edit_ops_v2.py FRESH_SOURCE.tsx OUT_DIR. Dry run on the Dec 16 proposed canvas (as a stand-in for the live source) produced 10 ops and decoded back to the 307 new rows; running it again on its own output stopped with "already contains 1217".
