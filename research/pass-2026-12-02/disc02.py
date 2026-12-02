"""pass-2026-12-02 discovery (copied from disc01.py) (compact): OpenAlex title.search filter queries (title.search filter, as on 2026-12-01)
for the ledger rotation head, plus historical (period-filtered), language-filtered, current-awareness queries and a small forward/backward citation chase.
Dedupe against index + candidates (DOI, normalised title). Writes hits02.json (screening input)."""
import json,re,urllib.request,urllib.parse,time,os,sys,unicodedata,html
sys.path.insert(0,'.'); from rlib import nu
B='/workspace/type1l-index/'
UA={'User-Agent':'CementIndexResearch/1.0 (mailto:research@example.org)'}
CF='cache02.jsonl'; CACHE={}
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
t('cross-failure-repair','concrete delamination bridge deck repair','concrete crack injection epoxy','cathodic protection reinforced concrete','concrete column jacketing','concrete repair mortar bond','fire damaged concrete assessment','carbon fibre strengthening concrete beams','concrete structure rehabilitation')
t('cross-supply-region','cement industry China','cement industry India','cement industry Africa','cement industry Brazil','cement plant capacity utilization','cement price','limestone quarry cement','European cement industry')
t('news','cement industry decarbonization roadmap','carbon capture cement plant','cement sector policy','construction industry concrete demand')
t('gaps','research needs concrete','knowledge gaps cement','future research directions concrete','challenges in concrete technology')
t('concrete-structural','reinforced concrete beam shear strength','punching shear slab','prestressed concrete girder','reinforced concrete column confinement','bond reinforcing bar concrete','reinforced concrete deflection')
t('cross-tests-codes','compressive strength test cylinder size','rebound hammer concrete','ultrasonic pulse velocity concrete','rapid chloride permeability test','slump test concrete','concrete core strength')
t('cross-environment-cost','cement CO2 emissions reduction','concrete life cycle cost','embodied carbon concrete','cement kiln alternative fuels','concrete carbon footprint')
t('cross-chemistry','calcium silicate hydrate structure','ettringite formation','portlandite carbonation','cement hydration kinetics','pore solution chemistry cement','tricalcium silicate hydration')
t('cross-mix','superplasticizer cement compatibility','air entraining admixture','set retarding admixture','aggregate grading concrete','water reducing admixture','concrete rheology')
t('cross-mechanics','concrete fracture energy','concrete creep model','concrete tensile strength','concrete elastic modulus','size effect concrete','concrete under multiaxial stress')
t('scm-limestone','limestone filler cement','Portland limestone cement','limestone powder concrete','limestone calcined clay cement durability','carboaluminate')
t('cross-durability','alkali silica reaction mitigation','concrete freeze thaw resistance','chloride diffusion concrete','sulfate resistance cement','delayed ettringite formation','concrete carbonation depth')
t('concrete-polymer-refractory','polymer concrete','polymer modified mortar','refractory castable','epoxy concrete','latex modified concrete','calcium aluminate refractory')
t('concrete-scc','self-compacting concrete','self-consolidating concrete','SCC rheology','self-compacting concrete fly ash','self-compacting concrete formwork pressure')
t('concrete-architectural','board-formed concrete','concrete aesthetics','sandblasted concrete surface','concrete surface colour uniformity')
# historical (period-filtered)
for tp,q,per in [('cross-chemistry','hydration','1900-01-01:1955-12-31'),('cross-durability','frost','1920-01-01:1965-12-31'),('concrete-structural','reinforced concrete','1941-01-01:1965-12-31'),('cross-tests-codes','concrete testing','1900-01-01:1960-12-31'),('cross-mix','admixtures','1940-01-01:1975-12-31'),('cross-mechanics','creep of concrete','1930-01-01:1975-12-31'),('scm-limestone','limestone','1960-01-01:1995-12-31'),('concrete-polymer-refractory','polymer concrete','1965-01-01:1990-12-31'),('cross-failure-repair','repair of concrete','1950-01-01:1985-12-31'),('cross-supply-region','cement industry','1900-01-01:1960-12-31'),('concrete-scc','self-compacting','1995-01-01:2003-12-31')]:
    t(tp,q,per=per)
# languages
for tp,q,l in [('cross-durability','Dauerhaftigkeit Beton','de'),('cross-chemistry','hydratation ciment','fr'),('concrete-scc','hormigón autocompactante','es'),('cross-tests-codes','ensaios concreto','pt'),('scm-limestone','calcare','it'),('concrete-structural','betonarme','tr'),('cross-mix','beton','pl'),('concrete-structural','beton','nl')]:
    t(tp,q,lang=l)
# current awareness
for q in ['concrete','cement','self-compacting concrete','limestone','reinforced concrete','concrete durability']:
    t('current-2026',q,per='2026-11-25:2026-12-31')
PR={(x[0],str(x[1]).replace('title.search:',''),x[2],x[3]) for x in json.load(open('../pass-2026-12-01/prior-queries-all.json'))}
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
    log.append(dict(topic=tp,query=q,period=per,lang=lang,api='openalex title.search',n=len(res),kept=n,status='ok' if d else 'error',runDate='2026-12-02'))
    print(tp,q,per,lang,len(res),n,flush=True)
# forward chase from 6 well-cited index records in focus topics (cites: filter), 2 new each
seeds=[x for x in V if x.get('doi') and set(x.get('topics') or [])&{'cross-durability','concrete-scc','scm-limestone','cross-chemistry','concrete-structural','cross-mechanics'}][:400]
fw=0
for x in seeds[::53][:8]:
    w=get('https://api.openalex.org/works/doi:'+x['doi'].lower()+'?select=id')
    if not w: continue
    d=get('https://api.openalex.org/works?per-page=25&sort=cited_by_count:desc&select='+SEL+'&filter=cites:'+w['id'].split('/')[-1])
    n=0
    for r in (d or {}).get('results') or []:
        if n>=2: break
        if take(r,(x.get('topics') or ['gaps'])[0],'cites '+x['id'],'forward:'+x['id']): n+=1; fw+=1
    log.append(dict(topic='citation-forward',query='cites '+x['id'],api='openalex cites',kept=n,runDate='2026-12-02'))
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
log.append(dict(topic='citation-backward',query='references of 2026-12-02 hits',api='openalex openalex_id',listed=len(ids),fetched=len(bw),kept=nb,runDate='2026-12-02'))
json.dump(dict(hits=list(hits.values()),log=log,skipped=skipped,fw=fw,bw=nb),open('hits02.json','w'),ensure_ascii=False)
print('hits',len(hits),'fw',fw,'bw',nb,'skipped',len(skipped))
