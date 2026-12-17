"""pass-2026-12-12 hand screening of hits12new.json (all 278 titles read; list in screen12.txt). Writes screen-excl-new.json."""
import json
R={45:'retraction notice ("Retracted: ..."), not a source (Nov 19 rules: retracted items are rejected)',
49:'occupational-medicine study of lung function in cement-factory workers (not cement or concrete materials/practice)',
53:'occupational-medicine review of cement-dust inflammation (not cement or concrete materials/practice)',
56:'occupational-medicine study of respiratory symptoms and interleukin-1β in cement-factory workers (not cement or concrete materials/practice)',
54:'geology: meteoric calcite "cement" in Jurassic–Pleistocene sediments of Egypt (sedimentary cementation homonym)',
107:'microwave curing of a rubber compound (not cement or concrete)',
120:'book review (of histories of concrete housing in Maputo), not the source itself',
121:'political-science article using "concrete and steel" figuratively (China–Saudi relations)',
123:'EU–Latin America policy article ("concrete action"; homonym)',
135:'microcracking of red sandstone under freeze-thaw (rock mechanics, not concrete)',
193:'Nature book review of three cement/concrete books (1906), not the source itself',
194:'Science book review (1905) of Taylor & Thompson\'s Treatise on Concrete, not the source itself',
196:'microcracking in a solid rocket propellant (homonym)',197:'microcracking in ceramics (homonym; not cementitious)',198:'microcracking in ferrous martensites (metallurgy homonym)',
202:'trade-mark/company-name law report (Rugby Portland Cement Co., 1891), not about cement or concrete',204:'trade-mark/company-name law report (Rugby Portland Cement Co., 1892), not about cement or concrete',
207:'Angewandte Chemie book notice (1938) of Hummel\'s Das Beton-ABC, not the source itself',208:'Angewandte Chemie book notice (1940) of Hummel\'s Das Beton-ABC, not the source itself',
232:'orthopaedic surgery (cemented K-wire fracture fixation; medical homonym)',
242:'fly-ash-filled polyester (polymer) composites, not a cementitious material',
245:'pyrometallurgical smelting and metal recovery from nickel-chromium slag (metallurgy, not a cement SCM study)',
257:'CeO2 in bismuth-borate glasses for radiation protection (glass, not concrete)'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
