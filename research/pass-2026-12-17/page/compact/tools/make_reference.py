"""Usage: python3 make_reference.py [IN.tsx] [OUT.tsx]  (defaults: ../applied-1210-oversize.tsx -> ../reference-1210-fixed-expanded.tsx)
Builds ../reference-1210-fixed-expanded.tsx: the uncompacted Dec 10 source (applied-1210-oversize.tsx) with two pre-existing
data defects repaired, used as the equality reference for the compact source:
 1. D1209_D..D1209_L (R7187–R7636, 450 rows) were missing from the live page (the Dec 9 apply evidently stopped short); restored
    verbatim from ../../../../pass-2026-12-09/page/d1209-block.ts.
 2. D1112_E and D1112_F (R1824–R1891, 68 rows) were pushed twice, so those rows rendered twice. The second copy is removed. The
    copies are identical except R1833's DOI: first copy 10.3390/en13205692 (wrong), second 10.3390/en13215692 (matches
    portable/verified-sources.json and Crossref) -> the kept row uses en13215692."""
import os
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.dirname(H)
import sys
IN=sys.argv[1] if len(sys.argv)>1 else C+'/applied-1210-oversize.tsx'; OUTF=sys.argv[2] if len(sys.argv)>2 else C+'/reference-1210-fixed-expanded.tsx'
s=open(IN).read(); s=s[s.index('import '):]
# 1. duplicate D1112_E/F
e1=s.index('// D1112_E (R1824–R1873)'); e2=s.index('// D1112_E (R1824–R1873)',e1+1)
end=s.index('const DAILY1112: Res[]',e2)
assert s.count('// D1112_E (R1824–R1873)')==2
s=s[:e2]+s[end:]
bad='"R1833", "CO2 Capture, Use, and Storage in the Cement Industry: State of the Art and Expectations", "MDPI (Energies)", "Review paper", "2020-10-30", "cross-environment-cost", "doi:10.3390/en13205692"'
assert s.count(bad)==1; s=s.replace(bad,bad.replace('en13205692','en13215692'))
# 2. missing D1209 chunks
b=open(C+'/../../../pass-2026-12-09/page/d1209-block.ts').read()
blk=b[b.index('// D1209_D (R7187–R7236)'):b.index('// D1209_M (R7637–R7686)')]
assert '// D1209_D' not in s and s.count('// D1209_M (R7637–R7686)')==1
s=s.replace('// D1209_M (R7637–R7686)',blk+'// D1209_M (R7637–R7686)')
open(OUTF,'w').write(s); print('reference written',len(s),'chars',len(s.encode()),'bytes')
