"""pass-2026-12-02 (copied from pass-2026-12-01/page/make_edit_ops.py and extended): builds the ops for Dec 2 (D1202/DAILY1202) on top of whatever the fresh ReadCanvas source already holds: if it lacks DAILY1130 the Nov 30 and Dec 1 ops come first; if it has DAILY1130 but lacks DAILY1201, the Dec 1 ops come first; if it has DAILY1201, only the Dec 2 ops are emitted.
Original docstring: Build Private Page edit-ops for the combined 2026-11-30 + 2026-12-01 publish (D1130/DAILY1130 then D1201/DAILY1201) against a FRESH ReadCanvas source (adapted from pass-2026-11-30/page/make_edit_ops.py; the Nov 30 ops were never applied).
Usage:  python3 make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]
FRESH_SOURCE must contain the Nov 29 changes (and NOT the Nov 30 ones) (D1129 / DAILY1129, Nov 29 scope sentence, evidence callout, what's-new, change-log and gaps rows).
Dry run: ../../pass-2026-11-29/page/canvas-2026-11-29-proposed.tsx (= current Page). Without an argument the script prints this text and exits.
Writes OUT_DIR/edit-ops.json (ordered {step, old_string, new_string}; each old_string must match exactly once at that point), OUT_DIR/canvas-2026-12-01-proposed.tsx, OUT_DIR/d1130-block.ts and OUT_DIR/d1201-block.ts. Fails loudly (SystemExit naming the step and the match count) if any anchor is missing or ambiguous; nothing is written then. Data: ../../pass-2026-11-30/page-d1130.json and ../page-d1201.json."""
import json,re,sys,os
if len(sys.argv)<2: raise SystemExit(__doc__)
HERE=os.path.dirname(os.path.abspath(__file__)); PD=os.path.dirname(HERE)+'/'
src=sys.argv[1]; OUT=(sys.argv[2] if len(sys.argv)>2 else HERE).rstrip('/')+'/'
base=open(src).read(); G30=json.load(open(PD+'../pass-2026-11-30/page-d1130.json')); G01=json.load(open(PD+'../pass-2026-12-01/page-d1201.json')); G02=json.load(open(PD+'page-d1202.json'))
def js(s): return json.dumps(s,ensure_ascii=False)
LET='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def row(r):
    href=r[6]; href='doi:'+href[len('https://doi.org/'):] if href.startswith('https://doi.org/') else href
    return '['+', '.join(js(x) for x in r[:6]+[href])+']'
