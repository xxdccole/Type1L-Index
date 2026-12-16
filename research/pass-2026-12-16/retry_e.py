"""pass-2026-11-30 step 1, new routes (not used 2026-11-20..29 or failed then):
(1) DOAJ article API by article id (answered 403/None on earlier days, 200 on 2026-11-30),
(2) Open Library general search with the title cleaned of edition designations, then the edition list (year-matched) and the linked Internet Archive item metadata,
(3) DSpace 7 discovery search at Kansas repositories (K-State Research Exchange krex.k-state.edu, KU ScholarWorks kuscholarworks.ku.edu),
(4) Crossref bibliographic search with title + first-author surname (no year window; accepted only at title similarity >=0.92 and year +-1).
Related-but-different documents found on the way (e.g. a thesis from the same KDOT project) are reported as 'related', not as the lead."""
import json,re,urllib.parse,concurrent.futures as cf
from rlib import *
from retry_c import getjh
L=[json.loads(l) for l in open('../review-retry.jsonl')]
def ok(a,b,th=0.9): return sim(a or '',b or '')>=th or (len(nu(b))>25 and nu(b) in nu(a or ''))
def yok(e,y):
    try: return not e.get('year') or not y or abs(int(str(y)[:4])-int(str(e['year'])[:4]))<=1
    except Exception: return True
def cleant(t): 
    t=re.sub(r'\s*\((?:K-TRAN|KSU|active)[^)]*\)\s*$','',t)
    return re.sub(r',?\s*\d+(st|nd|rd|th)\s+Edition\b','',t,flags=re.I).strip()
DS={'krex':'https://krex.k-state.edu','kuscholarworks':'https://kuscholarworks.ku.edu'}
def ds_search(base,q):
    j=getjh(base+'/server/api/discover/search/objects?size=10&query='+urllib.parse.quote(q))
    try: return [o['_embedded']['indexableObject'] for o in j['_embedded']['searchResult']['_embedded']['objects']]
    except Exception: return []
