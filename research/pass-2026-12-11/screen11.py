"""pass-2026-12-11 hand screening of hits11new.json (all 263 titles read; list in screen11.txt). Writes screen-excl-new.json."""
import json
R={218:'"concrete-historical data" = specific historical data records in information systems (computer science homonym, not concrete the material)',
220:'pack cementation of borided layers on C35 steel (metallurgy homonym, not cement or concrete)',
221:'microbially induced calcite precipitation "cementation" of overburden soil (geotechnical biocementation, not cement or concrete)'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
