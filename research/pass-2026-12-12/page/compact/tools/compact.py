"""One-time conversion: ../reference-1210-fixed-expanded.tsx (+ its decoded data from evaldata.js) -> ../canvas-2026-12-10-compact.tsx
Usage: node evaldata.js ../reference-1210-fixed-expanded.tsx /tmp/ref.json && python3 compact.py /tmp/ref.json [REFERENCE.tsx] [OUT.tsx]"""
import json, re, sys, heapq, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compactlib import *
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H)
src = open(sys.argv[2] if len(sys.argv) > 2 else C + '/reference-1210-fixed-expanded.tsx').read()
ref = json.load(open(sys.argv[1]))
OUTF = sys.argv[3] if len(sys.argv) > 3 else C + '/canvas-2026-12-10-compact.tsx'
extra_ids = {r[0] for r in ref['extra']}
rows = [r for r in ref['res'] if r[0] not in extra_ids]  # R1–R139 + R178–R8031 in RES order
num = lambda r: int(r[0][1:])

# ---- dictionaries (frequency-ordered; append-only from now on)
def freq(vals): c = collections.Counter(vals); return [v for v, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))]
PUB = freq(r[2] for r in rows); TYP = freq(r[3] for r in rows); TK = freq(t for r in rows for t in r[5])
assert len(TK) <= len(TA)
urls = [r[6] for r in rows]
cand = collections.defaultdict(list)
for ui, u in enumerate(urls):
    for m in re.finditer(r'[/.\-_=?&:]', u):
        p = u[:m.end()]
        if len(p) > 8: cand[p].append(ui)
cand = {p: v for p, v in cand.items() if len(v) >= 3}
cur = [0] * len(urls)
def gain(p): return sum(max(0, len(p) - 2 - cur[u]) for u in cand[p]) - (len(p) + 1)
heap = [(-gain(p), p) for p in cand]; heapq.heapify(heap); URLP = []
while heap and len(URLP) < 1000:
    g, p = heapq.heappop(heap); g2 = gain(p)
    if g2 <= 4: continue
    if heap and -heap[0][0] > g2: heapq.heappush(heap, (-g2, p)); continue
    URLP.append(p)
    for u in cand[p]: cur[u] = max(cur[u], len(p) - 2)
URLP.sort(key=lambda p: -sum(1 for u in cand[p]))
enc = Encoder(dict(PUB=PUB, TYP=TYP, TK=TK, URLP=URLP))

# ---- groups (from the original header comments)
lines = src.split('\n')
heads = []
for i, l in enumerate(lines):
    if re.match(r'// 20\d\d-\d\d-\d\d ', l) and re.match(r'const (DEEP\d|LV|D1\d{3})\b', lines[i + 1]):
        m = re.search(r'\(R(\d+)–R(\d+)', l)
        c = re.sub(r' Compact rows: \[id,title,publisher,type,date,topicsCSV,href\][^\n]*$', '', l)
        heads.append((c, int(m.group(1)), int(m.group(2))))
byn = {num(r): r for r in rows}
kb = []
for c, a, b in heads:
    kb.append(c + '\n')
    seg = []
    for n in range(a, b + 2):
        if n in byn and n <= b: seg.append(n); continue
        if seg: kb.append(k_block(seg[0], [enc.row(byn[x]) for x in seg])); seg = []
covered = sum(b - a + 1 for _, a, b in heads) - 1  # R428
assert covered == len(rows) - 139, (covered, len(rows))
base = [enc.row(byn[n]) for n in range(1, 140)]
assert enc.added == {k: [] for k in DICTS}

DOC = '''// MASTER RESOURCES — compact encoding v2 (2026-12-10; lossless re-encoding of the earlier object/array rows, see research/pass-2026-12-10/page/compact/README.md).
// Each K(start, `...`) line is one resource; ids are implicit: start, start+1, ... (R428 retired, so its block restarts at 429).
// Line = pubCode|typeCode|date|topicCodes|href|title — pub/type: base62 (A62) index into PUB/TYP; date: "" | yyyy | yyyymm | yyyymmdd;
// topics: one char per topic, TA index into TK, order kept; href: literal if it starts with "http", else 2 base62 chars indexing URLP + rest; title = rest of line.
// Dictionaries are append-only (new entries go before their "`); // @NAME-END" anchor). New daily K(...) blocks go before the "@ROWS-END" marker line.
const A62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
const TA = A62 + "!#%&*+-./:;<=>?@[]^_~";
const L = (s: string): string[] => s.split("\\n");
const N = (s: string): number => s.split("").reduce((v, c) => v * 62 + A62.indexOf(c), 0);
'''
DECODER = '''const RES: Res[] = [];
const ROWS: Res[] = [];
const K = (start: number, s: string, into: Res[] = ROWS) => {
  let id = start;
  for (const line of s.split("\\n")) {
    if (!line) continue;
    const p = line.split("|"); const d = p[2]; const h = p[4];
    into.push({ id: "R" + id++, t: p.slice(5).join("|"), pub: PUB[N(p[0])], type: TYP[N(p[1])], date: d.length > 4 ? d.slice(0, 4) + "-" + d.slice(4, 6) + (d.length > 6 ? "-" + d.slice(6) : "") : d, topics: p[3].split("").map((c) => TK[TA.indexOf(c)]), href: h.startsWith("http") ? h : URLP[N(h.slice(0, 2))] + h.slice(2) });
  }
};
'''
dicts = dict_block('PUB', enc.d['PUB']) + dict_block('TYP', enc.d['TYP']) + dict_block('TK', enc.d['TK']) + dict_block('URLP', enc.d['URLP'])
s = src
# region A: MASTER RESOURCES literal R1–R139
a = s.index('// MASTER RESOURCES'); b = s.index('];\n', s.index('const RES: Res[] = [')) + 3
s = s[:a] + DOC + dicts + DECODER + '// R1–R139 (original master list)\nK(1, `\n' + '\n'.join(base) + '\n`, RES);\n' + s[b:]
# region C: D1112 … DAILY1210
a = s.index('// 2026-11-12 daily pass'); b = s.index('const AXIS: AxisTopic[] = [')
s = s[:a] + s[b:]
# region B: DEEP1 … DAILY1111 -> all K blocks
a = s.index(heads[0][0][:40]); b = s.index('const EXTRA: Res[] = [')
s = s[:a] + ''.join(kb) + '// @ROWS-END\n' + s[b:]
m = re.search(r'RES\.push\(\.\.\.EXTRA, [^\n]*\);', s); s = s[:m.start()] + 'RES.push(...EXTRA, ...ROWS);' + s[m.end():]
m = re.search(r'for \(const r of \[\.\.\.DEEP1, [^\n]*\]\) \{', s); s = s[:m.start()] + 'for (const r of ROWS) {' + s[m.end():]
for w in ['DEEP1', 'LEADVERIFY', 'DAILY1', 'D1111', 'LV.']: assert w not in s.replace('// 2026', ''), w
open(OUTF, 'w').write(s)
print('PUB', len(PUB), 'TYP', len(TYP), 'TK', len(TK), 'URLP', len(URLP), '| chars', len(s), 'bytes', len(s.encode()))
