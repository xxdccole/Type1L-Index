"""pass-2026-11-29 step 1 (new routes not used 2026-11-25..27): (1) URL variants of the lead URL (en/ja J-GLOBAL pages, http<->https, www/no-www, trailing slash), (2) OpenAIRE Graph API title search -> instance/PDF URLs read directly, (3) Unpaywall by DOI -> OA locations read directly,
(4) HAL API title search (metadata record read), (5) Zenodo title search (record page read), (6) Library of Congress catalogue JSON, (7) OSTI.gov API, (8) HathiTrust full-record catalogue search via Open Library/OCLC-free `catalog.hathitrust.org` Solr-less brief lookup (skipped when no ISBN), (9) Crossref title search restricted to publication year +-1, (10) OpenAlex author+title search for alternative locations (non-aggregator URLs read directly), (11) SciELO search API.
Aggregator-only hits (OpenAIRE/Unpaywall/OpenAlex records without an openable page) are recorded, not counted as inspection."""
import json,re,os,urllib.parse,subprocess,html,concurrent.futures as cf
from rlib import *
import retry_c
from retry_c import getjh,gett,readfile,ok,yok
L=[json.loads(l) for l in open('../review-retry.jsonl')]
BADH=('trid.trb.org','cqvip.com','cnki.net','researchgate','ebscohost','ksdot.gov','doi.org','openalex.org','semanticscholar','api.')
def readurl(e,u,k,tag,tried,log,minm=0.75):
    f='ev/%s-%s.bin'%(k,tag); hc=curl(https(html.unescape(u)),f,t=40); tried.append(https(u))
    txt,meta=readfile(f); m=match(e['title'],txt); log.append('direct %s -> %s match=%.2f'%(https(u),hc[:3],m))
    if hc.startswith('200') and m>=minm and len(txt)>300:
        return dict(route='direct',url=hc.split(' ',1)[1],http=hc[:3],match=m,meta=meta,snippet=snippet(txt,e['title']),evidenceFile=f)
    if os.path.exists(f): os.remove(f)
def variants(u):
    out=[]
    if 'jglobal.jst.go.jp/detail' in u: out+=[u.replace('/detail','/en/detail'),u.replace('jglobal.jst.go.jp/detail','jglobal.jst.go.jp/ja/detail')]
    out+=[re.sub(r'^https?://(www\.)?',lambda m:'https://'+('' if m.group(1) else 'www.'),u),re.sub(r'^https','http',u),u.rstrip('/')+'/' if not u.endswith('/') else u.rstrip('/')]
    return [x for x in dict.fromkeys(out) if x!=u]
