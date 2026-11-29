"""pass-2026-11-29 screening of listing.txt (267 rows, single tranche). Excluded as off-topic (21): 47/49 clay-brick/infilled-masonry structural mechanics; 51/55/57 slag/fly-ash CO2 mineral carbonation and acetic-acid dissolution (not cement/concrete materials); 81 soil elastic properties; 84 refractory high-entropy alloys; 90 dental resin cements; 130 lime-stabilised marine clay; 184 steel frame design; 185 dental glass-ionomer; 186/187 business/econometrics of cement firms; 188 asbestos-cement fertilisers; 189 clay earth plasters (no cement); 221 chemistry education; 222 environmental management systems (Arabic); 257/260/262/264 limestone geology/sedimentology."""
import json
EX={47,49,51,55,57,81,84,90,130,184,185,186,187,188,189,221,222,257,260,262,264}
keys=json.load(open('listing-keys.json')); h=json.load(open('new-hits.json')); json.dump(h,open('all-hits.json','w'))
sel={};nodoi=[]
for i,k in enumerate(keys):
  if i in EX: continue
  w=dict(h[k]); w['_idx']=i; w.pop('referenced_works',None)
  if not w.get('doi'): nodoi.append(i); continue
  sel[k]=w
json.dump(sel,open('selected.json','w')); json.dump(nodoi,open('nodoi-idx.json','w'))
print(len(keys),len(EX),len(sel),'nodoi',len(nodoi))
