"""pass-2026-11-29 harvest (queries for news, gaps, concrete-structural, cross-tests-codes, cross-environment-cost, cross-chemistry, cross-mix, cross-mechanics, scm-limestone, cross-durability, concrete-polymer-refractory, concrete-scc, concrete-architectural, concrete-pavement-pervious, concrete-precast-insitu-print); adapted from pass-2026-11-28 harvest: OpenAlex title.search backfill for the next least-covered topics in the ledger rotation (apps, mix, field, supply, intl, microcracking, mass, cross-supply-region, cross-failure-repair, binder-portland, concrete-fibers, scm-flyash, concrete-hpc, cross-construction, guides) plus backward/forward citation chases, historical (<=1990) and language sweeps, and current awareness 2026-11-20 -> 2026-11-27. Exact repeats of prior-queries-all.json skipped."""
import re,collections
import json,urllib.request,urllib.parse,time
T='t';S_='s'
Q=[]
def t(tp,*qs):
    for q in qs: Q.append((tp,T,q,None,None))

t('news','cement industry news announcement','concrete industry outlook market report','cement plant decarbonisation announcement','low-carbon cement commercialisation','cement tariff trade imports')
t('gaps','research gaps cement concrete review','knowledge gaps concrete durability','open questions cement hydration','future research directions concrete','state of the art concrete research needs')
t('concrete-structural','reinforced concrete beam shear strength','reinforced concrete column confinement','prestressed concrete beam flexure','concrete slab punching shear','reinforced concrete frame seismic','concrete deep beam strut and tie','bond reinforcement concrete','concrete flat plate','composite steel concrete beam','concrete shear wall','reinforced concrete torsion','prestress losses concrete')
t('cross-tests-codes','concrete compressive strength test cylinder','cement test method standard','concrete code provisions comparison','rapid chloride permeability test','slump test accuracy','non-destructive testing concrete rebound hammer','ultrasonic pulse velocity concrete','core test concrete in-place strength','concrete quality control acceptance','Eurocode 2 concrete','ACI 318 provisions','cement strength test mortar prism')
t('cross-environment-cost','life cycle assessment concrete','embodied carbon concrete','cement CO2 emissions','carbon capture cement','concrete cost analysis','recycled aggregate environmental impact','supplementary cementitious materials carbon footprint','cement alternative fuels','concrete sustainability assessment','carbon uptake concrete carbonation','environmental product declaration cement','cost-benefit pavement concrete')
t('cross-chemistry','C-S-H structure','hydration kinetics cement','calcium aluminate hydration','ettringite formation','portlandite carbonation','C3S hydration','pore solution chemistry','gypsum dehydration cement','clinker burning chemistry','cement admixture interaction chemistry','calcium silicate hydrate molecular simulation','sulfate balance cement')
t('cross-mix','mix proportioning high performance','superplasticizer compatibility cement','aggregate shape concrete mixture','air entraining admixture','retarder admixture concrete','shrinkage reducing admixture','viscosity modifying admixture','recycled aggregate concrete mix','sand gradation mortar','lightweight aggregate concrete mix','cement paste volume mix','water reducing admixture')
t('cross-mechanics','creep of concrete','drying shrinkage concrete','autogenous shrinkage','tensile strength concrete','fracture energy concrete','elastic modulus concrete prediction','fatigue concrete','early age strength development','concrete under impact loading','compressive stress strain curve concrete','thermal expansion concrete coefficient','restrained shrinkage cracking')
t('scm-limestone','limestone calcined clay cement','limestone filler cement hydration','Portland limestone cement','limestone powder mortar strength','limestone cement sulfate resistance','limestone cement durability','carboaluminate hydration','Type IL cement','limestone cement standard','ground limestone concrete')
t('cross-durability','chloride ingress concrete','carbonation depth concrete','freeze-thaw resistance concrete','sulfate attack concrete','alkali-silica reaction mitigation','reinforcement corrosion concrete','concrete abrasion resistance','service life prediction concrete','acid attack cement','concrete permeability durability','delayed ettringite formation','marine environment concrete durability')
t('concrete-polymer-refractory','polymer modified concrete','polymer concrete','refractory castable','latex modified concrete','epoxy resin concrete','refractory concrete high temperature','polymer impregnated concrete','calcium aluminate cement refractory','resin mortar','polymer cement composite')
t('concrete-scc','self-compacting concrete rheology','self-consolidating concrete mix design','SCC formwork pressure','SCC segregation resistance','SCC strength durability','SCC powder content','SCC precast','self-compacting concrete fibres','SCC viscosity modifying','self-compacting concrete test methods')
t('concrete-architectural','architectural concrete finish','exposed aggregate concrete','white cement concrete','coloured concrete pigments','decorative concrete','fair-faced concrete','textured concrete formliner','glass fibre reinforced concrete cladding','polished concrete floor','translucent concrete')
t('concrete-pavement-pervious','pervious concrete pavement','concrete pavement design','jointed plain concrete pavement','roller compacted concrete pavement','concrete pavement overlay','pervious concrete clogging','porous concrete mix','continuously reinforced concrete pavement','concrete pavement faulting','airport concrete pavement','permeable pavement stormwater concrete','concrete road surface texture')
t('concrete-precast-insitu-print','3D printing concrete','additive manufacturing cementitious','precast concrete connections','cast in place concrete construction','extrusion printable concrete','precast concrete production energy','tilt-up concrete','printable mortar rheology','precast prestressed hollow-core','digital fabrication concrete')
# historical
for tp,q,per in [('cross-chemistry','hydration of cement',':1960'),('cross-mix','concrete aggregates',':1955'),('cross-mechanics','strength of concrete',':1950'),('cross-durability','durability of concrete',':1965'),('cross-tests-codes','concrete testing',':1960'),('concrete-structural','reinforced concrete design',':1950'),('concrete-pavement-pervious','concrete pavements',':1960'),('concrete-polymer-refractory','refractory concrete',':1975'),('scm-limestone','limestone in cement',':1980'),('cross-environment-cost','cost of concrete construction',':1980'),('concrete-precast-insitu-print','precast concrete',':1970'),('concrete-scc','self-compacting concrete',':2000'),('concrete-architectural','architectural concrete',':1990'),('cross-chemistry','cement chemistry',':1950'),('cross-durability','concrete deterioration',':1975')]:
    Q.append((tp,S_,q,per,None))
