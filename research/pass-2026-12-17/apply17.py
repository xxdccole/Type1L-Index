"""pass-2026-12-17 apply (copied from pass-2026-12-16/apply16.py; same logic) on top of the published 2026-12-16 state (R1–R8835, R428 retired).
(1) retry list (52 leads): retry_c/d/e/g/h re-run 2026-12-17 (OpenAlex calls skipped, credit budget kept for discovery) + new hand-checked routes
(web searches and hand checks of alternative public records: LIRIAS/Limo, repository pages, IFSTTAR BLPC article pages, HAL, Internet Archive, Istanbul Ticaret University proceedings PDFs, K-REx, Crossref) -> no promotion (prom17.py empty);
(2) open queue empty; (3) discovery = today's harvest (hits17new.json; verify17-new.json; screen-excl-new.json); no manual leads.
Atomic writes."""
import json,os,re,collections,html,sys,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
os.chdir(os.environ.get('W','/workspace/type1l-index')); VD='2026-12-17'; PASS='pass-2026-12-17'; PD='research/pass-2026-12-17/'
GL3={}; EN3=set(); EXTRA_EXCL3={}
from gl17 import GL17 as GL9, LANG17 as LANG9
import prom17 as prom09
S=json.load(open('site-data.json')); L=json.load(open('research-ledger.json')); N=json.load(open('research/resource-notes.json'))
VER=[json.loads(l) for l in open('research/portable/verified-sources.jsonl')]
CAN=[json.loads(l) for l in open('research/portable/candidates.jsonl')]
RL=[json.loads(l) for l in open('research/review-retry.jsonl')]
H3=dict(hits=[],log=[],skipped=[],fw=0,bw=0); H9=json.load(open(PD+'hits17new.json')); NH9=len(H9['hits']); MH=[]; H9['hits']+=MH
VR3={}; VR9={r['i']:r for r in json.load(open(PD+'verify17-new.json'))}
EX3=dict(excluded=[],reasons={}); EX9=json.load(open(PD+'screen-excl-new.json'))
NB=len(S['resources']); assert NB==8834 and S['resources'][-1]['id']=='R8835' and S['lastUpdated']=='2026-12-16'
assert sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate'))==0 and len(RL)==52
before={r['id']:json.dumps(r,sort_keys=True) for r in S['resources']}
def nt(t): return re.sub(r'\W+',' ',(t or '').lower()).strip()
DOIS=set((r.get('doi') or '').lower() for r in VER if r.get('doi')); TIT={nt(r['title']):r['id'] for r in S['resources']}
URLS=set(r['url'].rstrip('/').lower() for r in S['resources'])
out=[]; nxt=8836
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
OANOTE='OpenAlex: skipped on 2026-12-17 (OpenAlex meters anonymous use at 1,000 credits/day; the budget was kept for discovery; the same OpenAlex routes found nothing for this lead on 2026-12-02 and 2026-12-03)'
# ---------- (1) retry list
RES={}
RF=('retry-c.json','retry-d.json','retry-e.json','retry-g.json','retry-h.json')
for f in RF:
    if os.path.exists(PD+f):
        for x in json.load(open(PD+f)): RES.setdefault(x['title'],[]).append((f,x))
