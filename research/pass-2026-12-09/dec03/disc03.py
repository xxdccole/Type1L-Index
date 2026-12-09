"""pass-2026-12-03 discovery (copied from pass-2026-12-02/disc02.py) (compact): OpenAlex title.search filter queries (title.search filter, as on 2026-12-01)
for the ledger rotation head, plus historical (period-filtered), language-filtered, current-awareness queries and a small forward/backward citation chase.
Dedupe against index + candidates (DOI, normalised title). Writes hits03.json (screening input)."""
import json,re,urllib.request,urllib.parse,time,os,sys,unicodedata,html
sys.path.insert(0,'.'); from rlib import nu
B='/workspace/type1l-index/'
UA={'User-Agent':'CementIndexResearch/1.0 (mailto:research@example.org)'}
CF='cache03.jsonl'; CACHE={}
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
t('concrete-pavement-pervious','pervious concrete infiltration rate','pervious concrete compressive strength','pervious concrete mix design aggregate size','permeable interlocking concrete pavers','concrete pavement joint sealing','concrete pavement punchout','roller-compacted concrete pavement fatigue')
t('concrete-precast-insitu-print','3D printed concrete interlayer bond','3D printing concrete reinforcement','precast concrete sandwich panel','precast segmental bridge','prestressed hollow core','precast concrete pipe','buildability 3D concrete printing')
t('concrete-circular','recycled aggregate concrete compressive strength','recycled aggregate concrete shrinkage','recycled concrete aggregate carbonation treatment','construction demolition waste concrete','recycled plastic fibres concrete','CO2 curing concrete','carbonated recycled aggregate')
t('concrete-repair-grout-overlay','concrete overlay bond','bonded concrete overlay','repair mortar compatibility','cementitious grout bleeding','prepacked aggregate grout','bridge deck overlay latex','engineered cementitious composite repair')
t('standards','EN 197-1','ASTM C595','ASTM C150','ASTM C1157','cement standard comparison','concrete exposure class','EN 206 durability')
t('dot','state department of transportation concrete specification','bridge deck cracking','high performance concrete bridge deck','DOT pavement concrete mixtures','transportation research concrete materials')
t('carbon','cement plant CO2 capture','carbon capture utilization concrete','clinker substitution','embodied carbon reduction concrete buildings','decarbonization cement industry')
t('fresh','fresh concrete rheology','concrete slump','concrete air content','setting time concrete','concrete pumpability')
t('strength','concrete compressive strength prediction','concrete strength curing temperature','early-age concrete strength','high-strength concrete compressive','compressive strength development blended cement')
t('durability','chloride ingress concrete','concrete carbonation resistance','reinforcement corrosion concrete','concrete freeze-thaw','concrete sulfate attack')
t('scm','supplementary cementitious materials','pozzolanic reactivity','ground granulated blast furnace slag concrete','rice husk ash concrete','blended cement durability')
t('pavement','concrete pavement performance','concrete pavement deterioration','airfield concrete pavement','concrete pavement maintenance','concrete pavement temperature')
t('scm-clay','calcined clay cement','metakaolin mortar','calcined clay concrete','kaolinitic clay calcination','metakaolin geopolymer')
t('concrete-heavyweight','heavyweight concrete','radiation shielding concrete gamma','barite concrete','magnetite concrete','shielding concrete aggregates')
t('binder-white-masonry','masonry mortar','masonry cement','lime mortar','white cement concrete','coloured concrete pigment','plaster mortar')
# historical (period-filtered)
for tp,q,per in [('concrete-pavement-pervious','concrete road','1900-01-01:1945-12-31'),('concrete-precast-insitu-print','precast','1930-01-01:1975-12-31'),('concrete-circular','recycled concrete','1970-01-01:1999-12-31'),('concrete-repair-grout-overlay','grout','1950-01-01:1985-12-31'),('standards','cement specification','1900-01-01:1965-12-31'),('dot','highway concrete','1920-01-01:1970-12-31'),('carbon','cement kiln','1950-01-01:1990-12-31'),('fresh','workability','1930-01-01:1975-12-31'),('strength','compressive strength concrete','1900-01-01:1960-12-31'),('durability','durability of concrete','1930-01-01:1980-12-31'),('scm','pozzolana','1900-01-01:1975-12-31'),('pavement','concrete pavement','1941-01-01:1975-12-31'),('scm-clay','metakaolin','1970-01-01:2000-12-31'),('concrete-heavyweight','shielding concrete','1950-01-01:1985-12-31'),('binder-white-masonry','masonry cement','1900-01-01:1980-12-31')]:
    t(tp,q,per=per)
# languages
for tp,q,l in [('concrete-pavement-pervious','hormigón permeable','es'),('concrete-precast-insitu-print','Fertigteil Beton','de'),('concrete-circular','béton recyclé','fr'),('concrete-repair-grout-overlay','reparo concreto','pt'),('standards','norma cemento','it'),('durability','beton dayanıklılık','tr'),('scm','popiół lotny beton','pl'),('scm-clay','argila calcinada','pt'),('binder-white-masonry','mortier chaux','fr'),('strength','Druckfestigkeit Beton','de'),('fresh','trabajabilidad hormigón','es'),('pavement','betonverharding','nl')]:
    t(tp,q,lang=l)
# current awareness (since 2026-12-01)
for q in ['concrete','cement','pervious concrete','recycled aggregate','calcined clay','concrete pavement','3D printed concrete','geopolymer','limestone cement']:
    t('current-2026',q,per='2026-12-01:2026-12-31')
PR={(x[0],str(x[1]).replace('title.search:',''),x[2],x[3]) for x in json.load(open('prior-queries-all.json'))}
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
    log.append(dict(topic=tp,query=q,period=per,lang=lang,api='openalex title.search',n=len(res),kept=n,status='ok' if d else 'error',runDate='2026-12-03'))
    print(tp,q,per,lang,len(res),n,flush=True)
# forward chase from 6 well-cited index records in focus topics (cites: filter), 2 new each
seeds=[x for x in V if x.get('doi') and set(x.get('topics') or [])&{'concrete-pavement-pervious','concrete-precast-insitu-print','concrete-circular','concrete-repair-grout-overlay','scm-clay','concrete-heavyweight','binder-white-masonry','pavement'}][:400]
fw=0
for x in seeds[::53][:8]:
    w=get('https://api.openalex.org/works/doi:'+x['doi'].lower()+'?select=id')
    if not w: continue
    d=get('https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter=cites:'+w['id'].split('/')[-1])
    n=0
    for r in (d or {}).get('results') or []:
        if n>=2: break
        if take(r,(x.get('topics') or ['gaps'])[0],'cites '+x['id'],'forward:'+x['id']): n+=1; fw+=1
    log.append(dict(topic='citation-forward',query='cites '+x['id'],api='openalex cites',kept=n,runDate='2026-12-03'))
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
log.append(dict(topic='citation-backward',query='references of 2026-12-03 hits',api='openalex openalex_id',listed=len(ids),fetched=len(bw),kept=nb,runDate='2026-12-03'))
json.dump(dict(hits=list(hits.values()),log=log,skipped=skipped,fw=fw,bw=nb),open('hits03.json','w'),ensure_ascii=False)
print('hits',len(hits),'fw',fw,'bw',nb,'skipped',len(skipped))
