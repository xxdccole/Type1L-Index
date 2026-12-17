"""pass-2026-12-16: retry-list promotions built from records read on 2026-12-16 (adapted from pass-2026-12-12/prom12.py).
New routes this pass (web search per hard lead for alternative public records):
- ACI International Concrete Abstracts Portal record pages (concrete.org), read from the box: two Concrete International articles (leads 9 and 55).
- The Nordic Concrete Federation's own PDF of Nordic Concrete Research no. 1 (1982) article 9.1, plus the NCF issue contents page (lead 53).
- Monash University research portal record and PolyU Scholars Hub record, read through the WebFetch reader (both hosts answer a Cloudflare challenge to the box; not bypassed) (leads 5 and 17).
- swisscovery / Swiss National Library (Helveticat) catalogue record returned by the public swisscovery search service (Primo), for the Empa/ASTRA report (lead 18); DORA Empa item page is JavaScript-only.
- University of Pittsburgh-hosted PDF of the ZKG International 60 (2007) no. 3 article (lead 56).
- Mineralogical Society of America's own American Mineralogist PDF, read from its Wayback Machine capture (minsocam.org does not connect from the box; GeoScienceWorld HTTP 403) (lead 51).
- Crossref DOI metadata + doi.org registration + RILEM's own Materials and Structures issue contents pages (rilem.net) for the two French parts of Legrand's study (lead 47).
Evidence copies: ev2/ (box) -> ev-pages/ (bundle; PDFs not shipped, their extracted text is)."""
import json
VD='2026-12-16'
def ev(first,how):
    return 'Retry-list lead (first seen %s). Verified %s: %s Full text not reviewed unless stated.'%(first,VD,how)
L=[json.loads(l) for l in open('/workspace/type1l-index/research/review-retry.jsonl')]
T=lambda i:L[i]['title']
P={}
P[T(9)]=dict(title='Evaluating a 50 year Old Concrete Bridge',authors=['Aavanti C. Shroff'],publisher='American Concrete Institute (Concrete International)',type='Paper',date='1988-05',
  url='https://www.concrete.org/publications/internationalconcreteabstractsportal.aspx?id=3618&m=details',ids=dict(journal='Concrete International 10(5):56-62',aciPortal='3618',trid='https://trid.trb.org/view/326168'),
  topics=['concrete-structural','cross-failure-repair','apps'],lang='en',access='abstract_metadata',
  desc='Concrete International article (May 1988) on selecting a rehabilitation scheme for a fifty-year-old concrete bridge: an in-depth inspection followed by testing to determine the strength and quality of the existing concrete, evaluation of the adequacy of the structure, and consideration of several rehabilitation alternatives.',
  how='a web search led to the ACI International Concrete Abstracts Portal record; the record page was read from the box (title, author, Concrete International vol. 10 no. 5, pp. 56-62, date 5/1/1988, keywords, abstract).',short='ACI abstracts portal record (Concrete International 10(5), 1988)')
P[T(55)]=dict(title="Using Microsilica to Increase Concrete's Resistance to Aggressive Chemicals",authors=['T. A. Durning','M. C. Hicks'],publisher='American Concrete Institute (Concrete International)',type='Paper',date='1991-03',
  url='https://www.concrete.org/publications/internationalconcreteabstractsportal.aspx?id=2496&m=details',ids=dict(journal='Concrete International 13(3):42-48',aciPortal='2496',trid='https://trid.trb.org/view/351977'),
  topics=['scm-silica','durability','cross-durability'],lang='en',access='abstract_metadata',
  desc='Concrete International article (March 1991) presenting a 2-year study of the increase in chemical resistance from adding microsilica to concrete: concretes with varying microsilica dosages were exposed to alternating wet-dry cycles of several common organic and inorganic acids; microsilica increased time to failure in all solutions, by widely varying amounts.',
  how='a web search led to the ACI International Concrete Abstracts Portal record; the record page was read from the box (title, authors, Concrete International vol. 13 no. 3, pp. 42-48, date 3/1/1991, keywords, abstract).',short='ACI abstracts portal record (Concrete International 13(3), 1991)')
