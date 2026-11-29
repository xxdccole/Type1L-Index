"""pass-2026-11-28 harvest: OpenAlex title.search backfill for the next least-covered topics in the ledger rotation (apps, mix, field, supply, intl, microcracking, mass, cross-supply-region, cross-failure-repair, binder-portland, concrete-fibers, scm-flyash, concrete-hpc, cross-construction, guides) plus backward/forward citation chases, historical (<=1990) and language sweeps, and current awareness 2026-11-20 -> 2026-11-27. Exact repeats of prior-queries-all.json skipped."""
import re,collections
import json,urllib.request,urllib.parse,time
T='t';S_='s'
Q=[]
def t(tp,*qs):
    for q in qs: Q.append((tp,T,q,None,None))

t('apps','precast concrete bridge girders','prestressed concrete railway sleepers','concrete pipe culvert','concrete floor slab on grade','post-tensioned slab','concrete masonry units production','segmental bridge construction concrete','concrete piles driven','concrete tank water retaining','marine concrete structures')
t('mix','mixture proportioning method concrete','aggregate gradation packing density','paste volume concrete mixture','mix design high-volume fly ash','concrete mixture optimization performance','w/cm ratio durability mixture','mortar mix proportions sand','concrete mixture design ACI 211','particle packing cementitious')
t('field','hot weather concreting','cold weather concreting','concrete finishing troweling','concrete curing compound','plastic shrinkage cracking field','concrete placement vibration consolidation','concrete delivery time ready-mixed','concrete surface defects scaling','concrete sampling testing field quality','concrete bleeding finishing delay')
t('supply','cement plant energy fuel kiln','supplementary cementitious materials availability supply','cement market demand','ready-mixed concrete industry','alternative fuels cement kiln','cement transport logistics','coal ash supply decline','aggregate resources quarry sustainability','cement import','clinker production capacity')
t('intl','Canadian concrete practice','European cement standards EN 197','Nordic concrete','UK concrete specification BS 8500','German concrete DIN 1045','Swiss cement concrete','Australian concrete standard','Eurocode 2 concrete','Canadian cement CSA A3000','concrete Scandinavia frost')
t('microcracking','interfacial transition zone concrete','microcracking concrete acoustic emission','microcrack aggregate cement paste','ITZ thickness microstructure','microstructure fracture process zone','X-ray tomography cracks cement','nanoindentation interfacial transition zone','drying shrinkage microcracks','thermal microcracking heated concrete')
t('mass','thermal stress massive concrete','adiabatic temperature rise concrete','heat of hydration prediction','concrete block temperature gradient','delayed ettringite formation mass concrete','early age cracking restraint','foundation mat concrete thermal','pre-cooling concrete aggregates ice','maturity method temperature mass concrete')
t('cross-supply-region','regional cement market','supplementary materials regional availability','cement industry Middle East','cement production Southeast Asia','Latin America cement concrete industry','Russia cement production','Nigeria cement','Pakistan cement industry','Mexico cement','natural cement regional deposits')
t('cross-failure-repair','concrete structure failure investigation','concrete bridge collapse','alkali-silica reaction field structures','deterioration concrete parking structures','concrete corrosion repair case study','concrete dam deterioration','concrete sulfate attack field','cracking diagnosis concrete structures','concrete forensic engineering','concrete spalling fire')
t('binder-portland','Portland cement clinker phases','alite hydration','tricalcium aluminate gypsum','Portland cement history','clinker microstructure','cement fineness strength','belite cement','cement kiln dust','Bogue calculation clinker','Portland cement manufacture energy')
t('concrete-fibers','steel fibre reinforced concrete flexural','polypropylene fibre concrete','basalt fibre concrete','fibre pullout bond concrete','glass fibre reinforced cement','synthetic macro fibre concrete','fibre orientation concrete','natural fibre cement composite','carbon fibre cementitious','hybrid fibre reinforced concrete')
t('scm-flyash','fly ash concrete strength','high calcium fly ash','fly ash classification','fly ash carbon content air entrainment','fly ash alkali silica reaction','fly ash beneficiation','fly ash pozzolanic reactivity','fly ash sulfate resistance','fly ash blended cement','coal combustion products concrete')
t('concrete-hpc','high-performance concrete bridge','ultra-high performance concrete','reactive powder concrete','high strength concrete column','UHPC connection','very high strength concrete','high performance concrete mixture proportioning','UHPC fibre durability','high strength concrete fire spalling')
t('cross-construction','slipform paving construction','concrete pumping pressure','formwork pressure concrete','concrete construction productivity','concrete placement tremie underwater','post-tensioning construction practice','concrete cover reinforcement construction','construction joints concrete','concrete robotics construction')
t('guides','concrete practice guide','cement training handbook','concrete technology textbook','design and control of concrete mixtures','concrete manual field','inspector concrete certification','concrete problems and solutions guide')
# historical
for tp,q,per in [('apps','prestressed concrete',':1965'),('mix','concrete mix design',':1960'),('field','concrete finishing',':1970'),('supply','cement industry',':1960'),('intl','cement and concrete practice abroad',':1960'),('microcracking','bond between aggregate and cement paste',':1975'),('mass','heat of hydration cement',':1955'),('cross-failure-repair','concrete failures',':1970'),('binder-portland','portland cement constitution',':1950'),('concrete-fibers','fiber reinforced concrete',':1975'),('scm-flyash','fly ash in concrete',':1970'),('concrete-hpc','high strength concrete',':1980'),('cross-construction','concrete construction methods',':1960')]:
    Q.append((tp,S_,q,per,None))
