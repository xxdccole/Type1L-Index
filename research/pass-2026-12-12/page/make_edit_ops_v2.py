"""pass-2026-12-12 (copied from pass-2026-12-11), v2 (compact-encoding aware). Builds the Private Page ops for the Dec 12 pass (D1212) on top of a FRESH ReadCanvas source.
Usage:  python3 make_edit_ops_v2.py FRESH_SOURCE.tsx [OUT_DIR]
 * FRESH_SOURCE in the compact encoding v2 (has the "// @ROWS-END" marker, see compact/README.md): rows are emitted as compact lines
   (compact/tools/compactlib.py), new dictionary entries are appended before their "`); // @NAME-END" anchors, the D1212 rows go in
   K(start, `...`) blocks (<=150 rows per op) inserted before "// @ROWS-END". No RES.push / topic-loop edits are needed (they iterate ROWS).
 * FRESH_SOURCE in the legacy encoding (no "// @ROWS-END"): backward compatible — delegates to make_edit_ops.py (legacy ops, which no longer
   fit under the 2 MB canvas limit; convert with compact/ first).
Writes OUT_DIR/edit-ops.json (ordered {step, old_string, new_string}; each old_string must match exactly once at that point),
OUT_DIR/canvas-2026-12-12-proposed.tsx and OUT_DIR/d1212-block-compact.ts. Fails loudly (SystemExit naming the step) if any anchor is missing
or ambiguous, or if the decoded new rows differ from the data; nothing is written then.
Data: ../../pass-2026-12-11/page-d1211.json and ../page-d1212.json. Tools: compact/tools (copied from pass-2026-12-11 without node_modules; format in ../../pass-2026-12-10/page/compact/README.md).

FUTURE DAYS: copy this file to the new pass, keep stage_compact() unchanged, and update only the CONFIG section at the bottom
(previous-day anchors PREV_*, the day's JSON, tag/date, and the evidence-callout sentence)."""
import json, re, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PD = os.path.dirname(HERE) + '/'
sys.path.insert(0, HERE + '/compact/tools')
from compactlib import Encoder, parse_dicts, k_block, decode_line, untl, DICTS
if len(sys.argv) < 2: raise SystemExit(__doc__)
src = sys.argv[1]; OUT = (sys.argv[2] if len(sys.argv) > 2 else HERE).rstrip('/') + '/'
base = open(src).read(); base = base[base.index('import '):] if 'import ' in base else base
if '// @ROWS-END' not in base:
    print('legacy (non-compact) source -> delegating to make_edit_ops.py'); sys.exit(subprocess.call([sys.executable, HERE + '/make_edit_ops.py'] + sys.argv[1:]))
os.makedirs(OUT, exist_ok=True)
def js(s): return json.dumps(s, ensure_ascii=False)

def decode_source(s):
    """python decode of every K() block in a compact source -> {id: [title,pub,type,date,topics,href]}"""
    d = parse_dicts(s); out = {}
    for m in re.finditer(r'\nK\((\d+), `((?:[^`\\]|\\.)*)`(?:, RES)?\);', s, re.S):
        n = int(m.group(1))
        for line in m.group(2).split('\n'):
            if not line: continue
            out['R%d' % n] = decode_line(untl(line), d); n += 1
    return out

def apply(cur, ops, label=''):
    for o in ops:
        c = cur.count(o['old_string'])
        if c != 1: raise SystemExit('FAIL%s at step "%s": old_string matches %d times (need exactly 1).' % (label, o['step'], c))
        cur = cur.replace(o['old_string'], o['new_string'], 1)
    return cur

