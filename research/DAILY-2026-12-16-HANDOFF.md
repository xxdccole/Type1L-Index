# Daily pass 2026-12-16 — handoff (America/Chicago)

Built on the box. No daily runs took place on 2026-12-13 to 2026-12-15, so this pass resumes from the Dec 12 state. Before the run the working files matched live main (site-data.json identical to raw main; main HEAD 2c2096c, "Build site"). A pre-change backup is at /workspace/backup-pre-1216. Nothing was pushed from the box, the private Page was not edited, and no messages were sent.

## Counts
- Resources: 8,572 → 8834 (R1–R8835; R428 retired). New IDs R8574–R8835 (262 records). R1–R8573 unchanged (no corrections).
- Retry list: 61 at start → 9 leads promoted as 10 resources (R8574–R8583; Legrand's 1972 French rheology study has two parts), 0 rejected, 0 new → 52 remain (all lastTried 2026-12-16, attempts +1). The automatic retry routes (retry_c/d/e/g/h, OpenAlex skipped) found nothing new; all 9 promotions came from hand-checked alternative public records (prom16.py; evidence pages in pass-2026-12-16/ev-pages/).
- Open queue: 0 at start; nothing to process.
- Discovery: 267 harvested hits on the 15 rotation-head topics; 14 screened out (screen-excl-new.json); 253 checked → 252 promoted (R8584–R8835). 0 to the review list, 1 rejected as a duplicate (hit 132, same work as R109), 0 open. Forward chase 8 kept, backward chase 10 kept.
- Evidence levels: {"landing_page_inspected": 3, "abstract_metadata": 57, "doi_metadata": 199, "open_full_text_inspected": 3}.
- Languages: {"en": 229, "de": 10, "fr": 14, "es": 6, "pt": 3}. Dated 2026: 33.
- Rotation topics: concrete-fibers, scm-flyash, concrete-hpc, cross-construction, cross-failure-repair, cross-supply-region, news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone. Next rotation head: cross-durability, concrete-polymer-refractory, concrete-scc, concrete-architectural, concrete-pavement-pervious, ...
- Candidate status: {"promoted": 8475, "matched-verified": 24, "rejected": 275, "retry": 52}. Topics: 59.

## Retry-list promotions
- R8574 — A review of the current Australian standard test for shrinkage of modern concretes and its relevance in concrete specifications (Concrete Institute of Australia (Concrete in Australia), 2005; https://research.monash.edu/en/publications/a-review-of-the-current-australian-standard-test-for-shrinkage-of/)
- R8575 — Evaluating a 50 year Old Concrete Bridge (American Concrete Institute (Concrete International), 1988-05; https://www.concrete.org/publications/internationalconcreteabstractsportal.aspx?id=3618&m=details)
- R8576 — An investigation on the scope and applications of recycled aggregates in the Hong Kong construction industry (Conference presentation, Environmentally Friendly Structures (2001); PolyU Scholars Hub record, 2001; https://research.polyu.edu.hk/en/publications/an-investigation-on-the-scope-and-applications-of-recycled-aggreg/)
- R8577 — Grundlagen für die Verwendung von Recyclingbeton aus Betongranulat (Eidgenössisches Departement für Umwelt, Verkehr, Energie und Kommunikation UVEK, Bundesamt für Strassen (ASTRA), Forschungsbericht 645, 2010; https://permalink.snl.ch/bib/sz001615588)
- R8578 — Contribution à l'étude de la rhéologie du béton frais - I : Les mesures en rhéologie des mortiers. Les comportements rhéologiques des mortiers (RILEM (Matériaux et Constructions / Materials and Structures), 1972-09; https://doi.org/10.1007/bf02474870)
- R8579 — Contribution à l'étude de la rhéologie du béton frais - 2e partie (RILEM (Matériaux et Constructions / Materials and Structures), 1972-11; https://doi.org/10.1007/bf02476286)
- R8580 — X-ray diffraction studies on the transformation of kaolinite into metakaolin: I. Variability of interlayer spacings (Mineralogical Society of America (American Mineralogist), 1969; http://www.minsocam.org/ammin/AM54/AM54_1409.pdf)
- R8581 — Microsilica in Concrete (Nordic Concrete Federation (Nordic Concrete Research no. 1, 1982), 1982-12; https://nordicconcrete.net/wp-content/uploads/2017/11/Publication-no-01-09.pdf)
- R8582 — Using Microsilica to Increase Concrete's Resistance to Aggressive Chemicals (American Concrete Institute (Concrete International), 1991-03; https://www.concrete.org/publications/internationalconcreteabstractsportal.aspx?id=2496&m=details)
- R8583 — Optimierter Einsatz von feinzerkleinertem Recyclingbeton in Schlackenzement / Optimizing the use of recycled concrete fines in slag-cement (ZKG International, 2007; https://engineering.pitt.edu/contentassets/9865e9cb15c84b08818ea688b40dfc3d/zkginternationalno3v60.pdf)

## Notes
- research.monash.edu and research.polyu.edu.hk answer a Cloudflare challenge to the box (HTTP 403; not bypassed); the public record pages were read through the WebFetch reader. The Swinburne handle for the Australian shrinkage article now redirects to a "Research Bank has moved" notice.
- Swiss report: DORA Empa page is JavaScript-only; the Swiss National Library record (Helveticat) was read through the public swisscovery search; authors Sandy Schubert and Cathleen Hoffmann.
- American Mineralogist: minsocam.org does not connect from the box and GeoScienceWorld answers 403; the PDF was read through its Wayback Machine capture. The record URL is the original minsocam URL.
- R8578/R8579: Crossref DOI metadata plus the RILEM contents pages.
- Not promoted from the retry list: lead 58 (D-cracking TRB meeting paper; related KDOT KS-12-3 already R4298), lead 60 (strand-bond project; thesis already R6467 and the K-REx bitstream now shows a login page), lead 59 (Duracem KSU-23-6; no published report found), leads 4, 14, 54, 39, 48, 50 (contents only), 42 (IBN Cloudflare 403), 26 (PNJ login page), 6, 22, 43.
- The German query term "Betoninstandsetzung" was repeated from an earlier pass (an intended change to "Betonsanierung" did not persist); it is not an exact topic/period repeat, and the kept hits are deduplicated against the index.
- Several current-awareness records carry Crossref issue dates in 2027 (advance online publication of later issues); the dates are kept as given by Crossref.
- OpenAlex anonymous metering (1,000 credits/day): retry routes ran with OpenAlex skipped; topical, historical and language queries ran on Crossref.
- Remaining 52 leads: mostly TRID-only records, CQVIP/CNKI, and repositories answering HTTP 403 or not at all.

## Private Page (for the routine)
Run research/pass-2026-12-16/page/make_edit_ops_v2.py against a fresh ReadCanvas source (compact encoding v2) after updating its CONFIG for D1216 (previous-day anchor K(8305, `, already-applied guard K(8574, `, data ../page-d1216.json).
