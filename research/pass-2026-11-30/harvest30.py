"""pass-2026-11-30 harvest (from harvest29.py): OpenAlex title.search backfill for the ledger rotation head (concrete-circular, concrete-repair-grout-overlay, standards, dot, carbon, fresh, strength, durability, scm, pavement, scm-clay, concrete-heavyweight, binder-white-masonry, concrete-mass-rcc, scm-natural) plus historical period searches, 30 language sweeps, current awareness from 2026-11-29 and backward/forward citation chases (forward seeds include R5931-R6171). 429 responses honour Retry-After. Exact repeats of prior-queries-all.json skipped."""
import re,collections
import json,urllib.request,urllib.error,urllib.parse,time
T='t';S_='s'
Q=[]
def t(tp,*qs):
    for q in qs: Q.append((tp,T,q,None,None))

t('concrete-circular','recycled fine aggregate mortar','recycled aggregate concrete creep','recycled aggregate concrete beams','recycled concrete aggregate base course','circular economy cement concrete','waste plastic aggregate concrete','crumb rubber concrete','ceramic waste aggregate concrete','recycled aggregate pre-soaking','recycled concrete fines carbonation','recycled aggregate concrete fatigue','brick rubble aggregate concrete')
t('concrete-repair-grout-overlay','ultra-thin whitetopping','unbonded concrete overlay','hydrodemolition','repair mortar shrinkage cracking','column jacketing concrete','polymer modified repair mortar','electrochemical chloride extraction','realkalisation concrete','cementitious grout rheology','bacterial self-healing concrete','overlay bond shear strength','surface treatment concrete protection')
t('standards','EN 197-5','ASTM C1600','GB 175 cement','EN 12390','Vicat needle setting','ASTM C1202','ASTM C1260','Blaine fineness','prescriptive versus performance specification concrete','ISO cement test','BS 12 Portland cement','Japanese Industrial Standard concrete')
t('dot','bridge deck overlay performance state','highway concrete curing compound','pooled fund concrete','surface resistivity specification concrete','NCHRP concrete','Iowa Department of Transportation concrete','Texas Department of Transportation concrete','Minnesota concrete pavement','Caltrans concrete','Kansas Department of Transportation','highway agency alkali silica specification','bridge deck cracking survey')
t('carbon','cement kiln waste heat recovery','oxyfuel cement kiln','calcium looping cement','building concrete carbon footprint','biochar cement composite','carbon neutral cement 2050','electrification cement kiln','clinker factor reduction','CO2 emission factor cement production','green concrete','cement plant energy efficiency','net zero concrete')
t('fresh','concrete air void system','yield stress fresh concrete','concrete rheometer','flow table mortar','concrete pumping lubrication layer','calorimetry setting cement','concrete finishing evaporation','vibration fresh concrete compaction','mixing time concrete','flash set cement','hot weather concreting workability','fresh concrete temperature')
t('strength','size effect compressive strength concrete','high volume fly ash concrete strength','Abrams water cement ratio','splitting tensile strength concrete','compressive strength machine learning concrete','in-situ strength concrete structures','gel space ratio','curing temperature strength concrete','concrete strength variability','slag concrete strength development','cement strength class','long-term strength concrete')
t('durability','chloride binding cement','carbonation-induced corrosion','alkali carbonate reaction','sewer concrete biogenic corrosion','salt crystallization concrete','tidal zone concrete','electrical resistivity concrete durability','pitting corrosion reinforcing steel','salt scaling concrete','sulfuric acid resistance concrete','air permeability cover concrete','performance-based durability design concrete')
t('scm','supplementary cementitious materials hydration','pozzolanic reaction kinetics','slag fly ash ternary','biomass ash cement','waste glass powder pozzolan','sewage sludge ash cement','copper slag cement','steel slag cement','blended cement pore solution','blended cement hydration model','cement replacement microstructure','wood ash cement')
t('pavement','concrete pavement fatigue','load transfer concrete pavement','two-lift concrete pavement','concrete pavement smoothness','precast concrete pavement','fibre reinforced concrete pavement','concrete pavement joint deterioration','concrete pavement thermal stresses','subbase erosion concrete pavement','concrete pavement noise','mechanistic-empirical concrete pavement','concrete pavement life cycle cost')
t('scm-clay','calcined clay superplasticizer','low grade kaolinitic clay','flash calcined clay','calcined clay alkali silica reaction','metakaolin sulfate','calcined clay carbonation','LC3 hydration','calcined marl','calcined clay mortar','metakaolin high performance concrete','calcined clay industrial production','montmorillonite calcined')
t('concrete-heavyweight','hematite concrete','serpentine concrete','lead slag concrete','boron carbide concrete','colemanite concrete','barium concrete','spent fuel cask concrete','ilmenite concrete','high density mortar','attenuation coefficient concrete','neutron attenuation concrete','limonite concrete')
t('binder-white-masonry','white cement production','concrete masonry unit','masonry grout','stucco','rendering mortar','lime cement mortar strength','masonry mortar durability','mortar joint masonry','thin-bed mortar','natural cement','Rosendale cement','hollow concrete block')
t('concrete-mass-rcc','RCC pavement','mass concrete thermal control','dam concrete creep','RCC compaction','mass concrete fly ash','foundation mat thermal cracking','RCC dam seepage','mass concrete finite element temperature','cemented sand gravel','RCC strength','mass concrete curing','arch dam concrete')
t('scm-natural','volcanic pumice cement','natural zeolite concrete','perlite pozzolan','volcanic tuff cement','sugarcane bagasse ash concrete','wheat straw ash','corn cob ash','oil shale ash','volcanic scoria','calcined diatomite','natural pozzolan alkali-activated','Santorin earth')
# historical
for tp,q,per in [('concrete-circular','reuse of concrete',':1990'),('concrete-repair-grout-overlay','grouting',':1970'),('standards','cement specifications',':1950'),('dot','highway concrete',':1960'),('carbon','cement kiln',':1970'),('fresh','consistency of concrete',':1950'),('strength','strength of cement',':1940'),('durability','sea water concrete',':1950'),('scm','pozzolans',':1960'),('pavement','concrete roads',':1950'),('scm-clay','burnt clay',':1980'),('concrete-heavyweight','heavy concrete',':1980'),('binder-white-masonry','mortars',':1950'),('concrete-mass-rcc','dam concrete',':1950'),('scm-natural','volcanic ash',':1960'),('durability','corrosion of reinforcement','1966:1985'),('fresh','fresh concrete','1961:1985'),('carbon','cement energy','1971:1995'),('concrete-circular','recycled aggregate','1991:2000'),('pavement','concrete pavement','1961:1980')]:
    Q.append((tp,S_,q,per,None))
