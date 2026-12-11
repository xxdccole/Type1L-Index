"""pass-2026-12-10 (adapted from pass-2026-12-09/page/make_edit_ops.py): builds the Private Page ops for the Dec 10 pass (D1210/DAILY1210) on top of a FRESH
ReadCanvas source that already holds the Dec 9 changes (DAILY1209). If the source lacks DAILY1209, the Dec 9 script (../../pass-2026-12-09/page/make_edit_ops.py)
is run first into a temp dir and its ops are prepended (it in turn prepends Dec 2 and earlier if missing).
Usage:  python3 make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]
Writes OUT_DIR/edit-ops.json (ordered {step, old_string, new_string}; each old_string must match exactly once at that point), OUT_DIR/canvas-2026-12-10-proposed.tsx
and OUT_DIR/d1210-block.ts. Fails loudly (SystemExit naming the step and the match count) if any anchor is missing or ambiguous; nothing is written then.
Data: ../../pass-2026-12-09/page-d1209.json and ../page-d1210.json."""
import json,re,sys,os,subprocess,tempfile
if len(sys.argv)<2: raise SystemExit(__doc__)
HERE=os.path.dirname(os.path.abspath(__file__)); PD=os.path.dirname(HERE)+'/'
src=sys.argv[1]; OUT=(sys.argv[2] if len(sys.argv)>2 else HERE).rstrip('/')+'/'; os.makedirs(OUT,exist_ok=True)
base=open(src).read(); G09=json.load(open(PD+'../pass-2026-12-09/page-d1209.json')); G10=json.load(open(PD+'page-d1210.json'))
if 'DAILY1210' in base: raise SystemExit('Fresh source already contains DAILY1210; nothing to do.')
pre_ops=[]; cur=base
if 'DAILY1209' not in base:
    td=tempfile.mkdtemp(); subprocess.run([sys.executable,PD+'../pass-2026-12-09/page/make_edit_ops.py',src,td],check=True)
    pre_ops=json.load(open(td+'/edit-ops.json')); cur=open(td+'/canvas-2026-12-09-proposed.tsx').read()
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

# --- Dec 9 anchors (as produced by the Dec 9 stage)
S09=G09['summary']; r09=G09['rows']
S09.update(retryPromotedRange=('%s–%s'%(S09['retryPromotedIds'][0],S09['retryPromotedIds'][-1]) if len(S09['retryPromotedIds'])>1 else (S09['retryPromotedIds'] or ['none'])[0]),openQueuePromoted=0,newPromoted=S09['discoveryPromoted'])
sc09='Updated December 9, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Dec 9 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(G09['total'],r09[-1][0],r09[0][0],r09[-1][0],S09['retryPromoted'],S09['retryPromotedRange'],S09['newPromoted'],S09['discoveryRange'])
P09=dict(scope_old=sc09+'The Dec 2 daily pass added',scope_keep=sc09[sc09.index('The Dec 9 daily pass added'):]+'The Dec 2 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.'%S09['retryTotal'],cb_new_prefix='the list then held %d leads and no leads remained open. '%S09['retryTotal'],cap='Dec 9',
  wn_anchor='{ lead: "Dec 9", title: %s'%js(G09['news']['title'])[:-1],cl_anchor='[%s, %s'%(js(G09['change']['date']),js(G09['change']['entry'])[:60]),gap_anchor='{ title: "Daily pass limits (Dec 9)"')
S10=G10['summary']; S10.update(retryPromotedRange=('%s–%s'%(S10['retryPromotedIds'][0],S10['retryPromotedIds'][-1]) if len(S10['retryPromotedIds'])>1 else (S10['retryPromotedIds'] or ['none'])[0]),openQueuePromoted=0,newPromoted=S10['discoveryPromoted']); G10.setdefault('takeaways',{})
G10['cb']=('On Dec 10 the review/retry list was worked first again: %d of its %d leads were promoted (%s: records newly found on public pages — a BazTech record, a CSIC journal article page, a theses.fr record, a KTH DiVA record, a Ghent University thesis PDF, a public-domain scan of the 1927 Amsterdam testing-materials congress, and two Journal of the Chinese Ceramic Society papers on the journal portal) and %d were rejected; %d stay on it after another retry; the open queue was empty; %d new leads were checked (%d promoted %s, %d added to the review list, %d rejected as duplicates); the list now holds %d leads and no leads remain open.'%(S10["retryPromoted"],S10["retryStart"],S10["retryPromotedRange"],S10["retryRejected"],S10["retryStill"],S10["discoveryLeadsChecked"],S10["discoveryPromoted"],S10["discoveryRange"],S10["discoveryRetry"],S10["discoveryRejected"],S10["retryTotal"]))
PREV='DAILY1122, ...DAILY1125, ...DAILY1126, ...DAILY1127, ...DAILY1128, ...DAILY1129, ...DAILY1130, ...DAILY1201, ...DAILY1202, ...DAILY1209'
cur2,ops10,sk10=stage(cur,'1210','2026-12-10','Dec',G10,P09,PREV,0,0,0,0,0,month='December')
ops=pre_ops+ops10
chk=base
for o in ops:
    c=chk.count(o['old_string'])
    if c!=1: raise SystemExit('FAIL (sequential) at step "%s": %d matches'%(o['step'],c))
    chk=chk.replace(o['old_string'],o['new_string'],1)
assert chk==cur2
miss=[r[0] for r in G10['rows'] if '"%s"'%r[0] not in chk]; assert not miss,miss[:3]
open(OUT+'canvas-2026-12-10-proposed.tsx','w').write(cur2); json.dump(ops,open(OUT+'edit-ops.json','w'),ensure_ascii=False,indent=1)
print(src,'->',len(ops),'ops (%d earlier-stage + %d Dec 10); max new_string'%(len(pre_ops),len(ops10)),max(len(o['new_string'].encode()) for o in ops),'bytes; ids added',len(G10['rows']),'; skipped takes',sk10)
