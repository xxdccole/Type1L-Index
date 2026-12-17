"""pass-2026-12-03 step 1, routes NOT used on earlier passes for the retry list:
(1) BazTech record path on the Yadda host (https://yadda.icm.edu.pl/baztech/element/<id>) read with an honest research User-Agent. The /yadda/element/ path used before answers a bot check (browser UA) or redirects to bibliotekanauki.pl (research UA); the /baztech/ record path is served to identified bots. No bot check is bypassed: the record path is simply served.
(2) SUDOC (French union catalogue, ABES) SRU, UNIMARC records, title words search; accepted at title similarity >=0.9 and year +-1, then the public sudoc.fr record page read.
(3) Wikidata scholarly-article search (CirrusSearch haswbstatement:P31=Q13442814 + title words) -> P1476 title, P356 DOI, P953 full-work URL.
WorldCat (search.worldcat.org) and IA Scholar were checked by hand on 2026-12-03: WorldCat results load client-side only (internal API not used); scholar.archive.org answers a bot-verification page (not bypassed)."""
import json,re,os,urllib.parse,subprocess,html,concurrent.futures as cf,xml.etree.ElementTree as ET
from rlib import *
from retry_c import getjh,readfile,ok,yok
RUA='CementIndexResearch/1.0 (mailto:research@example.org)'
L=[json.loads(l) for l in open('../review-retry.jsonl')]
def get(u,f,t=40):
    p=subprocess.run(['curl','-sL','-g','-m',str(t),'-A',RUA,'-w','%{http_code} %{url_effective}','-o',f,u],capture_output=True,text=True); return p.stdout
STOP=set('the of and for in on a an to with by de la le les des du et en el los las y del di il per und der die das im von zur zum na w i z o do dla od po'.split())
def words(t,n=7):
    w=[x for x in nu(t).split() if x not in STOP and len(x)>2]
    return w[:n]
def one(e):
    k=re.sub(r'\W+','',nu(e['title']))[:40] or 'x%d'%abs(hash(e['title']))
    t=re.sub(r'\s*\((?:K-TRAN|KSU|active)[^)]*\)\s*$','',e['title']).strip(); tried=[]; log=[]; res=None; cands=[]
    u0=e.get('url') or ''
    # (1) BazTech record path
    m=re.search(r'(bwmeta1\.element\.baztech-article-[A-Za-z0-9-]+)',u0)
    if m:
        u='https://yadda.icm.edu.pl/baztech/element/'+m.group(1); f='ev/%s-baztech.html'%k; hc=get(u,f); tried.append(u)
        txt,meta=readfile(f); mm=match(t,txt)
        log.append('baztech record path %s -> %s match=%.2f'%(u,hc[:3],mm))
        if hc.startswith('200') and mm>=0.75 and len(txt)>300:
            res=dict(route='baztech-record',url=hc.split(' ',1)[1],http=hc[:3],match=mm,meta=meta,snippet=snippet(txt,t,1500),evidenceFile=f)
        elif os.path.exists(f): os.remove(f)
    # (2) SUDOC SRU
    w=words(t)
    if w and not res:
        q='https://www.sudoc.abes.fr/cbs/sru/?version=1.1&operation=searchRetrieve&recordSchema=unimarc&maximumRecords=8&query='+urllib.parse.quote(' and '.join('mti=%s'%x for x in w))
        p=subprocess.run(['curl','-s','-g','-m','40','-A',RUA,q],capture_output=True,text=True); tried.append(q); n=0
        for rec in re.findall(r'<record[ >].*?</record>',p.stdout,re.S):
            n+=1
            ppn=(re.findall(r'tag="001">([^<]+)',rec) or [''])[0]
            f200=(re.findall(r'tag="200"[^>]*>(.*?)</datafield>',rec,re.S) or [''])[0]
            ti=' '.join(re.findall(r'code="a">([^<]*)',f200)); st=' '.join(re.findall(r'code="e">([^<]*)',f200))
            yrs=re.findall(r'tag="21[04]"[^>]*>.*?code="d">[^<]*?(\d{4})',rec,re.S); y=yrs[0] if yrs else None
            th=re.findall(r'tag="328"[^>]*>(.*?)</datafield>',rec,re.S)
            au=[' '.join(re.findall(r'code="[ab]">([^<]*)',d)) for d in re.findall(r'tag="70[012]"[^>]*>(.*?)</datafield>',rec,re.S)]
            s=max(sim(html.unescape(ti),t),sim(html.unescape(ti+' '+st),t))
            if s>=0.9 and yok(e,y):
                cands.append(dict(route='sudoc',ppn=ppn,title=html.unescape(ti),subtitle=html.unescape(st),year=y,authors=[html.unescape(a) for a in au],thesisNote=[html.unescape(re.sub(r'<[^>]+>',' ',x)).strip() for x in th][:2],sim=round(s,3)))
        log.append('sudoc sru: %d records, %d matches'%(n,len([c for c in cands if c['route']=='sudoc'])))
        for c in [c for c in cands if c['route']=='sudoc'][:2]:
            if res: break
            u='https://www.sudoc.fr/'+c['ppn']; f='ev/%s-sudoc-%s.html'%(k,c['ppn']); hc=get(u,f); tried.append(u)
            txt,meta=readfile(f); mm=match(t,txt); log.append('sudoc record %s -> %s match=%.2f'%(u,hc[:3],mm))
            if hc.startswith('200') and mm>=0.75: res=dict(route='sudoc-record',url=u,http=hc[:3],match=mm,meta=meta,sudoc=c,snippet=snippet(txt,t,1500),evidenceFile=f)
            elif os.path.exists(f): os.remove(f)
    # (3) Wikidata
    if w:
        q='https://www.wikidata.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch='+urllib.parse.quote('haswbstatement:P31=Q13442814 '+' '.join(w[:6]))
        j=getjh(q); tried.append(q); ids=[s['title'] for s in ((j or {}).get('query') or {}).get('search') or []]
        nm=0
        if ids:
            q2='https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims|labels&languages=en&ids='+'|'.join(ids)
            j2=getjh(q2); tried.append(q2)
            for qid,ent in ((j2 or {}).get('entities') or {}).items():
                cl=ent.get('claims') or {}
                def v(p):
                    try: return cl[p][0]['mainsnak']['datavalue']['value']
                    except Exception: return None
                ti=(v('P1476') or {}).get('text') if isinstance(v('P1476'),dict) else ((ent.get('labels') or {}).get('en') or {}).get('value')
                yr=((v('P577') or {}).get('time') or '')[1:5] if isinstance(v('P577'),dict) else None
                if ti and sim(ti,t)>=0.9 and yok(e,yr):
                    nm+=1; cands.append(dict(route='wikidata',qid=qid,title=ti,year=yr,doi=v('P356'),fullWork=v('P953')))
        log.append('wikidata search: %d hits, %d title matches'%(len(ids),nm))
    return dict(title=e['title'],result=res,cands=cands,urlsTried=tried,log=log)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as ex: R=list(ex.map(one,L))
    json.dump(R,open('retry-h.json','w'),ensure_ascii=False,indent=1)
    import collections; print(collections.Counter((r['result'] or {}).get('route','none') for r in R))
    for r in R:
        if r['result']: print('OK',r['result']['route'],r['title'][:70],r['result']['url'][:110])
        for c in r['cands']: print('CAND',r['title'][:60],'||',json.dumps(c,ensure_ascii=False)[:300])
