"""pass-2026-12-02 apply (copied from apply01.py and adapted): on top of the published 2026-12-01 state (R1–R6750, R428 retired).
(1) retry list (115 leads): retry_c/d/e re-run 2026-12-02 + new retry_g (OpenAlex title.search, Crossref container-title, Semantic Scholar match) + manual checks;
(2) open queue empty; (3) discovery records from hits02.json/verify02.json (hand screening: screen-excl.json). Atomic writes."""
import json,os,re,collections,html,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.environ.get('W','/workspace/type1l-index')); VD='2026-12-02'; PASS='pass-2026-12-02'; PD='research/pass-2026-12-02/'
S=json.load(open('site-data.json')); L=json.load(open('research-ledger.json')); N=json.load(open('research/resource-notes.json'))
VER=[json.loads(l) for l in open('research/portable/verified-sources.jsonl')]
CAN=[json.loads(l) for l in open('research/portable/candidates.jsonl')]
RL=[json.loads(l) for l in open('research/review-retry.jsonl')]
H=json.load(open(PD+'hits02.json')); HITS=H['hits']; VR={r['i']:r for r in json.load(open(PD+'verify02.json'))}
EXCL=json.load(open(PD+'screen-excl.json'))
NB=len(S['resources']); assert NB==6749 and S['resources'][-1]['id']=='R6750' and S['lastUpdated']=='2026-12-01'
assert sum(1 for c in CAN if c['status']=='candidate')==0 and len(RL)==115
before={r['id']:json.dumps(r,sort_keys=True) for r in S['resources']}
DOIS=set((r.get('doi') or '').lower() for r in VER if r.get('doi')); TIT=set(re.sub(r'\W+',' ',r['title'].lower()).strip() for r in S['resources'])
out=[]; nxt=6751
def mk(r,origin,cidx=None):
    global nxt
    assert (r.get('doi') or '').lower() not in DOIS or not r.get('doi'), r['doi']
    assert re.sub(r'\W+',' ',r['title'].lower()).strip() not in TIT, r['title']
    rid='R%d'%nxt; nxt+=1
    S['resources'].append({'id':rid,'title':r['title'],'publisher':r['publisher'],'type':r['type'],'date':r['date'],'url':r['url'],'topics':list(r['topics'])})
    out.append(dict(id=rid,status='verified',title=r['title'],authors=r.get('authors'),publisher=r['publisher'],type=r['type'],date=r['date'],url=r['url'],doi=r.get('doi'),identifiers=r.get('ids') or {},topics=list(r['topics']),geography=None,language=r.get('lang','en'),description=r['desc'],access=r['access'],evidenceNote=r['evidence'],edition=None,rights=None,version=None,verifiedOn=VD,provenance=PASS,origin=origin,promotedFromCandidate=True,candidateIndex=cidx,added=VD))
    N[rid]=r['evidence']; DOIS.add((r.get('doi') or '').lower()); TIT.add(re.sub(r'\W+',' ',r['title'].lower()).strip()); return rid
def clean(s): s=re.sub(r'<[^>]+>',' ',html.unescape(s or '')); s=re.sub(r'\s+',' ',s).strip(); return re.sub(r'^(abstract|summary)[:.\s]+','',s,flags=re.I)
def snip(s,n=320):
    if len(s)<=n: return s
    c=s[:n].rsplit(' ',1)[0]; return c.rstrip(',;:')+'…'
def oa_abs(w):
    ii=w.get('abstract_inverted_index')
    if not ii: return ''
    pos=sorted((p,k) for k,v in ii.items() for p in v); return ' '.join(k for _,k in pos)
def date_of(m):
    for k in ('published-print','published-online','issued','published'):
        dp=((m.get(k) or {}).get('date-parts') or [[None]])[0]
        if dp and dp[0]: return '-'.join(('%02d'%x if i else str(x)) for i,x in enumerate(dp) if x)
    return None
