"""pass-2026-12-10: retry-list promotions built from record pages read from the box (or by the WebFetch reader) on 2026-12-10.
New routes this pass (not used before for these leads): BazTech /baztech/ record path found by a web search for a lead whose only URL was ResearchGate;
the CSIC journal (OJS) article page; the theses.fr public API; the KTH DiVA record and its RIS export; the Ghent University library full-text link;
the Lower Silesian Digital Library (DBC) public-domain DjVu of the 1927 Amsterdam congress proceedings (text layer read with djvutxt);
the journal's own CNKI-hosted portal (gxyb.cbpt.cnki.net) plus the CHNDOI resolution page for two Journal of the Chinese Ceramic Society papers.
Evidence copies: ev-pages/ (bundle) / ev2/ (box)."""
import re
VD='2026-12-10'
def ev(first,how):
    return 'Retry-list lead (first seen %s). Verified %s: %s Full text not reviewed unless stated.'%(first,VD,how)
P={
'Identification of parameters of concrete damage plasticity constitutive model':dict(
  title='Identification of parameters of concrete damage plasticity constitutive model',authors=['Tomasz Jankowiak','Tomasz Łodygowski'],
  publisher='Foundations of Civil and Environmental Engineering (Wydawnictwo Politechniki Poznańskiej)',type='Paper',date='2005',
  url='https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-article-BPP1-0059-0053',ids=dict(baztech='bwmeta1.element.baztech-article-BPP1-0059-0053',journal='Foundations of Civil and Environmental Engineering No. 6 (2005), pp. 53–69',issn='1642-9303'),
  topics=['cross-mechanics','microcracking','strength'],lang='en',access='abstract_metadata',
  desc='Method and laboratory-test requirements for identifying the material parameters of the concrete damage plasticity (CDP) constitutive model (uniaxial compression and tension, biaxial Kupfer curve, triaxial tests; class B50 concrete), checked on three- and four-point bending of notched beams by comparing predicted and observed crack patterns. Widely cited calibration source for Abaqus CDP models.',
  how='a web search found the BazTech record (the lead URL was a ResearchGate PDF link, which the box cannot open); the record page on the /baztech/ path of the Yadda host (served to identified research clients; no bot check bypassed) was read from the box: title, Polish title variant, authors and affiliations, publisher Wydawnictwo Politechniki Poznańskiej, journal, year, issue No. 6, pages 53–69, English and Polish abstracts, 9 references.',
  short='BazTech record page (FCEE No. 6, 2005)'),
'Estudio de la durabilidad del hormigón de árido reciclado en su aplicación como hormigón armado':dict(
  title='Estudio de la durabilidad del hormigón de árido reciclado en su aplicación como hormigón armado',authors=['Marilda Barra de Oliveira'],
  publisher='Informes de la Construcción (CSIC, Instituto de Ciencias de la Construcción Eduardo Torroja)',type='Paper',date='1997-02-28',
  url='https://informesdelaconstruccion.revistas.csic.es/index.php/informesdelaconstruccion/article/view/976',ids=dict(ojsArticle='976',doajLead='https://doaj.org/article/088fe703894043aeb681d0a4fa60bb59',relatedThesis='UPC doctoral thesis, 1997 (Dialnet tesis 243846)'),
  topics=['cross-durability','concrete-circular','durability'],lang='es',access='landing_page_inspected',
  desc='Spanish-language item in Informes de la Construcción (1997) on the durability of recycled-aggregate concrete used as reinforced concrete — the journal notice of the author\'s 1997 UPC doctoral thesis on the same subject (English gloss of the title; the article page lists no abstract).',
  how='the article page of the CSIC journal Informes de la Construcción (OJS) was read with the WebFetch reader (the box could not connect to the host): title, author, affiliation E.T.S. de Ingenieros de Caminos, Canales y Puertos, publication date 1997-02-28, PDF link, CC BY 4.0 licence badge. The DOAJ lead URL had answered HTTP 403. A web search also showed the related 1997 UPC doctoral thesis of the same title on Dialnet (search result only; not counted as inspected).',
  short='Informes de la Construcción article page (1997)'),
'Etude du comportement des chapes autonivelantes en ciment sulfo-alumineux : outils expérimentaux et de modélisation':dict(
  title='Etude du comportement des chapes autonivelantes en ciment sulfo-alumineux : outils expérimentaux et de modélisation',authors=['Tina Le Bihan'],
  publisher='INSA de Lyon (doctoral thesis)',type='Thesis',date='2010',url='https://theses.fr/2010ISAL0056',
  ids=dict(nnt='2010ISAL0056',advisors='Jean Ambroise and Jean-François Georgin',laboratory='LGCIE, EA 4126',leadUrl='http://hdl.handle.net/10068/862358'),
  topics=['binder-cac-csa','cross-mechanics','concrete-repair-grout-overlay','microcracking'],lang='fr',access='abstract_metadata',
  desc='French-language doctoral thesis (INSA de Lyon, 2010; English title "Study on the behaviour of self-leveling screeds made of calcium sulfo-aluminate cement: experimental and modeling tools") linking the formulation and very-early-age volume changes of a liquid CSA self-levelling screed to curling, with early-age measurements (stereo-correlation of surface movements, length change, hydration) and a porous-media hydro-mechanical model (capillary pressure–saturation coupling).',
  how='the public theses.fr API record for NNT 2010ISAL0056 was read from the box (found by a web search): title in French and English, author, advisors Jean Ambroise and Jean-François Georgin, INSA Lyon, discipline Génie civil, laboratory LGCIE, defended 2010, language French, English and French abstracts, RAMEAU subjects. The OpenGrey handle had answered HTTP 500.',
  short='theses.fr record (INSA Lyon 2010 thesis)'),
'Bergkrossmaterial som ballast i Betong':dict(
  title='Bergkrossmaterial som ballast i betong',authors=['Björn Lagerblad','Mikael Westerholm','Leif Fjällberg','Hans-Erik Gram'],
  publisher='Cement- och betonginstitutet (CBI), Stockholm',type='Report',date='2008',url='https://kth.diva-portal.org/smash/record.jsf?pid=diva2:497703',
  ids=dict(series='CBI rapport 1:2008',isbn='9789197607018',issn='0346-8240',urn='urn:nbn:se:kth:diva-81637',pages='122'),
  topics=['cross-mix','concrete-circular','fresh'],lang='sv',access='abstract_metadata',
  desc='Swedish-language CBI report (2008; English summary "Crushed rocks as aggregate in concrete") on replacing scarce natural sand with crushed-rock aggregate: characterisation of fine aggregate, fines and filler and the effect of their properties (shape, surface, grading) on rheology and workability (summarised from the Swedish abstract).',
  how='a web search found the KTH DiVA record (the lead URL was a ResearchGate PDF link); the DiVA record page and its RIS export were read from the box: title, English summary title, series CBI rapport 1:2008, four authors, year 2008, 122 pages, publisher CBI Stockholm, ISBN 9789197607018, ISSN 0346-8240, language Swedish, Swedish abstract, URN.',
  short='KTH DiVA record (CBI rapport 1:2008)'),
'Duurzaamheid van beton met alkali-geactiveerde slak uit de jaren 50 - Het Purdocement':dict(
  title='Duurzaamheid van beton met alkali-geactiveerde slak uit de jaren 50 - Het Purdocement',authors=['Maarten Vanooteghem'],
  publisher='Ghent University, Faculty of Engineering and Architecture (master\'s thesis)',type='Thesis',date='2011',url='https://lib.ugent.be/fulltxt/RUG01/001/805/488/RUG01-001805488_2012_0001_AC.pdf',
  ids=dict(ugentCatalog='rug01:001805488',promoter='Nele De Belie',supervisors='Elke Gruyaert, Anja Buchwald',leadUrl='https://lib.ugent.be/nl/catalog/rug01:001805488'),
  topics=['binder-activated','cross-durability','scm-slag','durability'],lang='nl',access='public_pdf_or_page',
  desc='Dutch-language master\'s thesis (Ghent University, academic year 2010–2011) on the durability of 1950s concrete made with Purdocement, an early Belgian alkali-activated slag cement, using cores from existing buildings (English gloss of the title). Related peer-reviewed paper: Buchwald et al., Materials and Structures (2013), already in the index.',
  how='the Ghent University library full-text link for catalogue record rug01:001805488 (lib.ugent.be/fulltxt/…, a public PDF served from the library\'s Alma storage) was opened from the box and its first pages read with pdftotext: title, author, promoter Prof. Nele De Belie, supervisors Elke Gruyaert and Anja Buchwald, Master in de ingenieurswetenschappen: bouwkunde, academic year 2010–2011, acknowledgements naming the buildings cored. The catalogue page itself loads client-side only.',
  short='Ghent University thesis PDF (2010–2011)'),
'Der heutige Stand der Festigkeitsprüfung von Zement nach Normen und deren Wert für die Praxis der Beton- und Eisenbeton-Bauweise':dict(
  title='Der heutige Stand der Festigkeitsprüfung von Zementen nach Normen',authors=['Mirko Roš'],
  publisher='Martinus Nijhoff, La Haye (Congrès International pour l\'Essai des Matériaux, Amsterdam 1927, Tome 2)',type='Conference paper',date='1928',
  url='https://dbc.wroc.pl/Content/7560/',ids=dict(dbcRecord='https://dbc.wroc.pl/dlibra/publication/8257/edition/7560',proceedings='Congrès International pour l\'Essai des Matériaux, Amsterdam, 12–17 septembre 1927, Tome second (La Haye: Martinus Nijhoff, 1928), pp. 85–105',dbc='publication 8257, edition 7560',leadUrl='https://www.dora.lib4ri.ch/empa/item/empa:30261',leadTitle='Der heutige Stand der Festigkeitsprüfung von Zement nach Normen und deren Wert für die Praxis der Beton- und Eisenbeton-Bauweise (DORA Empa record title)'),
  topics=['cross-tests-codes','standards','strength','intl'],lang='de',access='open_full_text_inspected',
  desc='German-language report by M. Roš (EMPA Zürich) to the 1927 Amsterdam International Congress for Testing Materials on the state of standard strength testing of cements (comparing national standard mortar tests, plastic-mortar prism methods, specific gravities and densities of standard mortar specimens across 17 countries) and its value for concrete and reinforced-concrete practice (English gloss of the title). Pages 85–105 of Tome 2 of the proceedings.',
  how='the DORA Empa record for this lead answered HTTP 502. A web search led to the public-domain scan of the congress proceedings (Tome 2, Martinus Nijhoff 1928) in the Lower Silesian Digital Library (Politechnika Wrocławska copy); the record page (Dublin Core metadata: public domain) and the DjVu file were read from the box, and its text layer (djvutxt) shows the table of contents entry "8. Der heutige Stand der Festigkeitsprüfung von Zementen nach Normen von M. Ros … 85" and the paper itself (running heads pp. 87–98). The DORA title adds "und deren Wert für die Praxis der Beton- und Eisenbeton-Bauweise"; the printed congress title is used here. The paper text was skimmed (OCR), not reviewed in detail.',
  short='1927 congress proceedings, public-domain scan (DBC)'),
'高性能混凝土（HPC）配合比设计新法——全计算法':dict(
  title='高性能混凝土（HPC）配合比设计新法——全计算法',authors=['陈建奎 (Chen Jiankui)','王栋民 (Wang Dongmin)'],
  publisher='Journal of the Chinese Ceramic Society (硅酸盐学报)',type='Paper',date='2000-04-26',url='https://doi.org/10.14062/j.issn.0454-5648.2000.02.023',doi='10.14062/j.issn.0454-5648.2000.02.023',
  ids=dict(journal='硅酸盐学报 2000(02): 194–198',portal='https://jccsoc.cbpt.cnki.net/portal/journal/portal/client/paper/4aba60055d0a4649050d32cef16ad371',doiAgency='CHNDOI (CNKI)',leadUrl='http://www.cqvip.com/qk/90326X/200002/4166829.html'),
  topics=['concrete-hpc','cross-mix','mix'],lang='zh',access='abstract_metadata',
  desc='Chinese-language paper (English title "New mix design method for HPC — overall calculation method"): proposes a general volume model of concrete, derives formulas for water content and sand ratio, and combines them with the water–cement (binder) ratio law for a fully calculated mix design of high-performance, high-strength and ordinary concrete (from the English abstract on the journal page).',
  how='a web search found the paper on the journal\'s own CNKI-hosted portal; that page was read from the box (year/issue 2000(02), pages 194–198, authors and affiliations (Wuhan University of Technology Beijing graduate school; China Building Materials Academy), DOI, Chinese and English abstracts, keywords), and the DOI was confirmed at doi.org (registered, handle response 1) and on its CHNDOI resolution page (title, authors, registration 2015-04-19). The CQVIP lead URL still gives no record content.',
  short='Journal of the Chinese Ceramic Society portal + CHNDOI (2000)'),
'纳米SiO2与水泥硬化浆体中Ca（OH）2的反应':dict(
  title='纳米SiO2与水泥硬化浆体中Ca(OH)2的反应',authors=['叶青 (Ye Qing)','张泽南 (Zhang Zenan)','陈荣升 (Chen Rongsheng)','马成畅 (Ma Chengchang)'],
  publisher='Journal of the Chinese Ceramic Society (硅酸盐学报)',type='Paper',date='2003-05-26',url='https://gxyb.cbpt.cnki.net/portal/journal/portal/client/paper/ce062ada28379c2d5918c975f87f10a6',
  ids=dict(journal='硅酸盐学报 2003(05): 517–522',englishTitle='Interaction of nano-SiO2 with portlandite at interface between hardened cement paste and aggregate',leadUrl='http://www.cqvip.com/QK/90326X/200305/7988069.html'),
  topics=['scm-emerging','cross-chemistry','microcracking','strength'],lang='zh',access='abstract_metadata',
  desc='Chinese-language paper (English title "Interaction of nano-SiO2 with portlandite at interface between hardened cement paste and aggregate"): XRD, SEM/EDAX and strength tests show amorphous nano-SiO2 reacting with portlandite from the first hour, fastest within 3 days; 3% nano-SiO2 reduces the orientation, crystal size and amount of Ca(OH)2 at the paste–aggregate interface and raises early strength (from the English abstract on the journal page).',
  how='a web search found the paper on the journal\'s own CNKI-hosted portal; that page was read from the box: year/issue 2003(05), pages 517–522, four authors (Zhejiang University of Technology), funding note, Chinese and English titles and abstracts, keywords and reference list. The portal lists no DOI. The CQVIP lead URL still gives no record content.',
  short='Journal of the Chinese Ceramic Society portal (2003)'),
}
def build(lead):
    d=P.get(lead['title'])
    if not d: return None
    return dict(title=d['title'],authors=d['authors'],publisher=d['publisher'],type=d['type'],date=d['date'],url=d['url'],doi=d.get('doi'),ids=d['ids'],topics=d['topics'],lang=d['lang'],
      desc=d['desc'],access=d['access'],evidence=ev(lead.get('firstSeen') or 'unknown',d['how']),_resolution='promoted from the review/retry list: '+d['short']+' read 2026-12-10',_short=d['short'])
