"""pass-2026-12-01: verify screened discovery leads (Crossref metadata + doi.org handle API); title similarity >=0.85 required."""
import json,subprocess,urllib.parse,concurrent.futures as cf,difflib,sys,re
sys.path.insert(0,'.'); from rlib import nu
H=json.load(open('hits01.json'))['hits']
SEL=[6,7,13,17,20,25,28,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,53,54,55,57,58,59,60,64,65,66,68,69,70,72,73,74,75,77,78,81,82,83,84,85,86,87,88,89,90,91,92,93,94,97,98,99,100,102,103,105,106,107,108,109,110,111,112,113,114,115,119,120,121,122,123,125,127,128,129,130,131,315,317,318,319,320,321,324,325,326,331,332,333,334,335,336,340,344,345,346,348,350,352,353,354,356,357,358,361,362,363,364,365,367,368,369]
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
  with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(one,SEL))
  json.dump(R,open('verify01.json','w'),ensure_ascii=False)
  for r in R:
    if not (r['registered'] and r['ra'] and r['sim']>=0.85): print('FAIL',r['i'],r['registered'],r['ra'],r['sim'],H[r['i']]['title'][:70])
  print('ok',sum(1 for r in R if r['registered'] and r['ra'] and r['sim']>=0.85),'of',len(R))