TYP={'journal-article':'Paper','JournalArticle':'Paper','edited-book':'Book','book':'Book','monograph':'Book','dissertation':'Thesis','Dissertation':'Thesis','book-chapter':'Book chapter','standard':'Standard','posted-content':'Preprint','proceedings-article':'Conference paper','report':'Report'}
GL={264:'German-language paper on detecting changes in concrete microstructure with non-destructive test methods to assess durability (English gloss of the title).',
265:'German-language paper on raising the durability of textile reinforcement for concrete by epoxy-resin impregnation (English gloss of the title).',
266:'German-language paper on the durability of concrete in the structural member (English gloss of the title).',
267:'German Committee for Structural Concrete (DAfStb) booklet 665 (2026): durability of concrete by the performance principle — acceptance testing on site and acceptance testing on the structure (English gloss of the title).',
268:'French-language paper using MRI and T1 relaxation to follow the effect of coupled hydration and drying on cement-paste microstructure (English gloss of the title).',
269:'French-language thesis on eco-design of cements: synthesis, hydration and durability (English gloss of the title).',
270:'French-language paper on the hydration of expansive cements: correlation between expansion and the formation of hydrates (English gloss of the title).',
271:'French-language discussion of a paper by J. Grandet and J.P. Ollivier on the formation of calcium monocarboaluminate hydrate at the contact of a limestone aggregate in Portland cement paste (English gloss of the title).',
272:'Spanish-language paper on the influence of nanosilica and microsilica additions on the mechanical, microstructural and durability behaviour of a self-compacting concrete (English gloss of the title).',
273:'Spanish-language paper evaluating the ACI-08, Eurocode 2 and EHE-08 prediction models for the mechanical properties of self-compacting concrete (English gloss of the title).',
274:'Spanish-language experimental rheological study of a steel-fibre-reinforced self-compacting concrete (English title given in the record).',
275:'Spanish-language document on foundation concrete and concreting with self-compacting, high-performance (70 MPa) concrete (English gloss of the title).',
276:'Portuguese-language paper on correlation curves for characterising concretes used in Rio de Janeiro by non-destructive tests (English gloss of the title).',
277:'Portuguese-language state-of-the-art review of infrared thermography as a non-destructive test for inspecting reinforced-concrete bridges (English gloss of the title).',
278:'Portuguese-language thesis contributing to the study of test methods for evaluating alkali–aggregate reactions in concrete (English gloss of the title).',
279:'Portuguese-language paper on evaluating the toughness of fibre-reinforced concretes with open-loop test systems (English gloss of the title).',
284:'Turkish-language paper comparing the different seismic-force calculation methods for reinforced-concrete buildings in the 2007 and 2019 Turkish earthquake codes (English gloss of the title).',
285:'Turkish-language paper comparing equivalent earthquake loads on a multi-storey reinforced-concrete building under the TDY-2007 and TBDY-2018 seismic codes (English gloss of the title).',
286:'Turkish-language paper assessing the structural-system performance of an existing reinforced-concrete building under earthquake loads per the 2007 and 2018 seismic codes (English gloss of the title).',
287:'Turkish-language paper examining period calculations of frame-type reinforced-concrete buildings with different empirical relations (English gloss of the title).',
288:'Polish-language paper (Wiadomości Konserwatorskie – Journal of Heritage Conservation 58, 2019, pp. 15–22) on concrete in adaptations and extensions of historic buildings, with examples from Porto (Praça de Lisboa, Casa dos 24, the Das Cardosas block); English title given in the paper.',
289:'Polish-language paper on concrete with an addition of mineral waste dust (English gloss of the title).',
290:'Polish-language paper on floor concrete: requirements and responsibility for quality under PN-EN 206 (English gloss of the title).',
291:'Polish-language paper on the influence of quartz mineral additions that modify the surface layer of concrete on its bond to a concrete substrate (English gloss of the title).'}
KW=[(r'fly ash|cinza volante|ceniza volante|cinzas volantes','scm-flyash'),(r'slag|ggbs|ggbfs','scm-slag'),(r'fib(re|er)|fibr','concrete-fibers'),(r'uhpc|ultra-high|high[- ]performance|high[- ]strength|reactive powder','concrete-hpc'),(r'recycled','concrete-circular'),(r'geopolym|alkali-activated|alkaline activation|N-A-S-H','binder-activated'),(r'self[- ]compact|self[- ]consolidat|autocompact|\bSCC\b','concrete-scc'),(r'blended|binary|ternary','binder-blended'),(r'calcined clay|LC3|metakaolin','scm-clay'),(r'crack|fissur','microcracking'),(r'chloride|carbonation|sulfate|durab|corrosion|alkali[- ]silica|alkali[- ]aggregate|freeze|frost|dauerhaft','cross-durability'),(r'limestone|calcaire|carboaluminate','scm-limestone'),(r'polymer concrete|polymer[- ]modified|epoxy|polyester|vinyl-ester|latex|refractor|castable','concrete-polymer-refractory'),(r'punching|beam|column|girder|slab|deflection|bond[- ]slip|reinforcing bar|betonarme|reinforced concrete','concrete-structural'),(r'creep|fracture|elastic modulus|modulus of elasticity|multiaxial|tensile strength|size effect','cross-mechanics'),(r'hydration|hydrat|ettringite|kinetics','cross-chemistry'),(r'superplasticizer|admixture|retard|rheolog|grading|aggregates?\b','cross-mix'),(r'test|rebound|ultrasonic|slump|cylinder|non-?destructive|ensaio|prüf|thermograph','cross-tests-codes'),(r'repair|strengthen|jacket|rehabilit|cathodic|fire|restoration','cross-failure-repair'),(r'cement industry|market|price|cartel|collusion|supply chain|cement belt|cement materials and industry','cross-supply-region'),(r'co2|carbon footprint|life[- ]cycle|emission|carbon capture|calcium looping|kiln|fuel|embodied|carbon leakage|decarboni','cross-environment-cost'),(r'research needs|challenges|knowledge gap','gaps'),(r'strength','strength'),(r'lightweight|foam|aerated','concrete-lightweight'),(r'pavement','pavement'),(r'precast','concrete-precast-insitu-print'),(r'3d .*print','concrete-precast-insitu-print'),(r'façade|facade|surface|aesthetic|historic','concrete-architectural'),(r'glass','scm-emerging'),(r'graphene|nano','scm-emerging'),(r'curing','field')]
TOPICS={t['id'] for t in S['topics']}
def topics_for(h,title):
    tp=[h['_topic']] if h['_topic'] in TOPICS else []
    for rx,t in KW:
        if re.search(rx,title,re.I) and t not in tp: tp.append(t)
    if not tp: tp=['cross-mix']
    return tp[:5]
# ---------- (1) retry list
RES={}
RF=('retry-c.json','retry-d.json','retry-e.json','retry-g.json')
for f in RF:
    if os.path.exists(PD+f):
        for x in json.load(open(PD+f)): RES.setdefault(x['title'],[]).append((f,x))