P[T(53)]=dict(title='Microsilica in Concrete',authors=['L. Hjorth'],publisher='Nordic Concrete Federation (Nordic Concrete Research no. 1, 1982)',type='Review paper',date='1982-12',
  url='https://nordicconcrete.net/wp-content/uploads/2017/11/Publication-no-01-09.pdf',ids=dict(journal='Nordic Concrete Research no. 1 (1982), article 9.1',issueContents='https://nordicconcrete.net/ncr-no-1-1982/',trid='https://trid.trb.org/view/196477',authorNote='The paper spells the author "Hjorth"; the TRID/OpenAlex lead spells "Hjort".'),
  topics=['scm-silica','cross-chemistry','durability'],lang='en',access='open_full_text_inspected',
  desc='Review paper (Nordic Concrete Research no. 1, 1982) on microsilica, a by-product of the ferro-alloy industry of extremely fine amorphous silica particles: its effects on fresh-concrete properties, pore-size distribution and hydration products, and hence on mechanical properties and durability, attributed to a microfiller effect and a pozzolanic effect; includes production and characteristic properties (18-page PDF).',
  how='a web search found the Nordic Concrete Federation\'s own PDF of the article and the NCF contents page for NCR no. 1 (1982, posted 11 December 1982, listing "L. Hjorth Microsilica in concrete"); the PDF was downloaded and read on the box (title, author and affiliation, synopsis, text, references).',short='Nordic Concrete Federation PDF (NCR no. 1, 1982)')
P[T(5)]=dict(title='A review of the current Australian standard test for shrinkage of modern concretes and its relevance in concrete specifications',authors=['Jay Gnananandan Sanjayan','Tarek Kamal Aly'],publisher='Concrete Institute of Australia (Concrete in Australia)',type='Paper',date='2005',
  url='https://research.monash.edu/en/publications/a-review-of-the-current-australian-standard-test-for-shrinkage-of/',ids=dict(journal='Concrete in Australia 31(2):25-28',issn='1440-656X',swinburneHandle='https://hdl.handle.net/1959.3/197418'),
  topics=['cross-mechanics','standards','cross-tests-codes'],lang='en',access='landing_page_inspected',
  desc='Journal article (Concrete in Australia, vol. 31 no. 2, 2005, pp. 25-28) reviewing the Australian standard shrinkage test for modern concretes and its relevance in concrete specifications.',
  how='a web search found the Monash University research-portal record; research.monash.edu answers a Cloudflare challenge to the box (HTTP 403; not bypassed), so the public record page (title, authors, journal Concrete in Australia 31(2):25-28, 2005, ISSN 1440-656X) was read through the WebFetch reader. The Swinburne handle now redirects to a "Research Bank has moved" notice.',short='Monash University repository record (Concrete in Australia 31(2), 2005)')
P[T(17)]=dict(title='An investigation on the scope and applications of recycled aggregates in the Hong Kong construction industry',authors=['Chi Sun Poon','S. Azhar'],publisher='Conference presentation, Environmentally Friendly Structures (2001); PolyU Scholars Hub record',type='Conference paper',date='2001',
  url='https://research.polyu.edu.hk/en/publications/an-investigation-on-the-scope-and-applications-of-recycled-aggreg/',ids=dict(handle='http://hdl.handle.net/10397/41289',pages='45-54',event='Environmentally Friendly Structures (2001)'),
  topics=['concrete-circular','cross-supply-region'],lang='en',access='landing_page_inspected',
  desc='Conference paper (Environmentally Friendly Structures, 2001, pp. 45-54; recorded by PolyU as a conference presentation) on the scope and applications of recycled aggregates in the Hong Kong construction industry.',
  how='a web search found the PolyU Scholars Hub record; research.polyu.edu.hk answers a Cloudflare challenge to the box (HTTP 403; not bypassed), so the public record page (title, authors, department, conference, 2001, pp. 45-54) was read through the WebFetch reader.',short='PolyU Scholars Hub record (Environmentally Friendly Structures, 2001)')
