"""pass-2026-11-30: hand-verified discovery records -> extras.json (read by build.py).
(1) ROSA P (USDOT National Transportation Library) catalogue records: search-result pages with RIS exports read via the WebFetch tool
    (rosap.ntl.bts.gov answers HTTP 403 to the box); copies in ev/rosap/q-*.txt, two record pages in ev/rosap/rec-*.txt.
    Records already in the index (by ROSA P id or title) are skipped; off-topic records (asphalt, soils, geotextiles, roadmaps, economics) excluded;
    a technical summary (24189) and a summary edition (80148) are not added separately (versions of 24188 / 80142).
(2) K-State Research Exchange (K-REx) DSpace 7 REST records (ev/krex-*.json). (3) Crossref record for the Purdocement paper (UGent Biblio lead)."""
import json,re,glob,html
TAGS='TY|AU|A1|A2|A3|A4|AB|KW|PY|DA|TI|T1|T2|T3|SN|PB|UR|DO|ER|M3|N1|CY|ID|LA|SP|EP|VL|IS|ET|DB|DP|L1|L2|Y1|Y2|C1|C2|C3|J2|JO|RP|ST|U1|U2|U3|U4|U5|AN|CN|OP'
QN={'q-dcracking-kansas.txt':'D-cracking Kansas limestone pavements','q-plc-kansas.txt':'"portland limestone cement" Kansas','q-silica-fume-overlay.txt':'silica fume bridge deck overlay experimental installation','q-testing-fly-ash.txt':'"testing of fly ash for use in concrete"','q-typeil-pavement.txt':'"Type IL" cement concrete pavement'}
REC={}
for f in sorted(glob.glob('ev/rosap/q-*.txt')):
    T=open(f).read(); fn=f.split('/')[-1]
    for line in T.split('\n'):
        if not line.startswith('TY - '): continue
        parts=re.split(r'\s(?=(?:%s) - )'%TAGS,' '+line)
        r={}
        for p in parts:
            p=p.strip(); m=re.match(r'(%s) - ?(.*)$'%TAGS,p,re.S)
            if m: r.setdefault(m.group(1),[]).append(m.group(2).strip())
        u=[x for x in r.get('UR',[]) if 'rosap.ntl.bts.gov/view/dot/' in x]
        if not u: continue
        rid=re.search(r'/view/dot/(\d+)',u[0]).group(1)
        # title and report number from the citation lines of the same search page
        apa=re.search(r'\(\d{4}\)\. (.+?)(?: \(Report No\. ([^)]+)\))?\. [^\n]*?https://rosap\.ntl\.bts\.gov/view/dot/%s\b'%rid,T)
        tl=re.search(r'Title : (.+?) (?:Corporate )?Creator\(s\) :[^\n]*\n(?:\s*\n)*[^\n]*?/view/dot/%s\b'%rid,T)
        r['_title']=(tl.group(1).strip() if tl else (r.get('TI') or [''])[0])
        r['_rn']=apa.group(2) if apa and apa.group(2) else None
        r['_q']=QN[fn]; r['_file']=f; REC.setdefault(rid,r)
