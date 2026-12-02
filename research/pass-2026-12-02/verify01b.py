"""Second attempt (sequential, 2 s spacing) for leads whose Crossref/DataCite metadata did not come back in verify01; also asks doi.org for the registration agency."""
import json,time,urllib.parse,difflib,sys
sys.path.insert(0,'.'); from rlib import nu
from verify01 import cj,H
R=json.load(open('verify01.json'))
for r in R:
    if r['registered'] and r['ra'] and (r['sim']>=0.85 or r['i']==103): continue
    d=r['doi']; time.sleep(2)
    c=cj('https://api.crossref.org/works/'+urllib.parse.quote(d,safe='/')); m=(c or {}).get('message') if isinstance(c,dict) else None
    ag=cj('https://doi.org/ra/'+urllib.parse.quote(d,safe='/'))
    r['agency']=(ag or [{}])[0].get('RA') if isinstance(ag,list) else None
    if m:
        t=(m.get('title') or [''])[0]; r['meta']=m; r['ra']='Crossref'; r['sim']=round(difflib.SequenceMatcher(None,nu(t),nu(H[r['i']]['title'])).ratio(),3)
    print(r['i'],r['ra'],r['agency'],r['sim'],H[r['i']]['title'][:60])
json.dump(R,open('verify01.json','w'),ensure_ascii=False)