P[T(18)]=dict(title='Grundlagen für die Verwendung von Recyclingbeton aus Betongranulat',authors=['Sandy Schubert','Cathleen Hoffmann'],publisher='Eidgenössisches Departement für Umwelt, Verkehr, Energie und Kommunikation UVEK, Bundesamt für Strassen (ASTRA), Forschungsbericht 645',type='Report',date='2010',
  url='https://permalink.snl.ch/bib/sz001615588',ids=dict(helveticat='sz001615588',swisscoveryHelveticat='alma991171440774305501',swisscoveryAlma='alma991171222386105501',series='Eidgenössisches Departement für Umwelt, Verkehr, Energie und Kommunikation, Bundesamt für Strassen 645 (FB645)',reportNo='AGB 2005/021',pages='78',parallelTitles=['Bases pour l\'utilisation du béton de recyclage en granulats de béton','Fundamentals for the use of recycled concrete comprised of concrete material'],doraEmpa='https://dora.lib4ri.ch/empa/item/empa:32544',aramis='https://www.aramis.admin.ch/Grunddaten/?ProjectID=20242',trid='https://trid.trb.org/view/1089265'),
  topics=['concrete-circular','cross-mechanics','cross-durability'],lang='de',access='landing_page_inspected',
  desc='Swiss ASTRA/AGB research report 645 (Empa, 2010, 78 pp., German with French and English summaries): state of knowledge on production, properties and uses of recycled concrete made with concrete granulate, including material characteristics (stress-strain behaviour, creep and shrinkage), durability, bond between steel and recycled concrete, and member tests (description from the ARAMIS project summary and the catalogue record).',
  how='a web search found the record in swisscovery, the Swiss library network; the public swisscovery search service returned the Helveticat (Swiss National Library) record and the network record (title with French and English parallel titles, authors S. Schubert and C. Hoffmann, Bern 2010, 78 pp., ASTRA series 645, research contract AGB 2005/021). The DORA Empa item page is JavaScript-only and was not read; the ARAMIS project pages (project AGB2005/021, completed 13.07.2010) were read from the box.',short='Swiss National Library (Helveticat) catalogue record via swisscovery (ASTRA report 645, 2010)')
P[T(56)]=dict(title='Optimierter Einsatz von feinzerkleinertem Recyclingbeton in Schlackenzement / Optimizing the use of recycled concrete fines in slag-cement',authors=['Donald J. Janssen','Julie M. Vandenbossche','Amir Koubaa'],publisher='ZKG International',type='Paper',date='2007',
  url='https://engineering.pitt.edu/contentassets/9865e9cb15c84b08818ea688b40dfc3d/zkginternationalno3v60.pdf',ids=dict(journal='ZKG International 60 (2007) no. 3',trid='https://trid.trb.org/view/940621'),
  topics=['scm-slag','concrete-circular','binder-blended'],lang='de',access='open_full_text_inspected',
  desc='Bilingual German/English paper (ZKG International 60, 2007, no. 3) on adding recycled concrete fines to interground slag cement: high slag proportions slow the early reaction, and recycled concrete fines allow a further reduction of Portland cement and in some cases improve the early reaction rate of the blend (8-page PDF).',
  how='a web search found the article PDF hosted by the University of Pittsburgh Swanson School of Engineering; it was downloaded and read on the box (German and English titles and summaries, three authors and affiliations, journal header "No. 3-2007 (Volume 60)").',short='University of Pittsburgh-hosted ZKG International PDF (2007)')
P[T(51)]=dict(title='X-ray diffraction studies on the transformation of kaolinite into metakaolin: I. Variability of interlayer spacings',authors=['G. B. Mitra','S. Bhattacherjee'],publisher='Mineralogical Society of America (American Mineralogist)',type='Paper',date='1969',
  url='http://www.minsocam.org/ammin/AM54/AM54_1409.pdf',ids=dict(journal='American Mineralogist 54(9-10):1409-1418',wayback='https://web.archive.org/web/20241012125740/http://www.minsocam.org/ammin/AM54/AM54_1409.pdf',geoscienceWorld='https://pubs.geoscienceworld.org/msa/ammin/article/54/9-10/1409/540554/X-ray-diffraction-studies-on-the-transformation-of'),
  topics=['scm-clay','cross-chemistry'],lang='en',access='open_full_text_inspected',
  desc='American Mineralogist paper (1969) studying Georgia kaolinite, untreated and dehydrated between 200 °C and 600 °C, by X-ray line broadening of basal reflections: the disorder present as variability of interlayer spacings increases at earlier dehydration stages and finally leads to collapse of the kaolin layer and formation of metakaolin (10-page PDF).',
  how='minsocam.org does not connect from the box and the GeoScienceWorld page answered HTTP 403, so the Mineralogical Society of America\'s own PDF was read from its Internet Archive Wayback Machine capture (2024-10-12, raw copy): title, authors, abstract and text.',short='American Mineralogist PDF via Wayback (1969)')