ROUTES=[f.split('.')[0] for f in RF if os.path.exists(PD+f) and json.load(open(PD+f))]
cidx={c['title']:i for i,c in enumerate(CAN) if c['status']=='retry'}
import subprocess
def cr(d): return json.loads(subprocess.run(['curl','-s','-m','40','-A','CementIndexResearch/1.0','https://api.crossref.org/works/'+d],capture_output=True,text=True).stdout)['message']
XNOTE={'Type IL cement effects on prestressing strand bond':'2026-12-02: TRID View/2489961 answered HTTP 504 to the WebFetch reader and timed out from the box.',
'CARBONATION IN REINFORCED CONCRETE: A BIBLIOGRAPHY':'2026-12-02: hdl.handle.net/10068/666217 timed out in the WebFetch reader and answered HTTP 500 from the box.'}
CQNOTE='2026-12-02: CQVIP article URLs now redirect to the CQVIP home page (HTTP 200, no record content).'
PROM={'Análisis de las propiedades mecánicas de adoquines permeables de hormigón cumpliendo la Normativa NTE INEN 3040 para tránsito peatonal':dict(
  title='Análisis de las propiedades mecánicas de adoquines permeables de hormigón cumpliendo la Normativa NTE INEN 3040 para tránsito peatonal',authors=['Cristian Augusto Colimba Huera','Cristian Estuardo Cando Guaman'],publisher='Universidad Central del Ecuador (Facultad de Ingeniería y Ciencias Aplicadas, Ingeniería Civil)',type='Thesis',date='2025-11-13',
  url='https://www.dspace.uce.edu.ec/handle/25000/38743',doi=None,ids=dict(handle='25000/38743',repository='https://www.dspace.uce.edu.ec/entities/publication/4b924913-c7b7-4067-840e-9480deadc31d',openalex='W7225489684',degree='Trabajo de grado (pregrado); tutor Mohammad Farid Alvansazyazdi'),topics=['concrete-pavement-pervious','pavement','cross-mix','cross-tests-codes'],lang='es',
  desc='Spanish-language undergraduate civil-engineering thesis (Universidad Central del Ecuador, 2025) on designing permeable concrete pavers for pedestrian traffic to reduce surface runoff: mixes with controlled grading were tested to the Ecuadorian paver standard NTE INEN 3040 and for infiltration per ACI 522R; the optimum paver reached 3.9 MPa indirect tensile strength at 28 days (minimum 3.6 MPa), 1.93 mm/s permeability and about 15.8% voids (from the Spanish abstract on the record).',
  access='landing_page_inspected',evidence='Retry-list lead (first seen 2026-11-26). Verified 2026-12-02: the UCE DSpace host, unreachable from the box on 2026-11-26 to 2026-12-01, answered again; the record page was read from the box (title, two authors, tutor, publisher UCE, date 2025-11-13, type undergraduate thesis, Spanish abstract, PDF bitstream listed). Full text not reviewed. Title not in English; description from the Spanish abstract.',
  _resolution='promoted from the review/retry list: UCE DSpace record page re-read 2026-12-02 (host reachable again)',_short='Ecuadorian thesis on permeable concrete pavers, UCE DSpace record now reachable'),
'Optimización del diseño de una mezcla de hormigón permeable a partir de tres distintas graduaciones.':dict(
  title='Optimización del diseño de una mezcla de hormigón permeable a partir de tres distintas graduaciones.',authors=['Cristian Andres León Altamirano','Gina Elizabeth Rosero Sangucho'],publisher='Universidad Central del Ecuador (Quito: UCE)',type='Thesis',date='2016-09-05',
  url='http://www.dspace.uce.edu.ec/handle/25000/7870',doi=None,ids=dict(handle='25000/7870',repository='https://www.dspace.uce.edu.ec/entities/publication/053b278f-8393-445b-91c7-03beea1cbee0',openalex='W7225551270',degree='Bachelor thesis; tutor Carlos Alberto Lasso Molina'),topics=['concrete-pavement-pervious','cross-mix','mix','strength'],lang='es',
  desc='Spanish-language bachelor thesis (Universidad Central del Ecuador, 2016) optimising a pervious-concrete mix from three aggregate gradings: effect of water/cement ratio and grading on physical and mechanical properties, a design based on the optimum-density method and ACI 522R proportioning aiming above 21 MPa, with compressive, indirect tensile and 28-day permeability tests (from the Spanish abstract on the record).',
  access='landing_page_inspected',evidence='Retry-list lead (first seen 2026-11-26). Verified 2026-12-02: the UCE DSpace host, unreachable from the box on 2026-11-26 to 2026-12-01, answered again; the record page was read from the box (title, two authors, tutor, publisher Quito: UCE, date 2016-09-05, type bachelor thesis, keywords, Spanish abstract, PDF bitstream listed). Full text not reviewed. Title not in English; description from the Spanish abstract.',
  _resolution='promoted from the review/retry list: UCE DSpace record page re-read 2026-12-02 (host reachable again)',_short='Ecuadorian thesis on pervious-concrete mix design, UCE DSpace record now reachable')}