# languages
for tp,q,l in [('lang-de','Zement Hydratation','de'),('lang-de','Betonbau Dauerhaftigkeit','de'),('lang-fr','durabilité des bétons','fr'),('lang-fr','hydratation du ciment','fr'),('lang-es','hormigón autocompactante','es'),('lang-es','durabilidad del hormigón','es'),('lang-pt','durabilidade do concreto','pt'),('lang-pt','argamassa cimentícia','pt'),('lang-ru','цементный камень','ru'),('lang-ru','железобетонные конструкции','ru'),('lang-zh','混凝土耐久性','zh'),('lang-zh','水泥水化','zh'),('lang-ja','コンクリートの耐久性','ja'),('lang-ja','水和反応 セメント','ja'),('lang-it','durabilità del calcestruzzo','it'),('lang-tr','beton dayanıklılığı','tr'),('lang-pl','cement portlandzki','pl'),('lang-id','kuat tekan beton','id'),('lang-vi','bê tông cường độ cao','vi'),('lang-ko','시멘트 수화','ko'),('lang-nl','betonconstructies','nl'),('lang-sv','cement betong hållfasthet','sv'),('lang-cs','cement hydratace','cs'),('lang-uk','залізобетон','uk'),('lang-ar','إسمنت','ar'),('lang-fa','سیمان','fa'),('lang-fi','betoni','fi'),('lang-hr','beton','hr'),('lang-hu','beton','hu'),('lang-ro','beton','ro')]:
    Q.append((tp,T,q,None,l))
