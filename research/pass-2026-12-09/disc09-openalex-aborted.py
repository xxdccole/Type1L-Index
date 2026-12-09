"""ABORTED 2026-12-09 after 3 queries: OpenAlex answered with a 1,000-credit/day anonymous budget, so discovery moved to disc09c.py (Crossref). Kept for the record. pass-2026-12-09 discovery (copied from pass-2026-12-03/disc03.py; Dec 3 hits used as an extra dedupe set) (compact): OpenAlex title.search filter queries (title.search filter, as on 2026-12-01)
for the ledger rotation head, plus historical (period-filtered), language-filtered, current-awareness queries and a small forward/backward citation chase.
Dedupe against index + candidates (DOI, normalised title). Writes hits09new.json (screening input)."""
import json,re,urllib.request,urllib.parse,time,os,sys,unicodedata,html
sys.path.insert(0,'.'); from rlib import nu
B='/workspace/type1l-index/'
UA={'User-Agent':'CementIndexResearch/1.0 (mailto:research@example.org)'}
CF='cache09.jsonl'; CACHE={}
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
t('concrete-mass-rcc','RCC dam interface shear','mass concrete thermal stress prediction','concrete dam aging','roller compacted concrete fly ash content','mass concrete cooling water','gravity dam concrete properties','mass concrete placement temperature')
t('scm-natural','natural pozzolan concrete durability','volcanic ash blended cement','pumice pozzolan concrete','zeolite cement mortar','diatomaceous earth cement','volcanic tuff pozzolan','natural pozzolan alkali silica')
t('binder-international','CEM II/A-LL','CEM III cement concrete','Portland composite cement EN 197','CEM II/B-M','limestone Portland cement Europe','ordinary Portland cement 53 grade','Portland pozzolana cement India')
t('binder-blended','ternary blended cement','Portland limestone cement concrete durability','blended cement hydration','binary blended cement strength','Type IP cement','slag blended cement concrete','performance specification cement ASTM C1157')
t('guides','concrete construction manual','concrete technology textbook','guide for concrete inspection','concrete quality control handbook','concrete practice training','guide to durable concrete')
t('apps','industrial concrete floor','precast prestressed bridge girder','concrete bridge deck performance','concrete floor slab curling','concrete tunnel lining segments','concrete parking structure')
t('mix','concrete mix proportioning method','water-cement ratio law','aggregate packing density concrete','optimized aggregate gradation concrete','paste volume concrete','concrete mixture optimization')
t('field','hot weather concreting','cold weather concreting','plastic shrinkage cracking field','concrete finishing practices','concrete consolidation vibration','in-place concrete strength maturity')
t('supply','cement shortage','ready-mixed concrete industry','cement imports','cement plant capacity','aggregate supply concrete','cement distribution logistics')
t('intl','Canadian concrete practice','CSA A23.1','European concrete standards EN 206','Eurocode 2 concrete','UK concrete practice','Canadian cement industry')
t('microcracking','interfacial transition zone concrete','microcracking concrete loading','ITZ porosity aggregate paste','microcrack drying shrinkage','acoustic emission concrete cracking','micro-cracking image analysis concrete')
t('mass','thermal control plan concrete','temperature differential mass concrete footing','mat foundation concrete temperature','massive concrete heat of hydration simulation','thermal cracking bridge pier','mass concrete insulation')
t('binder-portland','Portland cement clinker phases','Type II cement sulfate','air-entraining Portland cement','Type III cement early strength','tricalcium aluminate cement sulfate resistance','Portland cement fineness strength','alite belite clinker')
t('concrete-fibers','steel fibre reinforced concrete flexural toughness','polypropylene fibre concrete','glass fibre reinforced concrete','basalt fibre concrete','macro synthetic fibre','hybrid fibre concrete','fibre reinforced concrete shear')
t('scm-flyash','fly ash concrete long-term strength','fly ash particle size','fly ash cement paste microstructure','fly ash concrete curing temperature','ponded fly ash concrete','fly ash mass concrete','fly ash concrete freeze thaw')
for tp,q,per in [('concrete-mass-rcc','concrete dam','1900-01-01:1950-12-31'),('scm-natural','trass','1900-01-01:1980-12-31'),('binder-international','Portland cement standard','1900-01-01:1960-12-31'),('binder-blended','blended cement','1950-01-01:1990-12-31'),('guides','concrete practice','1900-01-01:1950-12-31'),('apps','concrete bridge','1900-01-01:1945-12-31'),('mix','proportioning concrete','1900-01-01:1960-12-31'),('field','winter concreting','1920-01-01:1980-12-31'),('supply','cement industry','1900-01-01:1960-12-31'),('intl','Canadian concrete','1930-01-01:1990-12-31'),('microcracking','microcracking concrete','1960-01-01:1995-12-31'),('mass','heat of hydration','1925-01-01:1975-12-31'),('binder-portland','Portland cement','1880-01-01:1930-12-31'),('concrete-fibers','fibre reinforced concrete','1960-01-01:1990-12-31'),('scm-flyash','fly ash concrete','1950-01-01:1985-12-31')]:
    t(tp,q,per=per)