def stage_compact(base, tag, date, mon, G, prev, month, chunk=150):
    SUM = G['summary']; rows = G['rows']; n = len(rows); first, last = rows[0][0], rows[-1][0]; total = G['total']
    day = date.split('-')[2].lstrip('0')
    if ('K(%s, `' % first[1:]) in base: raise SystemExit('Fresh source already contains %s (K(%s,...)); nothing to do.' % (tag, first[1:]))
    enc = Encoder(parse_dicts(base))
    lines = [(int(r[0][1:]), enc.row(r)) for r in rows]
    # split into K blocks: contiguous ids, <= chunk rows each
    blocks, seg = [], []
    for num, l in lines:
        if seg and (num != seg[-1][0] + 1 or len(seg) >= chunk): blocks.append(seg); seg = []
        seg.append((num, l))
    blocks.append(seg)
    head = '// %s daily pass (%s–%s): %d records — %d promoted from the review/retry list (%s), %d from the open queue (empty), %d new discovery records verified the same day (%s).\n' % (date, first, last, n, SUM['retryPromoted'], SUM['retryPromotedRange'], SUM['openQueuePromoted'], SUM['newPromoted'], SUM['discoveryRange'])
    kblocks = [k_block(b[0][0], [l for _, l in b]) for b in blocks]
    open(OUT + 'd%s-block-compact.ts' % tag.lower(), 'w').write(head + ''.join(kblocks))
    ops = []
    for name in DICTS:
        if enc.added[name]:
            a = '`); // @%s-END' % name
            from compactlib import tl
            ops.append(dict(step='append %d %s dictionary entries (%s)' % (len(enc.added[name]), name, tag), old_string=a, new_string=''.join('\n' + tl(e) for e in enc.added[name]) + a))
    A = '// @ROWS-END\n'
    for bi, kb in enumerate(kblocks):
        ops.append(dict(step='Insert D%s rows block %d/%d (R%d–R%d) before @ROWS-END' % (tag, bi + 1, len(kblocks), blocks[bi][0][0], blocks[bi][-1][0]), old_string=A, new_string=(head if bi == 0 else '') + kb + A))
    new_scope = 'Updated {} {}, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The {} {} daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(month, day, total, last, mon, day, first, last, SUM['retryPromoted'], SUM['retryPromotedRange'], SUM['newPromoted'], SUM['discoveryRange'])
    ops.append(dict(step='scope line (%s)' % tag, old_string=prev['scope_old'], new_string=new_scope + prev['scope_keep']))
    ops.append(dict(step='evidence callout (%s)' % tag, old_string=prev['cb_old'], new_string=prev['cb_new_prefix'] + G['cb']))
    ops.append(dict(step='whats new caption (%s)' % tag, old_string='<Section heading="What\'s new" id="new" caption="Last updated %s, 2026 (America/Chicago)">' % prev['cap'], new_string='<Section heading="What\'s new" id="new" caption="Last updated %s %s, 2026 (America/Chicago)">' % (mon, day)))
    wn = G['news']; a = prev['wn_anchor']
    ops.append(dict(step='whats new row (%s)' % tag, old_string=a, new_string='{ lead: %s, title: %s, detail: %s },\n          ' % (js(wn['date']), js(wn['title']), js(wn['detail'])) + a))
    cl = G['change']; a = prev['cl_anchor']
    ops.append(dict(step='changelog row (%s)' % tag, old_string=a, new_string='[%s, %s],\n          ' % (js(cl['date']), js(cl['entry'])) + a))
    a = prev['gap_anchor']
    ops.append(dict(step='gaps row (%s)' % tag, old_string=a, new_string='{ title: "Daily pass limits (%s %s)", detail: %s },\n            ' % (mon, day, js(G['gap'])) + a))
    cur0 = apply(base, ops); skipped = []
    for tid in G.get('takeaways', {}):
        m = re.search(r'\{key:"%s",[^\n]*?take:"((?:[^"\\]|\\.)*)"\}' % re.escape(tid), cur0)
        if not m: skipped.append(tid); continue
        ids = [r[0] for r in rows if tid in r[5].split(',')]
        if not ids: continue
        oldt = m.group(1)
        ops.append(dict(step='AXIS take %s (%s)' % (tid, tag), old_string='take:"%s"}' % oldt, new_string='take:"%s %s %s backfill: %d records (%s–%s), DOI/abstract/record-page/catalogue level."}' % (oldt, mon, day, len(ids), ids[0], ids[-1])))
    cur = apply(base, ops)
    # proof: decode the result and compare the new rows with the data
    dec = decode_source(cur)
    bad = [r[0] for r in rows if dec.get(r[0]) != [r[1], r[2], r[3], r[4], r[5].split(',') if r[5] else [], r[6]]]
    if bad: raise SystemExit('FAIL: %d new rows do not decode back to the data, e.g. %s' % (len(bad), bad[:3]))
    old = decode_source(base)
    if any(dec.get(k) != v for k, v in old.items()): raise SystemExit('FAIL: an existing row changed while appending')
    return cur, ops, skipped, enc.added

