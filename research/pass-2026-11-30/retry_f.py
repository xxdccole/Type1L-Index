"""pass-2026-11-30 step 1, targeted new routes: (1) KB URN resolver page -> the owning institution's DiVA host (e.g. ltu.diva-portal.org) MODS export
(earlier passes asked www.diva-portal.org and got 403/no record), (2) HAL search API by halId (earlier: title search only)."""
import json,re,html,subprocess
from rlib import *
from retry_c import getjh,gett
L=[json.loads(l) for l in open('../review-retry.jsonl')]
def ok(a,b,th=0.85): return sim(a or '',b or '')>=th or (len(nu(b))>25 and nu(b) in nu(a or ''))
R=[]
for e in L:
    urls=[e.get('url') or '']+list(e.get('urlsTried') or []); k=re.sub(r'\W+','',nu(e['title']))[:40]; tried=[];log=[];res=None
    u0=e.get('url') or ''
    if 'urn.kb.se' in u0:
        u=https(u0); x=gett(u,40); tried.append(u)
        m=re.search(r'https?://([\w.-]*diva-portal\.org)/smash/record\.jsf\?pid=(diva2:\d+)',x or '')
        log.append('urn.kb.se resolver page: %s'%(m.group(0) if m else 'no DiVA address'))
        if m:
            host,pid=m.group(1),m.group(2)
            q='https://%s/smash/references?referenceFormat=MODS&pids=[%s]&fileName=export.xml'%(host,pid); x=gett(q,60); tried.append(q)
            ti=' '.join(re.findall(r'<title>(.*?)</title>',x)[:1]); st=' '.join(re.findall(r'<subTitle>(.*?)</subTitle>',x)[:1])
            log.append('diva mods (%s): %s'%(host,ti and round(sim(ti,e['title']),2)))
            if ti and (ok(ti,e['title']) or ok(ti+' : '+st,e['title']) or ok(ti+' '+st,e['title'])):
                open('ev/%s-diva.xml'%k,'w').write(x)
                nm=re.findall(r'<name type="personal"[^>]*>(.*?)</name>',x,re.S)
                au=[' '.join(reversed(re.findall(r'<namePart type="(?:family|given)">(.*?)</namePart>',n))) for n in nm if 'aut' in n]
                res=dict(route='diva-mods',url='https://%s/smash/record.jsf?pid=%s'%(host,pid),apiUrl=q,meta=dict(title=html.unescape(ti),subTitle=html.unescape(st) or None,author=[html.unescape(a) for a in au if a][:10],dateIssued=re.findall(r'<dateIssued>(.*?)</dateIssued>',x)[:1],publisher=[html.unescape(p) for p in re.findall(r'<publisher>(.*?)</publisher>',x)][:2],genre=re.findall(r'<genre authority="diva" type="publicationTypeCode">(.*?)</genre>',x)[:1],language=re.findall(r'<languageTerm[^>]*>(.*?)</languageTerm>',x)[:1],series=[html.unescape(s) for s in re.findall(r'<relatedItem type="series">.*?<title>(.*?)</title>',x,re.S)][:1],urn=re.findall(r'<identifier type="urn">(.*?)</identifier>',x)[:1],abstract=html.unescape(' '.join(re.findall(r'<abstract[^>]*>(.*?)</abstract>',x,re.S)[:1]))[:1500]),evidenceFile='ev/%s-diva.xml'%k)
    m=re.search(r'hal\.science/(hal-\d+)',u0) or re.search(r'hal\.archives-ouvertes\.fr/(hal-\d+)',u0)
    if m and not res:
        q='https://api.archives-ouvertes.fr/search/?wt=json&q=halId_s:%s&fl=title_s,authFullName_s,producedDateY_i,uri_s,docType_s,journalTitle_s,abstract_s,language_s,doiId_s,halId_s'%m.group(1)
        j=getjh(q); tried.append(q); docs=((j or {}).get('response') or {}).get('docs') or []
        d=docs[0] if docs else None; log.append('hal api by halId: %s'%(round(max(sim(t,e['title']) for t in d['title_s']),2) if d else 'no doc'))
        if d and any(ok(t,e['title']) for t in d['title_s']):
            json.dump(d,open('ev/%s-hal.json'%k,'w'),ensure_ascii=False); res=dict(route='hal-api',url=d['uri_s'],apiUrl=q,meta=d)
    if tried: R.append(dict(title=e['title'],result=res,urlsTried=tried,log=log,agg=[]))
json.dump(R,open('retry-f.json','w'),ensure_ascii=False,indent=1)
for r in R: print('OK' if r['result'] else '--',r['title'][:70],r['log'])