LEG='a web search found the two French parts of Legrand\'s 1972 study in Matériaux et Constructions (Materials and Structures), registered with Crossref DOIs; Crossref metadata and doi.org registration were checked from the box, and RILEM\'s own issue contents pages (rilem.net) were read for the part titles, author and pages. The lead carries the English TRID title.'
P[T(47)]=dict(title="Contribution à l'étude de la rhéologie du béton frais - I : Les mesures en rhéologie des mortiers. Les comportements rhéologiques des mortiers",authors=['C. Legrand'],publisher='RILEM (Matériaux et Constructions / Materials and Structures)',type='Paper',date='1972-09',
  url='https://doi.org/10.1007/bf02474870',doi='10.1007/bf02474870',ids=dict(journal='Matériaux et Constructions 5(5):275-295',rilemContents='https://www.rilem.net/publication/publication/135',trid='https://trid.trb.org/view/1078067',leadTitleEnglish='Contribution to the study of fresh concrete rheology'),
  topics=['cross-mix','fresh'],lang='fr',access='doi_metadata',
  desc='First part of Legrand\'s study of fresh-concrete rheology (Matériaux et Constructions 5(5), 1972, pp. 275-295): measurements in mortar rheology and the rheological behaviour of mortars (English gloss of the French part title).',
  how=LEG+' This record is part I (vol. 5 no. 5, pp. 275-295).',short='Crossref DOI + RILEM contents (Matériaux et Constructions 5(5), 1972)')
EXTRA={T(47):[dict(title="Contribution à l'étude de la rhéologie du béton frais - 2e partie",authors=['C. Legrand'],publisher='RILEM (Matériaux et Constructions / Materials and Structures)',type='Paper',date='1972-11',
  url='https://doi.org/10.1007/bf02476286',doi='10.1007/bf02476286',ids=dict(journal='Matériaux et Constructions 5(6):379-393',rilemContents='https://www.rilem.net/publication/publication/136',trid='https://trid.trb.org/view/1078067',companionOf='part I, 10.1007/bf02474870'),
  topics=['cross-mix','fresh'],lang='fr',access='doi_metadata',
  desc='Second part of Legrand\'s study of fresh-concrete rheology (Matériaux et Constructions 5(6), 1972, pp. 379-393) (English gloss: Contribution to the study of fresh-concrete rheology, part 2).',
  how=LEG+' This record is the second part (vol. 5 no. 6, pp. 379-393).',short='Crossref DOI + RILEM contents (Matériaux et Constructions 5(6), 1972)')]}
def _mk(d):
    return dict(title=d['title'],authors=d['authors'],publisher=d['publisher'],type=d['type'],date=d['date'],url=d['url'],doi=d.get('doi'),ids=d['ids'],topics=d['topics'],lang=d['lang'],
      desc=d['desc'],access=d['access'],evidence=None,_short=d['short'],_how=d['how'])
def build(lead):
    d=P.get(lead['title'])
    if not d: return None
    r=_mk(d); r['evidence']=ev(lead.get('firstSeen') or 'unknown',d['how']); r['_resolution']='promoted from the review/retry list: '+d['short']+' read 2026-12-16'
    return r
def extras(lead):
    out=[]
    for d in EXTRA.get(lead['title'],[]):
        r=_mk(d); r['evidence']=ev(lead.get('firstSeen') or 'unknown',d['how'])+' Companion record of the same lead (second part).'; r['_resolution']='promoted from the review/retry list: '+d['short']+' read 2026-12-16'
        out.append(r)
    return out
