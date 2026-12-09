"""pass-2026-12-09 hand screening of hits09new.json (all 345 titles read). Writes screen-excl-new.json."""
import json
R={4:'hydraulic reliability of reservoir dam discharge flow (hydraulics, not concrete materials)',
10:'rock-mass foundation geotechnics for a dam site (geology, not concrete)',
11:'geophysical survey of foundation rock (geology, not concrete)',
124:'orthopaedic bone-cement shortage (medicine)',
131:'occupational-health biomarkers of cement-plant workers (medicine)',
141:'food science (microwave drying of strawberries)',
151:'mass-timber panel connections ("mass" homonym; timber engineering)',
153:'building thermal mass and insulation energy use ("mass" homonym; building energy)',
191:'trace-element geochemistry of coal fly ash particles (environmental chemistry, not cement/concrete use)',
216:'clay-mineral geochemistry near a trass deposit (geology)',
254:'ion hydration thermochemistry ("heat of hydration" homonym)',
255:'salt-hydrate thermochemistry ("heat of hydration" homonym)',
256:'ionic radii and ion hydration heats ("heat of hydration" homonym)',
257:'titanium dioxide immersion heat ("hydration" homonym)',
301:'glass-ceramic fabrication from coal ashes (not cement or concrete)',
326:'dental cement (dentin interface)'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
