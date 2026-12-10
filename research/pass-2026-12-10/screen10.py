"""pass-2026-12-10 hand screening of hits10new.json (all 302 titles read). Writes screen-excl-new.json."""
import json
R={43:'figure component of a book chapter ("Figure 1. ..."), not a standalone work',
46:'HR / organisational-behaviour study of cement-firm employees (management, not cement or concrete)',
48:'sales time-series forecasting method study at a cement firm (statistics/management)',
49:'green human-resources management in cement firms (management)',
50:'occupational-accident prevention at a cement plant (occupational safety)',
102:'molten-aluminium metal-matrix processing ("incorporation of aluminium" homonym)',
103:'molten-aluminium ceramic-particle wetting ("incorporation of aluminium" homonym)',
198:'1925 ACI committee-representation notice (administrative item, no technical content)',
202:'1907 Nature book review of two books (review notice)',
205:'agronomy: cement-kiln flue dust as agricultural liming material (soil science)',
206:'agronomy: liming qualities of cement-kiln flue dusts in a greenhouse trial (soil science)',
216:'carbon isotopes of calcite cement in limestone (sedimentary geology, "limestone cement" homonym)',
217:'cathodoluminescence of calcite cement in a Cambrian limestone (sedimentary geology)',
218:'atmospheric aerosol source apportionment (environmental chemistry)',
223:'polymer-wood composites (wood science)',
256:'bacterial pathogens of catfish in concrete ponds (aquaculture)',
262:'machine-learning classification of limestone thin-section images (petrography)',
264:'silver nanoparticles for biodeterioration of limestone mosaic tesserae (heritage microbiology, not cement or concrete)',
289:'Hanford tank-waste salt solidification volume change (nuclear waste chemistry, not cementitious)'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