ROUTES=[f.split('.')[0] for f in RF if os.path.exists(PD+f) and json.load(open(PD+f))]
cidx={c['title']:i for i,c in enumerate(CAN) if c['status']=='retry'}
_RT=lambda i: RL[i]['title']
XNOTE={
_RT(4):'2026-12-17: the LIRIAS handle now redirects to the KU Leuven Limo discovery app, which is JavaScript-only, and the WebFetch reader timed out; a web search found only aggregator pages, the KU Leuven Materials and Constructions research-archive listing of the PhD project and a CV; no inspectable record of the dissertation itself.',
_RT(5):'2026-12-17: a web search found only the TRID record and citations giving Transactions of the Institution of Engineers, Australia, Civil Engineering 29(3):148-156 (1987); no inspectable record.',
_RT(9):'2026-12-17: a web search found the journal record pages on old.jzjgxb.com (CN/Y2004/V25/I03/99) and an English-title record on en.cnki.com.cn; old.jzjgxb.com and manu25.magtech.com.cn did not connect from the box.',
_RT(12):'2026-12-17: a web search again found only the TRID record and the later IRC:77-1979 guidelines (a different document).',
_RT(18):'2026-12-17: a web search found only the TRID record and author lists.',
_RT(19):'2026-12-17: a web search found only the TRID record; the IFSTTAR BLPC article pages (ifsttar.fr/collections/BLPC) cover issues 201-281 (1996-2013) only, and Gallica answered a Cloudflare challenge (HTTP 403; not bypassed).',
_RT(22):'2026-12-17: the jurnal.pnj.ac.id view URL still redirects to the journal login page; not opened.',
_RT(23):'2026-12-17: a web search found only TRID records (the item and its English-title twin) and a Sorbonne catalogue record of the related thesis; the IFSTTAR BLPC article pages cover issues from 1996 only, and Gallica answered a Cloudflare challenge (HTTP 403; not bypassed).',
_RT(26):'2026-12-17: a web search found only the TRID record and related but different papers on the temperature-stress testing machine.',
_RT(35):'2026-12-17: a web search again found the OpenGrey handle record (hdl.handle.net did not connect from the box), an Open Library edition and records of the companion review (a different item); the bibliography itself was not opened.',
_RT(36):'2026-12-17: a web search found the TRID record and library holdings/abstract records (Smithsonian MCI, AATA); no inspectable copy.',
_RT(37):'2026-12-17: citations give Materials Protection 7(3):29-34 (1968); the Internet Archive copy of that issue (sim_materials-performance_1968-03_7_3) is an access-restricted lending item (download HTTP 401; not bypassed).',
_RT(38):'2026-12-17: ibn.idsi.md still answers a Cloudflare challenge to the box (HTTP 403).',
_RT(39):'2026-12-17: a web search again found the TRID record and citations giving the 1966 J. PCA Research and Development Laboratories paper (possibly an earlier version); the 1974 item itself was not found.',
_RT(43):'2026-12-17: a web search again found the Journal of American Science citation (6(5):6-9, 2010); americanscience.org is now an unrelated jobs site, and the ResearchGate copy was not used.',
_RT(45):'2026-12-17: the Istanbul Ticaret University publication PDFs in the 2026/06 folder (1-32) were scanned; only the proceedings table of contents (14.pdf, listing the paper on p. 133) mentions it; acikerisim.ticaret.edu.tr answered HTTP 403.',
_RT(47):'2026-12-17: a web search again found the International Bridge Conference 1984 table of contents (paper IBC-84-24, p. 151), the TRID record and later theses citing the paper; no readable copy of the paper was found.',
_RT(48):'2026-12-17: a web search found the PASCAL record, University of North Texas dissertations by co-authors (different items) and a citation giving Silicates Industriels 1983, no. 4, pp. 107-110; no inspectable record of the paper.',
_RT(49):'2026-12-17: a web search again found only the TRID record of the TRB 91st Annual Meeting paper and the related KDOT report KS-12-3 (already in the index as R4298); the meeting-paper version itself was not found.',
_RT(50):'2026-12-17: a web search again found the TRID Research-in-Progress record and unrelated Duracem items (a Nebraska Duracem N demonstration, RC3); no published KSU-23-6 report was found.',
_RT(51):'2026-12-17: the K-State thesis "Evaluation of prestressing strand bond with Type IL cement" (already in the index as R6467) is still listed on K-REx, but its bitstream download answers a K-REx login page; the KSU-25-1 project record itself stays on the list.',
}
XURL={
_RT(4):['https://kuleuven.limo.libis.be/discovery/search?query=any,contains,LIRIAS1772545&tab=LIRIAS&search_scope=lirias_profile&vid=32KUL_KUL:Lirias&offset=0'],
_RT(9):['http://old.jzjgxb.com/CN/Y2004/V25/I03/99'],
_RT(19):['https://www.ifsttar.fr/collections/BLPC'],
_RT(22):['https://jurnal.pnj.ac.id/index.php/snts/article/view/3705'],
_RT(23):['https://www.ifsttar.fr/collections/BLPC'],
_RT(37):['https://archive.org/details/sim_materials-performance_1968-03_7_3'],
_RT(45):['https://ticaret.edu.tr/yayinlar/e-kitaplar/','https://acikerisim.ticaret.edu.tr/xmlui/handle/11467/776'],
_RT(51):['https://krex.k-state.edu/server/api/discover/search/objects?query=prestressing%20strand%20bond%20Type%20IL'],
}
TRIDNOTE='2026-12-17: TRID (trid.trb.org) still fails TLS from the box; onlinepubs.trb.org (TRB PDFs) also does not connect, but its Wayback Machine captures do; this lead is still a TRID-only record.'
RLn=[]; retry_prom=[]; RMAP={}; PROM={}; retry_leads_promoted=0
for e in RL:
    r=prom09.build(e)
    if r:
        PROM[e['title']]=r; rid=mk(r,'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(rid); RMAP[e['title']]=rid; retry_leads_promoted+=1
        extra_ids=[]
        for x in prom09.extras(e):
            xid=mk(x,'retry-list-'+PASS,[cidx[e['title']]]); retry_prom.append(xid); extra_ids.append(xid); PROM[x['title']]=x; RMAP[x['title']]=xid
        CAN[cidx[e['title']]].update(status='promoted',promotedTo=rid,promotedOn=VD,previousStatus='retry',retryResolvedOn=VD,retryResolution=r['_resolution']+(' ; companion record(s) '+', '.join(extra_ids) if extra_ids else ''),lastTried=VD,attempts=(e.get('attempts') or 0)+1)
        if extra_ids: CAN[cidx[e['title']]]['promotedAlsoTo']=extra_ids
        continue
    e=dict(e); e['lastTried']=VD; e['attempts']=(e.get('attempts') or 0)+1
    lg=[]; nu_=[]
    for f,x in RES.get(e['title'],[]):
        nu_+=[u for u in (x.get('urlsTried') or []) if u not in e['urlsTried'] and u not in nu_ and 'api.openalex.org' not in u]
        for l in (x.get('log') or [])[-5:]:
            l2=OANOTE if l.lower().startswith('openalex') else l
            if '%s: %s'%(f.split('.')[0],l2) not in lg: lg.append('%s: %s'%(f.split('.')[0],l2))
    e['urlsTried']=e['urlsTried']+nu_+[u for u in XURL.get(e['title'],[]) if u not in e['urlsTried'] and u not in nu_]
    e['retryLog']=(e.get('retryLog') or [])+[VD+': '+l for l in lg[-14:]]+[VD+': re-run of '+', '.join(ROUTES)+' (OpenAlex calls skipped, credit budget)'+(' plus web searches for alternative records' if e['title'] in XNOTE else '')+'; no inspectable record']
    e['retryReason']=re.sub(r'still no inspectable record \(attempt \d+\)','still no inspectable record (attempt %d)'%e['attempts'],e['retryReason'])
    e['retryReason']=e['retryReason'].rstrip('.')+'. Retried again 2026-12-17 (%s re-run; OpenAlex skipped); still unavailable.'%', '.join(ROUTES)
    for key,note in XNOTE.items():
        if e['title']==key: e['retryLog'].append(note); e['retryReason']=e['retryReason'].rstrip('.')+'. '+note
    if 'trid.trb.org' in (e.get('url') or '') and TRIDNOTE not in e['retryLog']: e['retryLog'].append(TRIDNOTE)
    e['retryOutcome']='still-unavailable'; RLn.append(e)
    c=CAN[cidx[e['title']]]
    for k in ('lastTried','attempts','urlsTried','retryLog','retryReason','retryOutcome'): c[k]=e[k]
NRP=len(retry_prom); assert retry_leads_promoted+len(RLn)==52
RPD='; '.join('%s (%s)'%(rid,PROM[t]['_short']) for t,rid in RMAP.items()) or 'none'
# ---------- (3) discovery
SPECIAL=json.load(open(PD+'special17.json')) if os.path.exists(PD+'special17.json') else {}   # manual verifications / dispositions keyed "3:i" or "9:i"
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
      retryReason='On-topic title (%s); %s discovery hit (%s); named author(s) %s; dated %s. Unavailable: %s. Checked 2026-12-17; still no inspectable record (attempt 1).'%(TNAME.get(qt),'2026-12-17',h['_query'],', '.join(au[:3]) or 'unknown',h.get('publication_year') or 'n.d.',why),
      retryLog=[VD+': '+why],retryOutcome='still-unavailable',bestUrl='https://doi.org/'+d,topic=qt,sourceApi='openalex' if tag=='3' else 'crossref',query=h['_query'],addedOn=('2026-12-03' if tag=='3' else VD),reviewedOn=VD,reviewPass=PASS)
    CAN.append(e); RLn.append(e); newretry.append(e)