def stage(base,tag,date,mon,G,prev,prevtags,prevcount,prevlast,prevdesc,prev_list,prevleads_phrase,month='November'):
    SUM=G['summary']; rows=G['rows']; n=len(rows); first,last=rows[0][0],rows[-1][0]; total=G['total']
    chunks=[rows[i:i+50] for i in range(0,n,50)]
    blocks=['// D%s_%s (%s–%s)\nD%s.push(\n%s\n);\n'%(tag,LET[ci],ch[0][0],ch[-1][0],tag,',\n'.join(row(r) for r in ch)) for ci,ch in enumerate(chunks)]
    head='// %s daily pass (%s–%s): %d records — %d promoted from the review/retry list (%s), %d from the open queue (empty), %d new discovery records verified the same day (%s). Compact rows: [id,title,publisher,type,date,topicsCSV,href] — "doi:" expands to https://doi.org/.\nconst D%s: string[][] = [];\n'%(date,first,last,n,SUM['retryPromoted'],SUM['retryPromotedRange'],SUM['openQueuePromoted'],SUM['newPromoted'],SUM['discoveryRange'],tag)
    tail='const DAILY%s: Res[] = D%s.map((x) => ({ id: x[0], t: x[1], pub: x[2], type: x[3], date: x[4], topics: x[5] ? x[5].split(",") : [], href: x[6].startsWith("doi:") ? "https://doi.org/" + x[6].slice(4) : x[6] }));\n'%(tag,tag)
    open(OUT+'d%s-block.ts'%tag.lower(),'w').write(head+''.join(blocks)+tail)
    A='const AXIS: AxisTopic[] = ['; ops=[]
    groups=[blocks[i:i+3] for i in range(0,len(blocks),3)]
    for gi,g in enumerate(groups):
        ops.append(dict(step='Insert D%s block part %d/%d before AXIS'%(tag,gi+1,len(groups)),old_string=A,new_string=(head if gi==0 else '')+''.join(g)+(tail if gi==len(groups)-1 else '')+A))
    ops.append(dict(step='RES push (%s)'%tag,old_string='...'+prevtags+');',new_string='...'+prevtags+', ...DAILY%s);'%tag))
    ops.append(dict(step='topic loop (%s)'%tag,old_string='...'+prevtags+']) {',new_string='...'+prevtags+', ...DAILY%s]) {'%tag))
    old_scope=prev['scope_old']
    new_scope='Updated {} {}, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The {} {} daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(month,date.split('-')[2].lstrip('0'),total,last,mon,date.split('-')[2].lstrip('0'),first,last,SUM['retryPromoted'],SUM['retryPromotedRange'],SUM['newPromoted'],SUM['discoveryRange'])
    # keep the old scope sentence tail after the new one
    ops.append(dict(step='scope line (%s)'%tag,old_string=old_scope,new_string=new_scope+prev['scope_keep']))
    ops.append(dict(step='evidence callout (%s)'%tag,old_string=prev['cb_old'],new_string=prev['cb_new_prefix']+G['cb']))
    ops.append(dict(step='whats new caption (%s)'%tag,old_string='<Section heading="What\'s new" id="new" caption="Last updated %s, 2026 (America/Chicago)">'%prev['cap'],new_string='<Section heading="What\'s new" id="new" caption="Last updated %s %s, 2026 (America/Chicago)">'%(mon,date.split('-')[2].lstrip('0'))))
    wn=G['news']; a=prev['wn_anchor']
    ops.append(dict(step='whats new row (%s)'%tag,old_string=a,new_string='{ lead: %s, title: %s, detail: %s },\n          '%(js(wn['date']),js(wn['title']),js(wn['detail']))+a))
    cl=G['change']; a=prev['cl_anchor']
    ops.append(dict(step='changelog row (%s)'%tag,old_string=a,new_string='[%s, %s],\n          '%(js(cl['date']),js(cl['entry']))+a))
    a=prev['gap_anchor']
    ops.append(dict(step='gaps row (%s)'%tag,old_string=a,new_string='{ title: "Daily pass limits (%s %s)", detail: %s },\n            '%(mon,date.split('-')[2].lstrip('0'),js(G['gap']))+a))
    skipped=[]
    cur0=base
    for o in ops:
        c=cur0.count(o['old_string'])
        if c!=1: raise SystemExit('FAIL at step "%s": old_string matches %d times (need exactly 1).'%(o['step'],c))
        cur0=cur0.replace(o['old_string'],o['new_string'],1)
    for tid in G['takeaways']:
        m=re.search(r'\{key:"%s",[^\n]*?take:"((?:[^"\\]|\\.)*)"\}'%re.escape(tid),cur0)
        if not m: skipped.append(tid); continue
        ids=[r[0] for r in rows if tid in r[5].split(',')]
        if not ids: continue
        oldt=m.group(1)
        ops.append(dict(step='AXIS take %s (%s)'%(tid,tag),old_string='take:"%s"}'%oldt,new_string='take:"%s %s backfill: %d records (%s–%s), DOI/abstract/record-page/catalogue level."}'%(oldt,date[5:].replace('-','/') and mon+' '+date.split('-')[2].lstrip('0'),len(ids),ids[0],ids[-1])))
    cur=base
    for o in ops:
        c=cur.count(o['old_string'])
        if c!=1: raise SystemExit('FAIL at step "%s": old_string matches %d times (need exactly 1).'%(o['step'],c))
        cur=cur.replace(o['old_string'],o['new_string'],1)
    missing=[r[0] for r in rows if ('"%s"'%r[0]) not in cur]
    if missing: raise SystemExit('FAIL: %d new ids missing, e.g. %s'%(len(missing),missing[:3]))
    return cur,ops,skipped

