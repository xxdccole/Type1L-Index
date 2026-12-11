"""pass-2026-12-11: retry-list promotions built from record pages read from the box (or by the WebFetch reader) on 2026-12-11.
New routes this pass (not used before for these leads): a web search per hard lead for alternative public records, then
the journals' own OJS article pages (Jurnal Sipil Statik / Universitas Sam Ratulangi; Progress in Civil Engineering Journal / UMSU, plus its PDF),
the Neliti repository record (Forum Profesional Teknik Sipil; the journal's own UBB site answered a bot-check page that was not bypassed),
the Italian national legal-deposit doctoral-thesis repository (tesidottorato.depositolegale.it) and UNIVPM IRIS,
the Ecuadorian national repository network RRAAE (VuFind record and staff view),
RiuNet's public DSpace OAI-PMH endpoint (/server/oai/request; the HTML pages answer a bot-check page that was not bypassed),
and the NC State repository full item page read with the WebFetch reader (the box gets a bot-detection page; it was not solved or bypassed).
Evidence copies: ev2/ (box) -> ev-pages/ (bundle)."""
VD='2026-12-11'
def ev(first,how):
    return 'Retry-list lead (first seen %s). Verified %s: %s Full text not reviewed unless stated.'%(first,VD,how)
P={
'The Long Term Creep of the Wylfa P.V. Concrete for Loading Ages up to 12 1/2 Years':dict(
  title='The Long Term Creep of the Wylfa P.V. Concrete for Loading Ages up to 12 1/2 Years',authors=['R. D. Browne','P. B. Bamforth'],
  publisher='IASMiRT (SMiRT 3, London, 1975; NC State University Libraries repository)',type='Conference paper',date='1975',
  url='https://repository.lib.ncsu.edu/items/1c19d988-34b7-4468-adf2-e9f69dc300c8',ids=dict(handle='http://www.lib.ncsu.edu/resolver/1840.20/28318',series='SMiRT 3 – London, UK, 1975; Division H (Structural Analysis of Prestressed Concrete Reactor Pressure Vessels), H1 (Concrete Properties Relevant to PCRV), paper H1-8',file='H1-8.pdf (70.17 KB)'),
  topics=['cross-mechanics','concrete-structural','mass'],lang='en',access='landing_page_inspected',
  desc='SMiRT-3 (1975) conference paper on long-term creep of the concrete of the Wylfa prestressed concrete reactor pressure vessels, for loading ages up to 12½ years (description from the title and series; the paper itself was not opened).',
  how='a web search found the NC State University Libraries repository item; its full item record (Dublin Core: authors R.D. Browne and P.B. Bamforth, date issued 1975, publisher IASMiRT, series SMiRT 3 London 1975 / H / H1, type Conference Proceeding, file H1-8.pdf) was read with the WebFetch reader. The box\'s own request answered an Anubis bot-detection page; it was not solved or bypassed.',
  short='NC State repository item record (SMiRT-3, 1975)'),
'KUAT TEKAN BETON GEOPOLYMER BERBAHAN DASAR ABU TERBANG (FLY ASH)':dict(
  title='Kuat tekan beton geopolymer berbahan dasar abu terbang (fly ash)',authors=['Riger Manuahe','Marthin D. J. Sumajouw','Reky S. Windah'],
  publisher='Jurnal Sipil Statik (Universitas Sam Ratulangi, Manado)',type='Paper',date='2014-09-15',url='https://ejournal.unsrat.ac.id/v3/index.php/jss/article/view/5819',
  ids=dict(journal='Jurnal Sipil Statik 2(6) (2014)',issn='2337-6732',ojsArticle='5819',pdf='https://ejournal.unsrat.ac.id/v3/index.php/jss/article/download/5819/5352',leadUrl='http://download.portalgaruda.org/article.php?article=262343&val=1013'),
  topics=['binder-activated','scm-flyash','strength'],lang='id',access='abstract_metadata',
  desc='Indonesian-language paper (Jurnal Sipil Statik, 2014) on the compressive strength of fly-ash-based geopolymer concrete (no cement): 15 cm cubes oven-cured for 4, 8, 12 and 24 h; strength rose with curing time, with the optimum at 24 h (English gloss of the title and abstract).',
  how='a web search led to the journal\'s own OJS site; the site search and the article page were read from the box: title, three authors, Jurnal Sipil Statik vol. 2 no. 6, date 2014-09-15, ISSN 2337-6732, Indonesian abstract and keywords, PDF link. The Garuda lead URL had not answered.',
  short='Jurnal Sipil Statik article page (2014)'),
'ANALISIS PENGGUNAAN PASIR PANTAI SAMPUR SEBAGAI AGREGAT HALUS TERHADAP KUAT TEKAN BETON':dict(
  title='Analisis penggunaan pasir pantai Sampur sebagai agregat halus terhadap kuat tekan beton',authors=['Ahmad Dumyati','Donny Fransiskus Manalu'],
  publisher='Forum Profesional Teknik Sipil (FROPIL), Universitas Bangka Belitung',type='Paper',date='2015',url='https://www.neliti.com/publications/56269/analisis-penggunaan-pasir-pantai-sampur-sebagai-agregat-halus-terhadap-kuat-teka',
  ids=dict(journal='FROPIL 3(1) (2015)',issn='2338-2791',neliti='56269',journalSite='https://journal.ubb.ac.id/index.php/fropil/article/view/1203',leadUrl='http://journal.ubb.ac.id/index.php/sipil/article/download/281/204'),
  topics=['cross-mix','strength','cross-supply-region'],lang='id',access='abstract_metadata',
  desc='Indonesian-language paper (FROPIL, 2015) on using beach sand from Sampur (Pangkalpinang) as fine aggregate: untreated, rinsed and washed sand gave 16.36, 17.52 and 22.14 MPa against 28.68 MPa for the control sand, with the washed sand meeting the 17.5 MPa design strength (English gloss of the title and abstract).',
  how='a web search found the journal\'s new FROPIL article page (journal.ubb.ac.id/index.php/fropil/article/view/1203; it answered a "One moment, please" bot-check page to the box, not bypassed) and the Neliti repository record; the Neliti record page was read from the box: Dublin Core and citation metadata (title, authors, FROPIL vol. 3 no. 1, 2015, ISSN 2338-2791, publisher Bangka Belitung University, language id) and the full Indonesian abstract. The Neliti PDF answered HTTP 403.',
  short='Neliti record (FROPIL 2015)'),
'ANALISIS MEKANIS BETON BUSA DENGAN KOMBINASI SERAT SABUT KELAPA SERTA BAHAN TAMBAHAN ABU SEKAM PADI DAN SERBUK CANGKANG TELUR':dict(
  title='Analisis mekanis beton busa dengan kombinasi serat sabut kelapa serta bahan tambahan abu sekam padi dan serbuk cangkang telur',authors=['Fetra Venny Riza','Deni Sapriandi Lubis','Fira Vidia Br. Manurung','M. Rizky Rizaldi Nst'],
  publisher='Progress in Civil Engineering Journal (Universitas Muhammadiyah Sumatera Utara)',type='Paper',date='2020',url='https://jurnal.umsu.ac.id/index.php/PCEJ/article/view/6271',
  ids=dict(journal='Progress in Civil Engineering Journal 2(1) 2020, 53–67 (as printed on the PDF; the OJS page metadata says vol. 1 no. 2 and dates 2019/2021)',issn='2686-0457',ojsArticle='6271',pdf='https://jurnal.umsu.ac.id/index.php/PCEJ/article/download/6271/5107',leadUrl='http://journal.umsu.ac.id/index.php/PCEJ/article/view/6271'),
  topics=['concrete-cellular','concrete-fibers','scm-emerging','strength'],lang='id',access='open_full_text_inspected',
  desc='Indonesian-language paper on foam concrete with coconut-coir fibre plus rice-husk ash and eggshell powder (0–20%): 28-day compressive strength fell from 8.04 MPa (control) to 2.26 MPa at 20%, flexural strength from 2.7 to 1.35 MPa; tensile strength and elastic modulus also reported (English gloss of the title and abstract).',
  how='a web search found the article on the journal\'s current host (jurnal.umsu.ac.id; the lead used journal.umsu.ac.id, which had not answered); the OJS article page (Dublin Core/citation metadata, abstract, keywords) and the article PDF (header "Progress in Civil Engineering Journal, 2(1) 2020, 53-67", four authors, ISSN 2686-0457) were read from the box. The page metadata gives conflicting dates (citation_date 2019, DC issued 2021-01-05) and vol. 1 no. 2; the PDF\'s own citation line is used.',
  short='UMSU journal article page + PDF (2020)'),
'Comportamento del calcestruzzo riciclato sotto carichi ciclici':dict(
  title='Comportamento del calcestruzzo riciclato sotto carichi ciclici',authors=['Viviana Cecilia Letelier González'],
  publisher='Università Politecnica delle Marche (doctoral thesis)',type='Thesis',date='2009-02-13',url='https://tesidottorato.depositolegale.it/handle/20.500.14242/121591',
  ids=dict(handle='https://hdl.handle.net/20.500.14242/121591',iris='http://hdl.handle.net/11566/242453',urn='URN:NBN:IT:UNIVPM-121591',programme='Ingegneria dei Materiali, delle Acque e dei Terreni (Scuola di Dottorato di Ricerca della Facoltà di Ingegneria)',sector='ING-IND/22',leadUrl='http://openarchive.univpm.it/jspui/bitstream/123456789/1090/1/Abs.Letelier.ITA.pdf'),
  topics=['concrete-circular','cross-mechanics','strength'],lang='it',access='landing_page_inspected',
  desc='Italian-language doctoral thesis (Università Politecnica delle Marche, 2009) on the behaviour of recycled-aggregate concrete under cyclic loading (English gloss of the title; the full text is reserved).',
  how='a web search found the thesis in the Italian national legal-deposit repository of doctoral theses (tesidottorato.depositolegale.it) and in UNIVPM IRIS; both record pages were read from the box: title, author Letelier González Viviana Cecilia, Università Politecnica delle Marche, doctoral programme, date 2009-02-13, handle and URN identifiers, scientific sector ING-IND/22, type doctoral thesis; full text marked reserved / internal network. The BNCF OPAC record answered HTTP 403.',
  short='Italian legal-deposit thesis record + UNIVPM IRIS (2009)'),
'Utilización de hormigón celular como base y subbase en la construcción de carreteras':dict(
  title='Utilización de hormigón celular como base y subbase en la construcción de carreteras',authors=['Luis Ramiro Mejía Espinosa'],
  publisher='Pontificia Universidad Católica del Ecuador (PUCE), Quito (undergraduate thesis)',type='Thesis',date='2010',url='https://rraae.cedia.edu.ec/vufind/Record/PUCE_ee449ec352fe1b44d6113e23b370388e',
  ids=dict(repository='https://repositorio.puce.edu.ec/handle/123456789/26233',advisor='José Antonio Salvador Uzcátegui',rraae='PUCE_ee449ec352fe1b44d6113e23b370388e',leadUrl='https://repositorioslatinoamericanos.uchile.cl/handle/2250/2959651'),
  topics=['concrete-cellular','pavement','concrete-lightweight'],lang='es',access='abstract_metadata',
  desc='Spanish-language undergraduate thesis (PUCE, Quito, 2010) developing cellular concrete (Portland cement, fine sand, water and preformed foam) as a substitute for granular base and subbase layers in road construction (English gloss of the title and abstract).',
  how='a web search found the record in RRAAE, the Ecuadorian national repository network; its record page and staff view were read from the box: title, author Mejía Espinosa Luis Ramiro, advisor Salvador Uzcátegui José Antonio, PUCE Quito, 2010, bachelor thesis, open access, subjects, the Spanish abstract and the PUCE repository handle. The uchile.cl lead page returned only an empty DSpace shell.',
  short='RRAAE (Ecuador) record (PUCE thesis 2010)'),
'Estudio técnico del diseño y dosificación de hormigón permeable modificado con propiedades de impermeabilización':dict(
  title='Estudio técnico del diseño y dosificación de hormigón permeable modificado con propiedades de impermeabilización',authors=['Wilson Geovanny González Cárdenas','Jordi Sebastián Ortiz Zúñiga'],
  publisher='Universidad de Cuenca, Facultad de Arquitectura (undergraduate thesis)',type='Thesis',date='2026-02-20',url='https://rraae.cedia.edu.ec/vufind/Record/UCUENCA_4e85a933c7c45d8a5df4f04e9a9d6788',
  ids=dict(repository='https://dspace.ucuenca.edu.ec/handle/123456789/48047',advisor='Alex Daniel Serrano Tapia',relation='TA 1527',pages='64',licence='CC BY-NC 4.0',rraae='UCUENCA_4e85a933c7c45d8a5df4f04e9a9d6788'),
  topics=['concrete-pavement-pervious','cross-mix','mix'],lang='es',access='abstract_metadata',
  desc='Spanish-language undergraduate thesis (Universidad de Cuenca, 2026) on the technical mix design and proportioning of a modified pervious concrete with waterproofing properties, motivated by runoff and flooding in Cuenca, Ecuador (English gloss of the title and abstract).',
  how='a web search found the record in RRAAE, the Ecuadorian national repository network; its record page and staff view were read from the box: title, authors, advisor Serrano Tapia Alex Daniel, Universidad de Cuenca Facultad de Arquitectura, date 2026-02-20, 64 pages, bachelor thesis, CC BY-NC 4.0, subjects, the Spanish abstract and the repository handle. The university DSpace item page answered HTTP 404 to the box.',
  short='RRAAE (Ecuador) record (Cuenca thesis 2026)'),
'Propietats en estat fresc i endurit del formigó autocompactant amb substitució parcial de ciment per pols de vidre':dict(
  title='Propiedades en estado fresco y endurecido del hormigón autocompactante con sustitución parcial de cemento por polvo de vidrio',authors=['Marta Auñón Bachiller'],
  publisher='Universitat Politècnica de València, Escuela Técnica Superior de Arquitectura (undergraduate final project)',type='Thesis',date='2026-11-17',url='https://riunet.upv.es/handle/10251/244504',
  ids=dict(handle='https://riunet.upv.es/handle/10251/244504',oai='oai:riunet.upv.es:10251/244504',titleCatalan='Propietats en estat fresc i endurit del formigó autocompactant amb substitució parcial de ciment per pols de vidre',titleEnglish='Fresh and Hardened Properties of Self-Compacting Concrete with Partial Cement Replacement by Glass Powder',advisors='Josep Ramon Lliso Ferrando; Manuel Octavio Valcuende Payá'),
  topics=['concrete-scc','scm-emerging','fresh','strength'],lang='es',access='abstract_metadata',
  desc='Spanish-language bachelor\'s final project (UPV, 2026; English title "Fresh and Hardened Properties of Self-Compacting Concrete with Partial Cement Replacement by Glass Powder"): waste glass powder at several replacement levels in SCC, with fresh-state SCC tests (flowability, passing ability, stability), strength, porosity, electrical resistivity and the effect of glass particle size on pozzolanic activity.',
  how='RiuNet\'s public DSpace OAI-PMH endpoint (/server/oai/request, GetRecord oai_dc) was read from the box: Spanish, English and Catalan titles, author, advisors, department and school, subjects, Spanish and English abstracts, date 2026-11-17, bachelor thesis, open access. RiuNet\'s HTML pages answer a bot-check page to the box; it was not bypassed.',
  short='RiuNet OAI-PMH record (UPV 2026)'),
'Studio di conglomeranti cementizi contenenti differenti percentuali di calcestruzzo riciclato':dict(
  title='Studio di conglomeranti cementizi contenenti differenti percentuali di calcestruzzo riciclato',authors=['Herminio José Gabaldón Pérez'],
  publisher='Universitat Politècnica de València (undergraduate final project, exchange at Università Politecnica delle Marche, Ancona)',type='Thesis',date='2013-12-10',url='https://riunet.upv.es/handle/10251/34389',
  ids=dict(handle='https://riunet.upv.es/handle/10251/34389',oai='oai:riunet.upv.es:10251/34389',advisor='Ricardo Perelló Roso',leadUrl='https://riunet.upv.es/bitstream/10251/34389/1/PFG%20Y%20EXPO.pdf'),
  topics=['concrete-circular','strength','cross-mechanics'],lang='es',access='abstract_metadata',
  desc='Bachelor\'s final project with an Italian title and a Spanish abstract (RiuNet gives the language as Spanish) (UPV, 2013, written during an exchange at UNIVPM Ancona) on concretes with 0, 20, 50 and 100% recycled-concrete coarse aggregate: 28-day tensile and compressive strength, shrinkage and elastic modulus, set against the Spanish EHE-08 annex (up to 20% replacement) and the Italian NTC (English gloss of the title and Spanish abstract).',
  how='RiuNet\'s public DSpace OAI-PMH endpoint (/server/oai/request, GetRecord oai_dc) was read from the box: title, author, advisor, school and department, subjects, Spanish abstract, date 2013-12-10, bachelor thesis, publisher UPV, open access. RiuNet\'s HTML pages answer a bot-check page to the box; it was not bypassed.',
  short='RiuNet OAI-PMH record (UPV 2013)'),
'Balok Dan Pelat Beton Bertulang':dict(
  title='Balok dan pelat beton bertulang',authors=['Ali Asroni'],
  publisher='Graha Ilmu, Yogyakarta',type='Book',date='2010',url='https://opac.uma.ac.id/index.php?p=show_detail&id=6924',
  ids=dict(isbn='9789797566135',edition='1',pages='ix + 270 pp.',classification='691.3',catalogue='Perpustakaan Universitas Medan Area OPAC (SLiMS) record 6924',leadUrl='http://katalog.pustaka.unand.ac.id//index.php?p=show_detail&id=129646'),
  topics=['concrete-structural','guides'],lang='id',access='landing_page_inspected',
  desc='Indonesian-language textbook (Graha Ilmu, 2010) on reinforced-concrete beams and slabs; chapters: concrete and reinforcing steel, basic principles of reinforced concrete, singly and doubly reinforced rectangular beams, shear reinforcement, torsion reinforcement, reinforced-concrete slabs (English gloss of the title and contents).',
  how='a web search found other library catalogue records for the same book; the Universitas Medan Area OPAC record was read from the box: author Ali Asroni, publisher Graha Ilmu, Yogyakarta, 2010, edition 1, ix + 270 pp., 23 cm, ISBN 9789797566135, Indonesian, classification 691.3, and the chapter list. The Andalas University catalogue lead still answered HTTP 500.',
  short='library catalogue record (Universitas Medan Area OPAC)'),
'透水混凝土應用在港灣構造物設施與公路路面成效評估之研究(2/2)':dict(
  title='透水混凝土應用在港灣構造物設施與公路路面成效評估之研究(2/2)',authors=['張道光','李明君','顏聰','邱垂德','黃怡碩'],
  publisher='Institute of Transportation, Ministry of Transportation and Communications (交通部運輸研究所), Taiwan — Harbor and Marine Technology Center',type='Report',date='2011-04',url='https://www.iot.gov.tw/zh_tw/archive/pub/reports/-76467000',
  ids=dict(isbn='9789860273755',gpn='1010000528',gpi='https://gpi.culture.tw/books/1010000528',englishTitle='Performance evaluation on highway pavement and harbor and marine utilities by applying pervious concrete (2/2)',pages='242',file='b1004620.pdf (listed on the IOT page)',leadUrl='http://ir.lib.cyut.edu.tw:8080/bitstream/310901800/12331/1/'),
  topics=['concrete-pavement-pervious','pavement','dot','field'],lang='zh',access='abstract_metadata',
  desc='Chinese-language government research report (Taiwan Institute of Transportation, 2011; English title "Performance evaluation on highway pavement and harbor and marine utilities by applying pervious concrete (2/2)"): mix trials, a trial pervious-concrete road paving at the Directorate General of Highways Puli office, field infiltration (about 1,000 ml/15 s against the 400 ml/15 s norm), surface ravelling and smoothness after brushing and washing, a draft pervious-concrete highway paving guideline, and laboratory seawall tests showing lower run-up and better energy dissipation.',
  how='a web search found the report in Taiwan\'s Government Publications Information network (GPI) and on the Institute of Transportation publications page; both pages were read from the box: title and English title, authors, publisher, April 2011, 242 pp., ISBN 9789860273755, GPN 1010000528, keywords and abstract. The CYUT repository PDF lead had not answered.',
  short='Taiwan GPI + Institute of Transportation report pages (2011)'),
}
def build(lead):
    d=P.get(lead['title'])
    if not d: return None
    return dict(title=d['title'],authors=d['authors'],publisher=d['publisher'],type=d['type'],date=d['date'],url=d['url'],doi=d.get('doi'),ids=d['ids'],topics=d['topics'],lang=d['lang'],
      desc=d['desc'],access=d['access'],evidence=ev(lead.get('firstSeen') or 'unknown',d['how']),_resolution='promoted from the review/retry list: '+d['short']+' read 2026-12-11',_short=d['short'])
