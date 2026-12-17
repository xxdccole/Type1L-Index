"""pass-2026-12-17 (copied from pass-2026-12-16/verify16.py; from pass-2026-12-11/verify11.py; from pass-2026-12-10/verify10.py; from pass-2026-12-09/verify09.py, originally from pass-2026-12-03/verify03.py; hits/selection/output given by env HF, SF, OF): verify screened discovery leads (Crossref metadata + doi.org handle API); title similarity >=0.85 required."""
import json,subprocess,urllib.parse,concurrent.futures as cf,difflib,sys,re
sys.path.insert(0,'.'); from rlib import nu
import os
H=json.load(open(os.environ.get('HF','hits09.json')))['hits']
SEL=[i for i in range(len(H)) if i not in json.load(open(os.environ.get('SF','screen-excl.json')))['excluded']]
OF=os.environ.get('OF','verify09.json')
def cj(u):
    p=subprocess.run(['curl','-s','-m','40','-A','CementIndexResearch/1.0',u],capture_output=True,text=True)
    try: return json.loads(p.stdout)
    except Exception: return None
def one(i):
    h=H[i]; d=h['doi'].replace('https://doi.org/','')
    hd=cj('https://doi.org/api/handles/'+urllib.parse.quote(d,safe='/'))
    reg=(hd or {}).get('responseCode')==1
    c=cj('https://api.crossref.org/works/'+urllib.parse.quote(d,safe='/'))
    m=(c or {}).get('message') if isinstance(c,dict) else None
    ra='Crossref' if m else None
    if not m:
        dc=cj('https://api.datacite.org/dois/'+urllib.parse.quote(d,safe='/'))
        a=((dc or {}).get('data') or {}).get('attributes') if isinstance(dc,dict) else None
        if a: ra='DataCite'; m=dict(title=[(a.get('titles') or [{}])[0].get('title')],publisher=a.get('publisher'),author=[dict(name=x.get('name')) for x in a.get('creators') or []],issued={'date-parts':[[a.get('publicationYear')]]},type=(a.get('types') or {}).get('resourceTypeGeneral'),abstract=' '.join(x.get('description','') for x in a.get('descriptions') or [])[:2000])
    t=(m or {}).get('title') or ['']; t=t[0] if t else ''
    s=difflib.SequenceMatcher(None,nu(t),nu(h['title'])).ratio() if t else 0
    return dict(i=i,doi=d,registered=reg,ra=ra,sim=round(s,3),meta=m)
if __name__=="__main__":
  with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(one,SEL))
  json.dump(R,open(OF,'w'),ensure_ascii=False)
  for r in R:
    if not (r['registered'] and r['ra'] and r['sim']>=0.85): print('FAIL',r['i'],r['registered'],r['ra'],r['sim'],H[r['i']]['title'][:70])
  print('ok',sum(1 for r in R if r['registered'] and r['ra'] and r['sim']>=0.85),'of',len(R))
