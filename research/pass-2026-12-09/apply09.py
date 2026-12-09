"""pass-2026-12-09 apply (adapted from pass-2026-12-02/apply02.py) on top of the published 2026-12-02 state (R1–R7036, R428 retired).
(1) retry list (111 leads): retry_c/d/e/g/h re-run 2026-12-09 (OpenAlex calls skipped: OpenAlex now meters anonymous use at 1,000 credits/day) + prom09.py promotions;
(2) open queue empty; (3) discovery = the unpublished 2026-12-03 harvest (pass-2026-12-03/hits03.json; re-verified today, verify09-dec03.json; Dec 3 screening
plus gl03.EXTRA_EXCL3) and today's harvest (hits09new.json; verify09-new.json; screen-excl-new.json). No separate Dec 3 records. Atomic writes."""
import json,os,re,collections,html,sys,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
os.chdir(os.environ.get('W','/workspace/type1l-index')); VD='2026-12-09'; PASS='pass-2026-12-09'; PD='research/pass-2026-12-09/'; P3='research/pass-2026-12-03/'
from gl03 import GL3,EN3,EXTRA_EXCL3
from gl09 import GL9,LANG9
import prom09
S=json.load(open('site-data.json')); L=json.load(open('research-ledger.json')); N=json.load(open('research/resource-notes.json'))
VER=[json.loads(l) for l in open('research/portable/verified-sources.jsonl')]
CAN=[json.loads(l) for l in open('research/portable/candidates.jsonl')]
RL=[json.loads(l) for l in open('research/review-retry.jsonl')]
H3=json.load(open(P3+'hits03.json')); H9=json.load(open(PD+'hits09new.json'))
VR3={r['i']:r for r in json.load(open(PD+'verify09-dec03.json'))}; VR9={r['i']:r for r in json.load(open(PD+'verify09-new.json'))}
EX3=json.load(open(P3+'screen-excl.json')); EX9=json.load(open(PD+'screen-excl-new.json'))
NB=len(S['resources']); assert NB==7035 and S['resources'][-1]['id']=='R7036' and S['lastUpdated']=='2026-12-02'
assert sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate'))==0 and len(RL)==111
before={r['id']:json.dumps(r,sort_keys=True) for r in S['resources']}
def nt(t): return re.sub(r'\W+',' ',(t or '').lower()).strip()
DOIS=set((r.get('doi') or '').lower() for r in VER if r.get('doi')); TIT={nt(r['title']):r['id'] for r in S['resources']}
URLS=set(r['url'].rstrip('/').lower() for r in S['resources'])
out=[]; nxt=7037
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
    for k in ('published-print','published-online','issued','published'):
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
OANOTE='OpenAlex: skipped on 2026-12-09 (OpenAlex now meters anonymous use at 1,000 credits/day; the budget was kept for discovery; the same OpenAlex routes found nothing for this lead on 2026-12-02 and 2026-12-03)'
# ---------- (1) retry list
RES={}
RF=('retry-c.json','retry-d.json','retry-e.json','retry-g.json','retry-h.json')
for f in RF:
    if os.path.exists(PD+f):
        for x in json.load(open(PD+f)): RES.setdefault(x['title'],[]).append((f,x))
