"""pass-2026-12-01 discovery (compact): OpenAlex title.search filter queries (the anonymous `search=` endpoint answered HTTP 429 on 2026-12-01; title.search filter answered 200)
for the ledger rotation head, plus historical (period-filtered), language-filtered, current-awareness queries and a small forward/backward citation chase.
Dedupe against index + candidates (DOI, normalised title). Writes hits01.json (screening input)."""
import json,re,urllib.request,urllib.parse,time,os,sys,unicodedata,html
sys.path.insert(0,'.'); from rlib import nu
B='/workspace/type1l-index/'
UA={'User-Agent':'CementIndexResearch/1.0 (mailto:research@example.org)'}
CF='cache01.jsonl'; CACHE={}
if os.path.exists(CF):
    for l in open(CF): o=json.loads(l); CACHE[o['u']]=o['d']
def get(u):
    if u in CACHE: return CACHE[u]
    for i in range(6):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)); CACHE[u]=d; open(CF,'a').write(json.dumps(dict(u=u,d=d),ensure_ascii=False)+'\n'); return d
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(10*(i+1)); continue
            if e.code in (400,404): return None
            time.sleep(3)
        except Exception: time.sleep(3)
    return None
Q=[]
def t(tp,*qs,per=None,lang=None):
    for q in qs: Q.append((tp,q,per,lang))
t('binder-international','Korean cement industry','Turkish cement','Mexican cement','Egyptian cement','Pakistan cement','Vietnam cement','Indonesian cement','Saudi Arabia cement','Russian cement')
t('binder-blended','ternary blended cement','pozzolanic cement strength','binary blended cement durability','portland pozzolan cement','slag blended cement hydration products')
t('guides','concrete construction handbook','cement chemistry textbook','concrete repair manual','concrete petrography','concrete technology lecture notes')
t('apps','concrete sleepers','concrete poles','concrete railway','concrete wind turbine tower','nuclear containment concrete','concrete offshore platform')
t('mix','mix design recycled aggregate concrete','Taguchi concrete mix','response surface methodology concrete mix','water-binder ratio optimization','aggregate-cement ratio')
t('field','field cured concrete strength','concrete in-place strength testing','ready mixed concrete retempering','concrete construction defects','concrete honeycombing')
t('supply','cement industry energy consumption','cement production statistics','cement plant location','cement trade','aggregate supply concrete industry')
t('intl','concrete practice in Japan','concrete in developing countries','cement standards comparison','concrete codes comparison','tropical climate concrete')
t('microcracking','microcrack healing concrete','crack width measurement concrete','digital image correlation concrete cracking','microcracking freeze thaw concrete','load-induced microcracking')
t('mass','mass concrete slag cement temperature','mass concrete cooling pipes','thermal crack control massive concrete','mass concrete low heat cement')
t('binder-portland','Portland cement clinker burnability','clinker grindability','Portland cement composition strength','ferrite phase hydration','C3A hydration sulfate')
t('concrete-fibers','steel fibre concrete shear','fibre reinforced concrete fatigue','PVA fibre concrete','fibre reinforced concrete impact','cellulose fibre cement')
t('scm-flyash','fly ash geopolymer concrete strength','fly ash fineness concrete','high calcium fly ash concrete','fly ash concrete carbonation','fly ash concrete chloride')
t('concrete-hpc','UHPC shrinkage','ultra-high performance concrete steel fibers','high performance concrete creep','high strength lightweight concrete','UHPC bond reinforcement')
t('cross-construction','slip form concrete construction','concrete formwork removal','concrete construction quality','precast concrete construction','concrete spraying construction')
# historical (period-filtered)
for tp,q,per in [('binder-portland','portland cement','1900-01-01:1950-12-31'),('binder-blended','slag cement','1900-01-01:1965-12-31'),('scm-flyash','fly ash','1950-01-01:1980-12-31'),('concrete-fibers','fibre reinforced','1960-01-01:1985-12-31'),('mass','mass concrete','1930-01-01:1975-12-31'),('microcracking','microcracking','1960-01-01:1985-12-31'),('concrete-hpc','high strength concrete','1960-01-01:1990-12-31'),('mix','mix design','1920-01-01:1970-12-31'),('field','concreting','1900-01-01:1960-12-31'),('apps','reinforced concrete','1900-01-01:1940-12-31')]:
    t(tp,q,per=per)
# languages
for tp,q,l in [('binder-blended','cemento','es'),('scm-flyash','cinzas volantes','pt'),('concrete-fibers','béton fibré','fr'),('mass','Massenbeton','de'),('binder-portland','cemento portland','it'),('concrete-hpc','beton','tr'),('mix','beton','id'),('microcracking','fissuration béton','fr')]:
    t(tp,q,lang=l)
