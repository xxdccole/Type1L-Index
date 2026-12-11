# Daily pass 2026-12-11 — handoff (America/Chicago)

Built on the box. Before the run the working files matched live main byte-for-byte (main HEAD 1de44d4, "Recheck DOT qualified-product links on 2026-12-10"; the commits after the Dec 10 data commit 4ab9f56 touch only prices and DOT qualified-product files, so no rebase was needed). No other batch was writing Dec 11 files. Nothing was pushed, the private Page was not edited, and no messages were sent.

## Counts
- Resources: 8,030 → 8,303 (R1–R8304; R428 retired). New IDs R8032–R8304 (273 records). R1–R8031 unchanged (no corrections).
- Retry list: 86 at start → 11 promoted (R8032–R8042), 0 rejected, 0 new → 75 remain (all lastTried 2026-12-11, attempts +1). The automatic retry routes (retry_c/d/e/g/h, OpenAlex skipped) found nothing new; all 11 promotions came from hand-checked alternative public records (prom11.py).
- Open queue: 0 at start; nothing to process.
- Discovery: 263 harvested hits on the 15 rotation-head topics plus 1 manual DOI lead (264); 3 screened out (screen-excl-new.json); 261 checked → 261 promoted, plus 1 manual record (R8304) = 262 discovery additions (R8043–R8304). 0 to the review list, 0 rejected as duplicates, 0 open.
- Evidence levels: {"landing_page_inspected": 3, "abstract_metadata": 70, "open_full_text_inspected": 1, "doi_metadata": 199}.
- Languages: {"id": 4, "es": 8, "zh": 2, "it": 2, "en": 237, "de": 6, "pt": 7, "pl": 6, "tr": 1}. Dated 2026: 26.
- Rotation topics: concrete-scc, concrete-architectural, concrete-pavement-pervious, concrete-precast-insitu-print, concrete-circular, concrete-repair-grout-overlay, standards, dot, carbon, fresh, strength, durability, scm, pavement, scm-clay.

