"""pass-2026-12-11 apply (copied from pass-2026-12-10/apply10.py; same logic) on top of the published 2026-12-10 state (R1–R8031, R428 retired).
(1) retry list (86 leads): retry_c/d/e/g/h re-run 2026-12-11 (OpenAlex calls skipped, credit budget kept for discovery) + new hand-checked routes
(web search per hard lead; journal OJS pages; Neliti; Italian legal-deposit thesis repository + UNIVPM IRIS; RRAAE Ecuador; RiuNet OAI-PMH; Taiwan GPI/IOT; SLiMS OPAC; NCSU via WebFetch) -> prom11.py promotions;
(2) open queue empty; (3) discovery = today's harvest (hits11new.json; verify11-new.json; screen-excl-new.json) plus manual leads (manual11-hits.json: one ACI DOI; and one manual record:
the Taiwan IOT pervious-concrete report part 1/2, found while resolving the part 2/2 retry lead). Atomic writes."""
import json,os,re,collections,html,sys,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
os.chdir(os.environ.get('W','/workspace/type1l-index')); VD='2026-12-11'; PASS='pass-2026-12-11'; PD='research/pass-2026-12-11/'
GL3={}; EN3=set(); EXTRA_EXCL3={}
from gl11 import GL11 as GL9, LANG11 as LANG9
import prom11 as prom09
S=json.load(open('site-data.json')); L=json.load(open('research-ledger.json')); N=json.load(open('research/resource-notes.json'))
VER=[json.loads(l) for l in open('research/portable/verified-sources.jsonl')]
CAN=[json.loads(l) for l in open('research/portable/candidates.jsonl')]
RL=[json.loads(l) for l in open('research/review-retry.jsonl')]
H3=dict(hits=[],log=[],skipped=[],fw=0,bw=0); H9=json.load(open(PD+'hits11new.json')); NH9=len(H9['hits']); MH=json.load(open(PD+'manual11-hits.json')); H9['hits']+=MH
VR3={}; VR9={r['i']:r for r in json.load(open(PD+'verify11-new.json'))}; VR9.update({NH9+r['i']:dict(r,i=NH9+r['i']) for r in json.load(open(PD+'manual11-verify.json'))})
EX3=dict(excluded=[],reasons={}); EX9=json.load(open(PD+'screen-excl-new.json'))
NB=len(S['resources']); assert NB==8030 and S['resources'][-1]['id']=='R8031' and S['lastUpdated']=='2026-12-10'
assert sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate'))==0 and len(RL)==86
before={r['id']:json.dumps(r,sort_keys=True) for r in S['resources']}
def nt(t): return re.sub(r'\W+',' ',(t or '').lower()).strip()
DOIS=set((r.get('doi') or '').lower() for r in VER if r.get('doi')); TIT={nt(r['title']):r['id'] for r in S['resources']}
URLS=set(r['url'].rstrip('/').lower() for r in S['resources'])
out=[]; nxt=8032
def mk(r,origin,cidx=None):
    global nxt
    assert (r.get('doi') or '').lower() not in DOIS or not r.get('doi'), r['doi']
    assert nt(r['title']) not in TIT, r['title']
    assert r['url'].rstrip('/').lower() not in URLS, r['url']
    rid='R%d'%nxt; nxt+=1
    S['resources'].append({'id':rid,'title':r['title'],'publisher':r['publisher'],'type':r['type'],'date':r['date'],'url':r['url'],'topics':list(r['topics'])})
    out.append(dict(id=rid,status='verified',title=r['title'],authors=r.get('authors'),publisher=r['publisher'],type=r['type'],date=r['date'],url=r['url'],doi=r.get('doi'),identifiers=r.get('ids') or {},topics=list(r['topics']),geography=None,language=r.get('lang','en'),description=r['desc'],access=r['access'],evidenceNote=r['evidence'],edition=None,rights=None,version=None,verifiedOn=VD,provenance=PASS,origin=origin,promotedFromCandidate=True,candidateIndex=cidx,added=VD))
    N[rid]=r['evidence']; DOIS.add((r.get('doi') or '').lower()); TIT[nt(r['title'])]=rid; URLS.add(r['url'].rstrip('/').lower()); return rid
def clean(s): s=re.sub(r'<[^>]+>',' ',html.unescape(s or '')); s=re.sub(r'\s+',' ',s).strip(); return re.sub(r'^(abstract|summary)[:.\s]+','',s,flags=re.I)
def snip(s,n=320):
    if len(s)<=n: return s
    c=s[:n].rsplit(' ',1)[0]; return c.rstrip(',;:')+'…'
def oa_abs(w):
    ii=w.get('abstract_inverted_index')
    if not ii: return ''
    pos=sorted((p,k) for k,v in ii.items() for p in v); return ' '.join(k for _,k in pos)
def date_of(m):
    for k in ('published-print','published-online','issued','published','approved'):
        dp=((m.get(k) or {}).get('date-parts') or [[None]])[0]
        if dp and dp[0]: return '-'.join(('%02d'%x if i else str(x)) for i,x in enumerate(dp) if x)
    return None
TYP={'journal-article':'Paper','JournalArticle':'Paper','edited-book':'Book','book':'Book','monograph':'Book','dissertation':'Thesis','Dissertation':'Thesis','book-chapter':'Book chapter','standard':'Standard','posted-content':'Preprint','proceedings-article':'Conference paper','report':'Report','reference-entry':'Book chapter','book-section':'Book chapter','book-part':'Book chapter'}
exec(open(HERE+'/apply09_kw.py').read())
TOPICS={t['id'] for t in S['topics']}; TNAME={t['id']:(t.get('name') or t.get('title')) for t in S['topics']}
def topics_for(qt,title,base=None):
    tp=list(base or ([qt] if qt in TOPICS else []))
    for rx,t in KWX+KW:
        if len(tp)>=5: break
        if re.search(rx,title,re.I) and t not in tp and t in TOPICS: tp.append(t)
    if not tp: tp=['cross-mix']
    return tp[:5]
