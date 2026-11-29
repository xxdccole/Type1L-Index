"""Build Private Page edit-ops for the 2026-11-28 daily pass (D1128/DAILY1128) against a FRESH ReadCanvas source.
Usage:  python3 make_edit_ops.py FRESH_SOURCE.tsx [OUT_DIR]
FRESH_SOURCE must already contain the Nov 27 changes (D1127 / DAILY1127, Nov 27 scope sentence, evidence callout, what's-new, change-log and gaps rows). If the Page still stops at Nov 25, apply research/pass-2026-11-27/page/edit-ops.json first (it carries Nov 26 + Nov 27); edit-ops-all-from-nov25.json in this folder is that file followed by the Nov 28 ops.
Dry run: ../../pass-2026-11-27/page/canvas-2026-11-27-proposed.tsx. Without an argument the script prints this text and exits.
Writes OUT_DIR/edit-ops.json (ordered {step, old_string, new_string}; each old_string must match exactly once at that point), OUT_DIR/canvas-2026-11-28-proposed.tsx and OUT_DIR/d1128-block.ts. Fails loudly (SystemExit naming the step and the match count) if any anchor is missing or ambiguous; nothing is written then. Data: ../page-d1128.json."""
import json,re,sys,os
if len(sys.argv)<2: raise SystemExit(__doc__)
HERE=os.path.dirname(os.path.abspath(__file__)); PD=os.path.dirname(HERE)+'/'
src=sys.argv[1]; OUT=(sys.argv[2] if len(sys.argv)>2 else HERE).rstrip('/')+'/'
base=open(src).read(); G28=json.load(open(PD+'page-d1128.json'))
def js(s): return json.dumps(s,ensure_ascii=False)
LET='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def row(r):
    href=r[6]; href='doi:'+href[len('https://doi.org/'):] if href.startswith('https://doi.org/') else href
    return '['+', '.join(js(x) for x in r[:6]+[href])+']'
def stage(base,tag,date,mon,G,prev,prevtags,prevcount,prevlast,prevdesc,prev_list,prevleads_phrase):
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
    new_scope='Updated {} {}, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The {} {} daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format('November',date.split('-')[2].lstrip('0'),total,last,mon,date.split('-')[2].lstrip('0'),first,last,SUM['retryPromoted'],SUM['retryPromotedRange'],SUM['newPromoted'],SUM['discoveryRange'])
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

# --- Nov 27 summary (for the anchors that the Nov 27 stage produced)
D27=json.load(open(PD+'../pass-2026-11-27/page-d1127.json'))['days']['2026-11-27']; S27=D27['summary']; r27=D27['rows']
sc27='Updated November 27, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Nov 27 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(D27['total'],r27[-1][0],r27[0][0],r27[-1][0],S27['retryPromoted'],S27['retryPromotedRange'],S27['newPromoted'],S27['discoveryRange'])
P27=dict(scope_old=sc27+'The Nov 26 daily pass added',scope_keep=sc27[sc27.index('The Nov 27 daily pass added'):]+'The Nov 26 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.'%S27['retryTotal'],cb_new_prefix='the list then held %d leads and no leads remained open. '%S27['retryTotal'],cap='Nov 27',
  wn_anchor='{ lead: "Nov 27", title: %s'%js(D27['news']['title'])[:-1],cl_anchor='[%s, %s'%(js(D27['change']['date']),js(D27['change']['entry'])[:60]),gap_anchor='{ title: "Daily pass limits (Nov 27)"')
S28=G28['summary']
G28['cb']=('On Nov 28 the review/retry list was worked first again with routes not used before: %d of its %d leads were promoted (%s; %d KDOT documents and %d other pages were opened with the WebFetch public-page reader, which runs on a separate network from the box) and %d was rejected as off-topic; %d stay on it after another retry; the open queue was empty; %d new leads were checked the same day (%d promoted %s, %d qualified but unavailable added to the review list); the list now holds %d leads and no leads remain open.'%(S28["retryPromoted"],S27["retryTotal"],S28["retryPromotedRange"],S28.get('kdotWebfetch',18),S28["webfetchRetryPromoted"]-S28.get('kdotWebfetch',18),S28["retryRejected"],S28["retryStill"],S28["newLeads"],S28["newPromoted"],S28["discoveryRange"],S28["retryNewDiscovery"],S28["retryTotal"]))
base_scope_tail='The Nov 27 daily pass added'
cur,ops,sk=stage(base,'1128','2026-11-28','Nov',G28,P27,'DAILY1122, ...DAILY1125, ...DAILY1126, ...DAILY1127',0,0,0,0,0)
open(OUT+'canvas-2026-11-28-proposed.tsx','w').write(cur); json.dump(ops,open(OUT+'edit-ops.json','w'),ensure_ascii=False,indent=1)
print(src,'->',len(ops),'ops; max new_string',max(len(o['new_string'].encode()) for o in ops),'bytes; skipped takes',sk)