PROM['LONGTIME STUDY OF CONCRETE DURABILITY IN SULFATE SOILS']=dict(title='Longtime Study of Concrete Durability in Sulfate Soils',authors=['David Stark'],publisher='American Concrete Institute (ACI Special Publication SP-77)',type='Conference paper',date='1982-10-01',
  url='https://www.concrete.org/publications/internationalconcreteabstractsportal/m/details/id/6418',doi=None,ids=dict(listedDoi='10.14359/6418 (shown on the ACI page; not registered at doi.org on 2026-12-02, handle API response 100)',journal='ACI SP-77, pp. 21–40',trid='https://trid.trb.org/view/350738'),topics=['cross-durability','scm-flyash','scm-slag','binder-portland','field'],lang='en',
  desc='Eleven-year data on concrete beams stored in sulfate-bearing soil at Sacramento, California: cement type (C3A content) and above all cement factor/water–cement ratio governed sulfate resistance; 40% high-alumina slag replacement was generally detrimental, 20% fly ash helped leaner mixes, 40% fly ash was generally detrimental (especially with Type II/V cement in rich mixes), calcined shale behaved similarly, and air entrainment and steam curing helped (from the ACI abstract).',
  access='abstract_metadata',evidence='Retry-list lead (first seen 2026-11-21; TRID record not openable, DOI unregistered). Verified 2026-12-02: a Semantic Scholar title match (new retry_g route) confirmed the listed ACI DOI, and the public ACI International Concrete Abstracts Portal page for that paper was read from the box (title, author David Stark, SP-77 pp. 21–40, date 1982-10-01, keywords, abstract). The DOI itself is not registered at doi.org, so the ACI page is the link. Full text (paywalled) not opened.',
  _resolution='promoted from the review/retry list: public ACI abstract page read 2026-12-02 (DOI unregistered)',_short='Stark 1982, ACI SP-77 long-term sulfate-soil study, public ACI abstract page')
PROM['纳米SiO 2 改性聚合物水泥基复合材料早期微观结构及性能']=dict(title='纳米SiO 2 改性聚合物水泥基复合材料早期微观结构及性能',authors=['李刊','魏智强','乔宏霞','路承功','黄尚攀','杨博'],publisher='Acta Materiae Compositae Sinica (复合材料学报; Fuhe Cailiao Xuebao)',type='Paper',date='2020',
  url='https://doi.org/10.13801/j.cnki.fhclxb.20200218.002',doi='10.13801/j.cnki.fhclxb.20200218.002',ids=dict(registrationAgency='CHNDOI/ISTIC (registered 2020-09-21; no Crossref/DataCite record)',openalex='W3101088893'),topics=['concrete-polymer-refractory','scm-emerging','cross-chemistry','concrete-structural'],lang='zh',
  desc='Chinese-language paper on the early-age microstructure and properties of a nano-SiO2-modified polymer–cement-based composite (English gloss of the title).',
  access='doi_metadata',evidence='Retry-list lead (first seen 2026-11-21; journal site behind a captcha, no Crossref/DataCite record). Verified 2026-12-02: the DOI is registered at doi.org (handle API response 1) with the Chinese registration agency; its CHNDOI resolution page was read from the box (title, six authors, publisher CNKI/Tongfang, DOI registered 2020-09-21); a Semantic Scholar title match (new retry_g route) gives the same DOI and year. Full text not reviewed. Title not in English; description is an English gloss of the title. Author names follow the registry record (the OpenAlex lead lists 魏志强 and "Bo Feng Yang").',
  _resolution='promoted from the review/retry list: DOI registered at doi.org (CHNDOI); registry record page read 2026-12-02',_short='Chinese nano-SiO2 polymer–cement composite paper, DOI registry record read')