# --- Nov 29 summary (anchors produced by the Nov 29 stage = current Page)
D29=json.load(open(PD+'../pass-2026-11-29/page-d1129.json')); S29=D29['summary']; r29=D29['rows']
sc29='Updated November 29, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Nov 29 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(D29['total'],r29[-1][0],r29[0][0],r29[-1][0],S29['retryPromoted'],S29['retryPromotedRange'],S29['newPromoted'],S29['discoveryRange'])
P29=dict(scope_old=sc29+'The Nov 28 daily pass added',scope_keep=sc29[sc29.index('The Nov 29 daily pass added'):]+'The Nov 28 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.'%S29['retryTotal'],cb_new_prefix='the list then held %d leads and no leads remained open. '%S29['retryTotal'],cap='Nov 29',
  wn_anchor='{ lead: "Nov 29", title: %s'%js(D29['news']['title'])[:-1],cl_anchor='[%s, %s'%(js(D29['change']['date']),js(D29['change']['entry'])[:60]),gap_anchor='{ title: "Daily pass limits (Nov 29)"')
S30=G30['summary']
G30['cb']=('On Nov 30 the review/retry list was worked first again: %d of its %d leads were promoted (%s; %d opened with the WebFetch public-page reader, a separate network from the box, the others through an Open Library edition record, the DOAJ API, DiVA MODS exports, the HAL API and a journal record page) and %d were rejected; %d stay on it after another retry; the open queue was empty; %d new leads were checked the same day (%d promoted %s, %d qualified but unavailable added to the review list); the list now holds %d leads and no leads remain open.'%(S30["retryPromoted"],S29["retryTotal"],S30["retryPromotedRange"],S30["webfetchRetryPromoted"],S30["retryRejected"],S30["retryStill"],S30["newLeads"],S30["newPromoted"],S30["discoveryRange"],S30["retryNewDiscovery"],S30["retryTotal"]))
# --- Dec 1 stage on top of the Nov 30 result
r30=G30['rows']
sc30='Updated November 30, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Nov 30 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(G30['total'],r30[-1][0],r30[0][0],r30[-1][0],S30['retryPromoted'],S30['retryPromotedRange'],S30['newPromoted'],S30['discoveryRange'])
P30=dict(scope_old=sc30+'The Nov 29 daily pass added',scope_keep=sc30[sc30.index('The Nov 30 daily pass added'):]+'The Nov 29 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.'%S30['retryTotal'],cb_new_prefix='the list then held %d leads and no leads remained open. '%S30['retryTotal'],cap='Nov 30',
  wn_anchor='{ lead: "Nov 30", title: %s'%js(G30['news']['title'])[:-1],cl_anchor='[%s, %s'%(js(G30['change']['date']),js(G30['change']['entry'])[:60]),gap_anchor='{ title: "Daily pass limits (Nov 30)"')
S01=G01['summary']; S01.update(retryPromotedRange='%s–%s'%(S01['retryPromotedIds'][0],S01['retryPromotedIds'][-1]) if len(S01['retryPromotedIds'])>1 else S01['retryPromotedIds'][0],openQueuePromoted=0,newPromoted=S01['discoveryPromoted']); G01.setdefault('takeaways',{})
G01['cb']=('On Dec 1 the review/retry list was worked first again: %d of its %d leads were promoted (%s: a CQVIP lead listed under a misspelt title, matched to its Crossref record, and an Indonesian conference paper read from a Wayback copy of its record page) and %d were rejected; %d stay on it after another retry; the open queue was empty; %d new leads were checked the same day (%d promoted %s, %d added to the review list); the list now holds %d leads and no leads remain open.'%(S01["retryPromoted"],S30["retryTotal"],S01["retryPromotedRange"],S01["retryRejected"],S01["retryStill"],S01["discoveryLeadsChecked"],S01["discoveryPromoted"],S01["discoveryRange"],S01["discoveryRetry"],S01["retryTotal"]))
has30='DAILY1130' in base; has01='DAILY1201' in base; has02='DAILY1202' in base
if has02: raise SystemExit('Fresh source already contains DAILY1202; nothing to do.')
ops30=ops01=[]; sk30=sk01=[]
cur=base
if not has30:
    cur,ops30,sk30=stage(cur,'1130','2026-11-30','Nov',G30,P29,'DAILY1122, ...DAILY1125, ...DAILY1126, ...DAILY1127, ...DAILY1128, ...DAILY1129',0,0,0,0,0)
