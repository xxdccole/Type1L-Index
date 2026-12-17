"""pass-2026-12-09 re-run (run twice on 2026-12-09; the second run, NOOA=1 S2ONCE=1, finished at 06:53 CST and its retry-g.json is the one used): with NOOA=1 the OpenAlex call is skipped, and with S2ONCE=1 a Semantic Scholar HTTP 429 is logged once instead of waited out (the shared anonymous pool answered 429 throughout 2026-12-09). Originally pass-2026-12-02 step 1, routes not used on 2026-11-20..12-01 for the retry list:
(1) OpenAlex `title.search` filter (the anonymous `search=` route used by retry_c answered HTTP 429 on 2026-11-30/12-01) for each lead title, to find alternative records with a DOI or an openable location (accepted at title similarity >=0.9, year +-1);
(2) Crossref bibliographic search restricted to the lead's venue (query.container-title) without the author term, accepted at title similarity >=0.9 and year +-1 (retry_e used title+author only);
(3) Semantic Scholar title-match endpoint (/paper/search/match), recorded only if it returns a DOI or open PDF that is then checked at doi.org.
Hits are candidates for manual confirmation; nothing is promoted automatically."""
import json,re,urllib.parse,time,concurrent.futures as cf
from rlib import *
from retry_c import getjh
L=[json.loads(l) for l in open('../review-retry.jsonl')]
def yok(e,y):
    try: return not e.get('year') or not y or abs(int(str(y)[:4])-int(str(e['year'])[:4]))<=1
    except Exception: return True
def one(e):
    t=re.sub(r'\s*\((?:K-TRAN|KSU|active)[^)]*\)\s*$','',e['title']).strip(); tried=[]; log=[]; cands=[]
    q=re.sub(r'[,|:()]',' ',t)[:180]
    u='https://api.openalex.org/works?per-page=10&select=id,doi,title,publication_year,primary_location,locations,authorships&filter='+urllib.parse.quote('title.search:'+q,safe=':')
    j=getjh(u); tried.append(u); n=0
    for w in (j or {}).get('results') or []:
        s=sim(w.get('title') or '',t)
        if s>=0.9 and yok(e,w.get('publication_year')) and (w.get('id')!=e.get('openalexId')):
            locs=[l.get('landing_page_url') or l.get('pdf_url') for l in (w.get('locations') or []) if (l.get('landing_page_url') or l.get('pdf_url'))]
            cands.append(dict(route='openalex-title.search',id=w['id'],doi=w.get('doi'),title=w.get('title'),year=w.get('publication_year'),sim=round(s,3),locations=locs[:6],authors=[a['author']['display_name'] for a in w.get('authorships') or []][:6])); n+=1
        elif s>=0.9 and w.get('doi'):
            cands.append(dict(route='openalex-title.search(same id)',id=w['id'],doi=w.get('doi'),title=w.get('title'),year=w.get('publication_year'),sim=round(s,3)))
    log.append('openalex title.search: %d results, %d alternative records'%(len((j or {}).get('results') or []),n))
    if e.get('venue') and re.search(r'[A-Za-z]{4}',t):
        u='https://api.crossref.org/works?rows=5&select=DOI,title,author,issued,container-title&query.bibliographic='+urllib.parse.quote(t[:200])+'&query.container-title='+urllib.parse.quote(e['venue'][:120])
        j=getjh(u); tried.append(u); k=0
        for it in ((j or {}).get('message') or {}).get('items',[]):
            ti=(it.get('title') or [''])[0]; y=((it.get('issued') or {}).get('date-parts') or [[None]])[0][0]; s=sim(ti,t)
            if s>=0.9 and yok(e,y): cands.append(dict(route='crossref-container',doi=it['DOI'],title=ti,year=y,sim=round(s,3),container=it.get('container-title'))); k+=1
        log.append('crossref bibliographic+container-title: %d items, %d matches'%(len(((j or {}).get('message') or {}).get('items',[])),k))
    u='https://api.semanticscholar.org/graph/v1/paper/search/match?fields=title,year,externalIds,openAccessPdf,venue&query='+urllib.parse.quote(t[:200])
    j=getjh(u); tried.append(u); d=((j or {}).get('data') or [None])[0] if isinstance(j,dict) else None
    if d and sim(d.get('title') or '',t)>=0.9 and yok(e,d.get('year')) and ((d.get('externalIds') or {}).get('DOI') or (d.get('openAccessPdf') or {}).get('url')):
        cands.append(dict(route='s2-match',title=d.get('title'),year=d.get('year'),doi=(d.get('externalIds') or {}).get('DOI'),pdf=(d.get('openAccessPdf') or {}).get('url'),sim=round(sim(d.get('title') or '',t),3)))
    log.append('semantic scholar match: %s'%('rate-limited (HTTP 429), not waited out' if isinstance(j,dict) and j.get('_rateLimited') else ('match' if d else ('no match' if j else 'no response'))))
    return dict(title=e['title'],result=None,cands=cands,urlsTried=tried,log=log)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as ex: R=list(ex.map(one,L))
    json.dump(R,open('retry-g.json','w'),ensure_ascii=False,indent=1)
    for r in R:
        for c in r['cands']: print(r['title'][:60],'||',json.dumps(c,ensure_ascii=False)[:300])
