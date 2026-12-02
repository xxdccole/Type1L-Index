"""pass-2026-12-01 apply: on top of the applied pass-2026-11-30 state (R6172–R6470).
(1) retry list (117 leads): retry_c/d/e/f re-run 2026-12-01 + manual checks -> 2 promoted (Crossref record; Wayback record page), rest updated;
(2) open queue empty; (3) discovery records from hits01.json/verify01.json (screened by hand: SEL in verify01.py). Atomic writes."""
import json,os,re,collections,html,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.environ.get('W','/workspace/type1l-index')); VD='2026-12-01'; PASS='pass-2026-12-01'; PD='research/pass-2026-12-01/'
S=json.load(open('site-data.json')); L=json.load(open('research-ledger.json')); N=json.load(open('research/resource-notes.json'))
VER=[json.loads(l) for l in open('research/portable/verified-sources.jsonl')]
CAN=[json.loads(l) for l in open('research/portable/candidates.jsonl')]
RL=[json.loads(l) for l in open('research/review-retry.jsonl')]
H=json.load(open(PD+'hits01.json')); HITS=H['hits']; VR={r['i']:r for r in json.load(open(PD+'verify01.json'))}
NB=len(S['resources']); assert NB==6469 and S['resources'][-1]['id']=='R6470' and S['lastUpdated']=='2026-11-30'
assert sum(1 for c in CAN if c['status']=='candidate')==0 and len(RL)==117
before={r['id']:json.dumps(r,sort_keys=True) for r in S['resources']}
DOIS=set((r.get('doi') or '').lower() for r in VER if r.get('doi')); TIT=set(re.sub(r'\W+',' ',r['title'].lower()).strip() for r in S['resources'])
out=[]; nxt=6471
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
GL={337:'Turkish-language paper on using expanded perlite as an alternative to raw perlite aggregate in lightweight concrete and its effect on concrete properties (English gloss of the title).',
324:'Spanish-language paper on using fly ash in concrete mix proportioning as a partial substitute for cement (English gloss of the title).',
325:'Portuguese-language thesis on cement–fly ash–hydrated lime systems: hydration mechanism, microstructure and carbonation of concrete (English gloss of the title).',
326:'Portuguese-language document on high-performance concretes incorporating fly ash (English gloss of the title).',
331:'French-language paper: characterising the performance of a fibre-reinforced concrete from a bending test, part 2 — identifying an intrinsic tensile constitutive law (English gloss of the title).',
332:'French-language thesis on the high-temperature behaviour of concretes with added fibres (English gloss of the title).',
333:'German-language paper (1958) on measurements with vibrating-wire (string-frequency) gauges in mass concrete (English gloss of the title).',
334:'German-language chapter (1949, in "Talsperrenbeton", dam concrete) on cement content and strength of lean mass concrete (English gloss of the title).',
335:'German-language chapter (1949, in "Talsperrenbeton") on the causes of the large scatter in strength of lean mass concrete (English gloss of the title).',
336:'German-language chapter (1949, in "Talsperrenbeton") on producing mass concrete of uniform quality (English gloss of the title).',
340:'Indonesian-language paper on sodium-based activators for fly ash, trass and Sidoarjo mud in geopolymer concrete (English gloss of the title).',
344:'French-language thesis on early-age cracking of massive concrete structures: influence of cooling rate, construction joints and reinforcement (English gloss of the title).',
345:'French-language thesis on the influence of concrete strength and steel–concrete bond on cracking (English gloss of the title).',
346:'French-language thesis on minimum reinforcement for crack control in concrete structures (English gloss of the title).'}
KW=[(r'fly ash|cinza volante|ceniza volante|cinzas volantes','scm-flyash'),(r'slag|ggbs|ggbfs','scm-slag'),(r'fib(re|er)|fibr','concrete-fibers'),(r'uhpc|ultra-high|high[- ]performance|high[- ]strength|elevado desempenho','concrete-hpc'),(r'recycled','concrete-circular'),(r'geopolym|alkali-activated','binder-activated'),(r'pervious','concrete-pavement-pervious'),(r'self[- ]compact|self[- ]consolidat','concrete-scc'),(r'massenbeton|mass concrete|massive','mass'),(r'blended|binary|ternary','binder-blended'),(r'mix design|mix proportion|dosificaci|optimi[sz]ation of .*mix|taguchi|response surface','mix'),(r'calcined clay','scm-clay'),(r'crack|fissuration','microcracking'),(r'pavement|base or subbase','pavement'),(r'chloride|carbonation|sulfate|durab|corrosion|asr','cross-durability'),(r'strength','strength'),(r'kiln|energy|emission|life cycle|lca','cross-environment-cost'),(r'repair','concrete-repair-grout-overlay'),(r'lightweight|foam','concrete-lightweight'),(r'railway|sleeper|tower|containment|offshore|poles','apps'),(r'curing|retemper|in-place|in situ|construction|defect','field'),(r'petrograph','cross-tests-codes'),(r'glass','scm-emerging'),(r'marble|biochar|rice husk|straw ash|bentonite|tuff','scm-emerging'),(r'plant location|industry','supply')]
TOPICS={t['id'] for t in S['topics']}
def topics_for(h,title):
    tp=[h['_topic']] if h['_topic'] in TOPICS else []
    for rx,t in KW:
        if re.search(rx,title,re.I) and t not in tp: tp.append(t)
    if not tp: tp=['cross-mix']
    return tp[:5]
