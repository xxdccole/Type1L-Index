"""pass-2026-12-17 hand screening of hits17new.json (all 322 titles read; list in screen17.txt). Writes screen-excl-new.json."""
import json
R={61:'asphalt concrete pavement overlay thickness model (asphalt, not cement concrete)',
67:'ride quality of asphalt concrete pavements (asphalt, not cement concrete)',
106:'earlier conference version (Purdue ICDCS 2014, same authors, near-identical abstract) of the journal paper already in the index as R7790 (J. Advanced Concrete Technology 14, 2016)',
118:'asphalt overlay systems on steel bridge decks (asphalt, not cement concrete)',
125:'high-modulus asphalt concrete pavement (asphalt, not cement concrete)',
257:'journal announcement of exposed-concrete seminars ("Sichtbeton-Seminare im Süden", Bautechnik 2016), not a source',
278:'WC-Co cemented carbide (powder metallurgy; "cemented" homonym), not cement or concrete',
286:'ResearchGate-hosted unpublished preprint on seismic analysis/design of reinforced concrete buildings (structural design, not cement or concrete materials/practice)',
288:'geopolymer/industrial-waste binders for stabilising soft marine clay subgrades (soil stabilisation, not cement or concrete)',
291:'fly ash-lime-GGBS columns in subgrade soil (ground improvement, not cement or concrete)',
292:'characterisation of fly ash and bottom ash from a coal-fired power plant (ash characterisation without cement or concrete use)',
295:'coal-ash fusion and slag rheology in combustion with Fischer-Tropsch wax residue (combustion ash, not cement or concrete)',
302:'Marshall properties of bituminous mixes (asphalt, not cement concrete)',
306:'forward-chase hit: content marketing as a tool for science communication about concrete innovations (communication study, not a technical source)',
307:'forward-chase hit: waste concrete and rice husks for acidic mine drainage treatment (water treatment, not cement or concrete)'}
json.dump(dict(excluded=sorted(R),reasons={str(k):v for k,v in R.items()}),open('screen-excl-new.json','w'),ensure_ascii=False,indent=0)
print(len(R))