# current awareness (2026-11-28 onward + recent)
for q,per in [('concrete','2026-11-28:'),('cement','2026-11-28:'),('mortar','2026-11-28:'),('limestone calcined clay','2026-10-15:'),('self-compacting concrete','2026-10-01:'),('3D printed concrete','2026-10-15:'),('pervious concrete','2026-10-01:'),('carbon concrete life cycle','2026-10-15:'),('durability concrete','2026-10-15:'),('shrinkage concrete','2026-10-01:'),('compressive strength concrete','2026-10-15:'),('cement hydration','2026-10-01:'),('reinforced concrete','2026-10-15:'),('concrete pavement','2026-10-01:')]:
    Q.append(('current-2026',S_,q,per,None))
PR={tuple(x) for x in json.load(open('prior-queries-all.json'))}
UA={'User-Agent':'CementIndexResearch/1.0 (mailto:research@example.org)'}
import os,hashlib
CF='cache-urls.jsonl'; CACHE={}
if os.path.exists(CF):
  for l in open(CF):
    try: o=json.loads(l); CACHE[o['u']]=o['d']
    except Exception: pass
def get(u):
  if u in CACHE: return CACHE[u]
  err=None
  for i in range(8):
    try:
      d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)); CACHE[u]=d
      open(CF,'a').write(json.dumps(dict(u=u,d=d),ensure_ascii=False)+'\n'); return d
    except Exception as e: err=e; time.sleep(3*(i+1))
  raise err
SEL='id,doi,title,publication_year,publication_date,type,language,cited_by_count,authorships,primary_location,abstract_inverted_index,is_retracted,open_access,biblio,referenced_works'
TY='type:article|book-chapter|report|dissertation|book|review|standard'
out={};log=[];sk=[]
for tp,mode,q,per,lang in Q:
  if (tp,q,per,lang) in PR or (tp,'title.search:'+q,per,lang) in PR: sk.append([tp,q,per,lang]); continue
  if mode==T: f='title.search:%s,%s'%(q,TY)
  else:
    f='title_and_abstract.search:%s,%s'%(q,TY)
  if per:
    a,b=per.split(':'); 
    if a: f+=',from_publication_date:'+a
    if b: f+=',to_publication_date:'+(b+'-12-31' if len(b)==4 else b)
  if lang: f+=',language:'+lang
  p={'filter':f,'per-page':25,'sort':'cited_by_count:desc' if tp!='current-2026' else 'publication_date:desc','select':SEL,'mailto':'research@example.org'}
  ent=dict(topic=tp,mode='title.search' if mode==T else 'title_and_abstract.search',query=q,period=per,language=lang,n=0,errors=[])
  try:
    d=get('https://api.openalex.org/works?'+urllib.parse.urlencode(p)); ent['returned']=len(d['results'])
    for w in d['results']:
      k=(w.get('doi') or w['id']).lower()
      if k in out: out[k]['queries'].append([tp,q]); continue
      w['queries']=[[tp,q]]; out[k]=w; ent['n']+=1
  except Exception as e: ent['errors'].append(str(e))
  log.append(ent); print(tp,q,per,ent['n'],ent['errors'],flush=True); time.sleep(0.25)

json.dump(dict(log=log,skippedRepeats=sk),open('search-log.json','w'),indent=1); json.dump(out,open('api-hits.json','w'))

def add(w,q):
  k=(w.get('doi') or w['id']).lower()
  if k in out: out[k]['queries'].append(q); return 0
  w['queries']=[q]; out[k]=w; return 1
# ---- citation chases
SD=json.load(open('../../site-data.json'))
FOCUS={'news','gaps','concrete-structural','cross-tests-codes','cross-environment-cost','cross-chemistry','cross-mix','cross-mechanics','scm-limestone','cross-durability','concrete-polymer-refractory','concrete-scc','concrete-architectural','concrete-pavement-pervious','concrete-precast-insitu-print'}
seeds=[]
for r in SD['resources']:
  if not FOCUS & set(r['topics']): continue
  m=re.search(r'10\.\d{4,9}/[^\s?#]+',r.get('url') or '')
  if m: seeds.append((r['id'],m.group(0).lower().rstrip('/.')))
