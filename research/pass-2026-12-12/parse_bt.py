"""Parse BazTech record pages (retry_h evidence) into structured fields."""
import json,re,html
def lines(f):
    t=open(f,errors='ignore').read()
    b=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S|re.I); b=html.unescape(re.sub(r'<[^>]+>','\n',b))
    return [x.strip() for x in b.split('\n') if x.strip()]
def after(L,key,stop):
    if key not in L: return []
    i=L.index(key)+1; out=[]
    while i<len(L) and L[i] not in stop: out.append(L[i]); i+=1
    return out
KEYS=['Tytuł artykułu','Autorzy','Wybrane pełne teksty z tego czasopisma','Identyfikatory','Warianty tytułu','Konferencja','Języki publikacji','Abstrakty','Słowa kluczowe','Wydawca','Czasopismo','Rocznik','Tom','Strony','Opis fizyczny','Twórcy','Bibliografia','Typ dokumentu','Identyfikator YADDA','Uwagi']
def parse(f):
    L=lines(f); st=set(KEYS); d={}
    for k in KEYS: d[k]=after(L,k,st)
    ab=d['Abstrakty']; abs_={}
    cur=None
    for x in ab:
        if x in('PL','EN','DE','RU'): cur=x; abs_[cur]=''
        elif cur: abs_[cur]=(abs_[cur]+' '+x).strip()
    vt=d['Warianty tytułu']; ven=None
    if 'EN' in vt: ven=vt[vt.index('EN')+1] if vt.index('EN')+1<len(vt) else None
    au=[x for x in d['Twórcy'] if x!='autor' and not re.search(r'Politechnik|Instytut|Uniwersytet|Katedra|ul\.|Zakład|Akademi|Górażdże|Cement|S\.A\.|Sp\. z o\.o\.|Wydział|Grupa|Heidelberg|ITB',x)]
    ids=d['Identyfikatory']; doi=None
    for i,x in enumerate(ids):
        if x.upper()=='DOI' and i+1<len(ids): doi=ids[i+1]
    return dict(title=' '.join(d['Tytuł artykułu']),enTitle=ven,authors=au,affil=[x for x in d['Twórcy'] if x!='autor' and x not in au],abstracts=abs_,publisher=' '.join(d['Wydawca']),journal=' '.join(d['Czasopismo']),year=' '.join(d['Rocznik']),vol=' '.join(d['Tom']),pages=' '.join(d['Strony']).replace('--','–'),lang=d['Języki publikacji'],yadda=' '.join(d['Identyfikator YADDA']),doi=doi,conf=d['Konferencja'],notes=d['Uwagi'])
if __name__=='__main__':
    R=json.load(open('retry-h.json')); out={}
    for r in R:
        res=r['result']
        if res and res['route']=='baztech-record': out[r['title']]=dict(parse(res['evidenceFile']),url=res['url'],evidenceFile=res['evidenceFile'])
    json.dump(out,open('baztech-parsed.json','w'),ensure_ascii=False,indent=1)
    for k,v in out.items():
        print(json.dumps({x:(v[x][:400] if isinstance(v[x],str) else v[x]) for x in v if x not in('evidenceFile',)},ensure_ascii=False)[:1600]); print()