INCL={ # rosap id: base topics
'24188':['pavement','durability','dot'],'39559':['durability','dot'],'28820':['pavement','dot'],'28878':['durability','dot'],'24468':['durability','standards'],
'39162':['pavement','cross-tests-codes'],'16652':['pavement','dot'],'66792':['durability','pavement'],'89156':['pavement'],
'60693':['scm-limestone','binder-blended','dot'],'35575':['pavement','dot'],'89874':['dot','mix'],'57045':['dot','durability','mix'],'32313':['concrete-hpc','pavement'],
'73676':['pavement','mix'],'26334':['pavement','mix'],'26877':['pavement','standards'],'80867':['concrete-circular','dot'],'77739':['pavement','standards'],
'73548':['standards','dot','durability'],'41370':['pavement','intl'],'90107':['concrete-lightweight','strength'],'82350':['scm','scm-emerging','dot'],
'42061':['durability','dot'],'36265':['concrete-repair-grout-overlay','concrete-hpc'],'56394':['durability','dot'],'26746':['concrete-repair-grout-overlay','dot'],
'27955':['concrete-repair-grout-overlay','concrete-hpc'],'54794':['concrete-repair-grout-overlay','cross-tests-codes'],'19109':['scm-silica','dot'],
'19328':['scm-silica','concrete-repair-grout-overlay'],'68183':['concrete-hpc','guides'],'64339':['concrete-fibers','standards'],'56419':['concrete-hpc','guides'],
'20194':['concrete-repair-grout-overlay','dot'],'19518':['concrete-repair-grout-overlay','guides'],'20123':['concrete-repair-grout-overlay','dot'],'19310':['durability','dot'],
'75495':['concrete-hpc'],'80082':['concrete-hpc','dot'],'85460':['concrete-lightweight','guides'],'85450':['concrete-lightweight','guides'],'28896':['scm-flyash','standards'],
'36924':['pavement'],'53552':['pavement','concrete-repair-grout-overlay'],'29390':['pavement','dot'],'79702':['concrete-repair-grout-overlay','pavement'],
'38347':['pavement','carbon'],'76971':['strength','standards'],'80142':['carbon','dot'],'89816':['field','dot'],'62607':['field','durability'],'82293':['pavement','durability'],
'28651':['standards','dot'],'89383':['durability','cross-tests-codes']}
EXCLUDED={'77703':'asphalt mixtures','78996':'asphalt mixture design','23706':'general roadway rehabilitation specifications (mostly asphalt)','24189':'technical summary of report 24188 (same study; not a separate source)',
'40015':'geotextile tubes for ports','90134':'bridge-section research roadmap (not concrete materials)','38541':'general pavement sustainability reference (asphalt and concrete)',
'27445':'asphalt (Rosphalt) deck overlays','27472':'epoxy overlays on asphalt and concrete decks (polymer, not cementitious)','31205':'bridge preventive-maintenance economics','36858':'bridge preventive-maintenance economics',
'68195':'recycled materials for highway construction in general','77852':'chemical soil stabilisation','80148':'summary edition of report 80142 (same study)','59576':'issue-level record of Public Roads 29(6); the fly ash article is promoted from the review list instead'}
S=json.load(open('../../site-data.json'))
def tk(t): return re.sub(r'\W+','',html.unescape(t or '').lower())[:60]
have={tk(r['title']) for r in S['resources']}; haveurl=' '.join(r.get('url') or '' for r in S['resources'])
def nm(a):
    a=a.strip()
    if ',' in a: s,g=a.split(',',1); return (g.strip()+' '+s.strip()).strip()
    return a
def clean(t): return re.sub(r'\s+',' ',t).strip()
out=[]; skipped={}
for rid,base in INCL.items():
    r=REC.get(rid); assert r,rid
    title=clean(r['_title']).rstrip('.') if r['_title'].endswith('.') and not r['_title'].endswith('..') else clean(r['_title'])
    if tk(title) in have or '/view/dot/%s/'%rid in haveurl or haveurl.endswith('/view/dot/%s'%rid): skipped[rid]='already in index (title/URL)'; continue
    au=[nm(a) for a in r.get('AU',[]) if a.strip()] or None
    corp=r.get('A2',[]); pubs=r.get('A3',[]) or r.get('PB',[])
    date=(r.get('DA') or r.get('PY') or [None])[0]
    if date:
        date=re.sub(r'^(\d{4})/(\d{2})/(\d{2}).*',r'\1-\2-\3',date)
        date=re.sub(r'^(\d{4})-01-01$',r'\1',date); date=re.sub(r'^(\d{4}-\d{2})-01$',r'\1',date)  # ROSA P pads month/day with 01
    ab=clean(' '.join(r.get('AB',[]))).strip('"') if r.get('AB') else ''
    ids={'rosap':'https://rosap.ntl.bts.gov/view/dot/%s'%rid}
    if r['_rn']: ids['reportNumber']=r['_rn'].strip()
    dois=[d for d in r.get('DO',[]) if d.startswith('10.')]
    if dois: ids['listedDoi']=dois[0]+' (listed on the ROSA P record; not resolved from the box)'
    PBs=[p for p in r.get('PB',[]) if p and p not in corp]; pub=('; '.join(corp[:3])+((' (publisher: '+'; '.join(PBs[:2])+')') if PBs else '')) if corp else ('; '.join(r.get('PB',[])[:2]) or 'unknown')
    if r.get('A3'): ids['corporateContributors']='; '.join(r['A3'][:3])
    desc=(ab[:420].rsplit(' ',1)[0]+'…') if len(ab)>420 else ab
    if not desc: desc='Technical report catalogued in ROSA P%s; content beyond catalogue metadata not reviewed.'%(' (%s)'%date[:4] if date else '')
    ev=('New lead (pass-2026-11-30 discovery: ROSA P catalogue search %s) verified same day: ROSA P record read via the WebFetch tool (a public-page reader that runs outside the box network; rosap.ntl.bts.gov answers HTTP 403 to the box) — title, creators, corporate creators/publisher, date%s and RIS export. Full text (PDF) not reviewed.'%(r['_q'],', abstract' if ab else ''))
    if not au: ev+=' No personal authors on the record (unknown).'
    if rid=='66792': ev+=' Date as catalogued by ROSA P (likely the digitisation/cataloguing date of an older Iowa State Highway Commission report, R-259); the original issue date was not verified.'
    out.append(dict(key='rosap:'+rid,rec=dict(title=title,authors=au,publisher=pub,type='Report',date=date,url='https://rosap.ntl.bts.gov/view/dot/%s'%rid,doi=None,ids=ids,topics=base,geo=None,lang='en',desc=desc,access='abstract_metadata' if len(ab)>80 else 'catalog_metadata',evidence=ev,edition=None,rights=None),
        lead=dict(topic=base[0],venue='ROSA P (USDOT National Transportation Library)',sourceApi='rosap-webfetch',query='ROSA P search: '+r['_q'])))
