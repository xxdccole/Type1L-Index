"""pass-2026-12-11: manual discovery leads found while resolving retry-list leads (web searches); appended to the discovery harvest as hits with _src='manual'.
(1) 10.14359/10556 — ACI SP-199 (2001) paper on lime-pozzolan-cement binders, shown in a web search for the Toumbakari grouts retry lead (its sibling SP-212 grout paper is already indexed).
Writes manual11-hits.json and manual11-verify.json (Crossref + doi.org handle check, same as verify11.py)."""
import json,sys
sys.path.insert(0,'.')
from verify11 import cj
import urllib.parse,difflib
from rlib import nu
H=[dict(id=None,doi='https://doi.org/10.14359/10556',title='Substituting Portland Cement: Microstructure and Mechanical Properties of Lime-Pozzolan-Cement Binders',publication_year=2001,type='article',language='en',authorships=[],primary_location=dict(source=dict(display_name='SP-199: Seventh CANMET/ACI International Conference on Fly Ash, Silica Fume, Slag and Natural Pozzolans in Concrete')),abstract_inverted_index=None,_topic='binder-blended',_query='web search while resolving the retry lead "Lime-pozzolan-cement grouts and their structural effects on composite masonry walls"',_src='manual')]
V=[]
for i,h in enumerate(H):
    d=h['doi'].replace('https://doi.org/','')
    hd=cj('https://doi.org/api/handles/'+urllib.parse.quote(d,safe='/')); c=cj('https://api.crossref.org/works/'+urllib.parse.quote(d,safe='/'))
    m=(c or {}).get('message'); t=(m.get('title') or [''])[0]
    V.append(dict(i=i,doi=d,registered=(hd or {}).get('responseCode')==1,ra='Crossref' if m else None,sim=round(difflib.SequenceMatcher(None,nu(t),nu(h['title'])).ratio(),3),meta=m))
json.dump(H,open('manual11-hits.json','w'),ensure_ascii=False); json.dump(V,open('manual11-verify.json','w'),ensure_ascii=False)
print([(v['doi'],v['registered'],v['ra'],v['sim']) for v in V])