ROUTES=[f.split('.')[0] for f in RF if os.path.exists(PD+f) and json.load(open(PD+f))]
cidx={c['title']:i for i,c in enumerate(CAN) if c['status']=='retry'}
XNOTE={'ALKALI-ACTIVATED SLAG':'2026-12-09: TRID View/352975 answered HTTP 500 to the WebFetch reader (a separate network) and timed out from the box.',
'CARBONATION IN REINFORCED CONCRETE: A BIBLIOGRAPHY':'2026-12-09: hdl.handle.net/10068/666217 timed out in the WebFetch reader.'}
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
    e['urlsTried']=e['urlsTried']+nu_
    e['retryLog']=(e.get('retryLog') or [])+[VD+': '+l for l in lg[-14:]]+[VD+': re-run of '+', '.join(ROUTES)+' (OpenAlex calls skipped, credit budget); no inspectable record']
    e['retryReason']=re.sub(r'still no inspectable record \(attempt \d+\)','still no inspectable record (attempt %d)'%e['attempts'],e['retryReason'])
    if 'and on 2026-12-02 also the OpenAlex title.search filter' in e['retryReason'] and 'on 2026-12-09' not in e['retryReason']:
        e['retryReason']=e['retryReason'].replace('Semantic Scholar title-match endpoint; still','Semantic Scholar title-match endpoint, and on 2026-12-09 again (all routes except OpenAlex, whose anonymous credit budget was kept for discovery) plus the SUDOC SRU catalogue, the BazTech record path and Wikidata; still')
    elif 'on 2026-12-09' not in e['retryReason']: e['retryReason']=e['retryReason'].rstrip('.')+'. Retried again 2026-12-09 (%s re-run; OpenAlex skipped); still unavailable.'%', '.join(ROUTES)
    for key,note in XNOTE.items():
        if e['title']==key: e['retryLog'].append(note); e['retryReason']=e['retryReason'].rstrip('.')+'. '+note
    e['retryOutcome']='still-unavailable'; RLn.append(e)
    c=CAN[cidx[e['title']]]
    for k in ('lastTried','attempts','urlsTried','retryLog','retryReason','retryOutcome'): c[k]=e[k]
NRP=len(retry_prom); assert NRP+len(RLn)==111
RPD='; '.join('%s (%s)'%(rid,PROM[t]['_short']) for t,rid in RMAP.items()) or 'none'
# ---------- (3) discovery
SPECIAL=json.load(open(PD+'special09.json')) if os.path.exists(PD+'special09.json') else {}   # manual verifications / dispositions keyed "3:i" or "9:i"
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
    via={'search':'%s query "%s"'%(api,h['_query']),'backward':'backward citation chase (%s)'%h['_query']}.get(h['_src'],'forward citation chase (%s)'%h['_src'].replace('forward:','cited record '))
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
      retryReason='On-topic title (%s); %s discovery hit (%s); named author(s) %s; dated %s. Unavailable: %s. Checked 2026-12-09; still no inspectable record (attempt 1).'%(TNAME.get(qt),'2026-12-03/2026-12-09' if tag=='3' else '2026-12-09',h['_query'],', '.join(au[:3]) or 'unknown',h.get('publication_year') or 'n.d.',why),
      retryLog=[VD+': '+why],retryOutcome='still-unavailable',bestUrl='https://doi.org/'+d,topic=qt,sourceApi='openalex' if tag=='3' else 'crossref',query=h['_query'],addedOn=('2026-12-03' if tag=='3' else VD),reviewedOn=VD,reviewPass=PASS)
    CAN.append(e); RLn.append(e); newretry.append(e)