# two ROSA P record pages read individually (WebFetch) while retrying the Duracem/LC3 review-list lead
for rid,f,title,au,pub,date,rn,base,q in [
 ('24405','ev/rosap/rec-24405.txt','Class C fly ash in pavements',['Kromel E. Hanna','George Morcous','Maher K. Tadros'],'University of Nebraska–Lincoln, Dept. of Civil Engineering for Nebraska Dept. of Roads','2010-07','SPR501 (funding)',['scm-flyash','pavement','dot'],'ROSA P search while retrying the Duracem (limestone calcined clay cement) review-list lead'),
 ('75584','ev/rosap/rec-75584.txt','Development of Mix Designs and Matrix of Materials for MnROAD Low Carbon Concrete Test Site',['Nick Weitzel','Sarah Lopez','Tom Van Dam','Larry Sutter'],'NCE; National Road Research Alliance for Minnesota Department of Transportation','2024-03','MN NRRA202401',['carbon','pavement','dot'],'ROSA P search while retrying the Duracem (limestone calcined clay cement) review-list lead')]:
    if tk(title) in have: skipped[rid]='already in index'; continue
    T=open(f).read(); ab=re.search(r'Description: (.+)',T).group(1)
    ids={'rosap':'https://rosap.ntl.bts.gov/view/dot/%s'%rid}
    if rid=='75584': ids['reportNumber']=rn
    else: ids['funding']=rn
    desc=(ab[:420].rsplit(' ',1)[0]+'…') if len(ab)>420 else ab
    out.append(dict(key='rosap:'+rid,rec=dict(title=title,authors=au,publisher=pub,type='Report',date=date,url='https://rosap.ntl.bts.gov/view/dot/%s'%rid,doi=None,ids=ids,topics=base,geo=None,lang='en',desc=desc,access='abstract_metadata',evidence='New lead (pass-2026-11-30 discovery) verified same day: ROSA P record page read via the WebFetch tool (rosap.ntl.bts.gov answers HTTP 403 to the box) — title, creators, publisher, date, report/funding number and description. Full text (PDF) not reviewed.',edition='Final report (per the ROSA P record).',rights=None),
        lead=dict(topic=base[0],venue='ROSA P (USDOT National Transportation Library)',sourceApi='rosap-webfetch',query=q)))