OANOTE='OpenAlex: skipped on 2026-12-11 (OpenAlex meters anonymous use at 1,000 credits/day; the budget was kept for discovery; the same OpenAlex routes found nothing for this lead on 2026-12-02 and 2026-12-03)'
# ---------- (1) retry list
RES={}
RF=('retry-c.json','retry-d.json','retry-e.json','retry-g.json','retry-h.json')
for f in RF:
    if os.path.exists(PD+f):
        for x in json.load(open(PD+f)): RES.setdefault(x['title'],[]).append((f,x))
ROUTES=[f.split('.')[0] for f in RF if os.path.exists(PD+f) and json.load(open(PD+f))]
cidx={c['title']:i for i,c in enumerate(CAN) if c['status']=='retry'}
XNOTE={
'Influence of Al 2 O 3 nanoparticles on the compressive strength and workability of blended concrete':'2026-12-11: a web search again found only ResearchGate, Scribd and Google Scholar-cache copies (aggregator/document-sharing copies, not counted as inspection); the publisher hosts (jofamericanscience.org, americanscience.org) did not answer from the box (HTTP 000).',
'An investigation on the scope and applications of recycled aggregates in the Hong Kong construction industry':'2026-12-11: the PolyU research portal (research.polyu.edu.hk) answered HTTP 403 to both the box and the WebFetch reader; not bypassed. The IRA handle item stays withdrawn (2026-12-10 note).',
'A review of the current Australian standard test for shrinkage of modern concretes and its relevance in concrete specifications':'2026-12-11: the Monash research-portal record answered HTTP 403 to both the box and the WebFetch reader; not bypassed.',
'X-ray diffraction studies on the transformation of kaolinite into metakaolin: I. Variability of interlayer spacings':'2026-12-11: the Mineralogical Society of America PDF host (minsocam.org) did not answer from the box (HTTP 000); GeoScienceWorld unchanged.',
'Lime-pozzolan-cement grouts and their structural effects on composite masonry walls':'2026-12-11: a web search found no Lirias or other public record of this item; it found related ACI papers — 10.14359/12721 (sulfate resistance of lime-pozzolan-cement grouts, already indexed) and 10.14359/10556 (lime-pozzolan-cement binders, ACI SP-199, added today as a separate discovery record). Neither is this lead, which stays on the list.',
'Influenţa coroziunii elementelor din beton asupra stabilităţii construcţiilor':'2026-12-11: ibn.idsi.md answered HTTP 403 (Cloudflare challenge) to the box; not bypassed.',
'Deneysel Sonuçların Analizinde Yapay Sinir Ağları Kullanımı Ve Beton Dayanım Testi İçin Bir Uygulama':'2026-12-11: acikerisim.ticaret.edu.tr did not answer from the box (HTTP 000) and timed out for the WebFetch reader.',
'KARAKTERISTIK BETON BUSA YANG MENGALAMI BEBAN TEKAN':'2026-12-11: the PNJ proceedings (jurnal.pnj.ac.id) article and download paths redirect to a login page; a web search found only a university-library catalogue entry with the title alone (not enough to verify authors or date).',
'THE NEW CONCRETE STANDARDS - GETTING STARTED - AN INTRODUCTORY GUIDE TO THE NEW STANDARDS FOR CONCRETE BS EN 206-1 AND BS 8500':'2026-12-11: a web search found only a TRID record (TLS failure from the box) and a Scribd copy (document-sharing site, not used).',
'Duracem Evaluation for Kansas Paving Applications':'2026-12-11: rip.trb.org/View/2026344 still drops the connection (box: TLS failure; WebFetch reader: connection dropped).',
'Type IL cement effects on prestressing strand bond (K-TRAN KSU-25-1, active)':'2026-12-11: rip.trb.org/View/2489961 dropped the connection for the WebFetch reader and failed TLS from the box. A web search again shows the K-State thesis of the same title (already in the index); the project record itself stays on the list.',
'纤维增强复合材料(FRP)约束混凝土矩形柱应力-应变关系的研究':'2026-12-11: the journal magtech host (manu25.magtech.com.cn) did not answer from the box (HTTP 000).',
}
XURL={
'Influence of Al 2 O 3 nanoparticles on the compressive strength and workability of blended concrete':['http://www.jofamericanscience.org/'],
'An investigation on the scope and applications of recycled aggregates in the Hong Kong construction industry':['https://research.polyu.edu.hk/'],
'Influenţa coroziunii elementelor din beton asupra stabilităţii construcţiilor':['https://ibn.idsi.md/vizualizare_articol/111617'],
'Duracem Evaluation for Kansas Paving Applications':['https://rip.trb.org/View/2026344'],
'Type IL cement effects on prestressing strand bond (K-TRAN KSU-25-1, active)':['https://rip.trb.org/View/2489961'],
}
TRIDNOTE='2026-12-11: TRID (trid.trb.org) and RIP (rip.trb.org) still fail the TLS connection from the box and drop the connection for the WebFetch reader.'
RLn=[]; retry_prom=[]; RMAP={}; PROM={}
for e in RL:
    r=prom09.build(e)
    if r:
        PROM[e['title']]=r; rid=mk(r,'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(rid); RMAP[e['title']]=rid
        CAN[cidx[e['title']]].update(status='promoted',promotedTo=rid,promotedOn=VD,previousStatus='retry',retryResolvedOn=VD,retryResolution=r['_resolution'],lastTried=VD,attempts=(e.get('attempts') or 0)+1)
        continue
    e=dict(e); e['lastTried']=VD; e['attempts']=(e.get('attempts') or 0)+1
    lg=[]; nu_=[]
    for f,x in RES.get(e['title'],[]):
        nu_+=[u for u in (x.get('urlsTried') or []) if u not in e['urlsTried'] and u not in nu_ and 'api.openalex.org' not in u]
        for l in (x.get('log') or [])[-5:]:
            l2=OANOTE if l.lower().startswith('openalex') else l
            if '%s: %s'%(f.split('.')[0],l2) not in lg: lg.append('%s: %s'%(f.split('.')[0],l2))
    e['urlsTried']=e['urlsTried']+nu_+[u for u in XURL.get(e['title'],[]) if u not in e['urlsTried'] and u not in nu_]
    e['retryLog']=(e.get('retryLog') or [])+[VD+': '+l for l in lg[-14:]]+[VD+': re-run of '+', '.join(ROUTES)+' (OpenAlex calls skipped, credit budget)'+(' plus a web search for alternative records' if e['title'] in XNOTE else '')+'; no inspectable record']
    e['retryReason']=re.sub(r'still no inspectable record \(attempt \d+\)','still no inspectable record (attempt %d)'%e['attempts'],e['retryReason'])
    _o='and on 2026-12-10 again (same routes, OpenAlex skipped) plus a web search for alternative records; still'
    if _o in e['retryReason']: e['retryReason']=e['retryReason'].replace(_o,'and on 2026-12-10 (same routes, OpenAlex skipped, plus a web search for alternative records) and 2026-12-11 again (same routes, OpenAlex skipped); still')
    else: e['retryReason']=e['retryReason'].rstrip('.')+'. Retried again 2026-12-11 (%s re-run; OpenAlex skipped); still unavailable.'%', '.join(ROUTES)
    for key,note in XNOTE.items():
        if e['title']==key: e['retryLog'].append(note); e['retryReason']=e['retryReason'].rstrip('.')+'. '+note
    if 'trid.trb.org' in (e.get('url') or '') and TRIDNOTE not in e['retryLog']: e['retryLog'].append(TRIDNOTE)
    e['retryOutcome']='still-unavailable'; RLn.append(e)
    c=CAN[cidx[e['title']]]
    for k in ('lastTried','attempts','urlsTried','retryLog','retryReason','retryOutcome'): c[k]=e[k]
NRP=len(retry_prom); assert NRP+len(RLn)==86
RPD='; '.join('%s (%s)'%(rid,PROM[t]['_short']) for t,rid in RMAP.items()) or 'none'
# ---------- (3) discovery
SPECIAL=json.load(open(PD+'special11.json')) if os.path.exists(PD+'special11.json') else {}   # manual verifications / dispositions keyed "3:i" or "9:i"
leads=[]; dup_rej=[]; moved=[]; manual=[]
def disc(tag,i,h,v):
    key='%s:%d'%(tag,i); sp=SPECIAL.get(key)
    m=(v or {}).get('meta') or {}
    okv=v and v['registered'] and v['ra'] in ('Crossref','DataCite') and v['sim']>=0.85
    d=(v or {}).get('doi') or h['doi'].replace('https://doi.org/','')
    if sp and sp.get('action')=='retry' or (not okv and not sp):
        moved.append((tag,i,h,v,(sp or {}).get('why') or 'DOI metadata could not be retrieved today (registered=%s, agency=%s)'%((v or {}).get('registered'),(v or {}).get('agency') or (v or {}).get('ra')))); return
    if sp and sp.get('action')=='reject': dup_rej.append((tag,i,h,sp['why'])); return
    t=clean((m.get('title') or [h['title']])[0]) or h['title']
    if m.get('subtitle') and m['subtitle'][0] and nt(m['subtitle'][0]) not in nt(t) and len(t)<60: t=t+': '+clean(m['subtitle'][0])
    if sp and sp.get('title'): t=sp['title']
    cont=html.unescape((m.get('container-title') or [''])[0]); pubr=html.unescape(m.get('publisher') or 'unknown')
    au=[(a.get('given','')+' '+a.get('family','')).strip() or a.get('name','') for a in m.get('author',[])]
    au=[a for a in au if a] or [a['author']['display_name'] for a in h.get('authorships') or []][:12] or None
    typ=TYP.get(m.get('type'),'Paper')
    if m.get('type') in ('Other','Text'): typ='Thesis' if 'dissert' in (h.get('type') or '') else 'Paper'
    if (h.get('type') or '')=='dissertation' or m.get('type')=='dissertation': typ='Thesis'
    if typ=='Paper' and re.search(r'\breview\b|state of the art|state-of-the-art',t,re.I): typ='Review paper'
    dt=date_of(m) or (str(h.get('publication_year')) if h.get('publication_year') else None)
    datenote=''
    if dt and dt.startswith('1900') and typ=='Standard': dt=None; datenote=' Crossref gives 1900 (a placeholder for this continuously revised ASTM standard), so the date is left unknown.'
    ab=clean(m.get('abstract') or ''); src=v['ra'] if v else 'Crossref'
    if len(ab)<80: ab=clean(oa_abs(h)); src='OpenAlex'
    gl=(GL3 if tag=='3' else GL9).get(i)
    lang=(LANG9.get(i) if tag=='9' else None) or ('en' if (tag=='3' and i in EN3) else (h.get('language') or 'en'))
    if gl: desc=gl; access='doi_metadata'
    elif len(ab)>=80 and lang=='en': desc=snip(ab); access='abstract_metadata'
    else: desc='%s%s (%s); content beyond bibliographic metadata not reviewed.'%(typ,(' in '+cont) if cont else '',(dt or 'undated')[:4]); access='doi_metadata'
    if tag=='3': api='OpenAlex title.search'
    else: api='OpenAlex title.search' if (h['_topic']=='current-2026' or h['_src'].startswith('forward')) else 'Crossref query.bibliographic'
    via={'search':'%s query "%s"'%(api,h['_query']),'manual':h['_query'],'backward':'backward citation chase (%s)'%h['_query']}.get(h['_src'],'forward citation chase (%s)'%h['_src'].replace('forward:','cited record '))
    if tag=='3': via='first harvested 2026-12-03 in an unpublished pass: '+via
    ev='New lead (%s discovery: %s) verified %s. %s metadata%s inspected %s; DOI registered (doi.org handle API); full text not reviewed.'%(PASS,via,'on '+VD if tag=='3' else 'same day',src if src!='OpenAlex' else v['ra'],' and %s abstract'%src if access=='abstract_metadata' else '',VD)
    if gl: ev+=' Title not in English; description is an English gloss of the title.'
    ev+=datenote
    pub='%s (%s)'%(pubr,cont) if cont and cont not in pubr else pubr
    ids={}
    if cont: ids['journal']=('%s %s%s%s'%(cont,m.get('volume',''),'(%s)'%m['issue'] if m.get('issue') else '',':'+m['page'] if m.get('page') else '')).strip()
    if h.get('id'): ids['openalex']=h['id'].split('/')[-1]
    url='https://doi.org/'+d
    if sp:
        au=sp.get('authors',au); pub=sp.get('publisher',pub); typ=sp.get('type',typ); dt=sp.get('date',dt); url=sp.get('url',url); desc=sp.get('desc',desc); access=sp.get('access',access); lang=sp.get('lang',lang)
        if sp.get('evidence'): ev='New lead (%s discovery: %s) verified %s: %s'%(PASS,via,'on '+VD if tag=='3' else 'same day',sp['evidence'])
        if 'doi' in sp: d=sp['doi']
        ids.update(sp.get('ids') or {}); manual.append(key)
    if nt(t) in TIT: dup_rej.append((tag,i,h,'duplicate of existing record %s (same normalised title)'%TIT[nt(t)])); return
    tps=topics_for(h['_topic'],t)
    if h['_src']!='search':   # citation-chase hits: title keywords first, the seed/source topic only as a fallback
        kwt=[x for x in topics_for('',t) if x!='cross-mix' or re.search(r'superplasticizer|admixture|retard|rheolog|grading|aggregate',t,re.I)]
        tps=kwt or ([h['_topic']] if h['_topic'] in TOPICS else ['cross-mix'])
    if sp and sp.get('topics'): tps=sp['topics']
    r=dict(title=t,authors=au,publisher=pub,type=typ,date=dt,url=url,doi=d,ids=ids,topics=tps,lang=lang,desc=desc,access=access,evidence=ev)
    ld=dict(status='promoted',topic=h['_topic'],title=t,doi=d,year=h.get('publication_year'),authors=au,venue=cont or None,url=url,sourceApi='openalex' if 'OpenAlex' in api else 'crossref',query=h['_query'],cited_by=h.get('cited_by_count'),notes=via,addedOn=('2026-12-03' if tag=='3' else VD),openalexId=h.get('id'),reviewedOn=VD,reviewPass=PASS)
    CAN.append(ld); rid=mk(r,'discovery-'+PASS,[len(CAN)-1]); ld.update(promotedTo=rid,promotedOn=VD); leads.append(ld)
EXS3=set(EX3['excluded'])|set(EXTRA_EXCL3); EXS9=set(EX9['excluded'])
for i,h in enumerate(H3['hits']):
    if i in EXS3: continue
    disc('3',i,h,VR3.get(i))
for i,h in enumerate(H9['hits']):
    if i in EXS9: continue
    disc('9',i,h,VR9.get(i))
# manual discovery record found while resolving a retry lead (Taiwan IOT pervious-concrete report part 2/2): the companion part 1/2
MAN=[dict(title='透水混凝土應用在港灣構造物設施與公路路面成效評估之研究(1/2)',authors=['張道光 et al. (張道光等)'],
  publisher='Institute of Transportation, Ministry of Transportation and Communications (交通部運輸研究所), Taiwan — Harbor and Marine Technology Center',type='Report',date='2010-05',url='https://www.iot.gov.tw/zh_tw/archive/pub/reports/-39932725',doi=None,
  ids=dict(isbn='9789860237016',gpn='1009901784',gpi='https://gpi.culture.tw/books/1009901784',englishTitle='Perforance Evaluation on Highway Pavement and Harbor and Marine Utilities by Applying Pervious Concrete (1/2) [sic, as printed on GPI]',pages='214',file='B0994060.pdf (listed on the IOT page; not opened)'),
  topics=['concrete-pavement-pervious','pavement','dot','field'],lang='zh',access='abstract_metadata',
  desc='Chinese-language government research report (Taiwan Institute of Transportation, May 2010; part 1 of 2, English title "Performance evaluation on highway pavement and harbor and marine utilities by applying pervious concrete (1/2)"): planning workshops for trial pervious-concrete road and breakwater pavings and for a draft material and construction specification, a review of 10 pervious-concrete application cases, and a field clogging test in which simulated 20-year dust (fly ash) loading partly blocked the pores and cut in-place infiltration by up to about 30% at some points while the parking area stayed well above the 400 ml/15 s norm.',
  evidence='New lead (pass-2026-12-11 discovery: found while resolving the part 2/2 retry lead via a web search) verified same day: the Institute of Transportation publications page and the Taiwan Government Publications Information (GPI) record were read from the box (title, English title, authors "張道光等", publisher, May 2010, 214 pp., ISBN 9789860237016, GPN 1009901784, keywords and abstract). The report PDF was not opened; the description follows the official abstract.')]
for r in MAN:
    ld=dict(status='promoted',topic=r['topics'][0],title=r['title'],doi=None,year=2010,authors=r['authors'],venue=None,url=r['url'],sourceApi='web-search+iot.gov.tw+gpi.culture.tw',query='resolving retry lead: Taiwan IOT pervious-concrete report (2/2)',cited_by=None,notes='manual discovery record (companion volume of a retry-list promotion)',addedOn=VD,openalexId=None,reviewedOn=VD,reviewPass=PASS)
    CAN.append(ld); rid=mk(r,'discovery-'+PASS,[len(CAN)-1]); ld.update(promotedTo=rid,promotedOn=VD); leads.append(ld); manual.append('manual:'+rid)
# screening rejections recorded as candidates (status rejected) so the dedupe sets know them
nrej_screen=0
for tag,H,EXS,REA in (('3',H3,EXS3,dict(EX3['reasons'],**{str(k):v for k,v in EXTRA_EXCL3.items()})),('9',H9,EXS9,EX9['reasons'])):
    for i in sorted(EXS):
        h=H['hits'][i]; CAN.append(dict(status='rejected',topic=h['_topic'],title=h['title'],doi=(h.get('doi') or '').replace('https://doi.org/','') or None,year=h.get('publication_year'),url=h.get('doi'),sourceApi='openalex' if tag=='3' or h['_topic']=='current-2026' else 'crossref',query=h['_query'],notes='hand screening %s'%('2026-12-03 (unpublished pass), confirmed 2026-12-09' if tag=='3' else VD),rejectReason=REA.get(str(i)),addedOn=('2026-12-03' if tag=='3' else VD),reviewedOn=VD,reviewPass=PASS)); nrej_screen+=1
for tag,i,h,why in dup_rej:
    CAN.append(dict(status='rejected',topic=h['_topic'],title=h['title'],doi=(h.get('doi') or '').replace('https://doi.org/','') or None,year=h.get('publication_year'),url=h.get('doi'),query=h['_query'],rejectReason=why,addedOn=('2026-12-03' if tag=='3' else VD),reviewedOn=VD,reviewPass=PASS))
newretry=[]
for tag,i,h,v,why in moved:
    d=h['doi'].replace('https://doi.org/',''); qt=h['_topic'] if h['_topic'] in TOPICS else topics_for('',h['title'])[0]
    au=[a['author']['display_name'] for a in h.get('authorships') or []][:8]
    e=dict(status='retry',title=h['title'],authors=au,venue=((h.get('primary_location') or {}).get('source') or {}).get('display_name'),year=h.get('publication_year'),doi=d,url='https://doi.org/'+d,openalexId=h.get('id'),reviewTopic=qt,reviewTopicName=TNAME.get(qt),firstSeen=('2026-12-03' if tag=='3' else VD),lastTried=VD,attempts=1,
      urlsTried=['https://doi.org/api/handles/'+d,'https://api.crossref.org/works/'+d,'https://api.datacite.org/dois/'+d,'https://doi.org/ra/'+d],
      retryReason='On-topic title (%s); %s discovery hit (%s); named author(s) %s; dated %s. Unavailable: %s. Checked 2026-12-11; still no inspectable record (attempt 1).'%(TNAME.get(qt),'2026-12-11',h['_query'],', '.join(au[:3]) or 'unknown',h.get('publication_year') or 'n.d.',why),
      retryLog=[VD+': '+why],retryOutcome='still-unavailable',bestUrl='https://doi.org/'+d,topic=qt,sourceApi='openalex' if tag=='3' else 'crossref',query=h['_query'],addedOn=('2026-12-03' if tag=='3' else VD),reviewedOn=VD,reviewPass=PASS)
    CAN.append(e); RLn.append(e); newretry.append(e)
n=len(out); first,last=out[0]['id'],out[-1]['id']; ndisc=len(leads)
F3=[]
F9=['concrete-scc','concrete-architectural','concrete-pavement-pervious','concrete-precast-insitu-print','concrete-circular','concrete-repair-grout-overlay','standards','dot','carbon','fresh','strength','durability','scm','pavement','scm-clay']
focus=F3+F9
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
dois=[(r.get('doi') or '').lower() for r in VER+out if r.get('doi')]; assert len(dois)==len(set(dois))
acc=collections.Counter(r['access'] for r in out); tc=collections.Counter(t for r in out for t in r['topics']); langs=collections.Counter(r['language'] for r in out)
types=collections.Counter(r['type'] for r in out); cur=[r for r in out if (r['date'] or '')>='2026']
d3=sum(1 for l in leads if l['addedOn']=='2026-12-03'); d9=ndisc-d3
DR='%s–%s'%(out[NRP]['id'],last)
nre=len(dup_rej); nmv=len(moved)
S['lastUpdated']=VD
acc2=collections.Counter(r['access'] for r in out[:NRP])
S['whatsNew'].insert(0,{'date':'Dec 11','title':'Daily pass: %d verified additions (%s–%s), %d from the review list'%(n,first,last,NRP),'detail':'Retry list first: all 86 leads retried again (retry route sets re-run with OpenAlex skipped, plus web searches for alternative records on the hard leads); %d promoted from newly found public records — an NC State repository record (Wylfa creep, SMiRT-3 1975), three Indonesian journal records (one PDF opened), two Ecuadorian thesis records (RRAAE), two Universitat Politècnica de València theses (RiuNet OAI-PMH), an Italian doctoral thesis (legal-deposit repository and UNIVPM IRIS), an Indonesian library catalogue record, and a Taiwan Institute of Transportation report: %s; %d still unavailable. Open queue empty. Discovery on the next %d rotation topics (Crossref topical, historical and non-English searches; OpenAlex current awareness and forward chase; Crossref backward chase): %d leads promoted (%s), %d rejected as duplicates, %d added to the review list.'%(NRP,('%s–%s'%(retry_prom[0],retry_prom[-1]) if len(retry_prom)>1 else ', '.join(retry_prom) or 'none'),len(RLn)-nmv,len(focus),ndisc,DR,nre,nmv)})
S['changeLog'].append({'date':VD,'entry':'Daily pass 2026-12-11: %d verified additions %s–%s. Retry list: 86 retried, %d promoted (%s), 0 rejected, %d remain. Open queue: 0. Discovery: %d leads verified (Crossref/DataCite + doi.org, plus %d manual verification records) and promoted, %d moved to the review list, %d rejected as duplicates; %d screened out at hand screening (off-topic homonyms). Evidence: abstract-level %d, DOI metadata %d, record page read %d, open full text or PDF opened %d. No corrections to R1–R8031.'%(n,first,last,NRP,'%s–%s'%(retry_prom[0],retry_prom[-1]) if retry_prom else 'none',len(RLn)-nmv,ndisc,len(manual),nmv,nre,nrej_screen,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],acc['open_full_text_inspected']+acc['public_pdf_or_page'])})
S['gaps'].insert(0,'Daily pass 2026-12-11: discovery additions are Crossref/DOI-registry verified (%d with abstracts, %d DOI metadata only), not full-text reviewed; the %d retry-list promotions were read on public record pages (NC State repository, journal OJS pages, Neliti, RRAAE, RiuNet OAI-PMH, Italian legal-deposit thesis repository and IRIS, Taiwan GPI and IOT, a SLiMS library catalogue), and one Indonesian journal PDF was opened. Non-English additions (%d) mostly carry English title glosses. OpenAlex meters anonymous use (1,000 credits/day), so topical, historical and language queries again ran on Crossref (title-word match, citation-ranked; no language filter). Off-topic homonym hits (an information-systems "concrete" data paper, pack cementation of steel, microbial soil cementation) were excluded at screening. Review list: %d leads still not inspectable (TRID/RIP, CQVIP/CNKI, repositories answering HTTP 403 or not at all).'%(acc['abstract_metadata'],acc['doi_metadata'],NRP,sum(v for k,v in langs.items() if k!='en'),len(RLn)))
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
summ=dict(n=n,first=first,last=last,retryStart=86,retryPromoted=NRP,retryPromotedIds=retry_prom,retryRejected=0,retryNew=nmv,retryStill=len(RLn)-nmv,retryTotal=len(RLn),retryRoutesRun=ROUTES,openQueueStart=0,discoveryLeadsChecked=ndisc+nmv+nre,discoveryPromoted=ndisc,discoveryPromotedFromDec3=d3,discoveryPromotedToday=d9,discoveryRetry=nmv,discoveryRejected=nre,discoveryRejectedDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,w in dup_rej],discoveryRetryDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,v,w in moved],discoveryOpen=0,discoveryRange=DR,manualVerifications=manual,
  harvestHitsDec3=len(H3['hits']),harvestHitsToday=len(H9['hits']),screenedOutDec3=len(EXS3),screenedOutToday=len(EXS9),forwardChase=sum(1 for l in leads if 'forward citation' in l['notes']),backwardChase=sum(1 for l in leads if 'backward citation' in l['notes']),access=dict(acc),types=dict(types),languages=dict(langs),topics=dict(tc.most_common()),current2026=len(cur),candStatus=dict(cs),total=len(S['resources']),topicsTotal=len(S['topics']))
