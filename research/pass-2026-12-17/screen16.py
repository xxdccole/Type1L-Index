"""pass-2026-12-16 hand screening of hits16new.json (all 267 titles read; list in screen16.txt). Writes screen-excl-new.json."""
import json
R={52:'legal case review of Korean emissions-trading litigation (environmental-law article, not cement or concrete materials/practice)',
81:'duplicate Crossref record (proceedings-chapter DOI 10.1617/13680) of the same RILEM TC 178-TMC round-robin paper, Part I, kept as 10.1007/bf02482181 (hit 79)',
96:'biomedical self-setting bone cement (tricalcium silicate/phosphate for biological use), not construction cement',
148:'agronomy: pulverised fuel ash as a nutrient source for pasture (not cement or concrete)',
149:'water-supply catchment management: disposal of pulverised fuel ash (not cement or concrete)',
199:'journal news/contents section ("Beton- und Stahlbetonbau aktuell"), not a source',
200:'journal news/contents section ("Beton- und Stahlbetonbau aktuell"), not a source',
201:'journal news/contents section ("Beton- und Stahlbetonbau aktuell"), not a source',
220:'orthopaedic bone cement (PMMA) with local anaesthetic (medical homonym)',
234:'geochemistry of trace elements in coals and fly ash (not cement or concrete)',
237:'hydrometallurgical recovery of gold and silver from smelting slags (metallurgy, not a cement SCM study)',
239:'granulated blast furnace slag as an adsorbent for dyes (wastewater treatment, not a cement SCM study)',
255:'backward-chase hit: generic instrumented-indentation method (Oliver & Pharr), not about cement or concrete',
256:'backward-chase hit: micromechanics of misfitting inclusions (Acta Metallurgica), not about cement or concrete'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
