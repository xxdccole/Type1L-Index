"""pass-2026-12-09 discovery. OpenAlex now meters anonymous use (1,000 credits/day; a list query costs 10), so the topical, historical and
language queries run on the Crossref works API instead (query.bibliographic, sorted by relevance, 40 rows; kept only when every significant
query word occurs in the title, then ranked by Crossref citation count; date filters for the historical windows). OpenAlex is used only for the
current-awareness sweep (publication date 2026-12-01 onward) and the forward citation chase (cites: filter), within the remaining budget.
Backward chase: DOIs most often referenced by the kept hits (Crossref reference lists). Dedupe against the index, candidates and the unpublished
Dec 3 hit list (DOI and normalised title). Writes hits09new.json."""
import json,re,urllib.parse,time,os,sys,subprocess,collections,concurrent.futures as cf
sys.path.insert(0,'.'); from rlib import nu
B='/workspace/type1l-index/'
exec(open('queries09.py').read())
CF='cache09c.jsonl'; CACHE={}
if os.path.exists(CF):
    for l in open(CF): o=json.loads(l); CACHE[o['u']]=o['d']
def get(u):
    if u in CACHE: return CACHE[u]
    ua='CementIndexResearch/1.0' if 'crossref' in u else 'CementIndexResearch/1.0 (mailto:research@example.org)'
    for i in range(5):
        p=subprocess.run(['curl','-s','-g','-m','90','-A',ua,'-w','\n%{http_code}',u],capture_output=True,text=True)
        body,_,code=p.stdout.rpartition('\n')
        if code=='200':
            try: d=json.loads(body)
            except Exception: time.sleep(3); continue
            CACHE[u]=d; open(CF,'a').write(json.dumps(dict(u=u,d=d),ensure_ascii=False)+'\n'); return d
        if code in ('400','404'): return None
        time.sleep(8*(i+1))
    return None
STOP=set('the of and for in on a an to with by de la le les des du et en el los las y del di il per und der die das im von zur zum na w i z o do dla od po com do da em ile ve'.split())
def sigw(q): return [w for w in nu(q).split() if w not in STOP and len(w)>1]
def tmatch(q,title):
    tw=nu(title).split()
    for w in sigw(q):
        st=w[:5] if len(w)>5 else w
        if not any(x.startswith(st) for x in tw): return False
    return True
TYP={'journal-article':'article','book-chapter':'book-chapter','proceedings-article':'article','report':'report','dissertation':'dissertation','book':'book','monograph':'book','edited-book':'book','standard':'standard','reference-entry':'book-chapter'}
SELC='DOI,title,subtitle,author,issued,type,container-title,publisher,is-referenced-by-count,abstract,reference,relation,update-to'
def cr2oa(it,lang=None):
    dp=((it.get('issued') or {}).get('date-parts') or [[None]])[0]
    y=dp[0] if dp else None
    t=(it.get('title') or [''])[0]
    return dict(id=None,doi='https://doi.org/'+it['DOI'].lower(),title=re.sub(r'\s+',' ',t).strip(),publication_year=y,publication_date='-'.join(str(x) for x in dp if x) if y else None,type=TYP.get(it.get('type'),'article'),
      language=lang or it.get('language') or 'en',cited_by_count=it.get('is-referenced-by-count'),authorships=[dict(author=dict(display_name=(a.get('given','')+' '+a.get('family','')).strip() or a.get('name',''))) for a in it.get('author') or []],
      primary_location=dict(source=dict(display_name=(it.get('container-title') or [None])[0])),abstract_inverted_index=None,is_retracted=bool(it.get('update-to')),referenced_dois=[r['DOI'].lower() for r in it.get('reference') or [] if r.get('DOI')],crossrefType=it.get('type'))
PR={(x[0],str(x[1]).replace('title.search:',''),x[2],x[3]) for x in json.load(open('prior-queries-dec03.json'))}
PR|={(e['topic'],e['query'],e.get('period'),e.get('lang')) for e in json.load(open('../pass-2026-12-03/hits03.json'))['log'] if 'query' in e}
V=[json.loads(l) for l in open(B+'research/portable/verified-sources.jsonl')]; C=[json.loads(l) for l in open(B+'research/portable/candidates.jsonl')]
H3=json.load(open('../pass-2026-12-03/hits03.json'))['hits']
DO=set((x.get('doi') or '').lower() for x in V+C if x.get('doi'))|set((x.get('doi') or '').replace('https://doi.org/','').lower() for x in H3)
TI=set(nu(x.get('title')) for x in V+C+H3)
hits={}; log=[]; skipped=[]
BADT=re.compile(r'^(front matter|back matter|index|contents|table of contents|preface|editorial|erratum|corrigendum|book review|reviews?|discussion|closure|news|announcement)\b',re.I)
def take(w,tp,q,src):
    d=(w.get('doi') or '').replace('https://doi.org/','').lower(); ti=w.get('title') or ''
    if not d or len(ti)<15 or w.get('is_retracted') or d in DO or nu(ti) in TI or BADT.match(ti) or d in hits: return False
    hits[d]=dict(w,_topic=tp,_query=q,_src=src); TI.add(nu(ti)); return True