for tp,q,l in [('concrete-mass-rcc','béton compacté au rouleau','fr'),('scm-natural','puzolana natural','es'),('binder-international','cemento Portland compuesto','es'),('binder-blended','Hüttenzement','de'),('mix','dosaggio calcestruzzo','it'),('field','betonowanie zimą','pl'),('microcracking','microfissuration béton','fr'),('concrete-fibers','concreto reforçado com fibras','pt'),('scm-flyash','uçucu kül beton','tr'),('binder-portland','Portlandzement Klinker','de'),('mass','hormigón masivo','es'),('intl','betonnorm','nl'),('apps','prefabbricati calcestruzzo','it'),('guides','manual del hormigón','es')]:
    t(tp,q,lang=l)
for q in ['concrete durability','cement hydration','fly ash','fibre reinforced concrete','mass concrete','natural pozzolan','supplementary cementitious','concrete cracking','Portland cement']:
    t('current-2026',q,per='2026-12-01:2026-12-31')
PR={(x[0],str(x[1]).replace('title.search:',''),x[2],x[3]) for x in json.load(open('prior-queries-dec03.json'))}
PR|={(e['topic'],e['query'],e.get('period'),e.get('lang')) for e in json.load(open('../pass-2026-12-03/hits03.json'))['log'] if 'query' in e}
SEL='id,doi,title,publication_year,publication_date,type,language,cited_by_count,authorships,primary_location,abstract_inverted_index,is_retracted,biblio,referenced_works'
V=[json.loads(l) for l in open(B+'research/portable/verified-sources.jsonl')]; C=[json.loads(l) for l in open(B+'research/portable/candidates.jsonl')]
H3=json.load(open('../pass-2026-12-03/hits03.json'))['hits']
DO=set((x.get('doi') or '').lower() for x in V+C if x.get('doi'))|set((x.get('doi') or '').replace('https://doi.org/','').lower() for x in H3); TI=set(nu(x.get('title')) for x in V+C+H3)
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
    log.append(dict(topic=tp,query=q,period=per,lang=lang,api='openalex title.search',n=len(res),kept=n,status='ok' if d else 'error',runDate='2026-12-09'))
    print(tp,q,per,lang,len(res),n,flush=True)
# forward chase from 6 well-cited index records in focus topics (cites: filter), 2 new each
seeds=[x for x in V if x.get('doi') and set(x.get('topics') or [])&{'concrete-mass-rcc','scm-natural','binder-international','binder-blended','microcracking','mass','concrete-fibers','scm-flyash'}][:400]
fw=0
for x in seeds[::53][:8]:
    w=get('https://api.openalex.org/works/doi:'+x['doi'].lower()+'?select=id')
    if not w: continue
    d=get('https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter=cites:'+w['id'].split('/')[-1])
    n=0
    for r in (d or {}).get('results') or []:
        if n>=2: break
        if take(r,(x.get('topics') or ['gaps'])[0],'cites '+x['id'],'forward:'+x['id']): n+=1; fw+=1
    log.append(dict(topic='citation-forward',query='cites '+x['id'],api='openalex cites',kept=n,runDate='2026-12-09'))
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
log.append(dict(topic='citation-backward',query='references of 2026-12-09 new hits',api='openalex openalex_id',listed=len(ids),fetched=len(bw),kept=nb,runDate='2026-12-09'))
json.dump(dict(hits=list(hits.values()),log=log,skipped=skipped,fw=fw,bw=nb),open('hits09new.json','w'),ensure_ascii=False)
print('hits',len(hits),'fw',fw,'bw',nb,'skipped',len(skipped))