RLn=[]; retry_prom=[]; RMAP={}
for e in RL:
    if e['title'] in PROM:
        r=PROM[e['title']]; rid=mk(r,'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(rid); RMAP[e['title']]=rid
        CAN[cidx[e['title']]].update(status='promoted',promotedTo=rid,promotedOn=VD,previousStatus='retry',retryResolvedOn=VD,retryResolution=r['_resolution'],lastTried=VD,attempts=(e.get('attempts') or 0)+1)
        continue
    e=dict(e); e['lastTried']=VD; e['attempts']=(e.get('attempts') or 0)+1
    lg=[]; nu_=[]
    for f,x in RES.get(e['title'],[]):
        nu_+=[u for u in (x.get('urlsTried') or []) if u not in e['urlsTried'] and u not in nu_]
        lg+=['%s: %s'%(f.split('.')[0],l) for l in (x.get('log') or [])[-4:]]
    e['urlsTried']=e['urlsTried']+nu_
    e['retryLog']=(e.get('retryLog') or [])+[VD+': '+l for l in lg[-12:]]+[VD+': re-run of '+', '.join(ROUTES)+'; no inspectable record']
    e['retryReason']=re.sub(r'still no inspectable record \(attempt \d+\)','still no inspectable record (attempt %d)'%e['attempts'],e['retryReason'])
    if ' and 2026-12-01 via' in e['retryReason']:
        e['retryReason']=e['retryReason'].replace(' and 2026-12-01 via',', 2026-12-01 and 2026-12-02 via')
        e['retryReason']=e['retryReason'].replace('(bibliographic and author queries); still','(bibliographic and author queries), and on 2026-12-02 also the OpenAlex title.search filter, Crossref container-title search and the Semantic Scholar title-match endpoint; still')
    else: e['retryReason']=e['retryReason'].rstrip('.')+'. Retried again 2026-12-02 (%s re-run); still unavailable.'%', '.join(ROUTES)
    for key,note in XNOTE.items():
        if key in e['title']: e['retryLog'].append(VD+': '+note); e['retryReason']=e['retryReason'].rstrip('.')+'. '+note
    if 'cqvip.com' in (e.get('url') or ''): e['retryLog'].append(VD+': '+CQNOTE)
    e['retryOutcome']='still-unavailable'; RLn.append(e)
    c=CAN[cidx[e['title']]]
    for k in ('lastTried','attempts','urlsTried','retryLog','retryReason','retryOutcome'): c[k]=e[k]
NRP=len(retry_prom); assert NRP+len(RLn)==115
RPD='; '.join('%s (%s)'%(rid,PROM[t]['_short']) for t,rid in RMAP.items()) or 'none'
# ---------- (3) discovery
SPECIAL={267,288,302}
SEL=[r['i'] for r in json.load(open(PD+'verify02.json'))]
assert not set(SEL)&set(EXCL['excluded']) and len(SEL)+len(EXCL['excluded'])==len(HITS)
leads=[]; nret=0
for i in SEL:
    h=HITS[i]; v=VR[i]; m=v['meta'] or {}
    assert (v['registered'] and v['ra'] in ('Crossref','DataCite') and v['sim']>=0.85) or i in SPECIAL,i
    t=clean((m.get('title') or [h['title']])[0]) or h['title']
    if i==267: t=h['title']   # Crossref title is the series label only; the subtitle (checked by hand) completes the OpenAlex title
    d=v['doi']; cont=html.unescape((m.get('container-title') or [''])[0]); pubr=html.unescape(m.get('publisher') or 'unknown')
    au=[(a.get('given','')+' '+a.get('family','')).strip() or a.get('name','') for a in m.get('author',[])]
    au=[a for a in au if a] or [a['author']['display_name'] for a in h.get('authorships') or []][:12] or None
    typ=TYP.get(m.get('type'),'Paper')
    if m.get('type') in ('Other','Text'): typ='Thesis' if 'dissert' in (h.get('type') or '') else 'Paper'
    if (h.get('type') or '')=='dissertation': typ='Thesis'
    if typ=='Paper' and re.search(r'\breview\b|state of the art|state-of-the-art',t,re.I): typ='Review paper'
    dt=date_of(m) or (str(h.get('publication_year')) if h.get('publication_year') else None)
    ab=clean(m.get('abstract') or ''); src=v['ra']
    if len(ab)<80: ab=clean(oa_abs(h)); src='OpenAlex'
    lang=h.get('language') or 'en'
    if i in GL: desc=GL[i]; access='doi_metadata'
    elif len(ab)>=80 and lang=='en': desc=snip(ab); access='abstract_metadata'
    else: desc='%s%s (%s); content beyond bibliographic metadata not reviewed.'%(typ,(' in '+cont) if cont else '',(dt or 'undated')[:4]); access='doi_metadata'
    via={'search':'OpenAlex title.search query "%s"%s'%(h['_query'],' (%s)'%h['_query_period'] if h.get('_query_period') else ''),'backward':'backward citation chase (%s)'%h['_query']}.get(h['_src'],'forward citation chase (%s)'%h['_src'].replace('forward:','cited record '))
    ev='New lead (%s discovery: %s) verified same day. %s metadata%s inspected %s; DOI registered (doi.org handle API); full text not reviewed.'%(PASS,via,v['ra'],' and %s abstract'%src if access=='abstract_metadata' else '',VD)
    if i in GL: ev+=' Title not in English; description is an English gloss of the title.'
    if i==267: ev+=' Crossref lists the title as "DAfStb-Heft 665" with the subtitle in its subtitle field (edited book, DIN Media, 2026).'
    pub='%s (%s)'%(pubr,cont) if cont and cont not in pubr else pubr
    ids={}
    if cont: ids['journal']=('%s %s%s%s'%(cont,m.get('volume',''),'(%s)'%m['issue'] if m.get('issue') else '',':'+m['page'] if m.get('page') else '')).strip()
    if h.get('id'): ids['openalex']=h['id'].split('/')[-1]
    url='https://doi.org/'+d
    if i==302:
        t=h['title']; au=['Sema Alacali','Fatih Cibuk']; pub='Techno-Press (Computers and Concrete)'; typ='Paper'; dt='2026-07'; lang='en'
        ids['journal']='Computers and Concrete 38(1):157–191'
        desc='Develops a gene-expression-programming model to predict the axial load capacity of circular concrete-filled steel tube (CFST) columns externally confined with FRP, from 227 experimental data points in the literature (75% for training); compared with other machine-learning models (from the publisher abstract).'; access='landing_page_inspected'
        ev='New lead (%s discovery: %s) verified same day: the DOI is registered at doi.org with KISTI (no Crossref record), so the Techno-Press article page it resolves to was read from the box (title, authors Alacali and Cibuk, Computers and Concrete 38(1):157–191, July 2026, abstract). Full text not reviewed.'%(PASS,via)
    if i==288:
        t=h['title']; au=['Marcin Furtak','Justyna Kobylarczyk','Dominika Kuśnierz-Krupa']; pub='Wiadomości Konserwatorskie – Journal of Heritage Conservation'; typ='Paper'; dt='2019'
        ids['journal']='Wiadomości Konserwatorskie 58:15–22'; ids['listedDoi']='10.17425/wk58porto (listed by OpenAlex; not registered at doi.org on 2026-12-02)'
        url='https://bibliotekanauki.pl/articles/218603.pdf'; access='landing_page_inspected'; d=None
        ev='New lead (%s discovery: %s) verified same day: the article PDF on Library of Science (bibliotekanauki.pl) was read from the box (title, three authors with ORCIDs, keywords, Polish/English text, citation line "Wiadomosci Konserwatorskie 2019;58:15-22"). The DOI listed by OpenAlex is not registered at doi.org, so the PDF is the link. Title not in English; description from the paper.'%(PASS,via)
    if i==235: dt=None; ev+=' Crossref/OpenAlex give 1900 (a placeholder for this continuously revised ASTM standard), so the date is left unknown.'
    tps=topics_for(h,t)
    if i==288: tps=['concrete-architectural','cross-mix','apps']
    r=dict(title=t,authors=au,publisher=pub,type=typ,date=dt,url=url,doi=d,ids=ids,topics=tps,lang=lang,desc=desc,access=access,evidence=ev)
    ld=dict(status='promoted',topic=h['_topic'],title=t,doi=d,year=h.get('publication_year'),authors=au,venue=cont or None,url=url,sourceApi='openalex',query=h['_query'],cited_by=h.get('cited_by_count'),notes=via,addedOn=VD,openalexId=h.get('id'),reviewedOn=VD,reviewPass=PASS)
    CAN.append(ld); rid=mk(r,'discovery-'+PASS,[len(CAN)-1]); ld.update(promotedTo=rid,promotedOn=VD); leads.append(ld)
n=len(out); first,last=out[0]['id'],out[-1]['id']; ndisc=len(leads)
focus=['cross-failure-repair','cross-supply-region','news','gaps','concrete-structural','cross-tests-codes','cross-environment-cost','cross-chemistry','cross-mix','cross-mechanics','scm-limestone','cross-durability','concrete-polymer-refractory','concrete-scc','concrete-architectural']
# topic membership
tmap={t['id']:t for t in S['topics']}; byid={r['id']:r for r in S['resources']}
for r in S['resources'][NB:]:
    for t in r['topics']:
        if r['id'] not in tmap[t]['resourceIds']: tmap[t]['resourceIds'].append(r['id'])
for t in S['topics']:
    for i_ in t['resourceIds']: assert t['id'] in byid[i_]['topics'],(t['id'],i_)
for r in S['resources']:
    for t in r['topics']: assert r['id'] in tmap[t]['resourceIds']
for r in S['resources'][:NB]: assert json.dumps(r,sort_keys=True)==before[r['id']],r['id']
assert not any(r['id']=='R428' for r in S['resources'])
ids=[r['id'] for r in S['resources']]; assert len(ids)==len(set(ids))
urls=[r['url'].rstrip('/').lower() for r in S['resources']]; assert len(urls)==len(set(urls)),[u for u,c in collections.Counter(urls).items() if c>1]
acc=collections.Counter(r['access'] for r in out); tc=collections.Counter(t for r in out for t in r['topics']); langs=collections.Counter(r['language'] for r in out)
types=collections.Counter(r['type'] for r in out); cur=[r for r in out if (r['date'] or '')>='2026']
S['lastUpdated']=VD
S['whatsNew'].insert(0,{'date':'Dec 2','title':'Daily pass: %d verified additions (%s–%s), %d from the review list'%(n,first,last,len(retry_prom)),'detail':'Retry list first: all 115 leads retried again (retry route sets re-run plus a new route set: OpenAlex title.search, Crossref container-title search, Semantic Scholar title match; WebFetch spot checks); %d promoted: %s; %d still unavailable. Open queue empty. Discovery on the next rotation topics (%s) with historical, de/es/fr/it/nl/pl/pt/tr and current-awareness searches plus a citation chase: %d leads promoted (%s–%s).'%(NRP,RPD,len(RLn),', '.join(focus),ndisc,out[len(retry_prom)]['id'],last)})
S['changeLog'].append({'date':VD,'entry':'Daily pass 2026-12-02: %d verified additions %s–%s. Retry list: 115 retried, %d promoted (%s), 0 rejected, %d remain. Open queue: 0. Discovery: %d leads verified the same day (Crossref/DataCite + doi.org; 2 by publisher page or PDF read) and promoted, 0 to the review list, 0 rejected. Evidence: abstract-level %d, DOI metadata %d, record page/PDF read %d. No corrections to R1–R6750.'%(n,first,last,NRP,', '.join(retry_prom) or 'none',len(RLn),ndisc,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'])})
S['gaps'].insert(0,'Daily pass 2026-12-02: additions are Crossref/DOI-registry verified (%d with abstracts, %d DOI metadata only) — not full-text reviewed. Non-English additions (%d) mostly carry English title glosses only (the two Ecuadorian theses and the Polish heritage paper are described from their own text). Discovery again used the OpenAlex title.search filter (citation-sorted), which surfaces older, well-cited work; off-topic homonym hits (limestone geology and quarrying, plant frost injury, genetic \"admixture\", ion hydration chemistry, dental cement, \"concrete\" aesthetics/art, finance/HR) were excluded at screening. Review list: %d leads still not inspectable (TRID, CNKI/CQVIP, BazTech, unreachable repositories).'%(acc['abstract_metadata'],acc['doi_metadata'],sum(v for k,v in langs.items() if k!='en'),len(RLn)))
def wj(path,obj,indent=2):
    tmp=path+'.tmp'; json.dump(obj,open(tmp,'w'),indent=indent,ensure_ascii=False); os.replace(tmp,path)
def wl(path,rows):
    tmp=path+'.tmp'
    with open(tmp,'w') as f:
        for x in rows: f.write(json.dumps(x,ensure_ascii=False)+'\n')
    os.replace(tmp,path)
wj('site-data.json',S); wj('research/resource-notes.json',N)
VER+=out; wl('research/portable/verified-sources.jsonl',VER); wj('research/portable/verified-sources.json',VER,1)
wl('research/portable/candidates.jsonl',CAN); wj('research/portable/candidates.json',CAN,1)
wj(PD+'verified-%s-%s.json'%(first.lower(),last.lower()),out,1)
wl('research/review-retry.jsonl',sorted(RLn,key=lambda x:(x.get('reviewTopicName') or '~',x['title'].lower())))
cs=collections.Counter(c['status'] for c in CAN)
summ=dict(n=n,first=first,last=last,retryStart=115,retryPromoted=len(retry_prom),retryPromotedIds=retry_prom,retryRejected=0,retryNew=0,retryStill=len(RLn),retryTotal=len(RLn),retryRoutesRun=ROUTES,openQueueStart=0,discoveryLeadsChecked=ndisc,discoveryPromoted=ndisc,discoveryRetry=0,discoveryRejected=0,discoveryOpen=0,discoveryRange='%s–%s'%(out[len(retry_prom)]['id'],last),harvestHits=len(HITS),screenedOutOffTopic=len(EXCL['excluded']),forwardChase=sum(1 for i in SEL if HITS[i]['_src'].startswith('forward')),backwardChase=sum(1 for i in SEL if HITS[i]['_src']=='backward'),access=dict(acc),types=dict(types),languages=dict(langs),topics=dict(tc.most_common()),current2026=len(cur),candStatus=dict(cs),total=len(S['resources']),topicsTotal=len(S['topics']))
wj(PD+'apply-summary.json',summ,1); print(json.dumps(summ,ensure_ascii=False)[:1500])
# ---------- ledger

PQ=json.load(open('research/pass-2026-12-01/prior-queries-all.json')); PQs={tuple(x) for x in PQ}
for e_ in H['log']:
    if 'query' in e_ and e_.get('api')=='openalex title.search':
        k=[e_['topic'],e_['query'],e_.get('period'),e_.get('lang')]
        if tuple(k) not in PQs: PQ.append(k); PQs.add(tuple(k))
json.dump(PQ,open(PD+'prior-queries-all.json','w'),ensure_ascii=False)
rec=dict(id=PASS,date=VD,zone='America/Chicago',kind='daily-retry-list+discovery+lead-verification+citation-chase',focusTopics=focus+['retry list first (115 leads)'],currentAwareness='OpenAlex title.search with publication dates 2026-11-25 to 2026-12-31 (6 queries)',status='complete',
 note='Discovery queries used the OpenAlex title.search filter (sorted by citations; current awareness by date), as on 2026-12-01. %d exact repeats of earlier queries were skipped.'%len(H['skipped']),
 repositories=['OpenAlex works API (title.search filter, language and date filters, cites and openalex_id filters for the citation chase)','Crossref works API (per DOI)','doi.org handle API and RA lookup','Techno-Press article page (one KISTI DOI)','Library of Science bibliotekanauki.pl PDF (one Polish article)','DataCite API (fallback)','retry routes: retry_c (direct re-read, Wayback CDX, OpenAlex versions, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ API, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_g (new 2026-12-02: OpenAlex title.search, Crossref container-title search, Semantic Scholar title match)'],
 periods='All years for topical title searches; historical windows 1900–1955, 1900–1960, 1920–1965, 1930–1975, 1940–1975, 1941–1965, 1950–1985, 1960–1995, 1965–1990, 1995–2003; current 2026-11-25 onward',languages=sorted(langs),
 apiQueries=H['log'],skippedRepeatQueries=H['skipped'],citationsFollowed=[dict(direction='forward',seedRecords=6,candidatesKept=H['fw'],recordsAddedHere=summ['forwardChase']),dict(direction='backward',candidatesKept=H['bw'],recordsAddedHere=summ['backwardChase'])],
 triage='%d harvest hits after dedupe (index/candidates by DOI and normalised title); hand screening of all titles excluded %d off-topic homonyms or duplicates (reasons in screen-excl.json: limestone geology/quarrying, plant frost injury, genetic admixture, ion hydration chemistry, dental cement, concrete art/aesthetics, finance/HR, one repository duplicate); %d leads verified (Crossref or DataCite + doi.org; one KISTI DOI via the publisher page; one unregistered DOI via the Library of Science PDF) and promoted.'%(len(HITS),len(EXCL['excluded']),ndisc),
 leadsProcessed=ndisc,retryList=dict(start=115,promoted=NRP,promotedIds=retry_prom,rejected=[],stillUnavailable=len(RLn),newlyAdded=0,total=len(RLn)),openQueue=dict(start=0,promoted=[],movedToRetry=0,rejected=[]),verifiedAdded=n,idRange='%s–%s'%(first,last),openLeadsAfterPass=0,openLeads=[],verificationStatus=dict(acc),topicsTouched=dict(tc.most_common()),corrections=[],
 gaps=['Discovery additions DOI-level/abstract-level only','Non-English titles glossed from the title only','Citation-sorted title search favours older well-cited work; abstracts mostly absent for Elsevier items','%d review-list leads still not inspectable'%len(RLn)],
 nextSteps=['Next rotation head: see nextRotationHead','Second-page (less-cited) results for the same focus topics','Retry the review list again (TRID, CNKI/CQVIP, BazTech, Latin American repositories)','Forward citation chase from the Dec 2 additions'],
 summary='Retry list first: %d promoted (%s), 0 rejected, %d still unavailable, 0 new. Open queue: empty. %d new leads checked the same day: %d promoted, 0 to the review list, 0 rejected, 0 open. %d verified additions %s–%s.'%(NRP,', '.join(retry_prom) or 'none',len(RLn),ndisc,ndisc,n,first,last))
L['passes'].append(rec)
for t in L['topics']:
    st=tmap[t['id']]; t['resourceIds']=list(st['resourceIds']); t['resourceCount']=len(st['resourceIds'])
    add=[r['id'] for r in out if t['id'] in r['topics']]
    if add: t['verifiedAdditions']=t.get('verifiedAdditions',[])+add; t['lastTouched']=VD
    qs=[dict(tool='OpenAlex',query='title.search:'+e_['query'],period=e_.get('period'),language=e_.get('lang'),hits=e_.get('n'),date=VD,**{'pass':PASS}) for e_ in H['log'] if e_.get('topic')==t['id'] and e_.get('api')=='openalex title.search']
    if qs: t['searches']=t.get('searches',[])+qs
    if t['id'] in focus: t['passStatus']='daily_pass_2026-12-02_backfill'; t['lastDeepPass']=PASS; t['nextSteps']=['Less-cited / recent results for the same queries','Older proceedings and non-English literature','Avoid repeating 2026-11-12 to 2026-12-02 queries (see ledger)']
q=L['globalNextQueue']; moved=[x for x in q if x['topicId'] in focus]; L['globalNextQueue']=[x for x in q if x['topicId'] not in focus]+[dict(x,reason='Backfilled in pass-2026-12-02; rotate to end') for x in moved]
rec['nextRotationHead']=[x['topicId'] for x in L['globalNextQueue'][:15]]; rec['nextSteps'][0]='Next rotation head (least-recently backfilled): '+', '.join(rec['nextRotationHead'])
L['updated']=VD; L['lastDeepPass']=PASS
L['stats']=dict(topics=len(S['topics']),resourcesAtStart=NB,resourcesAfterPass=len(S['resources']),verifiedAdded=n,candidatesTotal=len(CAN),candidatesOpen=cs.get('candidate',0),candidatesPromoted=cs['promoted'],candidatesMatchedVerified=cs['matched-verified'],candidatesRejected=cs['rejected'],candidatesRetry=cs['retry'],leadsProcessedThisPass=ndisc,retryListPromotedThisPass=NRP,previous=L['stats'])
wj('research-ledger.json',L)
# ---------- index.md
md=open('index.md').read().split('\n'); assert md[1].startswith('Last updated: 2026-12-01')
md[1]='Last updated: 2026-12-02 (America/Chicago) — daily pass (%d verified additions: %d from the review list; open queue empty; no open leads). Daily research index; foundational coverage, not exhaustive. Historical records and gaps below are preserved; see expansion notes for current scope.'%(n,len(retry_prom))
o=['','## 2026-12-02 — daily pass (retry list first, open queue empty, discovery + same-day lead verification)',
'Step 1 — retry list (115 leads at start): all retried again (%s run 2026-12-02; retry_g is a new route set: OpenAlex title.search filter, Crossref container-title search, Semantic Scholar title match; WebFetch spot checks of TRID and handle.net pages; CQVIP article URLs now redirect to the CQVIP home page). %d promoted: %s. 0 rejected. %d remain (lastTried 2026-12-02, attempts +1, URLs appended).'%(', '.join(ROUTES),NRP,RPD,len(RLn)),
'Step 2 — open queue: 0 open candidates at start; nothing to process.',
'Step 3 — discovery: OpenAlex title.search on the next rotation topics (%s), historical searches (windows between 1900 and 2003), language-filtered searches (de, es, fr, it, nl, pl, pt, tr), a current-awareness sweep (2026-11-25 onward) and a citation chase (forward from 8 records, backward from the references of new hits). %d hits after dedupe; %d excluded at hand screening as off-topic homonyms or duplicates (limestone geology/quarrying, plant frost injury, genetic "admixture", ion hydration chemistry, dental cement, concrete art/aesthetics, finance/HR; reasons in pass-2026-12-02/screen-excl.json); %d leads verified the same day (Crossref/DataCite + doi.org; one KISTI DOI via the publisher page; one unregistered DOI via the Library of Science PDF) and promoted (%s–%s); 0 to the review list; 0 rejected; 0 open.'%(', '.join(focus),len(HITS),len(EXCL['excluded']),ndisc,out[len(retry_prom)]['id'],last),
'- Evidence (all %d additions): abstract-level %d, DOI metadata only %d, record page/PDF read %d. Nothing full-text reviewed. Non-English: %d (English title glosses). Dated 2026: %d.'%(n,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],sum(v for k,v in langs.items() if k!='en'),len(cur)),
'- Review list now %d leads (research/review-retry.md; https://xxdccole.github.io/Type1L-Index/review/).'%len(RLn),
'- Corrections to existing records: none (R1–R6750 byte-identical).','','### New verified resources (2026-12-02)']
for r in out:
    o.append(' | '.join([r['id'],','.join(r['topics']),r['title'],r['publisher'] or 'unknown',r['type'],r['date'] or 'undated',r['url']]))
    au=', '.join(a for a in (r['authors'] or []) if a) if r.get('authors') else 'unknown'
    o.append('  Note: Authors: %s. %s Access: %s. %s'%(au,r['description'],r['access'],r['evidenceNote']))
o+=['','### Open leads (2026-12-02)','- none','','### Added to the review list (2026-12-02)','- none']
open('index.md.tmp','w').write('\n'.join(md).rstrip('\n')+'\n'+'\n'.join(o)+'\n'); os.replace('index.md.tmp','index.md')
pg=[[r['id'],r['title'],r['publisher'] or '',r['type'],r['date'] or '',','.join(r['topics']),r['url']] for r in out]
json.dump(dict(rows=pg,news=S['whatsNew'][0],change=S['changeLog'][-1],gap=S['gaps'][0],total=len(S['resources']),summary=summ),open(PD+'page-d1202.json','w'),ensure_ascii=False,indent=0)
print('done',first,last,len(S['resources']))
