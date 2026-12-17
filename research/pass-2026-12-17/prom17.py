"""pass-2026-12-17: retry-list promotions (adapted from pass-2026-12-16/prom16.py).
The 52 leads on the review/retry list were retried on 2026-12-17: retry_c/d/e/g/h re-run (OpenAlex skipped), then web searches and hand checks of
alternative public records for the non-Chinese leads:
- lead 4 (Toumbakari dissertation): LIRIAS now redirects to the KU Leuven Limo discovery app (JavaScript only); WebFetch timed out; web search found only aggregator pages, the KU Leuven research-archive project listing and a CV.
- lead 5 (Rangan 1987): only the TRID record and citations (Transactions IEAust CE 29(3):148-156).
- lead 9 (FRP-confined rectangular columns, 2004): old.jzjgxb.com record pages did not connect from the box; manu25.magtech did not connect.
- lead 12 (Ghosh & Phull 1976): only TRID and the later IRC:77-1979 guidelines (a different document).
- lead 18 (Regourd & Hornain 1978): only TRID and author lists.
- leads 19, 23 (Bulletin de liaison 1979/1985): only TRID; the IFSTTAR/Université Gustave Eiffel BLPC article pages cover issues 201-281 (1996-2013) only; HAL BLPC collection mostly 1990 onward; Gallica answered a Cloudflare challenge (HTTP 403, not bypassed).
- lead 22 (foam concrete, PNJ): jurnal.pnj.ac.id still redirects to the journal login page.
- lead 26 (mass concrete temperature-stress machine, 1990): only TRID and related (different) papers.
- lead 35 (Parrott carbonation bibliography): only the OpenGrey handle (no connection from the box), Open Library, and records of the companion review.
- lead 36 (Poitevin & Regourd 1983): TRID and library holdings records only.
- lead 37 (Stratfull 1968, Materials Protection 7(3)): Internet Archive has the March 1968 issue only as an access-restricted lending item (HTTP 401; not bypassed).
- lead 38 (Moldovan INCERCOM 2012): ibn.idsi.md still answers HTTP 403 (Cloudflare) to the box.
- lead 39 (Ost & Monfore 1974): only TRID; citations point to the 1966 J. PCA Res. Dev. Lab. paper (possibly earlier version).
- lead 43 (Nazari et al. 2010): americanscience.org is now an unrelated jobs site; ResearchGate copy not used.
- lead 45 (Hasgül & Anagün 2005): the Istanbul Ticaret University PDFs 1-32 in the 2026/06 folder were scanned; only the proceedings table of contents (14.pdf, p. 133) mentions the paper; acikerisim.ticaret.edu.tr answered HTTP 403.
- lead 47 (Rockbond 1984): only the IBC 1984 table of contents and TRID.
- lead 48 (glass content of slag 1983): PASCAL record and citations (Silicates Industriels 1983 4:107-110); no inspectable record.
- lead 49 (D-cracking meeting paper): related KDOT KS-12-3 already R4298.
- lead 50 (Duracem KSU-23-6): no published report found.
- lead 51 (strand bond KSU-25-1): the K-State thesis is already R6467 (bitstream still answers a K-REx login page).
- Chinese-language leads (CQVIP/CNKI): CQVIP returns its portal shell without record content; CNKI redirects to a captcha page (not bypassed); Crossref had no DOI records.
No lead could be inspected, so P is empty."""
P={}; EXTRA={}
def build(lead): return None
def extras(lead): return []