def one(e):
    t=e['title']; ct=cleant(t); tried=[]; log=[]; res=None; related=[]; k=re.sub(r'\W+','',nu(t))[:40]
    urls=[e.get('url') or '',e.get('bestUrl') or '']+list(e.get('urlsTried') or [])
    # (1) DOAJ API
    for u in urls:
        m=re.search(r'doaj\.org/article/([0-9a-f]{32})',u or '')
        if m and not res:
            q='https://doaj.org/api/articles/'+m.group(1); j=getjh(q); tried.append(q); bj=(j or {}).get('bibjson') or {}
            log.append('doaj api: %s'%(round(sim(bj.get('title') or '',t),2) if bj.get('title') else (j or {}).get('error','no record')))
            if bj and ok(bj.get('title'),t):
                json.dump(j,open('ev/%s-doaj.json'%k,'w'),ensure_ascii=False)
                res=dict(route='doaj-api',url='https://doaj.org/article/'+m.group(1),apiUrl=q,meta=dict(title=bj.get('title'),author=[a.get('name') for a in bj.get('author',[])],year=bj.get('year'),journal=(bj.get('journal') or {}).get('title'),publisher=(bj.get('journal') or {}).get('publisher'),volume=(bj.get('journal') or {}).get('volume'),number=(bj.get('journal') or {}).get('number'),start_page=bj.get('start_page'),end_page=bj.get('end_page'),identifier=bj.get('identifier'),link=[l.get('url') for l in bj.get('link',[])],keywords=bj.get('keywords'),abstract=(bj.get('abstract') or '')[:1500],language=(bj.get('journal') or {}).get('language')),evidenceFile='ev/%s-doaj.json'%k)
            break
    # (2) Open Library general search + editions
    if not res:
        q='https://openlibrary.org/search.json?limit=10&q='+urllib.parse.quote(ct[:150]); j=getjh(q); tried.append(q)
        au=[a.split()[-1].lower() for a in (e.get('authors') or []) if a.split() and not re.search(r'univ|kdot|department|association',a,re.I)]
        hit=None
        for d in (j or {}).get('docs',[]):
            if sim(d.get('title',''),ct)>=0.92 and (not au or any(x in ' '.join(d.get('author_name') or []).lower() for x in au)): hit=d; break
        log.append('openlibrary q-search: %d docs, %s'%(len((j or {}).get('docs',[])),'work '+hit['key'] if hit else 'no match'))
        if hit:
            ej=getjh('https://openlibrary.org'+hit['key']+'/editions.json?limit=50'); tried.append('https://openlibrary.org'+hit['key']+'/editions.json')
            best=None
            for ed in (ej or {}).get('entries',[]):
                y=re.findall(r'\d{4}',ed.get('publish_date') or '')
                if e.get('year') and y and int(y[-1])==int(str(e['year'])[:4]): best=ed; break
            if best:
                ia={}
                if best.get('ocaid'):
                    jj=getjh('https://archive.org/metadata/%s/metadata'%best['ocaid']); tried.append('https://archive.org/metadata/%s'%best['ocaid']); ia=(jj or {}).get('result') or {}
                ed_m=re.search(r'(\d+)(st|nd|rd|th)\s+Edition',t,re.I); vol=ia.get('volume')
                authors=[]
                for a in best.get('authors',[]):
                    aj=getjh('https://openlibrary.org'+a['key']+'.json'); authors.append((aj or {}).get('name'))
                desc=ia.get('description') or []; desc=[desc] if isinstance(desc,str) else desc
                note='; '.join(x for x in desc if 'EB001' in x or 'Serial' in x or 'pages' in x)
                meta=dict(title=best.get('title'),edition=(ed_m.group(0) if ed_m and (not vol or vol==ed_m.group(1)) else None),author='; '.join(a for a in authors if a),publisher=(best.get('publishers') or [None])[0],date=best.get('publish_date'),isbn10=(best.get('isbn_10') or best.get('isbn_13') or [None])[0],oclc=(best.get('oclc_numbers') or [None])[0],lccn=(best.get('lccn') or [None])[0],editionNote=('Internet Archive item %s (catalogue metadata only; lending copy not opened): %s; volume field %s; LCCN %s.'%(best['ocaid'],note,vol,ia.get('lccn')) if ia else None))
                json.dump(dict(edition=best,ia=ia),open('ev/%s-ol.json'%k,'w'),ensure_ascii=False)
                res=dict(route='openlibrary-edition',url='https://openlibrary.org'+best['key'],workUrl='https://openlibrary.org'+hit['key'],meta=meta,evidenceFile='ev/%s-ol.json'%k)
                log.append('openlibrary edition %s (%s) matches the lead year'%(best['key'],best.get('publish_date')))
            else: log.append('openlibrary: no edition dated %s'%e.get('year'))
    # (3) Kansas DSpace 7 repositories
    if not res and re.search(r'[A-Za-z]{4}',ct):
        for nm,base in DS.items():
            q=base+'/server/api/discover/search/objects?size=10&query='+urllib.parse.quote(ct[:150]); tried.append(q)
            objs=ds_search(base,ct[:150]); best=None
            for o in objs:
                md={kk:[v['value'] for v in vs] for kk,vs in (o.get('metadata') or {}).items()}
                ti=(md.get('dc.title') or [''])[0]; y=(md.get('dc.date.issued') or [''])[0][:4]
                if ok(ti,ct,0.92) and yok(e,y): best=(o,md); break
            log.append('%s dspace7 discover: %d objects, %s'%(nm,len(objs),'match '+best[0].get('handle') if best else 'no match'))
            if best:
                o,md=best; md['abstract']=(md.get('dc.description.abstract') or [''])[0]
                json.dump(o,open('ev/%s-%s.json'%(k,nm),'w'),ensure_ascii=False)
                res=dict(route='dspace7-rest',url='https://hdl.handle.net/'+o['handle'],meta=md,evidenceFile='ev/%s-%s.json'%(k,nm)); break
    # (4) Crossref bibliographic search with author
    if not res and re.search(r'[A-Za-z]{4}',ct):
        au=[a.split()[-1] for a in (e.get('authors') or []) if a.split() and not re.search(r'univ|kdot|department',a,re.I)]
        q='https://api.crossref.org/works?rows=5&select=DOI,title,author,issued,container-title,type&query.bibliographic='+urllib.parse.quote(ct[:200])+(('&query.author='+urllib.parse.quote(au[0])) if au else '')
        j=getjh(q); tried.append(q); best=None
        for it in ((j or {}).get('message') or {}).get('items',[]):
            ti=(it.get('title') or [''])[0]; y=((it.get('issued') or {}).get('date-parts') or [[None]])[0][0]
            if sim(ti,ct)>=0.92 and yok(e,y) and e.get('year'): best=it; break
        log.append('crossref bibliographic+author: %d items, %s'%(len(((j or {}).get('message') or {}).get('items',[])),'DOI '+best['DOI'] if best else 'no match'))
        if best: res=dict(route='crossref-search',url='https://doi.org/'+best['DOI'],doi=best['DOI'],meta=best)
    return dict(title=t,result=res,urlsTried=tried,log=log,agg=[],related=related)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(2) as ex: R=list(ex.map(one,L))
    json.dump(R,open('retry-e.json','w'),ensure_ascii=False,indent=1)
    import collections; print(collections.Counter((r['result'] or {}).get('route','none') for r in R))
    for r in R:
        if r['result']: print('OK',r['result']['route'],r['title'][:70],r['result']['url'][:110])