# current awareness
for q in ['concrete','cement','fly ash','fibre reinforced concrete','ultra-high performance concrete','blended cement']:
    t('current-2026',q,per='2026-11-15:2026-12-31')
PR={(x[0],str(x[1]).replace('title.search:',''),x[2],x[3]) for x in json.load(open('../pass-2026-11-30/prior-queries-all.json'))}
SEL='id,doi,title,publication_year,publication_date,type,language,cited_by_count,authorships,primary_location,abstract_inverted_index,is_retracted,biblio,referenced_works'
V=[json.loads(l) for l in open(B+'research/portable/verified-sources.jsonl')]; C=[json.loads(l) for l in open(B+'research/portable/candidates.jsonl')]
DO=set((x.get('doi') or '').lower() for x in V+C if x.get('doi')); TI=set(nu(x.get('title')) for x in V+C)
hits={}; log=[]; skipped=[]
def take(w,tp,q,src):
    d=(w.get('doi') or '').replace('https://doi.org/','').lower()
    ti=w.get('title') or ''
    if not d or len(ti)<15 or w.get('is_retracted') or d in DO or nu(ti) in TI: return False
    if d in hits: return False
    hits[d]=dict(w,_topic=tp,_query=q,_src=src); return True
for tp,q,per,lang in Q:
    if (tp,q,per,lang) in PR: skipped.append([tp,q,per,lang]); continue
    f='title.search:'+q+',type:article|book-chapter|report|dissertation|book|review|standard'
    if per: a,b=per.split(':'); f+=',from_publication_date:%s,to_publication_date:%s'%(a,b)
    if lang: f+=',language:'+lang
    u='https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter='+urllib.parse.quote(f,safe=':,|')
    if tp=='current-2026': u=u.replace('sort=cited_by_count:desc','sort=publication_date:desc')
    d=get(u); res=(d or {}).get('results') or []
    n=0
    for w in res:
        if n>=(3 if tp=='current-2026' else 4): break
        if take(w,tp,q,'search'): n+=1
    log.append(dict(topic=tp,query=q,period=per,lang=lang,api='openalex title.search',n=len(res),kept=n,status='ok' if d else 'error',runDate='2026-12-01'))
    print(tp,q,per,lang,len(res),n,flush=True)
# forward chase from 6 well-cited index records in focus topics (cites: filter), 2 new each
seeds=[x for x in V if x.get('doi') and set(x.get('topics') or [])&{'binder-blended','concrete-fibers','scm-flyash','concrete-hpc','mass','microcracking'}][:400]
fw=0
for x in seeds[::67][:6]:
    w=get('https://api.openalex.org/works/doi:'+x['doi'].lower()+'?select=id')
    if not w: continue
    d=get('https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter=cites:'+w['id'].split('/')[-1])
    n=0
    for r in (d or {}).get('results') or []:
        if n>=2: break
        if take(r,(x.get('topics') or ['gaps'])[0],'cites '+x['id'],'forward:'+x['id']): n+=1; fw+=1
    log.append(dict(topic='citation-forward',query='cites '+x['id'],api='openalex cites',kept=n,runDate='2026-12-01'))
# backward chase: references of kept search hits, top-cited 12 new
refs={}
for h in list(hits.values()):
    for r in (h.get('referenced_works') or [])[:40]: refs[r.split('/')[-1]]=h
ids=list(refs); bw=[]
for i in range(0,min(len(ids),400),50):
    d=get('https://api.openalex.org/works?per-page=50&select='+SEL+'&filter=openalex_id:'+'|'.join(ids[i:i+50]))
    bw+=(d or {}).get('results') or []
bw.sort(key=lambda w:-(w.get('cited_by_count') or 0)); nb=0
for w in bw:
    if nb>=12: break
    src=refs[w['id'].split('/')[-1]]
    if take(w,src['_topic'] if src['_topic']!='current-2026' else 'gaps','refs of '+(src.get('doi') or ''),'backward'): nb+=1
log.append(dict(topic='citation-backward',query='references of 2026-12-01 hits',api='openalex openalex_id',listed=len(ids),fetched=len(bw),kept=nb,runDate='2026-12-01'))
json.dump(dict(hits=list(hits.values()),log=log,skipped=skipped,fw=fw,bw=nb),open('hits01.json','w'),ensure_ascii=False)
print('hits',len(hits),'fw',fw,'bw',nb,'skipped',len(skipped))