# languages
for tp,q,l in [('lang-de','Frischbeton','de'),('lang-de','Hochleistungsbeton','de'),('lang-fr','béton armé','fr'),('lang-fr','ciment Portland clinker','fr'),('lang-es','hormigón armado durabilidad','es'),('lang-es','cemento Portland adiciones','es'),('lang-pt','concreto armado','pt'),('lang-pt','cimento Portland','pt'),('lang-ru','тяжёлый бетон','ru'),('lang-ru','портландцемент','ru'),('lang-zh','粉煤灰混凝土','zh'),('lang-zh','硅酸盐水泥熟料','zh'),('lang-ja','プレストレストコンクリート','ja'),('lang-ja','フライアッシュ','ja'),('lang-it','calcestruzzo armato','it'),('lang-tr','çimento harcı','tr'),('lang-pl','beton zwykły','pl'),('lang-id','beton mutu tinggi','id'),('lang-vi','xi măng poóc lăng','vi'),('lang-ko','콘크리트 균열','ko'),('lang-nl','beton','nl'),('lang-sv','betong','sv'),('lang-cs','beton','cs'),('lang-uk','бетон','uk'),('lang-ar','خرسانة','ar'),('lang-fa','بتن','fa')]:
    Q.append((tp,T,q,None,l))
# current awareness (to 2026-11-28)
for q,per in [('concrete','2026-11-26:'),('cement','2026-11-26:'),('mortar','2026-11-26:'),('fly ash','2026-10-15:'),('high-performance concrete','2026-10-15:'),('precast concrete','2026-10-15:'),('fibre reinforced concrete','2026-10-15:'),('portland cement','2026-10-01:'),('microcracking','2026-09-01:'),('thermal cracking concrete','2026-09-01:'),('concrete bridge','2026-10-15:'),('cement kiln','2026-10-01:'),('hot weather concreting','2026-09-01:'),('mix design','2026-10-15:'),('geopolymer','2026-11-26:'),('calcined clay','2026-11-26:')]:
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
FOCUS={'apps','mix','field','supply','intl','microcracking','mass','cross-supply-region','cross-failure-repair','binder-portland','concrete-fibers','scm-flyash','concrete-hpc','cross-construction','guides'}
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
s19=[(r['id'],re.search(r'10\.\d{4,9}/[^\s?#]+',r['url']).group(0).lower().rstrip('/.')) for r in SD['resources'] if 5250<=int(r['id'][1:])<=5664 and re.search(r'10\.\d{4,9}/',r.get('url') or '')]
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
