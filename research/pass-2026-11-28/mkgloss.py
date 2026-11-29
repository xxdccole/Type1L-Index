"""pass-2026-11-28 English title-level glosses (Grok Bot, from titles only; content not reviewed) for non-English discovery records -> glosses.json (by listing idx)."""
import json
T={190:'production and properties of concrete made with waste plastic boxes (English title; article language recorded as Arabic)',
191:'shear (bending-shear) failure of slender high-performance-concrete members with and without prestressing',
192:'the shear-cracking behaviour of reinforced and prestressed concrete beams made of normal-strength and high-performance concrete',
193:'ultra-high-performance concrete (UHPC): production, properties and possible applications',
194:'using residues from coal cleaning (washing) to obtain pozzolanic additions for Portland cement',
197:'the invention of reinforced concrete: Hennebique, 1890-1914',
198:'the state of the art and reflections on the carbonation of reinforced concrete',
199:'the watertightness of reinforced-concrete structures: leakage through a cracked element',
200:'the compressive strength of high-strength concrete made with fly ash and an additive (admixture)',
201:'testing the compressive strength of high-strength concrete',
202:'the compressive strength of high-quality concrete using fly ash and glass powder as filler (bilingual Indonesian/English title)',
203:'remarks on CNR-DT 203/2006, the instructions for design, execution and control of concrete structures reinforced with fibre-reinforced composite (FRP) bars',
206:'how the type and replacement ratio of fly ash affect the properties of fly-ash concrete (admixtures session, paper 1022)',
207:'the pozzolanic reaction rate of fly ash in hardened cement and the influence of various factors',
209:'the differences between PN-88/B-06250 (ordinary concrete) and PN-EN 206-1:2003 (concrete: specification, performance, production and conformity)',
213:'developing a methodology for the maintenance of reinforced-concrete structures',
214:'the calculation and detailing of common reinforced-concrete structures',
217:'the effect of magnesium sulfate, sodium sulfate and sodium sulfide salts in concrete mixing water on the properties of fresh and hardened cement mortar'}
LN={'ar':'Arabic','de':'German','es':'Spanish','fr':'French','id':'Indonesian','it':'Italian','ja':'Japanese','pl':'Polish','pt':'Portuguese','tr':'Turkish','ru':'Russian'}
TY={'Paper':'paper','Thesis':'thesis','Book':'book','Book chapter':'book chapter','Report':'report'}
P=json.load(open('plan.json')); G={}
for r in P['recs']:
    i=r.get('_idx')
    if i in T: G[str(i)]='%s-language %s (%s) on %s. Title-level gloss; content not reviewed.'%(LN[r['lang']],TY.get(r['type'],'paper'),(r['date'] or 'n.d.')[:4],T[i])
json.dump(G,open('glosses.json','w'),ensure_ascii=False,indent=0); print(len(G),len(T))