print('seeds',len(seeds),flush=True)
oa={}
for i in range(0,len(seeds),40):
  try: d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'doi:'+'|'.join('https://doi.org/'+x for _,x in seeds[i:i+40]),'per-page':50,'select':'id,doi,publication_year,cited_by_count,referenced_works','mailto':'research@example.org'}))
  except Exception as ex: print('seed err',ex); continue
  for w in d['results']: oa[(w['doi'] or '').replace('https://doi.org/','').lower()]=w
  time.sleep(0.3)
sid={x:rid for rid,x in seeds}
refs=collections.defaultdict(list)
for x,w in oa.items():
  if (w.get('publication_year') or 9999)<2006:
    for r in w.get('referenced_works') or []: refs[r.split('/')[-1]].append(sid.get(x,x))
ids=[k for k,v in refs.items() if len(set(v))>=2]+[k for k,v in refs.items() if len(set(v))<2]
print('refs',len(refs),flush=True); got={}
for i in range(0,len(ids),50):
  try: d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'openalex:'+'|'.join(ids[i:i+50]),'per-page':50,'select':SEL,'mailto':'research@example.org'}))
  except Exception as ex: print('ref err',ex); continue
  for w in d['results']: got[w['id'].split('/')[-1]]=w
  time.sleep(0.3)
kb=0
for wid,w in got.items():
  cs=refs[wid]
  if len(set(cs))>=2 or (w.get('publication_year') or 9999)<1990: kb+=add(w,['citation-chase','refs of '+','.join(sorted(set(cs))[:6])])
print('backward',kb,flush=True)
top=sorted(oa.values(),key=lambda w:-(w.get('cited_by_count') or 0))[:25]
s19=[(r['id'],re.search(r'10\.\d{4,9}/[^\s?#]+',r['url']).group(0).lower().rstrip('/.')) for r in SD['resources'] if 5665<=int(r['id'][1:])<=5930 and re.search(r'10\.\d{4,9}/',r.get('url') or '')]
oa19={}
for i in range(0,len(s19),40):
  try: d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'doi:'+'|'.join('https://doi.org/'+x for _,x in s19[i:i+40]),'per-page':50,'select':'id,doi,publication_year,cited_by_count','mailto':'research@example.org'}))
  except Exception as ex: print('s19 err',ex); continue
  for w in d['results']: oa19[(w['doi'] or '').replace('https://doi.org/','').lower()]=w
  time.sleep(0.3)
sid.update({x:rid for rid,x in s19})
top19=sorted(oa19.values(),key=lambda w:-(w.get('cited_by_count') or 0))[:10]
fwdseeds=[sid.get((w['doi'] or '').replace('https://doi.org/','').lower()) for w in top+top19]
print('fwd seeds',fwdseeds,flush=True)
kf=0
for w in top+[w for w in top19 if w not in top]:
  wid=w['id'].split('/')[-1]; sd=sid.get((w['doi'] or '').replace('https://doi.org/','').lower())
  for lab,extra in (('old','to_publication_date:2010-12-31'),('new','from_publication_date:2025-01-01')):
    try:
      d=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'cites:%s,%s,type:article|book-chapter|report|dissertation|book|review'%(wid,extra),'per-page':6 if lab=='old' else 4,'sort':'cited_by_count:desc','select':SEL,'mailto':'research@example.org'}))
      kf+=sum(add(x,['citation-chase-fwd','cites '+str(sd)]) for x in d['results'])
    except Exception as ex: print('fwd err',ex)
    time.sleep(0.3)
print('forward',kf,flush=True)
json.dump(dict(log=log,skippedRepeats=sk,chase=dict(seeds=len(seeds),seedsInOpenAlex=len(oa),refs=len(refs),refsFetched=len(got),backwardKept=kb,forwardSeeds=fwdseeds,forwardKept=kf)),open('search-log.json','w'),indent=1)
json.dump(out,open('api-hits.json','w')); print('total',len(out))