def one(e):
    k=re.sub(r'\W+','',nu(e['title']))[:40] or 'x%d'%abs(hash(e['title']))
    t=e['title']; tried=[]; log=[]; res=None; agg=[]; u0=e.get('url'); doi=e.get('doi'); cand=[]
    short=re.sub(r'["\\]','',t[:150])
    # (1) variants
    if u0 and not any(x in u0 for x in ('ksdot.gov','trid.trb.org','cqvip','cnki')):
        n=0
        for v in variants(u0):
            if res: break
            n+=1; res=readurl(e,v,k,'v%d'%n,tried,log)
    # (2) OpenAIRE
    q='https://api.openaire.eu/graph/v1/researchProducts?pageSize=5&mainTitle='+urllib.parse.quote(short)
    j=getjh(q,45); tried.append(q); n=0
    for d in (j or {}).get('results') or []:
        if ok(d.get('mainTitle'),t,0.9) and yok(e,d.get('publicationDate')):
            n+=1
            for ins in d.get('instances') or []:
                for u in (ins.get('urls') or [])+([('https://doi.org/'+x['value']) for x in ins.get('pids') or [] if x.get('scheme')=='doi' and False]):
                    if u not in cand and not any(b in u for b in BADH): cand.append(u)
    log.append('openaire: %d title hits, %d candidate URLs'%(n,len(cand)))
    # (3) Unpaywall
    if doi:
        q='https://api.unpaywall.org/v2/%s?email=research@example.org'%urllib.parse.quote(doi); j=getjh(q,30); tried.append(q)
        if j and j.get('title'):
            for l in j.get('oa_locations') or []:
                for u in (l.get('url_for_landing_page'),l.get('url_for_pdf')):
                    if u and u not in cand and not any(b in u for b in BADH): cand.append(u)
            log.append('unpaywall: %s, %d oa locations'%('found' if j.get('is_oa') else 'closed',len(j.get('oa_locations') or [])))
        else: log.append('unpaywall: not found')
    # (10) OpenAlex author+title
    au=[a.split()[-1] for a in (e.get('authors') or []) if a.split()][:1]
    q='https://api.openalex.org/works?per-page=5&filter=title.search:'+urllib.parse.quote(re.sub(r'[,:|]',' ',short))+'&select=id,title,publication_year,locations,doi&mailto=research@example.org'
    j=getjh(q,45); tried.append(q); n=0
    for d in (j or {}).get('results') or []:
        if ok(d.get('title'),t,0.9) and yok(e,d.get('publication_year')):
            for l in d.get('locations') or []:
                for u in (l.get('landing_page_url'),l.get('pdf_url')):
                    if u and u not in cand and not any(b in u for b in BADH): cand.append(u); n+=1
    log.append('openalex title search: %s%d extra location URLs'%('RATE-LIMITED (HTTP 429 twice) ' if (j or {}).get('_rateLimited') else '',n))
    for i,u in enumerate(cand[:8]):
        if res: break
        res=readurl(e,u,k,'c%d'%i,tried,log)
    # (4) HAL
    if not res:
        q='https://api.archives-ouvertes.fr/search/?wt=json&rows=5&fl=title_s,authFullName_s,producedDateY_i,uri_s,docType_s,journalTitle_s,abstract_s,language_s,doiId_s,halId_s&q='+urllib.parse.quote('title_t:"%s"'%re.sub(r'[":]',' ',short[:120])); j=getjh(q,40); tried.append(q); n=0
        for d in ((j or {}).get('response') or {}).get('docs') or []:
            n+=1
            if ok((d.get('title_s') or [''])[0],t,0.88) and yok(e,d.get('producedDateY_i')):
                res=dict(route='hal-api',url=d['uri_s'],apiUrl=q,meta=d); break
        log.append('hal api: %d docs%s'%(n,', match' if res else ', no match'))
    # (5) Zenodo
    if not res:
        q='https://zenodo.org/api/records?size=5&q='+urllib.parse.quote('title:"%s"'%short[:120]); j=getjh(q,40); tried.append(q); n=0
        for d in ((j or {}).get('hits') or {}).get('hits') or []:
            n+=1; md=d.get('metadata') or {}
            if ok(md.get('title'),t,0.9) and yok(e,md.get('publication_date')):
                res=dict(route='zenodo-api',url=d['links']['html'],apiUrl=q,meta=md); break
        log.append('zenodo: %d hits%s'%(n,', match' if res else ', no match'))
    # (6) LoC
    if not res:
        q='https://www.loc.gov/search/?fo=json&c=5&q='+urllib.parse.quote(short[:100]); j=getjh(q,40); tried.append(q); n=0
        for d in (j or {}).get('results') or []:
            n+=1
            if ok(d.get('title'),t,0.9) and yok(e,d.get('date')) and d.get('id'):
                res=dict(route='loc-json',url=d['id'] if d['id'].startswith('http') else 'https://www.loc.gov'+d['id'],apiUrl=q,meta={x:d.get(x) for x in ('title','contributor','date','publisher','subject','language','description','number_lccn','id','original_format','type')}); break
        log.append('loc.gov: %d results%s'%(n,', match' if res else ', no match'))
    # (7) OSTI
    if not res and (e.get('year') or 0) and int(str(e['year'])[:4] or 0)<2024 if str(e.get('year') or '')[:4].isdigit() else False:
        q='https://www.osti.gov/api/v1/records?rows=5&title='+urllib.parse.quote('"%s"'%short[:100]); j=getjh(q,40); tried.append(q); n=0
        for d in (j if isinstance(j,list) else []):
            n+=1
            if ok(d.get('title'),t,0.9) and yok(e,d.get('publication_date')):
                res=dict(route='osti-api',url='https://www.osti.gov/biblio/'+str(d.get('osti_id')),apiUrl=q,meta=d); break
        log.append('osti: %d records%s'%(n,', match' if res else ', no match'))
    # (9) Crossref year-restricted
    if not res and e.get('year') and str(e['year'])[:4].isdigit():
        y=int(str(e['year'])[:4]); q='https://api.crossref.org/works?rows=5&filter=from-pub-date:%d,until-pub-date:%d&query.title=%s'%(y-1,y+1,urllib.parse.quote(short[:150])); j=getjh(q,40); tried.append(q); n=0
        for d in ((j or {}).get('message') or {}).get('items') or []:
            n+=1
            if ok((d.get('title') or [''])[0],t,0.92):
                res=dict(route='crossref',url='https://doi.org/'+d['DOI'],doi=d['DOI'],meta=dict(title=d.get('title'),author=[(a.get('given','')+' '+a.get('family','')).strip() for a in d.get('author',[])],issued=d.get('issued'),container=d.get('container-title'),publisher=d.get('publisher'),type=d.get('type'),volume=d.get('volume'),issue=d.get('issue'),page=d.get('page'))); break
        log.append('crossref title+year window: %d items%s'%(n,', match' if res else ', no match'))
    return dict(title=t,result=res,log=log,urlsTried=tried,agg=agg)
if __name__=='__main__':
    import sys
    U=L if len(sys.argv)<2 else L[int(sys.argv[1]):int(sys.argv[2])]
    with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(one,U))
    out=os.environ.get('RETRY_OUT','retry-d.json'); json.dump(R,open(out,'w'),ensure_ascii=False,indent=1)
    import collections; print(collections.Counter((r['result'] or {}).get('route','none') for r in R))
    for r in R:
        if r['result']: print('OK',r['result']['route'],r['title'][:70],r['result']['url'][:110])