if not has01:
    cur,ops01,sk01=stage(cur,'1201','2026-12-01','Dec',G01,P30,'DAILY1122, ...DAILY1125, ...DAILY1126, ...DAILY1127, ...DAILY1128, ...DAILY1129, ...DAILY1130',0,0,0,0,0,month='December')
# --- Dec 2 stage on top of the Dec 1 result
r01=G01['rows']
sc01='Updated December 1, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Dec 1 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(G01['total'],r01[-1][0],r01[0][0],r01[-1][0],S01['retryPromoted'],S01['retryPromotedRange'],S01['newPromoted'],S01['discoveryRange'])
P01=dict(scope_old=sc01+'The Nov 30 daily pass added',scope_keep=sc01[sc01.index('The Dec 1 daily pass added'):]+'The Nov 30 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.'%S01['retryTotal'],cb_new_prefix='the list then held %d leads and no leads remained open. '%S01['retryTotal'],cap='Dec 1',
  wn_anchor='{ lead: "Dec 1", title: %s'%js(G01['news']['title'])[:-1],cl_anchor='[%s, %s'%(js(G01['change']['date']),js(G01['change']['entry'])[:60]),gap_anchor='{ title: "Daily pass limits (Dec 1)"')
S02=G02['summary']; S02.update(retryPromotedRange=('%s–%s'%(S02['retryPromotedIds'][0],S02['retryPromotedIds'][-1]) if len(S02['retryPromotedIds'])>1 else (S02['retryPromotedIds'] or ['none'])[0]),openQueuePromoted=0,newPromoted=S02['discoveryPromoted']); G02.setdefault('takeaways',{})
G02['cb']=('On Dec 2 the review/retry list was worked first again: %d of its %d leads were promoted (%s: a Chinese nano-SiO2 polymer–cement paper whose DOI is registered with the Chinese registration agency, two Ecuadorian theses on pervious concrete whose university repository answered again, and Stark’s 1982 ACI sulfate-soil study read on the public ACI abstract page) and %d were rejected; %d stay on it after another retry; the open queue was empty; %d new leads were checked the same day (%d promoted %s, %d added to the review list); the list now holds %d leads and no leads remain open.'%(S02["retryPromoted"],S01["retryTotal"],S02["retryPromotedRange"],S02["retryRejected"],S02["retryStill"],S02["discoveryLeadsChecked"],S02["discoveryPromoted"],S02["discoveryRange"],S02["discoveryRetry"],S02["retryTotal"]))
cur2,ops02,sk02=stage(cur,'1202','2026-12-02','Dec',G02,P01,'DAILY1122, ...DAILY1125, ...DAILY1126, ...DAILY1127, ...DAILY1128, ...DAILY1129, ...DAILY1130, ...DAILY1201',0,0,0,0,0,month='December')
ops=ops30+ops01+ops02
chk=base
for o in ops:
    c=chk.count(o['old_string'])
    if c!=1: raise SystemExit('FAIL (sequential) at step "%s": %d matches'%(o['step'],c))
    chk=chk.replace(o['old_string'],o['new_string'],1)
assert chk==cur2
allids=[r[0] for r in (r30 if not has30 else [])+(G01['rows'] if not has01 else [])+G02['rows']]; miss=[i for i in allids if '"%s"'%i not in chk]; assert not miss,miss[:3]
open(OUT+'canvas-2026-12-02-proposed.tsx','w').write(cur2); json.dump(ops,open(OUT+'edit-ops.json','w'),ensure_ascii=False,indent=1)
print(src,'->',len(ops),'ops (%d Nov 30 + %d Dec 1 + %d Dec 2); max new_string'%(len(ops30),len(ops01),len(ops02)),max(len(o['new_string'].encode()) for o in ops),'bytes; ids added',len(allids),'; has30/has01',has30,has01,'; skipped takes',sk30,sk01,sk02)