# languages
for tp,q,l in [('lang-de','Betoninstandsetzung','de'),('lang-de','Weißzement','de'),('lang-fr','béton compacté au rouleau','fr'),('lang-fr','ciment blanc','fr'),('lang-es','hormigón compactado con rodillo','es'),('lang-es','puzolana natural','es'),('lang-pt','concreto reciclado','pt'),('lang-pt','pozolana natural','pt'),('lang-it','malta di calce','it'),('lang-ru','зола уноса','ru'),('lang-ru','ремонт бетона','ru'),('lang-zh','碾压混凝土','zh'),('lang-zh','再生混凝土','zh'),('lang-zh','防辐射混凝土','zh'),('lang-ja','ローラ転圧コンクリート','ja'),('lang-ja','補修 コンクリート','ja'),('lang-ko','재생골재','ko'),('lang-pl','beton ciężki','pl'),('lang-tr','puzolan','tr'),('lang-id','beton daur ulang','id'),('lang-vi','bê tông đầm lăn','vi'),('lang-nl','gerecycleerd beton','nl'),('lang-cs','beton odolnost','cs'),('lang-sv','betongkonstruktioner','sv'),('lang-uk','цемент','uk'),('lang-fa','بتن غلتکی','fa'),('lang-ar','خرسانة معاد تدويرها','ar'),('lang-es','mortero de reparación','es'),('lang-pt','argamassa de reparo','pt'),('lang-fr','pouzzolane','fr')]:
    Q.append((tp,T,q,None,l))
# current awareness (2026-11-29 onward + recent)
for q,per in [('concrete','2026-11-29:'),('cement','2026-11-29:'),('mortar','2026-11-29:'),('recycled aggregate','2026-10-15:'),('concrete repair','2026-10-01:'),('calcined clay','2026-10-15:'),('natural pozzolan','2026-09-01:'),('roller compacted concrete','2026-08-01:'),('radiation shielding concrete','2026-09-01:'),('cement carbon capture','2026-10-01:'),('concrete rheology','2026-10-01:'),('supplementary cementitious materials','2026-10-15:'),('alkali-silica reaction','2026-09-01:'),('masonry mortar','2026-09-01:')]:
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
  for i in range(30):
    try:
      d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA if 'crossref' not in u else {'User-Agent':'CementIndexResearch/1.0'}),timeout=60)); CACHE[u]=d
      open(CF,'a').write(json.dumps(dict(u=u,d=d),ensure_ascii=False)+'\n'); return d
    except urllib.error.HTTPError as e:
      err=e
      if e.code==429: ra=int(e.headers.get('Retry-After') or 30); print('  429 wait',ra,flush=True); time.sleep(min(ra,90)+2)
      elif e.code in (400,404): raise
      else: time.sleep(3*(i+1))
    except Exception as e: err=e; time.sleep(3*(min(i,8)+1))
  raise err