n=len(out); first,last=out[0]['id'],out[-1]['id']; ndisc=len(leads)
F3=['concrete-pavement-pervious','concrete-precast-insitu-print','concrete-circular','concrete-repair-grout-overlay','standards','dot','carbon','fresh','strength','durability','scm','pavement','scm-clay','concrete-heavyweight','binder-white-masonry']
F9=['concrete-mass-rcc','scm-natural','binder-international','binder-blended','guides','apps','mix','field','supply','intl','microcracking','mass','binder-portland','concrete-fibers','scm-flyash']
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
S['whatsNew'].insert(0,{'date':'Dec 9','title':'Daily pass: %d verified additions (%s–%s), %d from the review list'%(n,first,last,NRP),'detail':'Retry list first: all 111 leads retried again (retry route sets re-run, OpenAlex calls skipped because OpenAlex now meters anonymous use; SUDOC catalogue and BazTech record pages read); %d promoted (Polish BazTech papers and French doctoral theses from SUDOC): %s; %d still unavailable. Open queue empty. Discovery folded in the unpublished Dec 3 harvest (re-verified today) and ran today\'s rotation (%d topics in all) with historical, non-English and current-awareness searches plus a citation chase: %d leads promoted (%s), %d rejected as duplicates, %d added to the review list.'%(NRP,('%s–%s'%(retry_prom[0],retry_prom[-1]) if len(retry_prom)>1 else ', '.join(retry_prom) or 'none'),len(RLn)-nmv,len(focus),ndisc,DR,nre,nmv)})
S['changeLog'].append({'date':VD,'entry':'Daily pass 2026-12-09 (covers 2026-12-03 to 2026-12-09; the 2026-12-03 run was never published and is folded in here): %d verified additions %s–%s. Retry list: 111 retried, %d promoted (%s), 0 rejected, %d remain. Open queue: 0. Discovery: %d leads verified (%d from the Dec 3 harvest re-verified today, %d from today\'s harvest; Crossref/DataCite + doi.org%s) and promoted, %d moved to the review list, %d rejected as duplicates; %d screened out at hand screening (off-topic homonyms, version duplicates, one malformed record). Evidence: abstract-level %d, DOI metadata %d, record page read %d. No corrections to R1–R7036.'%(n,first,last,NRP,'%s–%s'%(retry_prom[0],retry_prom[-1]) if retry_prom else 'none',len(RLn)-nmv,ndisc,d3,d9,'; %d by publisher or registry page'%len(manual) if manual else '',nmv,nre,nrej_screen,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'])})
S['gaps'].insert(0,'Daily pass 2026-12-09: additions are Crossref/DOI-registry verified (%d with abstracts, %d DOI metadata only) or read on a public catalogue/record page (%d: BazTech, SUDOC) — not full-text reviewed. Non-English additions (%d) mostly carry English title glosses; Polish BazTech papers and French SUDOC theses are described from their abstracts where the record has one. OpenAlex now meters anonymous use (1,000 credits/day), so topical, historical and language queries ran on Crossref (title-word match, citation-ranked) and OpenAlex was used only for current awareness and the forward chase; Crossref has no language filter, so non-English coverage relies on non-English query terms. Off-topic homonym hits (bone and dental cement, ion "heat of hydration", "mass" timber and building thermal mass, dam hydraulics and rock foundations, asphalt concrete) were excluded at screening. Review list: %d leads still not inspectable (TRID, CNKI/CQVIP, unreachable repositories).'%(acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],sum(v for k,v in langs.items() if k!='en'),len(RLn)))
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
summ=dict(n=n,first=first,last=last,retryStart=111,retryPromoted=NRP,retryPromotedIds=retry_prom,retryRejected=0,retryNew=nmv,retryStill=len(RLn)-nmv,retryTotal=len(RLn),retryRoutesRun=ROUTES,openQueueStart=0,discoveryLeadsChecked=ndisc+nmv+nre,discoveryPromoted=ndisc,discoveryPromotedFromDec3=d3,discoveryPromotedToday=d9,discoveryRetry=nmv,discoveryRejected=nre,discoveryRejectedDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,w in dup_rej],discoveryRetryDetail=[dict(set=t,i=i,title=h['title'],why=w) for t,i,h,v,w in moved],discoveryOpen=0,discoveryRange=DR,manualVerifications=manual,
  harvestHitsDec3=len(H3['hits']),harvestHitsToday=len(H9['hits']),screenedOutDec3=len(EXS3),screenedOutToday=len(EXS9),forwardChase=sum(1 for l in leads if 'forward citation' in l['notes']),backwardChase=sum(1 for l in leads if 'backward citation' in l['notes']),access=dict(acc),types=dict(types),languages=dict(langs),topics=dict(tc.most_common()),current2026=len(cur),candStatus=dict(cs),total=len(S['resources']),topicsTotal=len(S['topics']))
wj(PD+'apply-summary.json',summ,1); print(json.dumps({k:v for k,v in summ.items() if 'Detail' not in k},ensure_ascii=False)[:2500])
# ---------- ledger
PQ=json.load(open(P3+'prior-queries-all.json')); PQs={tuple(x) for x in PQ}
for e_ in H3['log']+H9['log']:
    if 'query' in e_ and e_.get('api') in ('openalex title.search','crossref query.bibliographic'):
        k=[e_['topic'],e_['query'],e_.get('period'),e_.get('lang')]
        if tuple(k) not in PQs: PQ.append(k); PQs.add(tuple(k))
json.dump(PQ,open(PD+'prior-queries-all.json','w'),ensure_ascii=False)
log3=[dict(e_,note='run 2026-12-03 (unpublished pass); hits re-verified 2026-12-09') for e_ in H3['log']]
rec=dict(id=PASS,date=VD,zone='America/Chicago',kind='daily-retry-list+discovery+lead-verification+citation-chase',focusTopics=focus+['retry list first (111 leads)'],currentAwareness='OpenAlex title.search with publication dates 2026-12-01 to 2026-12-31 (9 queries on 2026-12-03 and 9 different queries on 2026-12-09)',status='complete',
 note='Covers 2026-12-03 to 2026-12-09. The 2026-12-03 run (retries, 397-hit OpenAlex harvest on the 15 rotation-head topics, screening, Crossref checks) was never applied or published; its hits were re-verified at Crossref/doi.org on 2026-12-09 and folded into this pass (no separate Dec 3 records). Dec 4–8 had no passes. On 2026-12-09 OpenAlex was found to meter anonymous use (1,000 credits/day; 10 per list query), so today\'s topical, historical and language queries used the Crossref works API (query.bibliographic, 40 rows, kept only when every significant query word is in the title, ranked by Crossref citation count) and OpenAlex only for current awareness and the forward chase. %d exact repeats of earlier queries were skipped.'%(len(H3['skipped'])+len(H9['skipped'])),
 repositories=['OpenAlex works API (2026-12-03: title.search, language/date filters, cites/openalex_id; 2026-12-09: current-awareness title.search and cites: only)','Crossref works API (2026-12-09 query.bibliographic discovery with date filters; per-DOI verification; reference lists for the backward chase)','doi.org handle API and RA lookup','DataCite API (fallback)','BazTech record pages (yadda.icm.edu.pl/baztech/element/...)','SUDOC (ABES) SRU and public record pages','retry routes: retry_c (direct re-read, Wayback CDX, J-STAGE, NDL, DNB/BnF, Internet Archive, DataCite), retry_d (URL variants, OpenAIRE, Unpaywall, HAL, Zenodo, LoC, OSTI, Crossref year window), retry_e (DOAJ, Open Library, K-REx/KU ScholarWorks, Crossref bibliographic+author), retry_g (Crossref container-title, Semantic Scholar match), retry_h (BazTech record path, SUDOC SRU, Wikidata); OpenAlex routes skipped on 2026-12-09','WebFetch spot checks (TRID, handle.net)'],
 periods='All years for topical searches; historical windows 1880–1930, 1900–1945/1950/1960/1965/1975/1980, 1920–1970/1980, 1925–1975, 1930–1975/1980/1990, 1941–1975, 1950–1985/1990, 1960–1990/1995, 1970–1999/2000; current 2026-12-01 onward',languages=sorted(langs),
 apiQueries=log3+H9['log'],skippedRepeatQueries=H3['skipped']+H9['skipped'],citationsFollowed=[dict(direction='forward',date='2026-12-03',candidatesKept=H3['fw']),dict(direction='forward',date=VD,candidatesKept=H9['fw']),dict(direction='backward',date='2026-12-03',candidatesKept=H3['bw']),dict(direction='backward',date=VD,candidatesKept=H9['bw']),dict(recordsAddedHere=dict(forward=summ['forwardChase'],backward=summ['backwardChase']))],
 triage='%d Dec 3 hits + %d Dec 9 hits after dedupe (index, candidates and the Dec 3 list, by DOI and normalised title); hand screening excluded %d + %d off-topic homonyms or version duplicates (reasons in pass-2026-12-03/screen-excl.json, gl03.EXTRA_EXCL3 and pass-2026-12-09/screen-excl-new.json); %d leads verified on 2026-12-09 and promoted, %d rejected as duplicates of index records, %d qualified but unverifiable moved to the review list.'%(len(H3['hits']),len(H9['hits']),len(EXS3),len(EXS9),ndisc,nre,nmv),
 leadsProcessed=ndisc+nre+nmv,retryList=dict(start=111,promoted=NRP,promotedIds=retry_prom,rejected=[],stillUnavailable=len(RLn)-nmv,newlyAdded=nmv,total=len(RLn)),openQueue=dict(start=0,promoted=[],movedToRetry=0,rejected=[]),verifiedAdded=n,idRange='%s–%s'%(first,last),openLeadsAfterPass=0,openLeads=[],verificationStatus=dict(acc),topicsTouched=dict(tc.most_common()),corrections=[],
 gaps=['Discovery additions DOI-level/abstract-level only','Non-English titles glossed from the title only (BazTech/SUDOC records described from their abstracts)','OpenAlex anonymous credit budget (1,000/day) limits OpenAlex-based discovery and retry routes; Crossref has no language filter','Citation-ranked title-word matching favours older well-cited work','%d review-list leads still not inspectable'%len(RLn)],
 nextSteps=['Next rotation head: see nextRotationHead','Second-page (less-cited) results for the same focus topics','Retry the review list again (TRID, CNKI/CQVIP, handle.net/OpenGrey, Latin American repositories); include OpenAlex routes when credit allows','Forward citation chase from the Dec 9 additions'],
 summary='Retry list first: %d promoted (%s), 0 rejected, %d still unavailable, %d new. Open queue: empty. %d new leads checked (Dec 3 harvest re-verified + Dec 9 harvest): %d promoted, %d to the review list, %d rejected as duplicates, 0 open. %d verified additions %s–%s.'%(NRP,', '.join(retry_prom) or 'none',len(RLn)-nmv,nmv,ndisc+nre+nmv,ndisc,nmv,nre,n,first,last))
L['passes'].append(rec)
for t in L['topics']:
    st=tmap[t['id']]; t['resourceIds']=list(st['resourceIds']); t['resourceCount']=len(st['resourceIds'])
    add=[r['id'] for r in out if t['id'] in r['topics']]
    if add: t['verifiedAdditions']=t.get('verifiedAdditions',[])+add; t['lastTouched']=VD
    qs=[dict(tool='OpenAlex' if e_['api'].startswith('openalex') else 'Crossref',query=('title.search:' if e_['api'].startswith('openalex') else 'query.bibliographic:')+e_['query'],period=e_.get('period'),language=e_.get('lang'),hits=e_.get('n'),date=e_.get('runDate',VD),**{'pass':PASS}) for e_ in H3['log']+H9['log'] if e_.get('topic')==t['id'] and e_.get('api') in ('openalex title.search','crossref query.bibliographic')]
    if qs: t['searches']=t.get('searches',[])+qs
    if t['id'] in focus: t['passStatus']='daily_pass_2026-12-09_backfill'; t['lastDeepPass']=PASS; t['nextSteps']=['Less-cited / recent results for the same queries','Older proceedings and non-English literature','Avoid repeating 2026-11-12 to 2026-12-09 queries (see ledger)']
q=L['globalNextQueue']; mv=[x for x in q if x['topicId'] in focus]; mv.sort(key=lambda x:focus.index(x['topicId']))
L['globalNextQueue']=[x for x in q if x['topicId'] not in focus]+[dict(x,reason='Backfilled in pass-2026-12-09; rotate to end') for x in mv]
rec['nextRotationHead']=[x['topicId'] for x in L['globalNextQueue'][:15]]; rec['nextSteps'][0]='Next rotation head (least-recently backfilled): '+', '.join(rec['nextRotationHead'])
L['updated']=VD; L['lastDeepPass']=PASS
L['stats']=dict(topics=len(S['topics']),resourcesAtStart=NB,resourcesAfterPass=len(S['resources']),verifiedAdded=n,candidatesTotal=len(CAN),candidatesOpen=sum(1 for c in CAN if c['status'] not in ('promoted','rejected','retry','matched-verified','duplicate')),candidatesPromoted=cs['promoted'],candidatesMatchedVerified=cs['matched-verified'],candidatesRejected=cs['rejected'],candidatesRetry=cs['retry'],leadsProcessedThisPass=ndisc+nre+nmv,retryListPromotedThisPass=NRP,previous=L['stats'])
wj('research-ledger.json',L)
# ---------- index.md
md=open('index.md').read().split('\n'); assert md[1].startswith('Last updated: 2026-12-02')
md[1]='Last updated: 2026-12-09 (America/Chicago) — daily pass (%d verified additions: %d from the review list; open queue empty; no open leads). Daily research index; foundational coverage, not exhaustive. Historical records and gaps below are preserved; see expansion notes for current scope.'%(n,NRP)
o=['','## 2026-12-09 — daily pass (retry list first, open queue empty, discovery + lead verification; folds in the unpublished 2026-12-03 run)',
'Step 1 — retry list (111 leads at start): all retried again on 2026-12-09 (%s; OpenAlex calls skipped because OpenAlex now meters anonymous use at 1,000 credits/day; WebFetch spot checks: TRID HTTP 500, handle.net timeout). %d promoted from public catalogue/record pages first found on 2026-12-03 and re-read today: %s. 0 rejected. %d remain (lastTried 2026-12-09, attempts +1, URLs appended).'%(', '.join(ROUTES),NRP,RPD,len(RLn)-nmv),
'Step 2 — open queue: 0 open candidates at start; nothing to process.',
'Step 3 — discovery: (a) the unpublished 2026-12-03 harvest (OpenAlex title.search on %s, with historical windows, es/de/fr/pt/it/tr/pl/nl queries, current awareness from 2026-12-01 and a citation chase; %d hits, %d excluded at screening) was re-verified at Crossref/doi.org today; (b) today\'s rotation (%s) ran on the Crossref works API (title-word match, citation-ranked; historical windows 1880–1999; fr/es/de/it/pl/pt/tr/nl query terms) with OpenAlex current awareness (2026-12-01 onward) and forward chase, plus a Crossref backward chase; %d hits, %d excluded as off-topic homonyms (reasons in screen-excl-new.json). %d leads promoted (%s; %d from the Dec 3 harvest, %d from today\'s), %d to the review list, %d rejected as duplicates, 0 open.'%(', '.join(F3),len(H3['hits']),len(EXS3),', '.join(F9),len(H9['hits']),len(EXS9),ndisc,DR,d3,d9,nmv,nre),
'- Evidence (all %d additions): abstract-level %d, DOI metadata only %d, record page read %d. Nothing full-text reviewed. Non-English: %d (English title glosses or abstracts). Dated 2026: %d.'%(n,acc['abstract_metadata'],acc['doi_metadata'],acc['landing_page_inspected'],sum(v for k,v in langs.items() if k!='en'),len(cur)),
'- Review list now %d leads (research/review-retry.md; https://xxdccole.github.io/Type1L-Index/review/).'%len(RLn),
'- Corrections to existing records: none (R1–R7036 byte-identical).','','### New verified resources (2026-12-09)']
for r in out:
    o.append(' | '.join([r['id'],','.join(r['topics']),r['title'],r['publisher'] or 'unknown',r['type'],r['date'] or 'undated',r['url']]))
    au=', '.join(a for a in (r['authors'] or []) if a) if r.get('authors') else 'unknown'
    o.append('  Note: Authors: %s. %s Access: %s. %s'%(au,r['description'],r['access'],r['evidenceNote']))
o+=['','### Open leads (2026-12-09)','- none','','### Added to the review list (2026-12-09)']+(['- %s (%s): %s'%(e['title'],e['doi'],e['retryReason'].split('Unavailable: ')[-1].split('. Checked')[0]) for e in newretry] or ['- none'])
open('index.md.tmp','w').write('\n'.join(md).rstrip('\n')+'\n'+'\n'.join(o)+'\n'); os.replace('index.md.tmp','index.md')
pg=[[r['id'],r['title'],r['publisher'] or '',r['type'],r['date'] or '',','.join(r['topics']),r['url']] for r in out]
json.dump(dict(rows=pg,news=S['whatsNew'][0],change=S['changeLog'][-1],gap=S['gaps'][0],total=len(S['resources']),summary=summ),open(PD+'page-d1209.json','w'),ensure_ascii=False,indent=0)
print('done',first,last,len(S['resources']))