# ---------- (1) retry list
RES={}
for f in ('retry-c.json','retry-d.json','retry-e.json','retry-f.json'):
    if os.path.exists(PD+f):
        for x in json.load(open(PD+f)): RES.setdefault(x['title'],[]).append((f,x))
ROUTES=[f.split('.')[0] for f in ('retry-c.json','retry-d.json','retry-e.json','retry-f.json') if os.path.exists(PD+f) and json.load(open(PD+f))]
cidx={c['title']:i for i,c in enumerate(CAN) if c['status']=='retry'}
PROM={'Interracial Interaction of Aggregate-Cement Paste in Concrete':'10.1007/s11595-015-1111-z'}
import subprocess
def cr(d): return json.loads(subprocess.run(['curl','-s','-m','40','-A','CementIndexResearch/1.0','https://api.crossref.org/works/'+d],capture_output=True,text=True).stdout)['message']
XNOTE={'Type IL cement effects on prestressing strand bond':'2026-12-01: TRID View/2489961 answered HTTP 500 to the WebFetch reader; a web-search snippet of that record names PIs Robert Peterman and Parth Panchmatia (K-TRAN KSU-25-1, start 2024-07-01, expected completion 2026-05-31), the same advisors and title as R6467 (K-State MS report, PDF embargoed). Not matched, because the TRID record itself was not opened and R6467 names no project number.',
'D-Cracking Field Performance of Kansas':'2026-12-01: TRID view/1130497 answered HTTP 500 to the WebFetch reader.',
'CARBONATION IN REINFORCED CONCRETE: A BIBLIOGRAPHY':'2026-12-01: hdl.handle.net/10068/666217 timed out in the WebFetch reader.'}
PROM2={'PENGARUH PEMAKAIAN SERAT IJUK DAN FOAM-AGENT TERHADAP SIFAT MEKANIK BETON BUSA':dict(title='PENGARUH PEMAKAIAN SERAT IJUK DAN FOAM-AGENT TERHADAP SIFAT MEKANIK BETON BUSA',authors=['Erwin Rommel','Rofikatul Karimah','Putri Ayu Widyaningsih'],publisher='Universitas Muhammadiyah Malang (Prosiding SENTRA — Seminar Teknologi dan Rekayasa)',type='Conference paper',date='2019-01-10',
  url='https://web.archive.org/web/20231003215032/http://research-report.umm.ac.id/index.php/sentra/article/view/2211',doi=None,ids=dict(listedDoi='10.22219/sentra.v0i4.2211 (shown on the record; not registered at doi.org on 2026-12-01)',original='http://research-report.umm.ac.id/index.php/sentra/article/view/2211',proceedings='Prosiding SENTRA no. 4, pp. II-97–103',openalex='W2953383094'),topics=['concrete-cellular','concrete-fibers','cross-mechanics'],lang='id',
  desc='Indonesian-language conference paper on foam concrete with a foaming agent (0, 1 and 2% by weight of cement) and palm (ijuk) fibre (0 and 2%): the foaming agent lowered density, compressive and splitting tensile strength, while the fibre raised them (from the English abstract on the record).',
  access='landing_page_inspected',evidence='Retry-list lead (first seen 2026-11-27). Verified 2026-12-01: Wayback Machine copy (2023-10-03) of the UMM journal record page re-read from the box (title, three authors, issued 2019-01-10, Prosiding SENTRA no. 4, pages II-97–103, English abstract); a retry_c run on 2026-11-30 had found the same snapshot after that day\'s plan was built. The listed DOI is not registered at doi.org (handle API response 100), so the archived record page is the link. Full text not reviewed. Title not in English; description from the English abstract.')}