# K-REx (DSpace 7 REST, read from the box)
it=json.load(open('ev/krex-47563-item.json')); g=lambda k:[x['value'] for x in it['metadata'].get(k,[])]
ab=g('dc.description.abstract')[0]
out.append(dict(key='krex:2097/47563',rec=dict(title=g('dc.title')[0],authors=['Jannat Ara Jabin'],publisher='Kansas State University, Department of Civil Engineering (sponsor: Kansas Department of Transportation)',type='Report',date='2026',url='https://hdl.handle.net/2097/47563',doi=None,ids={'handle':'2097/47563','degree':'Master of Science (K-State MS report; graduation December 2026)'},topics=['binder-blended','apps','dot'],geo=None,lang='en',desc=(ab[:420].rsplit(' ',1)[0]+'…') if len(ab)>420 else ab,access='abstract_metadata',
  evidence='New lead (pass-2026-11-30 discovery: K-REx search for Type IL cement work sponsored by KDOT, while retrying the KSU-25-1 review-list lead) verified same day: K-State Research Exchange record read via the DSpace 7 REST API (title, author, advisors Parth Panchmatia and Robert J. Peterman, degree, KDOT sponsorship, abstract). The PDF is embargoed until 2028-12-20 (HTTP 401) and was not read. The record does not name a KDOT project number, so it is not treated as the KSU-25-1 final report.',edition=None,rights=None),
  lead=dict(topic='binder-blended',venue='K-State Research Exchange',sourceApi='dspace7-rest',query='K-REx discover: "Type IL" prestress')))
it2=json.load(open('ev/krex-45284-search.json'))['_embedded']['searchResult']['_embedded']['objects'][0]['_embedded']['indexableObject']; g=lambda k:[x['value'] for x in it2['metadata'].get(k,[])]
ab=g('dc.description.abstract')[0]
out.append(dict(key='krex:2097/45284',rec=dict(title=g('dc.title')[0],authors=['Ahmed Gara'],publisher='Kansas State University, Department of Civil Engineering',type='Thesis',date='2025',url='https://hdl.handle.net/2097/45284',doi=None,ids={'handle':'2097/45284','degree':'Master of Science (graduation August 2025)'},topics=['binder-lc3','scm-clay','durability'],geo=None,lang='en',desc=(ab[:420].rsplit(' ',1)[0]+'…') if len(ab)>420 else ab,access='abstract_metadata',
  evidence='New lead (pass-2026-11-30 discovery: K-REx search for limestone calcined clay cement work while retrying the Duracem review-list lead) verified same day: K-State Research Exchange record read via the DSpace 7 REST discover API (title, author, advisor Parth Panchmatia, degree, subjects, abstract). Full text not reviewed. Not the Duracem report itself, which stays on the review list.',edition=None,rights=None),
  lead=dict(topic='binder-lc3',venue='K-State Research Exchange',sourceApi='dspace7-rest',query='K-REx discover: limestone calcined clay cement')))
# Purdocement (UGent Biblio lead -> Crossref)
c=json.load(open('ev/cr-purdocement.json'))['message']
out.append(dict(key='doi:10.1617/s11527-013-0200-8',rec=dict(title=c['title'][0],authors=[a.get('given','')+' '+a['family'] for a in c['author']],publisher='Springer (Materials and Structures)',type='Paper',date='2015' if False else '-'.join('%02d'%x if i else str(x) for i,x in enumerate(c['issued']['date-parts'][0])),url='https://doi.org/10.1617/s11527-013-0200-8',doi='10.1617/s11527-013-0200-8',ids={'journal':'Materials and Structures %s(%s):%s'%(c.get('volume'),c.get('issue'),c.get('page'))},topics=['binder-activated','scm-slag'],geo=None,lang='en',desc='History of Purdocement, an alkali-activated slag cement used in Belgium in the 1950s (Crossref metadata; abstract not registered).',access='doi_metadata',
  evidence='New lead (pass-2026-11-30 discovery: UGent Biblio record 7096157 found while retrying a review-list lead) verified same day: Crossref metadata inspected 2026-11-30 (title, five authors, Materials and Structures 48(1-2):501-511, issued 2013-10-22 online); full text not reviewed.',edition=None,rights=None),
  lead=dict(topic='binder-activated',venue='Materials and Structures',sourceApi='ugent-biblio+crossref',query='UGent Biblio API: alkali-activated slag cement Belgium')))
json.dump(out,open('extras.json','w'),indent=1,ensure_ascii=False)
json.dump(dict(skipped=skipped,excluded=EXCLUDED),open('extras-screen.json','w'),indent=1)
print(len(out),'skipped',skipped)
for x in out: print(x['key'],'|',x['rec']['date'],'|',x['rec']['title'][:80],'|',(x['rec']['authors'] or [''])[:2],'|',x['rec']['ids'].get('reportNumber'),'|',len(x['rec']['desc']))