wj(PD+'apply-summary.json',summ,1); print(json.dumps({k:v for k,v in summ.items() if 'Detail' not in k},ensure_ascii=False)[:2500])
# ---------- ledger
PQ=json.load(open(PD+'prior-queries-all.json')); PQs={tuple(x) for x in PQ}
for e_ in H3['log']+H9['log']:
    if 'query' in e_ and e_.get('api') in ('openalex title.search','crossref query.bibliographic'):
        k=[e_['topic'],e_['query'],e_.get('period'),e_.get('lang')]
        if tuple(k) not in PQs: PQ.append(k); PQs.add(tuple(k))
json.dump(PQ,open(PD+'prior-queries-all.json','w'),ensure_ascii=False)
log3=[]
rec=dict(id=PASS,date=VD,zone='America/Chicago',kind='daily-retry-list+discovery+lead-verification+citation-chase',focusTopics=focus+['retry list first (86 leads)'],currentAwareness='OpenAlex title.search with publication dates 2026-12-09 to 2026-12-31 (10 queries)',status='complete',
 note='Retry list first (86 leads): retry_c/d/e/g/h re-run with OpenAlex calls skipped (anonymous credit budget kept for discovery), then web searches on the hard leads for alternative public records, which found 11 inspectable records (prom11.py) and one companion report (manual record). Discovery: Crossref works API (query.bibliographic, 40 rows, kept only when every significant query word is in the title, ranked by Crossref citation count, up to 3 per query) for topical, historical and language queries; OpenAlex for current awareness and the forward chase. Queries were checked against prior-queries-all.json before the run and exact repeats replaced (%d skipped at run time).'%len(H9['skipped']),
 repositories=['Crossref works API (query.bibliographic discovery with date filters; per-DOI verification; reference lists for the backward chase)','OpenAlex works API (current-awareness title.search from 2026-12-09; cites: forward chase)','doi.org handle API and RA lookup','DataCite API (fallback)','web search (alternative public records for retry leads)','NC State repository record via the WebFetch reader (the box got a bot-check page, not bypassed)','Jurnal Sipil Statik OJS (ejournal.unsrat.ac.id)','Progress in Civil Engineering Journal OJS + PDF (journal.umsu.ac.id)','Neliti record page','tesidottorato.depositolegale.it + UNIVPM IRIS','RRAAE (Ecuadorian repository network) record pages','RiuNet DSpace OAI-PMH endpoint (the HTML pages gave a bot check, not bypassed)','Taiwan GPI (gpi.culture.tw) and Institute of Transportation publication pages','UMA SLiMS OPAC record','retry routes: retry_c (direct re-read, Wayback CDX, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite, Europe PMC), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_g (Crossref container-title, Semantic Scholar match), retry_h (BazTech record path, SUDOC SRU, Wikidata); OpenAlex routes skipped','WebFetch spot checks (RIP, Monash and PolyU research portals, NC State, ticaret.edu.tr)'],
 periods='All years for topical searches; historical windows 1880–1930, 1880–1950, 1900–1940/1950, 1905–1935, 1915–1960, 1920–1965/1975/1980, 1930–1975/1985, 1940–1990, 1945–1990, 1950–1990, 1970–1999; current 2026-12-09 onward',languages=sorted(langs),
 apiQueries=H9['log'],skippedRepeatQueries=H9['skipped'],citationsFollowed=[dict(direction='forward',date=VD,seeds=8,candidatesKept=H9['fw']),dict(direction='backward',date=VD,candidatesKept=H9['bw']),dict(recordsAddedHere=dict(forward=summ['forwardChase'],backward=summ['backwardChase'])),dict(direction='companion',date=VD,note='Taiwan IOT pervious-concrete report (2/2) retry lead -> its part (1/2) added as a record'),dict(direction='related',date=VD,note='Toumbakari lime-pozzolan-cement grout retry lead -> ACI SP-199 paper 10.14359/10556 added as a discovery lead')],
 triage='%d hits after dedupe (index and candidates, by DOI and normalised title); hand screening excluded %d (reasons in pass-2026-12-11/screen-excl-new.json); %d leads verified on 2026-12-11 and promoted (incl. 1 manual record and 1 manual DOI lead), %d rejected as duplicates of index records, %d qualified but unverifiable moved to the review list.'%(len(H9['hits']),len(EXS9),ndisc,nre,nmv),
 leadsProcessed=ndisc+nre+nmv,retryList=dict(start=86,promoted=NRP,promotedIds=retry_prom,rejected=[],stillUnavailable=len(RLn)-nmv,newlyAdded=nmv,total=len(RLn)),openQueue=dict(start=0,promoted=[],movedToRetry=0,rejected=[]),verifiedAdded=n,idRange='%s–%s'%(first,last),openLeadsAfterPass=0,openLeads=[],verificationStatus=dict(acc),topicsTouched=dict(tc.most_common()),corrections=[],
 gaps=['Discovery additions DOI-level/abstract-level only','Non-English titles glossed from the title only','OpenAlex anonymous credit budget (1,000/day) limits OpenAlex-based discovery and retry routes; Crossref has no language filter','Citation-ranked title-word matching favours older well-cited work','TRID and RIP (trb.org) fail TLS from the box and drop for WebFetch; CQVIP gives no record content; Monash and PolyU research portals answer HTTP 403 — %d review-list leads still not inspectable'%len(RLn)],
 nextSteps=['Next rotation head: see nextRotationHead','Second-page (less-cited) results for the same focus topics','Retry the review list again; for repositories with HTML bot checks try their OAI-PMH endpoint (worked for RiuNet on 2026-12-11); for TRID leads look for KDOT/ROSA P or journal copies; include OpenAlex routes when credit allows','Forward citation chase from the Dec 11 additions'],
 summary='Retry list first: %d promoted (%s), 0 rejected, %d still unavailable, %d new. Open queue: empty. %d new leads checked: %d promoted, %d to the review list, %d rejected as duplicates, 0 open. %d verified additions %s–%s.'%(NRP,', '.join(retry_prom) or 'none',len(RLn)-nmv,nmv,ndisc+nre+nmv,ndisc,nmv,nre,n,first,last))