SEL='id,doi,title,publication_year,publication_date,type,language,cited_by_count,authorships,primary_location,abstract_inverted_index,is_retracted,open_access,biblio,referenced_works'
TY='type:article|book-chapter|report|dissertation|book|review|standard'
out={};log=[];sk=[]
def oa_search_once(u):
  """OpenAlex search: one attempt (+1 after Retry-After<=40s); None when the anonymous search cluster answers 429."""
  if u in CACHE: return CACHE[u]
  for i in range(2):
    try:
      d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)); CACHE[u]=d
      open(CF,'a').write(json.dumps(dict(u=u,d=d),ensure_ascii=False)+'\n'); return d
    except urllib.error.HTTPError as e:
      if e.code==429 and i==0: return None  # single attempt: fall back to Crossref at once
      if e.code==429: return None
      raise
  return None
CRT='journal-article,book-chapter,report,dissertation,book,monograph,standard,proceedings-article,edited-book,reference-book'
def crossref_then_oa(q,per,lang,current):
  f=['type:'+x for x in CRT.split(',')]
  if per:
    a_,b_=per.split(':')
    if a_: f.append('from-pub-date:'+a_)
    if b_: f.append('until-pub-date:'+(b_+'-12-31' if len(b_)==4 else b_))
  p={'query.bibliographic':q,'rows':25,'filter':','.join(f),'select':'DOI'}  # public pool: the polite pool (mailto) answered 429 on 2026-11-30
  if current: p.update(sort='published',order='desc')
  cu='https://api.crossref.org/works?'+urllib.parse.urlencode(p)
  d=get(cu); dois=[x['DOI'].lower() for x in d['message']['items']]
  res=[]
  if dois:
    ou='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'doi:'+'|'.join('https://doi.org/'+x for x in dois),'per-page':50,'select':SEL,'mailto':'research@example.org'})
    res=get(ou)['results']
  if lang: res=[w for w in res if (w.get('language') or '')==lang]
  return cu,len(dois),res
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
    d=oa_search_once('https://api.openalex.org/works?'+urllib.parse.urlencode(p))
    if d is None:
      cu,nd,rs=crossref_then_oa(q,per,lang,tp=='current-2026')
      ent['mode']='crossref.query.bibliographic->openalex.doi (OpenAlex search answered HTTP 429)'; ent['crossrefUrl']=cu; ent['crossrefDois']=nd
      d={'results':rs}
    ent['returned']=len(d['results'])
    for w in d['results']:
      k=(w.get('doi') or w['id']).lower()
      if k in out: out[k]['queries'].append([tp,q]); continue
      w['queries']=[[tp,q]]; out[k]=w; ent['n']+=1
  except Exception as e: ent['errors'].append(str(e))
  log.append(ent); print(tp,q,per,ent['mode'][:8],ent['n'],ent['errors'],flush=True); time.sleep(0.25)

json.dump(dict(log=log,skippedRepeats=sk),open('search-log.json','w'),indent=1); json.dump(out,open('api-hits.json','w'))

def add(w,q):
  k=(w.get('doi') or w['id']).lower()
  if k in out: out[k]['queries'].append(q); return 0
  w['queries']=[q]; out[k]=w; return 1
# ---- citation chases
SD=json.load(open('../../site-data.json'))
FOCUS={'concrete-circular','concrete-repair-grout-overlay','standards','dot','carbon','fresh','strength','durability','scm','pavement','scm-clay','concrete-heavyweight','binder-white-masonry','concrete-mass-rcc','scm-natural'}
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
s19=[(r['id'],re.search(r'10\.\d{4,9}/[^\s?#]+',r['url']).group(0).lower().rstrip('/.')) for r in SD['resources'] if 5931<=int(r['id'][1:])<=6171 and re.search(r'10\.\d{4,9}/',r.get('url') or '')]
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