def crq(a):
    tp,q,per,lang=a
    f='type:journal-article,type:book-chapter,type:proceedings-article,type:report,type:dissertation,type:book,type:monograph,type:standard,type:edited-book'
    if per: x,y=per.split(':'); f+=',from-pub-date:%s,until-pub-date:%s'%(x[:10],y[:10])
    u='https://api.crossref.org/works?rows=40&select='+SELC+'&filter='+f+'&query.bibliographic='+urllib.parse.quote(q)
    return a,u,get(u)
work=[a for a in Q if a[0]!='current-2026']
cur=[a for a in Q if a[0]=='current-2026']
todo=[a for a in work if a not in PR]; skipped=[list(a) for a in work+cur if a in PR]
with cf.ThreadPoolExecutor(3) as ex:
    for (tp,q,per,lang),u,d in ex.map(crq,todo):
        items=((d or {}).get('message') or {}).get('items') or []
        ok=[it for it in items if tmatch(q,(it.get('title') or [''])[0])]
        ok.sort(key=lambda it:-(it.get('is-referenced-by-count') or 0)); n=0
        for it in ok:
            if n>=4: break
            if take(cr2oa(it,lang),tp,q,'search'): n+=1
        log.append(dict(topic=tp,query=q,period=per,lang=lang,api='crossref query.bibliographic',url=u,n=len(items),titleMatched=len(ok),kept=n,status='ok' if d else 'error',runDate='2026-12-09'))
        print(tp,q,per,lang,len(items),len(ok),n,flush=True)
# current awareness via OpenAlex (date-sorted, 2026-12-01 onward)
SEL='id,doi,title,publication_year,publication_date,type,language,cited_by_count,authorships,primary_location,abstract_inverted_index,is_retracted,biblio,referenced_works'
for tp,q,per,lang in cur:
    if (tp,q,per,lang) in PR: continue
    f='title.search:'+q+',type:article|book-chapter|report|dissertation|book|review|standard,from_publication_date:2026-12-01,to_publication_date:2026-12-31'
    u='https://api.openalex.org/works?per-page=25&sort=publication_date:desc&select='+SEL+'&filter='+urllib.parse.quote(f,safe=':,|')
    d=get(u); res=(d or {}).get('results') or []; n=0
    for w in res:
        if n>=3: break
        if take(w,tp,q,'search'): n+=1
    log.append(dict(topic=tp,query=q,period=per,lang=lang,api='openalex title.search',n=len(res),kept=n,status='ok' if d else 'error',runDate='2026-12-09'))
    print(tp,q,len(res),n,flush=True)
# forward chase (OpenAlex cites:), 8 seeds from the focus topics, 2 new each
FOC={'concrete-mass-rcc','scm-natural','binder-international','binder-blended','microcracking','mass','concrete-fibers','scm-flyash','guides','apps','mix','field','supply','intl','binder-portland'}
seeds=[x for x in V if x.get('doi') and set(x.get('topics') or [])&FOC][:800]; fw=0
for x in seeds[::97][:8]:
    w=get('https://api.openalex.org/works/doi:'+x['doi'].lower()+'?select=id')
    if not w: continue
    d=get('https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter=cites:'+w['id'].split('/')[-1])
    n=0
    for r in (d or {}).get('results') or []:
        if n>=2: break
        tp=[t for t in (x.get('topics') or []) if t in FOC] or (x.get('topics') or ['gaps'])
        if take(r,tp[0],'cites '+x['id'],'forward:'+x['id']): n+=1; fw+=1
    log.append(dict(topic='citation-forward',query='cites '+x['id'],api='openalex cites',kept=n,runDate='2026-12-09'))
# backward chase: DOIs most referenced by the kept Crossref hits
cnt=collections.Counter(r for h in hits.values() for r in set(h.get('referenced_dois') or []))
cand=[r for r,c in cnt.most_common(80) if c>=2 and r not in DO and r not in hits][:30]; nb=0
def crd(dd): return dd,get('https://api.crossref.org/works/'+urllib.parse.quote(dd,safe='/'))
src_of={}
for h in hits.values():
    for r in h.get('referenced_dois') or []: src_of.setdefault(r,h)
with cf.ThreadPoolExecutor(3) as ex: got=list(ex.map(crd,cand))
got=[(dd,(j or {}).get('message')) for dd,j in got if j]
got.sort(key=lambda t:-(t[1].get('is-referenced-by-count') or 0))
for dd,m in got:
    if nb>=12: break
    s=src_of[dd]
    if take(cr2oa(m),s['_topic'] if s['_topic']!='current-2026' else 'gaps','refs of '+s['doi'],'backward'): nb+=1
log.append(dict(topic='citation-backward',query='DOIs referenced by >=2 of the 2026-12-09 new hits',api='crossref works (reference lists, then per-DOI)',listed=len(cand),fetched=len(got),kept=nb,runDate='2026-12-09'))
json.dump(dict(hits=list(hits.values()),log=log,skipped=skipped,fw=fw,bw=nb),open('hits09new.json','w'),ensure_ascii=False)
print('hits',len(hits),'fw',fw,'bw',nb,'skipped',len(skipped))