L['passes'].append(rec)
for t in L['topics']:
    st=tmap[t['id']]; t['resourceIds']=list(st['resourceIds']); t['resourceCount']=len(st['resourceIds'])
    add=[r['id'] for r in out if t['id'] in r['topics']]
    if add: t['verifiedAdditions']=t.get('verifiedAdditions',[])+add; t['lastTouched']=VD
    qs=[dict(tool='OpenAlex' if e_['api'].startswith('openalex') else 'Crossref',query=('title.search:' if e_['api'].startswith('openalex') else 'query.bibliographic:')+e_['query'],period=e_.get('period'),language=e_.get('lang'),hits=e_.get('n'),date=e_.get('runDate',VD),**{'pass':PASS}) for e_ in H3['log']+H9['log'] if e_.get('topic')==t['id'] and e_.get('api') in ('openalex title.search','crossref query.bibliographic')]
    if qs: t['searches']=t.get('searches',[])+qs
    if t['id'] in focus: t['passStatus']='daily_pass_2026-12-11_backfill'; t['lastDeepPass']=PASS; t['nextSteps']=['Less-cited / recent results for the same queries','Older proceedings and non-English literature','Avoid repeating 2026-11-12 to 2026-12-10 queries (see ledger)']
q=L['globalNextQueue']; mv=[x for x in q if x['topicId'] in focus]; mv.sort(key=lambda x:focus.index(x['topicId']))
L['globalNextQueue']=[x for x in q if x['topicId'] not in focus]+[dict(x,reason='Backfilled in pass-2026-12-11; rotate to end') for x in mv]
rec['nextRotationHead']=[x['topicId'] for x in L['globalNextQueue'][:15]]; rec['nextSteps'][0]='Next rotation head (least-recently backfilled): '+', '.join(rec['nextRotationHead'])
L['updated']=VD; L['lastDeepPass']=PASS
L['stats']=dict(topics=len(S['topics']),resourcesAtStart=NB,resourcesAfterPass=len(S['resources']),verifiedAdded=n,candidatesTotal=len(CAN),candidatesOpen=sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate')),candidatesPromoted=cs['promoted'],candidatesMatchedVerified=cs['matched-verified'],candidatesRejected=cs['rejected'],candidatesRetry=cs['retry'],leadsProcessedThisPass=ndisc+nre+nmv,retryListPromotedThisPass=NRP,previous=L['stats'])
wj('research-ledger.json',L)
# ---------- index.md
md=open('index.md').read().split('\n'); assert md[1].startswith('Last updated: 2026-12-10')
md[1]='Last updated: 2026-12-11 (America/Chicago) — daily pass (%d verified additions: %d from the review list; open queue empty; no open leads). Daily research index; foundational coverage, not exhaustive. Historical records and gaps below are preserved; see expansion notes for current scope.'%(n,NRP)
o=['','## 2026-12-11 — daily pass (retry list first, open queue empty, discovery + lead verification)',
'Step 1 — retry list (86 leads at start): all retried again on 2026-12-11 (%s re-run, OpenAlex calls skipped for the credit budget; then web searches on the hard leads for alternative public records; spot checks: TRID/RIP TLS failure and dropped connections, Monash and PolyU research portals HTTP 403, NC State and RiuNet bot-check pages not bypassed — NC State read through the WebFetch reader, RiuNet through its OAI-PMH endpoint). %d promoted: %s. 0 rejected. %d remain (lastTried 2026-12-11, attempts +1, URLs and notes appended).'%(', '.join(ROUTES),NRP,RPD,len(RLn)-nmv),
'Step 2 — open queue: 0 open candidates at start; nothing to process.',
'Step 3 — discovery: rotation %s on the Crossref works API (title-word match, citation-ranked, up to 3 per query; historical windows 1880–1999; de/es/fr/it/nl/pl/pt/tr query terms) with OpenAlex current awareness (2026-12-09 onward) and forward chase, plus a Crossref backward chase; %d hits (incl. 1 manual DOI lead), %d excluded at screening (reasons in pass-2026-12-11/screen-excl-new.json). %d leads promoted (%s, including one manual record: the Taiwan IOT pervious-concrete report part 1/2), %d to the review list, %d rejected as duplicates, 0 open.'%(', '.join(F9),len(H9['hits']),len(EXS9),ndisc,DR,nmv,nre),
'- Evidence (all %d additions): abstract-level %d, DOI metadata only %d, record page read %d, open PDF opened %d. Non-English: %d (English title glosses or abstracts). Dated 2026: %d.'%(n,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],acc['open_full_text_inspected']+acc['public_pdf_or_page'],sum(v for k,v in langs.items() if k!='en'),len(cur)),
'- Review list now %d leads (research/review-retry.md; https://xxdccole.github.io/Type1L-Index/review/).'%len(RLn),
'- Corrections to existing records: none (R1–R8031 byte-identical).','','### New verified resources (2026-12-11)']
for r in out:
    o.append(' | '.join([r['id'],','.join(r['topics']),r['title'],r['publisher'] or 'unknown',r['type'],r['date'] or 'undated',r['url']]))
    au=', '.join(a for a in (r['authors'] or []) if a) if r.get('authors') else 'unknown'
    o.append('  Note: Authors: %s. %s Access: %s. %s'%(au,r['description'],r['access'],r['evidenceNote']))
o+=['','### Open leads (2026-12-11)','- none','','### Added to the review list (2026-12-11)']+(['- %s (%s): %s'%(e['title'],e['doi'],e['retryReason'].split('Unavailable: ')[-1].split('. Checked')[0]) for e in newretry] or ['- none'])
open('index.md.tmp','w').write('\n'.join(md).rstrip('\n')+'\n'+'\n'.join(o)+'\n'); os.replace('index.md.tmp','index.md')
pg=[[r['id'],r['title'],r['publisher'] or '',r['type'],r['date'] or '',','.join(r['topics']),r['url']] for r in out]
json.dump(dict(rows=pg,news=S['whatsNew'][0],change=S['changeLog'][-1],gap=S['gaps'][0],total=len(S['resources']),summary=summ),open(PD+'page-d1211.json','w'),ensure_ascii=False,indent=0)
print('done',first,last,len(S['resources']))