RLn=[]; retry_prom=[]; RMAP={}
for e in RL:
    if e['title'] in PROM:
        d=PROM[e['title']]; m=cr(d); t=m['title'][0]
        assert 'nterfacial interaction of aggregate' in t and m['author'][0]['family']=='Kong'
        au=[(a.get('given','')+' '+a.get('family','')).strip() for a in m.get('author',[])]
        r=dict(title=t,authors=au,publisher='%s (%s)'%(m.get('publisher'),(m.get('container-title') or [''])[0]),type='Paper',date=date_of(m),url='https://doi.org/'+d,doi=d,ids=dict(journal='%s %s(%s):%s'%((m.get('container-title') or [''])[0],m.get('volume',''),m.get('issue',''),m.get('page','')),openalex=e.get('openalexId'),cqvip=e.get('url')),topics=['cross-chemistry','microcracking','cross-mechanics'],lang='en',
               desc=snip(clean(m.get('abstract'))) if m.get('abstract') else 'Paper on the interfacial interaction between aggregate and cement paste in concrete, Journal of Wuhan University of Technology–Materials Science Edition (2015); content beyond bibliographic metadata not reviewed.',
               access='abstract_metadata' if m.get('abstract') else 'doi_metadata',
               evidence='Retry-list lead (first seen %s; listed under the misspelt title "Interracial Interaction of Aggregate-Cement Paste in Concrete" from a CQVIP record). Verified %s: Crossref bibliographic search (retry_e route) found DOI %s; Crossref record read — title "%s", authors Kong & Du, same journal and year (2015) as the lead, so the lead title is a typo for "Interfacial". Full text not reviewed.'%(e.get('firstSeen'),VD,d,t))
        rid=mk(r,'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(rid); RMAP['kong']=rid
        CAN[cidx[e['title']]].update(status='promoted',promotedTo=rid,promotedOn=VD,previousStatus='retry',retryResolvedOn=VD,retryResolution='promoted from the review/retry list: Crossref record found by bibliographic search (lead title misspelt)',lastTried=VD,attempts=(e.get('attempts') or 0)+1)
        continue
    if e['title'] in PROM2:
        rid=mk(PROM2[e['title']],'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(rid); RMAP['umm']=rid
        CAN[cidx[e['title']]].update(status='promoted',promotedTo=rid,promotedOn=VD,previousStatus='retry',retryResolvedOn=VD,retryResolution='promoted from the review/retry list: Wayback copy of the record page re-read 2026-12-01',lastTried=VD,attempts=(e.get('attempts') or 0)+1)
        continue
    e=dict(e); e['lastTried']=VD; e['attempts']=(e.get('attempts') or 0)+1
    lg=[]; nu_=[]
    for f,x in RES.get(e['title'],[]):
        nu_+=[u for u in (x.get('urlsTried') or []) if u not in e['urlsTried'] and u not in nu_]
        lg+=['%s: %s'%(f.split('.')[0],l) for l in (x.get('log') or [])[-4:]]
    e['urlsTried']=e['urlsTried']+nu_
    e['retryLog']=(e.get('retryLog') or [])+[VD+': '+l for l in lg[-10:]]+[VD+': re-run of '+', '.join(ROUTES)+'; no inspectable record']
    e['retryReason']=re.sub(r'still no inspectable record \(attempt \d+\)','still no inspectable record (attempt %d)'%e['attempts'],e['retryReason'])
    e['retryReason']=e['retryReason'].replace(' and 2026-11-30 via',', 2026-11-30 and 2026-12-01 via') if ' and 2026-11-30 via' in e['retryReason'] else e['retryReason'].rstrip('.')+'. Retried again 2026-12-01 (%s re-run); still unavailable.'%', '.join(ROUTES)
    for key,note in XNOTE.items():
        if key in e['title']: e['retryLog'].append(VD+': '+note); e['retryReason']=e['retryReason'].rstrip('.')+'. '+note
    e['retryOutcome']='still-unavailable'; RLn.append(e)
    c=CAN[cidx[e['title']]]
    for k in ('lastTried','attempts','urlsTried','retryLog','retryReason','retryOutcome'): c[k]=e[k]
NRP=len(retry_prom); assert NRP==2 and len(RLn)==115
RPD='%s (Kong & Du 2015, "Interfacial interaction of aggregate-cement paste in concrete": a CQVIP lead listed under a misspelt title, matched to its Crossref record) and %s (Indonesian foam-concrete/palm-fibre conference paper: Wayback copy of the record page re-read)'%(RMAP['kong'],RMAP['umm'])
# ---------- (3) discovery
import importlib.util
SEL=[r['i'] for r in json.load(open(PD+'verify01.json'))]
leads=[]; nret=0
for i in SEL:
    h=HITS[i]; v=VR[i]; m=v['meta']
    assert (v['registered'] and v['ra'] in ('Crossref','DataCite','JaLC') and (v['sim']>=0.85 or i in (103,201))) or i==337,i
    t=clean((m.get('title') or [h['title']])[0]) or h['title']
    if i in (103,201): t=h['title']   # Crossref title lacks the subtitle that OpenAlex lists (prefix checked by hand)
    d=v['doi']; cont=(m.get('container-title') or [''])[0]; pubr=m.get('publisher') or 'unknown'
    au=[(a.get('given','')+' '+a.get('family','')).strip() or a.get('name','') for a in m.get('author',[])]
    au=[a for a in au if a] or [a['author']['display_name'] for a in h.get('authorships') or []][:12] or None
    typ=TYP.get(m.get('type'),'Paper')
    if m.get('type') in ('Other','Text'): typ='Thesis' if 'dissert' in (h.get('type') or '') else 'Paper'
    if typ=='Paper' and re.search(r'\breview\b|state of the art',t,re.I): typ='Review paper'
    typ={115:'Repository deposit (Zenodo)',326:'Unpublished document (DataCite type Other)',350:'Repository deposit (TU Dortmund)'}.get(i,typ)
    dt=date_of(m) or (str(h.get('publication_year')) if h.get('publication_year') else None)
    ab=clean(m.get('abstract') or ''); src=v['ra']
    if len(ab)<80: ab=clean(oa_abs(h)); src='OpenAlex'
    lang=h.get('language') or 'en'
    if i in GL: desc=GL[i]; access='doi_metadata'
    elif len(ab)>=80 and lang=='en': desc=snip(ab); access='abstract_metadata'
    else: desc='%s%s (%s); content beyond bibliographic metadata not reviewed.'%(typ,(' in '+cont) if cont else '',(dt or 'undated')[:4]); access='doi_metadata'
    via={'search':'OpenAlex title.search query "%s"%s'%(h['_query'],''),'backward':'backward citation chase (%s)'%h['_query']}.get(h['_src'],'forward citation chase (%s)'%h['_src'].replace('forward:','cited record '))
    ev='New lead (%s discovery: %s) verified same day. %s metadata%s inspected %s; DOI registered (doi.org handle API); full text not reviewed.'%(PASS,via,v['ra'],' and %s abstract'%src if access=='abstract_metadata' else '',VD)
    if i in GL: ev+=' Title not in English; description is an English gloss of the title.'
    pub='%s (%s)'%(pubr,cont) if cont and cont not in pubr else pubr
    ids={}
    if cont: ids['journal']=('%s %s%s%s'%(cont,m.get('volume',''),'(%s)'%m['issue'] if m.get('issue') else '',':'+m['page'] if m.get('page') else '')).strip()
    if h.get('id'): ids['openalex']=h['id'].split('/')[-1]
    url='https://doi.org/'+d if d else v['landing']
    if i==337:
        ids['listedDoi']=v['listedDoi']+' (listed by OpenAlex; not registered at doi.org on 2026-12-01)'; access='landing_page_inspected'
        ev='New lead (%s discovery: %s) verified same day: DergiPark article record page read from the box (title, four authors, Politeknik Dergisi 13:159, Turkish abstract). The DOI listed by OpenAlex is not registered at doi.org, so the record page is the link. Full text not reviewed. Title/abstract not in English; description is an English gloss of the title.'%(PASS,via)
    r=dict(title=t,authors=au,publisher=pub,type=typ,date=dt,url=url,doi=d,ids=ids,topics=topics_for(h,t),lang=lang,desc=desc,access=access,evidence=ev)
    ld=dict(status='promoted',topic=h['_topic'],title=t,doi=d,year=h.get('publication_year'),authors=au,venue=cont or None,url=url,sourceApi='openalex',query=h['_query'],cited_by=h.get('cited_by_count'),notes=via,addedOn=VD,openalexId=h.get('id'),reviewedOn=VD,reviewPass=PASS)
    CAN.append(ld); rid=mk(r,'discovery-'+PASS,[len(CAN)-1]); ld.update(promotedTo=rid,promotedOn=VD); leads.append(ld)
MAN=[dict(title='The Effect of Varying Limestone Content in Cement on the Bond of 270 ksi Seven-Wire Post Tensioned Strand to Grout',authors=['Ryan Ruzycki','Pete Speier'],publisher='Deep Foundations Institute (DFI) Anchored Earth Retention Committee; hosted by ADSC: The International Association of Foundation Drilling',type='Report',date='2026-07',
  url='https://www.adsc-iafd.com/wp-content/uploads/2026/07/Report_Strand-Bond-Study-with-Varying-Limestone-Content_26-07-13.pdf',doi=None,ids=dict(pages='15'),topics=['scm-limestone','binder-blended','concrete-repair-grout-overlay','cross-tests-codes','apps'],lang='en',
  desc='Pullout tests (ASTM A981) of 0.6-in. Grade 270 seven-wire strand in neat cement grouts (w/c 0.45) with limestone contents from 1.1% (Type I/II) to 20%: mixes at 15% and 20% limestone fell below the ASTM A416 Supplement S1 acceptance value at 0.01-in. slip, bond kept rising to about 0.10-in. slip for all mixes, and the authors argue the 0.01-in. criterion is overly conservative for Type IL ground-anchor grouts.',
  access='landing_page_inspected',evidence='New lead (pass-2026-12-01 discovery: web search while retrying the KSU-25-1 Type IL strand-bond review-list lead) verified same day: the 15-page PDF was downloaded from the box and read with pdftotext (title page with DFI Anchored Earth Retention Committee and authors, abstract, introduction, results tables with test dates January 2025, conclusions). Date from the PDF metadata (created 2026-07-13) and the upload path; no report number shown. Full text skimmed, not reviewed in depth.')]
for r in MAN:
    ld=dict(status='promoted',topic='scm-limestone',title=r['title'],doi=None,year=2026,authors=r['authors'],venue='DFI / ADSC',url=r['url'],sourceApi='web search',query='"Type IL cement" prestressing strand bond K-TRAN Kansas report',notes='web search during retry of a review-list lead',addedOn=VD,reviewedOn=VD,reviewPass=PASS)
    CAN.append(ld); rid=mk(r,'discovery-'+PASS,[len(CAN)-1]); ld.update(promotedTo=rid,promotedOn=VD); leads.append(ld)
n=len(out); first,last=out[0]['id'],out[-1]['id']; ndisc=len(leads)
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
S['whatsNew'].insert(0,{'date':'Dec 1','title':'Daily pass: %d verified additions (%s–%s), %d from the review list'%(n,first,last,len(retry_prom)),'detail':'Retry list first: all 117 leads retried again (retry route sets re-run, WebFetch and web-search spot checks); %d promoted: %s; %d still unavailable. Open queue empty. Discovery on the next rotation topics (binder-international, binder-blended, guides, apps, mix, field, supply, intl, microcracking, mass, binder-portland, concrete-fibers, scm-flyash, concrete-hpc, cross-construction) with historical, de/es/fr/id/it/pt/tr and current-awareness searches plus a small citation chase: %d leads promoted (%s–%s). Also published with this update: the 2026-11-30 pass (R6172–R6470).'%(NRP,RPD,len(RLn),ndisc,out[len(retry_prom)]['id'],last)})
S['changeLog'].append({'date':VD,'entry':'Daily pass 2026-12-01: %d verified additions %s–%s. Retry list: 117 retried, %d promoted (%s), 0 rejected, %d remain. Open queue: 0. Discovery: %d leads verified the same day (Crossref/DataCite/JaLC + doi.org; 2 by record page or PDF read) and promoted, 0 to the review list, 0 rejected. Evidence: abstract-level %d, DOI metadata %d, record page/PDF read %d. No corrections to R1–R6470.'%(n,first,last,NRP,', '.join(retry_prom),len(RLn),ndisc,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'])})
S['gaps'].insert(0,'Daily pass 2026-12-01: additions are Crossref/DOI-registry verified (%d with abstracts, %d DOI metadata only) — not full-text reviewed. Non-English additions (%d) carry English title glosses only. OpenAlex anonymous `search=` answered HTTP 429, so discovery used the title.search filter only (citation-sorted), which surfaces older, well-cited work; off-topic homonym hits (geology/diagenesis \"cement\", occupational health, finance, dental/bone cement, soil stabilisation, composite laminates, mathematics \"concrete\") were excluded at screening. Review list: %d leads still not inspectable (TRID, CNKI/CQVIP, BazTech, unreachable repositories).'%(acc['abstract_metadata'],acc['doi_metadata'],sum(v for k,v in langs.items() if k!='en'),len(RLn)))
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
summ=dict(n=n,first=first,last=last,retryStart=117,retryPromoted=len(retry_prom),retryPromotedIds=retry_prom,retryRejected=0,retryNew=0,retryStill=len(RLn),retryTotal=len(RLn),retryRoutesRun=ROUTES,openQueueStart=0,discoveryLeadsChecked=ndisc,discoveryPromoted=ndisc,discoveryRetry=0,discoveryRejected=0,discoveryOpen=0,discoveryRange='%s–%s'%(out[len(retry_prom)]['id'],last),harvestHits=len(HITS),screenedOutOffTopic=len(HITS)-len(SEL),forwardChase=sum(1 for i in SEL if HITS[i]['_src'].startswith('forward')),backwardChase=sum(1 for i in SEL if HITS[i]['_src']=='backward'),access=dict(acc),types=dict(types),languages=dict(langs),topics=dict(tc.most_common()),current2026=len(cur),candStatus=dict(cs),total=len(S['resources']),topicsTotal=len(S['topics']),combinedWith='pass-2026-11-30 (R6172–R6470, 299 records) applied first, unchanged except re-check')
wj(PD+'apply-summary.json',summ,1); print(json.dumps(summ,ensure_ascii=False)[:1500])
# ---------- ledger
focus=['binder-international','binder-blended','guides','apps','mix','field','supply','intl','microcracking','mass','binder-portland','concrete-fibers','scm-flyash','concrete-hpc','cross-construction']
PQ=json.load(open('research/pass-2026-11-30/prior-queries-all.json')); PQs={tuple(x) for x in PQ}
for e_ in H['log']:
    if 'query' in e_ and e_.get('api')=='openalex title.search':
        k=[e_['topic'],e_['query'],e_.get('period'),e_.get('lang')]
        if tuple(k) not in PQs: PQ.append(k); PQs.add(tuple(k))
json.dump(PQ,open(PD+'prior-queries-all.json','w'),ensure_ascii=False)
rec=dict(id=PASS,date=VD,zone='America/Chicago',kind='daily-retry-list+discovery+lead-verification+citation-chase',focusTopics=focus+['retry list first (117 leads)'],currentAwareness='OpenAlex title.search with publication dates 2026-11-15 to 2026-12-31 (6 queries)',status='complete',
 note='Combined with the unapplied pass-2026-11-30 (applied first from its plan.json after a 2026-12-01 re-check: 215 DOIs still registered at doi.org, ROSA P/DOAJ pages spot-checked). OpenAlex anonymous search= answered HTTP 429 on 2026-12-01; all discovery queries used the title.search filter (sorted by citations; current awareness by date).',
 repositories=['OpenAlex works API (title.search filter, language and date filters, cites and openalex_id filters for the citation chase)','Crossref works API (per DOI)','doi.org handle API and RA lookup','JaLC API (one Japanese DOI)','DergiPark record page (one Turkish article)','DataCite API (fallback)','retry routes: retry_c (direct re-read, Wayback CDX, OpenAlex versions, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ API, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_f (DiVA MODS via KB URN, HAL by id)'],
 periods='All years for topical title searches; historical windows 1900–1940, 1900–1950, 1900–1960, 1900–1965, 1920–1970, 1930–1975, 1950–1980, 1960–1985, 1960–1990; current 2026-11-15 onward',languages=sorted(langs),
 apiQueries=H['log'],skippedRepeatQueries=H['skipped'],citationsFollowed=[dict(direction='forward',seedRecords=6,candidatesKept=H['fw'],recordsAddedHere=summ['forwardChase']),dict(direction='backward',candidatesKept=H['bw'],recordsAddedHere=summ['backwardChase'])],
 triage='%d harvest hits after dedupe (index/candidates by DOI and normalised title); keyword/off-topic exclusion (geology "cement", occupational health, finance, dental/bone cement, soil-cement, mathematics "concrete"), then hand screening of all remaining titles in two tranches; %d leads verified (Crossref, DataCite or JaLC + doi.org) and promoted.'%(len(HITS),ndisc),
 leadsProcessed=ndisc,retryList=dict(start=117,promoted=NRP,promotedIds=retry_prom,rejected=[],stillUnavailable=len(RLn),newlyAdded=0,total=len(RLn)),openQueue=dict(start=0,promoted=[],movedToRetry=0,rejected=[]),verifiedAdded=n,idRange='%s–%s'%(first,last),openLeadsAfterPass=0,openLeads=[],verificationStatus=dict(acc),topicsTouched=dict(tc.most_common()),corrections=[],
 gaps=['Discovery additions DOI-level/abstract-level only','Non-English titles glossed from the title only','Citation-sorted title search favours older well-cited work; abstracts mostly absent for Elsevier items','%d review-list leads still not inspectable'%len(RLn)],
 nextSteps=['Next rotation head: see nextRotationHead','Second-page (less-cited) results for the same focus topics','Retry the review list again (TRID, CNKI/CQVIP, BazTech, Latin American repositories)','Forward citation chase from the Nov 30/Dec 1 additions'],
 summary='Retry list first: %d promoted (%s), 0 rejected, %d still unavailable, 0 new. Open queue: empty. %d new leads checked the same day: %d promoted, 0 to the review list, 0 rejected, 0 open. %d verified additions %s–%s.'%(NRP,', '.join(retry_prom),len(RLn),ndisc,ndisc,n,first,last))
L['passes'].append(rec)
for t in L['topics']:
    st=tmap[t['id']]; t['resourceIds']=list(st['resourceIds']); t['resourceCount']=len(st['resourceIds'])
    add=[r['id'] for r in out if t['id'] in r['topics']]
    if add: t['verifiedAdditions']=t.get('verifiedAdditions',[])+add; t['lastTouched']=VD
    qs=[dict(tool='OpenAlex',query='title.search:'+e_['query'],period=e_.get('period'),language=e_.get('lang'),hits=e_.get('n'),date=VD,**{'pass':PASS}) for e_ in H['log'] if e_.get('topic')==t['id'] and e_.get('api')=='openalex title.search']
    if qs: t['searches']=t.get('searches',[])+qs
    if t['id'] in focus: t['passStatus']='daily_pass_2026-12-01_backfill'; t['lastDeepPass']=PASS; t['nextSteps']=['Less-cited / recent results for the same queries','Older proceedings and non-English literature','Avoid repeating 2026-11-12 to 2026-12-01 queries (see ledger)']
q=L['globalNextQueue']; moved=[x for x in q if x['topicId'] in focus]; L['globalNextQueue']=[x for x in q if x['topicId'] not in focus]+[dict(x,reason='Backfilled in pass-2026-12-01; rotate to end') for x in moved]
rec['nextRotationHead']=[x['topicId'] for x in L['globalNextQueue'][:15]]; rec['nextSteps'][0]='Next rotation head (least-recently backfilled): '+', '.join(rec['nextRotationHead'])
L['updated']=VD; L['lastDeepPass']=PASS
L['stats']=dict(topics=len(S['topics']),resourcesAtStart=NB,resourcesAfterPass=len(S['resources']),verifiedAdded=n,candidatesTotal=len(CAN),candidatesOpen=cs.get('candidate',0),candidatesPromoted=cs['promoted'],candidatesMatchedVerified=cs['matched-verified'],candidatesRejected=cs['rejected'],candidatesRetry=cs['retry'],leadsProcessedThisPass=ndisc,retryListPromotedThisPass=NRP,previous=L['stats'])
wj('research-ledger.json',L)
# ---------- index.md
md=open('index.md').read().split('\n'); assert md[1].startswith('Last updated: 2026-11-30')
md[1]='Last updated: 2026-12-01 (America/Chicago) — daily pass (%d verified additions: %d from the review list; open queue empty; no open leads), published together with the 2026-11-30 pass. Daily research index; foundational coverage, not exhaustive. Historical records and gaps below are preserved; see expansion notes for current scope.'%(n,len(retry_prom))
o=['','## 2026-12-01 — daily pass (retry list first, open queue empty, discovery + same-day lead verification)',
'Step 1 — retry list (117 leads at start): all retried again (%s re-run 2026-12-01; WebFetch spot checks of TRID and handle.net pages; a web search for the Kansas KSU-25-1 lead). %d promoted: %s. 0 rejected. %d remain (lastTried 2026-12-01, attempts +1, URLs appended).'%(', '.join(ROUTES),NRP,RPD,len(RLn)),
'Step 2 — open queue: 0 open candidates at start; nothing to process.',
'Step 3 — discovery: OpenAlex title.search on the next rotation topics (%s), historical searches (1900–1990 windows), language-filtered searches (de, es, fr, id, it, pt, tr), a current-awareness sweep (2026-11-15 onward) and a small citation chase (forward from 6 records, backward from the references of new hits). %d hits after dedupe; off-topic hits excluded at screening; %d leads verified at Crossref and doi.org the same day and promoted (%s–%s); 0 to the review list; 0 rejected; 0 open. Off-topic homonym hits were excluded at screening (geology/diagenesis, occupational health, finance, dental/bone cement, soil stabilisation, composite laminates, fly-ash trace-element chemistry, mathematics).'%(', '.join(focus),len(HITS),ndisc,out[len(retry_prom)]['id'],last),
'- Evidence (all %d additions): abstract-level %d, DOI metadata only %d, record page/PDF read %d. Nothing full-text reviewed. Non-English: %d (English title glosses). Dated 2026: %d.'%(n,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],sum(v for k,v in langs.items() if k!='en'),len(cur)),
'- Review list now %d leads (research/review-retry.md; https://xxdccole.github.io/Type1L-Index/review/).'%len(RLn),
'- Corrections to existing records: none (R1–R6470 byte-identical).','','### New verified resources (2026-12-01)']
for r in out:
    o.append(' | '.join([r['id'],','.join(r['topics']),r['title'],r['publisher'] or 'unknown',r['type'],r['date'] or 'undated',r['url']]))
    au=', '.join(a for a in (r['authors'] or []) if a) if r.get('authors') else 'unknown'
    o.append('  Note: Authors: %s. %s Access: %s. %s'%(au,r['description'],r['access'],r['evidenceNote']))
o+=['','### Open leads (2026-12-01)','- none','','### Added to the review list (2026-12-01)','- none']
open('index.md.tmp','w').write('\n'.join(md).rstrip('\n')+'\n'+'\n'.join(o)+'\n'); os.replace('index.md.tmp','index.md')
pg=[[r['id'],r['title'],r['publisher'] or '',r['type'],r['date'] or '',','.join(r['topics']),r['url']] for r in out]
json.dump(dict(rows=pg,news=S['whatsNew'][0],change=S['changeLog'][-1],gap=S['gaps'][0],total=len(S['resources']),summary=summ),open(PD+'page-d1201.json','w'),ensure_ascii=False,indent=0)
print('done',first,last,len(S['resources']))
