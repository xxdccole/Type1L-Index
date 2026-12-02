"""Second screening tranche (2026-12-01): verify further hand-screened hits the same way as verify01 (Crossref per DOI, DataCite fallback, doi.org handle API), slower to avoid throttling; merged into verify01.json."""
import json,time,sys,concurrent.futures as cf
sys.path.insert(0,'.')
from verify01 import one
T2=[133,134,135,136,137,138,141,142,143,144,145,146,147,148,149,150,151,152,153]+list(range(154,168))+[170,171]+list(range(172,184))+list(range(184,193))+[194,195,198]+[201,202,203,204,205,206,207]+list(range(209,221))+list(range(221,241))+list(range(241,261))+[261,263,264,265,266,267,268,269,271,273,274,275,276,277,278,279,280]+list(range(281,289))+[290,292,297,298,299,300,305,306,307,308,311,312,313]
R=json.load(open('verify01.json')); have={r['i'] for r in R}
T2=[i for i in T2 if i not in have]
with cf.ThreadPoolExecutor(3) as ex: R2=list(ex.map(one,T2))
bad=[r for r in R2 if not (r['registered'] and r['ra'] and r['sim']>=0.85)]
for r in bad:
    time.sleep(2); x=one(r['i']); r.update(x)
json.dump(R+R2,open('verify01.json','w'),ensure_ascii=False)
H=json.load(open('hits01.json'))['hits']
for r in R2:
    if not (r['registered'] and r['ra'] and r['sim']>=0.85): print('FAIL',r['i'],r['registered'],r['ra'],r['sim'],H[r['i']]['title'][:70],((r['meta'] or {}).get('title') or [''])[0][:70])
print('tranche2',len(R2),'ok',sum(1 for r in R2 if r['registered'] and r['ra'] and r['sim']>=0.85))
