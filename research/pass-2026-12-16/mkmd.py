"""pass-2026-12-16 copy (from pass-2026-12-12/mkmd.py). Regenerate research/review-retry.md from research/review-retry.jsonl (format of the 2026-11-19 file; adapted from research/pass-2026-11-19-retry/mkmd.py)."""
import json,collections,sys
B='/workspace/type1l-index/research/'
L=[json.loads(l) for l in open(B+'review-retry.jsonl')]
S=json.load(open(B+'pass-2026-12-16/apply-summary.json'))
def md(s): return (s or '').replace('|','\\|').replace('\n',' ')
out=['# Leads to review and retry','',
'Updated December 16, 2026 (America/Chicago). Generated from `research/review-retry.jsonl`.','',
'These leads look real and on-topic: they have a credible title, author, venue, or catalogue or citation hit. But they could not be inspected when they were found, so they are **not index resources** and have no R numbers. Off-topic leads, true duplicates, retractions and non-sources stay `rejected` in `research/candidates.jsonl`.','',
'Topics are suggested groupings for review. The daily run sets final topics when it promotes a lead.','',
'- **Ready to promote** (`retryOutcome: "promotable"`): a retry opened a real record and the verified metadata is recorded. The next daily run assigns R numbers.',
'- **Still unavailable** (`retryOutcome: "still-unavailable"`): no legitimate route opened a record. The daily run retries these. No paywall bypass and no accounts.','',
f"Promoted from this list on 2026-12-16: {S['retryPromotedLeads']} leads as {S['retryPromoted']} resources ({S['retryPromotedIds'][0]}–{S['retryPromotedIds'][-1]}: records newly found by web searches for alternative public records — two Concrete International articles on the ACI abstracts portal, a 1982 Nordic Concrete Research review read in the Nordic Concrete Federation's own PDF, a 2005 Concrete in Australia article (Monash University repository record, read through the WebFetch reader), a 2001 PolyU conference paper (PolyU Scholars Hub record, read through the WebFetch reader), a 2010 Swiss ASTRA/Empa report on recycled concrete (Swiss National Library catalogue record via the public swisscovery search), a 2007 ZKG International paper (University of Pittsburgh-hosted PDF), a 1969 American Mineralogist paper (Mineralogical Society of America PDF via its Wayback Machine capture) and the two French parts of Legrand's 1972 study of fresh-concrete rheology (Crossref DOIs and RILEM contents pages)). {S['retryRejected']} leads were rejected. OpenAlex routes were skipped again on 2026-12-16 because OpenAlex meters anonymous use (1,000 credits/day). No daily runs took place on 2026-12-13 to 2026-12-15.",
f"Totals: {len(L)} leads. {sum(e['retryOutcome']=='promotable' for e in L)} ready to promote, {sum(e['retryOutcome']!='promotable' for e in L)} still unavailable ({S['retryStill']} carried over and retried again on 2026-12-16, {S['retryNew']} added on 2026-12-16).",'']
for outcome,head in (('promotable','Ready to promote'),('still-unavailable','Still unavailable')):
    rows=[e for e in L if e['retryOutcome']==outcome]
    out+=[f'## {head} ({len(rows)})','']
    g=collections.OrderedDict()
    for e in sorted(rows,key=lambda x:(x.get('reviewTopicName') or '~',x['title'].lower())): g.setdefault(e.get('reviewTopicName') or 'Unassigned',[]).append(e)
    for t,rs in g.items():
        out+=[f'### {t} ({len(rs)})','']
        for e in rs:
            au=e.get('authors') or []
            by='; '.join(x for x in [', '.join(au[:4]) + (' et al.' if len(au)>4 else ''), e.get('venue') or '', str(e.get('year') or 'n.d.')] if x)
            ident=[]
            if e.get('doi'): ident.append('DOI '+e['doi'])
            if e.get('openalexId'): ident.append('OpenAlex '+e['openalexId'].split('/')[-1])
            out.append(f"- **{md(e['title'])}**  ")
            out.append(f"  {md(by)}  ")
            if ident: out.append(f"  Identifier: {', '.join(ident)}  ")
            q,_,rest=e['retryReason'].partition('. Unavailable: ')
            out.append(f"  Why it qualifies: {md(q)}.  ")
            un=rest.split('. Retried')[0].split('. Checked')[0]
            out.append(f"  Why it is unavailable: {md(un)}.  ")
            links=[f"[lead URL]({e['url']})"] if e.get('url') else []
            out.append(f"  Last tried {e['lastTried']} · {e['attempts']} attempt{'s' if e['attempts']!=1 else ''} · first seen {e['firstSeen']} · {len(e['urlsTried'])} URLs tried" + (' · '+' · '.join(links) if links else ''))
            out.append('')
open(B+'review-retry.md','w').write('\n'.join(out))
print(len(out),len(L))