## Retry-list promotions
- R8032 — Balok dan pelat beton bertulang (Graha Ilmu, Yogyakarta, 2010; https://opac.uma.ac.id/index.php?p=show_detail&id=6924)
- R8033 — Estudio técnico del diseño y dosificación de hormigón permeable modificado con propiedades de impermeabilización (Universidad de Cuenca, Facultad de Arquitectura (undergraduate thesis), 2026-02-20; https://rraae.cedia.edu.ec/vufind/Record/UCUENCA_4e85a933c7c45d8a5df4f04e9a9d6788)
- R8034 — 透水混凝土應用在港灣構造物設施與公路路面成效評估之研究(2/2) (Institute of Transportation, Ministry of Transportation and Communications (交通部運輸研究所), Taiwan — Harbor and Marine Technology Center, 2011-04; https://www.iot.gov.tw/zh_tw/archive/pub/reports/-76467000)
- R8035 — Propiedades en estado fresco y endurecido del hormigón autocompactante con sustitución parcial de cemento por polvo de vidrio (Universitat Politècnica de València, Escuela Técnica Superior de Arquitectura (undergraduate final project), 2026-11-17; https://riunet.upv.es/handle/10251/244504)
- R8036 — Analisis mekanis beton busa dengan kombinasi serat sabut kelapa serta bahan tambahan abu sekam padi dan serbuk cangkang telur (Progress in Civil Engineering Journal (Universitas Muhammadiyah Sumatera Utara), 2020; https://jurnal.umsu.ac.id/index.php/PCEJ/article/view/6271)
- R8037 — Comportamento del calcestruzzo riciclato sotto carichi ciclici (Università Politecnica delle Marche (doctoral thesis), 2009-02-13; https://tesidottorato.depositolegale.it/handle/20.500.14242/121591)
- R8038 — Studio di conglomeranti cementizi contenenti differenti percentuali di calcestruzzo riciclato (Universitat Politècnica de València (undergraduate final project, exchange at Università Politecnica delle Marche, Ancona), 2013-12-10; https://riunet.upv.es/handle/10251/34389)
- R8039 — Utilización de hormigón celular como base y subbase en la construcción de carreteras (Pontificia Universidad Católica del Ecuador (PUCE), Quito (undergraduate thesis), 2010; https://rraae.cedia.edu.ec/vufind/Record/PUCE_ee449ec352fe1b44d6113e23b370388e)
- R8040 — Analisis penggunaan pasir pantai Sampur sebagai agregat halus terhadap kuat tekan beton (Forum Profesional Teknik Sipil (FROPIL), Universitas Bangka Belitung, 2015; https://www.neliti.com/publications/56269/analisis-penggunaan-pasir-pantai-sampur-sebagai-agregat-halus-terhadap-kuat-teka)
- R8041 — The Long Term Creep of the Wylfa P.V. Concrete for Loading Ages up to 12 1/2 Years (IASMiRT (SMiRT 3, London, 1975; NC State University Libraries repository), 1975; https://repository.lib.ncsu.edu/items/1c19d988-34b7-4468-adf2-e9f69dc300c8)
- R8042 — Kuat tekan beton geopolymer berbahan dasar abu terbang (fly ash) (Jurnal Sipil Statik (Universitas Sam Ratulangi, Manado), 2014-09-15; https://ejournal.unsrat.ac.id/v3/index.php/jss/article/view/5819)

## Manual discovery records
- R8303 — 10.14359/10556 (ACI SP-199, 2001; lime-pozzolan-cement binders): seen while resolving the Toumbakari grout retry lead; Crossref + doi.org verified (DOI metadata only, no authors in Crossref).
- R8304 — Taiwan IOT pervious-concrete report part 1/2 (May 2010, ISBN 9789860237016): companion to retry promotion R8034; IOT and GPI record pages read (PDF not opened).

## Notes
- OpenAlex anonymous metering (1,000 credits/day): retry routes ran with OpenAlex skipped; discovery topical/historical/language queries on Crossref; OpenAlex only for current awareness (2026-12-09 onward, 10 queries) and the forward chase (8 seeds, 14 kept); Crossref backward chase 12 kept.
- R8112: the Crossref title has two corrupted characters after "Eurocode 4"; shown as a full stop (special11.json, noted in identifiers.titleNote). Standards with Crossref's 1900 placeholder date (e.g. R8226 ASTM C495) have the date left unknown.
- Not bypassed: TRID/RIP (TLS failure from the box; WebFetch dropped), NC State repository bot check (the WebFetch reader returned the record), RiuNet HTML bot check (its public OAI-PMH endpoint was used), Monash and PolyU research portals (HTTP 403 on the box and WebFetch), ibn.idsi.md (HTTP 403 Cloudflare), PNJ proceedings (login redirect). No accounts or payments.
- Aggregator copies (ResearchGate, Scribd, Taixueshu/Wanfang-type pages, document-sharing sites) were seen for some Chinese and English leads and were not counted as inspection.
- Topic tags for discovery records come from the same keyword rules as earlier passes; a few are loose (e.g. R8200 and R8260 tagged concrete-architectural).

## Private Page (for the routine)
Run research/pass-2026-12-11/page/make_edit_ops_v2.py against a fresh ReadCanvas source (compact encoding v2). Tag D1211; data ../page-d1211.json; the previous-day guard is K(7741, `; the already-applied guard is K(8032, `. Tested against pass-2026-12-10/page/compact/canvas-2026-12-10-compact.tsx: 9 ops (60 PUB appends, 2 row blocks R8032–R8181 and R8182–R8304, 6 prose ops), max new_string 20.8 KB, result 1,304,697 bytes; the generator's decode self-check passed. The test output is page/edit-ops.json and page/canvas-2026-12-11-proposed.tsx (only valid if the live source equals the Dec 10 compact file).
