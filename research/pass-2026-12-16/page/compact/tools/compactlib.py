"""Shared helpers for the compact Cement & Concrete Index canvas encoding (v2, introduced 2026-12-10).

Row line (inside a K(start, `...`) template literal; one resource per line, ids implicit = start, start+1, ...):
    pubCode|typeCode|date|topicCodes|href|title
  pubCode   base62 index into PUB  (A62 digits, variable length)
  typeCode  base62 index into TYP
  date      "" | yyyy | yyyymm | yyyymmdd   (decoded to "", yyyy, yyyy-mm, yyyy-mm-dd)
  topicCodes one char per topic key, char = TA[index into TK], order preserved ("" = no topics)
  href      starts with "http" -> literal; otherwise 2 base62 chars = index into URLP, then the rest of the URL
  title     everything after the 5th "|" (so titles may contain "|")
Template-literal escaping applies to every field: \\ -> \\\\, ` -> \\`, ${ -> \\${ .
"""
import re, json
A62 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
TA = A62 + '!#%&*+-./:;<=>?@[]^_~'
DICTS = ('PUB', 'TYP', 'TK', 'URLP')
MAX_URLP = 17 * 62 + 29  # code "ht" would be ambiguous with literal "http..."

def b62(n, width=0):
    s = ''
    while True:
        s = A62[n % 62] + s; n //= 62
        if n == 0: break
    return s.rjust(width, '0')

def tl(s):
    """escape for a JS template literal"""
    return s.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')

def untl(s):
    out = []; i = 0
    while i < len(s):
        if s[i] == '\\': out.append(s[i + 1]); i += 2
        else: out.append(s[i]); i += 1
    return ''.join(out)

def dict_block(name, entries, comment=''):
    for e in entries: assert '\n' not in e
    return 'const %s = L(`%s`); // @%s-END%s\n' % (name, '\n'.join(tl(e) for e in entries), name, comment)

def parse_dicts(src):
    """read PUB/TYP/TK/URLP from a compact source -> {name: [entries]}"""
    out = {}
    for name in DICTS:
        m = re.search(r'const %s = L\(`((?:[^`\\]|\\.)*)`\); // @%s-END' % (name, name), src, re.S)
        if not m: raise SystemExit('compact source lacks dictionary %s (anchor "`); // @%s-END")' % (name, name))
        out[name] = [untl(x) for x in m.group(1).split('\n')]
    return out

class Encoder:
    def __init__(self, dicts):
        self.d = {k: list(v) for k, v in dicts.items()}
        self.idx = {k: {e: i for i, e in reversed(list(enumerate(v)))} for k, v in self.d.items()}
        self.added = {k: [] for k in DICTS}
        self.prefixes = sorted(((p, i) for i, p in enumerate(self.d['URLP'])), key=lambda x: -len(x[0]))
    def code(self, name, value):
        if value not in self.idx[name]:
            self.idx[name][value] = len(self.d[name]); self.d[name].append(value); self.added[name].append(value)
            if name == 'TK': assert len(self.d['TK']) <= len(TA), 'TK alphabet exhausted'
        return self.idx[name][value]
    def href(self, h):
        assert '|' not in h and '\n' not in h, h
        for p, i in self.prefixes:
            if len(p) > 2 and h.startswith(p):
                assert i < MAX_URLP; return b62(i, 2) + h[len(p):]
        if h.startswith('http'): return h
        i = self.code('URLP', ''); assert i < MAX_URLP
        return b62(i, 2) + h
    def row(self, r):
        """r = [id, title, pub, type, date, topics (list or CSV), href] -> encoded line (already template-escaped)"""
        _, t, pub, typ, date, topics, href = r
        if isinstance(topics, str): topics = topics.split(',') if topics else []
        assert re.fullmatch(r'(\d{4}(-\d{2}(-\d{2})?)?)?', date), date
        assert '\n' not in t and '\r' not in t, t
        tc = ''.join(TA[self.code('TK', k)] for k in topics)
        line = '|'.join([b62(self.code('PUB', pub)), b62(self.code('TYP', typ)), date.replace('-', ''), tc, self.href(href), t])
        return tl(line)

def decode_line(line, d):
    """python mirror of the TS decoder (for tests); line already un-escaped"""
    p = line.split('|'); dt = p[2]; h = p[4]
    n = lambda s: sum(A62.index(c) * 62 ** i for i, c in enumerate(reversed(s)))
    return ['|'.join(p[5:]), d['PUB'][n(p[0])], d['TYP'][n(p[1])],
            (dt[:4] + '-' + dt[4:6] + ('-' + dt[6:] if len(dt) > 6 else '')) if len(dt) > 4 else dt,
            [d['TK'][TA.index(c)] for c in p[3]], h if h.startswith('http') else d['URLP'][n(h[:2])] + h[2:]]

def k_block(start, lines):
    return 'K(%d, `\n%s\n`);\n' % (start, '\n'.join(lines))
