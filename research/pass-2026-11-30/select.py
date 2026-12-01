"""pass-2026-11-30 screening of listing.txt (263 rows, single tranche). Excluded as off-topic (34): 41 lime-stabilised kaolinite soil; 64/69/71 concrete-filled steel tube structural tests; 65 clay-brick masonry mechanics; 70 masonry-infilled steel frames; 104/105/106/107/110/111/113 arch-dam structural monitoring/dynamics (no concrete materials content); 125 steel frames; 126 dental glass-ionomer; 127 business sustainability disclosure; 128 cement-industry econometrics; 129 asbestos-cement fertilisers; 131 polyester-mortar brick masonry FE model; 134 chemistry 'single-mortar' synthesis; 136/142 'brick-and-mortar' composites; 138 retail stores; 140/147 mortar finite-element coupling methods; 149 robotic masonry joint vision; 156 resilient modulus for flexible pavement; 158 pavement-condition management index; 187 cement-treated soil; 196 recycled bituminous concrete; 202 asphalt overlay glass-fibre grid; 212 steel fatigue of composite bridge; 229 expansive soil stabilisation; 238 paraffin/diatomite phase-change composite."""
import json
EX={41,64,65,69,70,71,104,105,106,107,110,111,113,125,126,127,128,129,131,134,136,138,140,142,147,149,156,158,187,196,202,212,229,238}
keys=json.load(open('listing-keys.json')); h=json.load(open('new-hits.json')); json.dump(h,open('all-hits.json','w'))
sel={};nodoi=[]
for i,k in enumerate(keys):
  if i in EX: continue
  w=dict(h[k]); w['_idx']=i; w.pop('referenced_works',None)
  if not w.get('doi'): nodoi.append(i); continue
  sel[k]=w
json.dump(sel,open('selected.json','w')); json.dump(nodoi,open('nodoi-idx.json','w'))
print(len(keys),len(EX),len(sel),'nodoi',len(nodoi))
