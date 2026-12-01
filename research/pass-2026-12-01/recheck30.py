"""Re-check (2026-12-01) of the unapplied pass-2026-11-30 records: DOI still registered (doi.org handle API) / URL still answers."""
import json,urllib.request,concurrent.futures as cf,ssl
P=json.load(open('../pass-2026-11-30/plan.json'))
ctx=ssl.create_default_context()
def chk(r):
    d=r.get('doi')
    try:
        if d:
            u='https://doi.org/api/handles/'+d
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Type1L-Index research (mailto:none)'}),timeout=25))
            return r['title'],'doi',j.get('responseCode')
        req=urllib.request.Request(r['url'],headers={'User-Agent':'Mozilla/5.0 (Type1L-Index research recheck)'})
        with urllib.request.urlopen(req,timeout=25,context=ctx) as f: return r['title'],'url',f.status
    except Exception as e: return r['title'],'err',str(e)[:100]
with cf.ThreadPoolExecutor(16) as ex: res=list(ex.map(chk,P['recs']))
json.dump(res,open('recheck30.json','w'),ensure_ascii=False,indent=0)
import collections;print(collections.Counter((k,str(v)[:30]) for _,k,v in res))
for t,k,v in res:
    if k=='err' or (k=='doi' and v!=1) or (k=='url' and v!=200): print(k,v,t[:80])