# ================= CONFIG (update per day) =================
G11 = json.load(open(PD + '../pass-2026-12-11/page-d1211.json')); G12 = json.load(open(PD + 'page-d1212.json'))
if 'K(8032, `' not in base: raise SystemExit('Fresh compact source lacks the Dec 11 rows (K(8032, ...)); apply Dec 11 first (see ../../pass-2026-12-11/page/make_edit_ops_v2.py).')
S11 = G11['summary']; r11 = G11['rows']
S11.update(retryPromotedRange=('%s–%s' % (S11['retryPromotedIds'][0], S11['retryPromotedIds'][-1]) if len(S11['retryPromotedIds']) > 1 else (S11['retryPromotedIds'] or ['none'])[0]), openQueuePromoted=0, newPromoted=S11['discoveryPromoted'])
sc11 = 'Updated December 11, 2026 (America/Chicago): {:,} resource records (R1–{}; R428 retired before publication). The Dec 11 daily pass added {}–{} ({} promoted from the review/retry list, {}; open queue empty; then {} new discovery records verified the same day, {}). '.format(G11['total'], r11[-1][0], r11[0][0], r11[-1][0], S11['retryPromoted'], S11['retryPromotedRange'], S11['newPromoted'], S11['discoveryRange'])
P11 = dict(scope_old=sc11 + 'The Dec 10 daily pass added', scope_keep=sc11[sc11.index('The Dec 11 daily pass added'):] + 'The Dec 10 daily pass added',
  cb_old='the list now holds %d leads and no leads remain open.' % S11['retryTotal'], cb_new_prefix='the list then held %d leads and no leads remained open. ' % S11['retryTotal'], cap='Dec 11',
  wn_anchor='{ lead: "Dec 11", title: %s' % js(G11['news']['title'])[:-1], cl_anchor='[%s, %s' % (js(G11['change']['date']), js(G11['change']['entry'])[:60]), gap_anchor='{ title: "Daily pass limits (Dec 11)"')
S12 = G12['summary']; S12.update(retryPromotedRange=('%s–%s' % (S12['retryPromotedIds'][0], S12['retryPromotedIds'][-1]) if len(S12['retryPromotedIds']) > 1 else (S12['retryPromotedIds'] or ['none'])[0]), openQueuePromoted=0, newPromoted=S12['discoveryPromoted']); G12.setdefault('takeaways', {})
G12['cb'] = ('On Dec 12 the review/retry list was worked first again: %d of its %d leads were promoted (%s: records newly found through public routes — seven Transportation Research Record / Highway Research Record papers read in TRB\'s own PDFs through their Wayback Machine captures, two Concrete International abstracts on the ACI portal, an ASTM STP chapter and a 1967 Informes de la Construcción article with Crossref DOIs, a 1988 Swedish CBI report in the LIBRIS national catalogue, a 2002 UCSD report record in Google Books and a 2003 UK concrete-standards guide in the NBS index) and %d were rejected; %d stay on it after another retry; the open queue was empty; %d new leads were checked (%d promoted %s, %d added to the review list, %d rejected as duplicates); the list now holds %d leads and no leads remain open.' % (S12["retryPromoted"], S12["retryStart"], S12["retryPromotedRange"], S12["retryRejected"], S12["retryStill"], S12["discoveryLeadsChecked"], S12["discoveryPromoted"], S12["discoveryRange"], S12["discoveryRetry"], S12["discoveryRejected"], S12["retryTotal"]))
cur2, ops, sk12, added = stage_compact(base, '1212', '2026-12-12', 'Dec', G12, P11, month='December')
# ===========================================================
chk = apply(base, ops, ' (sequential)'); assert chk == cur2
open(OUT + 'canvas-2026-12-12-proposed.tsx', 'w').write(cur2); json.dump(ops, open(OUT + 'edit-ops.json', 'w'), ensure_ascii=False, indent=1)
print(src, '->', len(ops), 'ops; max new_string', max(len(o['new_string'].encode()) for o in ops), 'bytes; ids added', len(G12['rows']), '; dict entries added', {k: len(v) for k, v in added.items()}, '; skipped takes', sk12, '; result', len(cur2), 'chars', len(cur2.encode()), 'bytes')