n=len(out); first,last=out[0]['id'],out[-1]['id']; ndisc=len(leads)
F3=[]
F9=['cross-durability','concrete-polymer-refractory','concrete-scc','concrete-architectural','concrete-pavement-pervious','concrete-precast-insitu-print','concrete-circular','concrete-repair-grout-overlay','standards','dot','carbon','fresh','strength','durability','scm']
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
DR=('%s–%s'%(out[NRP]['id'],last)) if len(out)>NRP else 'none'
nre=len(dup_rej); nmv=len(moved)
S['lastUpdated']=VD
acc2=collections.Counter(r['access'] for r in out[:NRP])
S['whatsNew'].insert(0,{'date':'Dec 17','title':'Daily pass: %d verified additions (%s–%s), %d from the review list'%(n,first,last,NRP),'detail':'Retry list first: all 52 leads retried again (retry route sets re-run with OpenAlex skipped, plus web searches and hand checks for alternative public records: repository and library pages, IFSTTAR BLPC article pages, HAL, Internet Archive, Istanbul Ticaret University proceedings PDFs, K-REx, Crossref); none could be inspected, so %d promoted, 0 rejected, %d remain. Open queue empty. Discovery on the next %d rotation topics (Crossref topical, historical and non-English searches; OpenAlex current awareness from 2026-12-16 and forward chase; Crossref backward chase): %d leads promoted (%s), %d rejected (off-topic or duplicate), %d added to the review list.'%(NRP,len(RLn)-nmv,len(focus),ndisc,DR,nre+nrej_screen,nmv)})
S['changeLog'].append({'date':VD,'entry':'Daily pass 2026-12-17: %d verified additions %s–%s. Retry list: 52 retried, %d leads promoted as %d resources, 0 rejected, %d remain. Open queue: 0. Discovery: %d leads verified (Crossref/DataCite + doi.org) and promoted, %d moved to the review list, %d rejected as duplicates; %d screened out at hand screening (asphalt/bituminous items, a cemented-carbide homonym, soil-stabilisation and ash-characterisation items, a journal seminar announcement, a ResearchGate preprint on structural design, a communication study, a mine-drainage treatment study and a conference version of an indexed paper). Evidence: abstract-level %d, DOI metadata %d, record page read %d, open full text or PDF opened %d. No corrections to R1–R8835.'%(n,first,last,retry_leads_promoted,NRP,len(RLn)-nmv,ndisc,nmv,nre,nrej_screen,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],acc['open_full_text_inspected']+acc['public_pdf_or_page'])})
S['gaps'].insert(0,'Daily pass 2026-12-17: discovery additions are Crossref/DataCite DOI-registry verified (%d with abstracts, %d DOI metadata only), not full-text reviewed; non-English additions (%d) mostly carry English title glosses. Some thesis records carry no date in Crossref; defence dates from theses.fr were used for three French theses, and other undated records stay undated. OpenAlex meters anonymous use (1,000 credits/day), so topical, historical and language queries again ran on Crossref (title-word match, citation-ranked; no language filter). Review list: %d leads still not inspectable (TRID-only records, CQVIP/CNKI, repositories answering HTTP 403, login pages or not at all, and an access-restricted Internet Archive lending copy).'%(acc['abstract_metadata'],acc['doi_metadata'],sum(v for k,v in langs.items() if k!='en'),len(RLn)))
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
summ=dict(n=n,first=first,last=last,retryStart=52,retryPromoted=NRP,retryPromotedLeads=retry_leads_promoted,retryPromotedIds=retry_prom,retryRejected=0,retryNew=nmv,retryStill=len(RLn)-nmv,retryTotal=len(RLn),retryRoutesRun=ROUTES,openQueueStart=0,discoveryLeadsChecked=ndisc+nmv+nre,discoveryPromoted=ndisc,discoveryPromotedFromDec3=d3,discoveryPromotedToday=d9,discoveryRetry=nmv,discoveryRejected=nre,discoveryRejectedDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,w in dup_rej],discoveryRetryDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,v,w in moved],discoveryOpen=0,discoveryRange=DR,manualVerifications=manual,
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
rec=dict(id=PASS,date=VD,zone='America/Chicago',kind='daily-retry-list+discovery+lead-verification+citation-chase',focusTopics=focus+['retry list first (52 leads)'],currentAwareness='OpenAlex title.search with publication dates 2026-12-16 to 2026-12-31 (14 queries)',status='complete',
 note='Retry list first (52 leads): retry_c/d/e/g/h re-run with OpenAlex calls skipped (anonymous credit budget kept for discovery), then web searches and hand checks of alternative public records (see prom17.py notes); no lead could be inspected, so none promoted. Discovery: Crossref works API (query.bibliographic, 40 rows, kept only when every significant query word is in the title, ranked by Crossref citation count, up to 3 per query) for topical, historical and language queries; OpenAlex for current awareness and the forward chase. Queries were checked against prior-queries-all.json before the run and exact repeats replaced (%d skipped at run time). theses.fr records supplied defence dates for three French theses.'%(len(H9['skipped'])),
 repositories=['Crossref works API (query.bibliographic discovery with date filters; per-DOI verification; reference lists for the backward chase)','OpenAlex works API (current-awareness title.search from 2026-12-16; cites: forward chase)','doi.org handle API and RA lookup','DataCite API (fallback; ResearchGate preprint metadata)','theses.fr API (defence dates of French doctoral theses)','Semantic Scholar Graph API (abstract comparison for a version-duplicate check)','Purdue e-Pubs conference paper record page','web search (alternative public records for retry leads)','Internet Archive (Materials Protection March 1968 issue: access-restricted lending item, not opened)','IFSTTAR / Université Gustave Eiffel BLPC article pages (issues 201-281 only)','HAL API (BLPC collection)','K-REx DSpace discovery API','Istanbul Ticaret University publication PDFs (proceedings table of contents)','retry routes: retry_c (direct re-read, Wayback CDX, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite, Europe PMC), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_g (Crossref container-title, Semantic Scholar match), retry_h (BazTech record path, SUDOC SRU, Wikidata); OpenAlex routes skipped','WebFetch spot checks (TRID HTTP 500; LIRIAS timed out; Gallica HTTP 403)'],
 periods='All years for topical searches; historical windows 1900–1960, 1920–1960, 1930–1970, 1945–1970, 1946–1975, 1950–1970/1980/1985/1990, 1951–1975, 1960–1985/1995, 1981–1995, 1988–2000; current 2026-12-16 onward',languages=sorted(langs),
 apiQueries=H9['log'],skippedRepeatQueries=H9['skipped'],citationsFollowed=[dict(direction='forward',date=VD,seeds=8,candidatesKept=H9['fw']),dict(direction='backward',date=VD,candidatesKept=H9['bw']),dict(recordsAddedHere=dict(forward=summ['forwardChase'],backward=summ['backwardChase'])),dict(direction='record-url',date=VD,note='web search per retry lead -> alternative public records; no retry lead resolved (see prom17.py notes)'),dict(direction='related',date=VD,note='conference paper hit 106 (ICDCS 2014, Qian, Zhang & Ueda) compared with R7790 (JACT 2016): earlier version of the same study, rejected as duplicate')],
 triage='%d hits after dedupe (index and candidates, by DOI and normalised title); hand screening excluded %d (reasons in pass-2026-12-17/screen-excl-new.json); %d leads verified on 2026-12-17 and promoted, %d rejected as duplicates of index records, %d qualified but unverifiable moved to the review list.'%(len(H9['hits']),len(EXS9),ndisc,nre,nmv),
 leadsProcessed=ndisc+nre+nmv,retryList=dict(start=52,promoted=NRP,promotedIds=retry_prom,rejected=[],stillUnavailable=len(RLn)-nmv,newlyAdded=nmv,total=len(RLn)),openQueue=dict(start=0,promoted=[],movedToRetry=0,rejected=[]),verifiedAdded=n,idRange='%s–%s'%(first,last),openLeadsAfterPass=0,openLeads=[],verificationStatus=dict(acc),topicsTouched=dict(tc.most_common()),corrections=[],
 gaps=['Discovery additions DOI-level/abstract-level only','Non-English titles glossed from the title only','OpenAlex anonymous credit budget (1,000/day) limits OpenAlex-based discovery and retry routes; Crossref has no language filter','Citation-ranked title-word matching favours older well-cited work','TRID (trb.org) fails TLS from the box and answers HTTP 500 to WebFetch; onlinepubs.trb.org only via Wayback captures; CQVIP gives no record content; Monash and PolyU research portals answer HTTP 403 — %d review-list leads still not inspectable'%len(RLn)],
 nextSteps=['Next rotation head: see nextRotationHead','Second-page (less-cited) results for the same focus topics','Retry the review list again; TRID-only leads remain the largest group; include OpenAlex routes when credit allows','Forward citation chase from the Dec 17 additions'],
 summary='Retry list first: %d promoted (%s), 0 rejected, %d still unavailable, %d new. Open queue: empty. %d new leads checked: %d promoted, %d to the review list, %d rejected as duplicates, 0 open. %d verified additions %s–%s.'%(NRP,', '.join(retry_prom) or 'none',len(RLn)-nmv,nmv,ndisc+nre+nmv,ndisc,nmv,nre,n,first,last))
