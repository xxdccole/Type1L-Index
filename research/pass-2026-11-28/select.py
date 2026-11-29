"""pass-2026-11-28 screening of listing.txt (271 rows, single tranche). Excluded as off-topic: 11 soil stabilisation with cement kiln dust; 43/83 zeolite synthesis and agricultural use of coal fly ash; 80 MSWI fly-ash inertisation; 124/133 geology of marine/surface cementation; 126/127/128/130 soil/airborne heavy-metal surveys around cement factories; 131/132/147/146/265/266/269/270 corporate finance/audit/economics/management/pricing studies of cement firms; 141 steel frame design; 143 glass-ionomer dental cement; 148 fertiliser from asbestos-cement; 181 concrete-filled steel tube design; 204/205 seismic vulnerability scoring of masonry and school buildings; 208 zeolite for adsorption; 251/260 soil stabilisation; 267 refractory lining design for kiln."""
import json
EX={11,43,80,83,124,126,127,128,130,131,132,133,141,143,146,147,148,181,204,205,208,251,260,265,266,267,269,270}
keys=json.load(open('listing-keys.json')); h=json.load(open('new-hits.json')); json.dump(h,open('all-hits.json','w'))
sel={};nodoi=[]
for i,k in enumerate(keys):
  if i in EX: continue
  w=dict(h[k]); w['_idx']=i; w.pop('referenced_works',None)
  if not w.get('doi'): nodoi.append(i); continue
  sel[k]=w
json.dump(sel,open('selected.json','w')); json.dump(nodoi,open('nodoi-idx.json','w'))
print(len(keys),len(EX),len(sel),'nodoi',len(nodoi))
