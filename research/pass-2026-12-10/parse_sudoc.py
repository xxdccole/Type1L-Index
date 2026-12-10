"""pass-2026-12-09: parse the public sudoc.fr record pages saved by retry_h (today's re-read) into fields."""
import json,re,html
def lines(f):
    t=open(f,errors='ignore').read()
    b=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S|re.I); b=html.unescape(re.sub(r'<[^>]+>','\n',b))
    return [re.sub(r'\s+',' ',x).strip() for x in b.split('\n') if x.strip()]
def val(L,k):
    out=[]
    for i,x in enumerate(L):
        if x.startswith(k) and i+1<len(L): out.append(L[i+1])
    return out
def parse(f):
    L=lines(f); d=dict(head=L[0] if L else '',date=val(L,'Date :'),publisher=val(L,'Editeur / Publisher :'),type=val(L,'Type :'),lang=val(L,'Langue / Language :'),thesis=val(L,'Thèse :')+val(L,'Thèse / Thesis :'))
    ab=[]; 
    for i,x in enumerate(L):
        if x.startswith('Résumé / Abstract'): ab.append(L[i+1] if i+1<len(L) else '')
    d['abstracts']=ab
    au=[]; 
    for i,x in enumerate(L):
        if x.startswith('(') and i>0 and re.search(r'Auteur|Directeur|Organisme|Laboratoire|Président|Rapporteur|Membre|École doctorale',x): au.append([L[i-1],x])
    d['people']=au; d['lines']=L[:80]
    return d
if __name__=='__main__':
    R=json.load(open('retry-h.json')); out={}
    for r in R:
        res=r['result']
        if res and res['route']=='sudoc-record': out[r['title']]=dict(parse(res['evidenceFile']),url=res['url'],evidenceFile=res['evidenceFile'],ppn=res['url'].rsplit('/',1)[-1])
    json.dump(out,open('sudoc-parsed.json','w'),ensure_ascii=False,indent=1)
    for k,v in out.items(): print(json.dumps({x:v[x] for x in v if x!='lines'},ensure_ascii=False)[:2500]); print()