L['passes'].append(rec)
for t in L['topics']:
    st=tmap[t['id']]; t['resourceIds']=list(st['resourceIds']); t['resourceCount']=len(st['resourceIds'])
    add=[r['id'] for r in out if t['id'] in r['topics']]
    if add: t['verifiedAdditions']=t.get('verifiedAdditions',[])+add; t['lastTouched']=VD
    qs=[dict(tool='OpenAlex' if e_['api'].startswith('openalex') else 'Crossref',query=('title.search:' if e_['api'].startswith('openalex') else 'query.bibliographic:')+e_['query'],period=e_.get('period'),language=e_.get('lang'),hits=e_.get('n'),date=e_.get('runDate',VD),**{'pass':PASS}) for e_ in H3['log']+H9['log'] if e_.get('topic')==t['id'] and e_.get('api') in ('openalex title.search','crossref query.bibliographic')]
    if qs: t['searches']=t.get('searches',[])+qs
    if t['id'] in focus: t['passStatus']='daily_pass_2026-12-17_backfill'; t['lastDeepPass']=PASS; t['nextSteps']=['Less-cited / recent results for the same queries','Older proceedings and non-English literature','Avoid repeating 2026-11-12 to 2026-12-17 queries (see ledger)']
q=L['globalNextQueue']; mv=[x for x in q if x['topicId'] in focus]; mv.sort(key=lambda x:focus.index(x['topicId']))
L['globalNextQueue']=[x for x in q if x['topicId'] not in focus]+[dict(x,reason='Backfilled in pass-2026-12-17; rotate to end') for x in mv]
rec['nextRotationHead']=[x['topicId'] for x in L['globalNextQueue'][:15]]; rec['nextSteps'][0]='Next rotation head (least-recently backfilled): '+', '.join(rec['nextRotationHead'])
L['updated']=VD; L['lastDeepPass']=PASS
L['stats']=dict(topics=len(S['topics']),resourcesAtStart=NB,resourcesAfterPass=len(S['resources']),verifiedAdded=n,candidatesTotal=len(CAN),candidatesOpen=sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate')),candidatesPromoted=cs['promoted'],candidatesMatchedVerified=cs['matched-verified'],candidatesRejected=cs['rejected'],candidatesRetry=cs['retry'],leadsProcessedThisPass=ndisc+nre+nmv,retryListPromotedThisPass=NRP,previous=L['stats'])
wj('research-ledger.json',L)
# ---------- index.md
md=open('index.md').read().split('\n'); assert md[1].startswith('Last updated: 2026-12-16')
md[1]='Last updated: 2026-12-17 (America/Chicago) — daily pass (%d verified additions: %d resources from review-list leads; open queue empty; no open leads). Daily research index; foundational coverage, not exhaustive. Historical records and gaps below are preserved; see expansion notes for current scope.'%(n,NRP)
o=['','## 2026-12-17 — daily pass (retry list first, open queue empty, discovery + lead verification)',
'Step 1 — retry list (52 leads at start): all retried again on 2026-12-17 (%s re-run, OpenAlex calls skipped for the credit budget; then web searches and hand checks for alternative public records: LIRIAS/Limo, repository and library pages, the IFSTTAR BLPC article pages, HAL, Internet Archive, Istanbul Ticaret University proceedings PDFs, K-REx and Crossref). %d leads promoted as %d resources: %s. 0 rejected. %d remain (lastTried 2026-12-17, attempts +1, URLs and notes appended).'%(', '.join(ROUTES),retry_leads_promoted,NRP,RPD,len(RLn)-nmv),
'Step 2 — open queue: 0 open candidates at start; nothing to process.',
'Step 3 — discovery: rotation %s on the Crossref works API (title-word match, citation-ranked, up to 3 per query; historical windows 1900–2000; de/es/fr/pt query terms) with OpenAlex current awareness (2026-12-16 onward) and forward chase, plus a Crossref backward chase; %d hits, %d excluded at screening (reasons in pass-2026-12-17/screen-excl-new.json). %d leads promoted (%s), %d to the review list, %d rejected as duplicates, 0 open.'%(', '.join(F9),len(H9['hits']),len(EXS9),ndisc,DR,nmv,nre),
'- Evidence (all %d additions): abstract-level %d, DOI metadata only %d, record page read %d, open PDF opened %d. Non-English: %d (English title glosses or abstracts). Dated 2026: %d.'%(n,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],acc['open_full_text_inspected']+acc['public_pdf_or_page'],sum(v for k,v in langs.items() if k!='en'),len(cur)),
'- Review list now %d leads (research/review-retry.md; https://xxdccole.github.io/Type1L-Index/review/).'%len(RLn),
'- Corrections to existing records: none (R1–R8835 byte-identical).','','### New verified resources (2026-12-17)']
for r in out:
    o.append(' | '.join([r['id'],','.join(r['topics']),r['title'],r['publisher'] or 'unknown',r['type'],r['date'] or 'undated',r['url']]))
    au=', '.join(a for a in (r['authors'] or []) if a) if r.get('authors') else 'unknown'
    o.append('  Note: Authors: %s. %s Access: %s. %s'%(au,r['description'],r['access'],r['evidenceNote']))
o+=['','### Open leads (2026-12-17)','- none','','### Added to the review list (2026-12-17)']+(['- %s (%s): %s'%(e['title'],e['doi'],e['retryReason'].split('Unavailable: ')[-1].split('. Checked')[0]) for e in newretry] or ['- none'])
open('index.md.tmp','w').write('\n'.join(md).rstrip('\n')+'\n'+'\n'.join(o)+'\n'); os.replace('index.md.tmp','index.md')
pg=[[r['id'],r['title'],r['publisher'] or '',r['type'],r['date'] or '',','.join(r['topics']),r['url']] for r in out]
json.dump(dict(rows=pg,news=S['whatsNew'][0],change=S['changeLog'][-1],gap=S['gaps'][0],total=len(S['resources']),summary=summ),open(PD+'page-d1217.json','w'),ensure_ascii=False,indent=0)
print('done',first,last,len(S['resources']))
