/* Cement & Concrete Index — aggregate gradation simulator (client-side, no server).
 * Theoretical plant (Whiten crusher + screen partition) and blend-vs-spec tool.
 * Default materials are generic, labeled examples. Specification bands are published
 * standard limits (ASTM C33/C33M, FAA AC 150/5370-10H), not producer or job data.
 * Works in a browser (attaches on gradation/) and in Node (module.exports).
 */
(function (root) {
"use strict";

const SIEVES=[['6"',150],['4"',100],['3"',75],['2"',50],['1-1/2"',37.5],['1"',25],['3/4"',19],['1/2"',12.5],['3/8"',9.5],
 ['No. 4',4.75],['No. 8',2.36],['No. 10',2.0],['No. 16',1.18],['No. 30',0.6],['No. 40',0.425],['No. 50',0.3],['No. 100',0.15],['No. 200',0.075]];
const S=SIEVES.map(s=>s[1]),N=S.length,LAB=SIEVES.map(s=>s[0]);
const up=i=>i===0?S[0]*1.5:S[i-1], lo=i=>i===N?S[N-1]/4:S[i];
const rep=i=>i===0?S[0]*1.25:i===N?S[N-1]/2:Math.sqrt(S[i-1]*S[i]);
function fill(P){ // P: array of numbers or null (len N) -> filled % passing, non-increasing with size decrease
 const k=[];P.forEach((v,i)=>{if(v!==null&&v!==''&&isFinite(+v))k.push(i)});
 const out=new Array(N);if(!k.length)return out.fill(100);
 for(let i=0;i<N;i++){
  if(i<k[0]){out[i]=100;continue}
  if(i>k[k.length-1]){const j=k[k.length-1];out[i]=+P[j]*Math.pow(S[i]/S[j],0.5);continue}
  let a=k[0];for(const j of k){if(j<=i)a=j}let b=k.find(j=>j>=i);
  if(a===b){out[i]=+P[a];continue}
  const t=Math.log(S[a]/S[i])/Math.log(S[a]/S[b]);out[i]=+P[a]+(+P[b]-+P[a])*t;}
 for(let i=1;i<N;i++)out[i]=Math.min(out[i],out[i-1]);return out.map(v=>Math.max(0,Math.min(100,v)));}
function toMass(Pf,tot=100){const m=new Array(N+1);m[0]=100-Pf[0];for(let i=1;i<N;i++)m[i]=Pf[i-1]-Pf[i];m[N]=Pf[N-1];
 return m.map(v=>Math.max(0,v)*tot/100);}
const sum=a=>a.reduce((x,y)=>x+y,0), add=(a,b)=>a.map((v,i)=>v+b[i]), scl=(a,f)=>a.map(v=>v*f), zero=()=>new Array(N+1).fill(0);
function toPass(m){const T=sum(m);if(T<=1e-12)return new Array(N).fill(NaN);const P=new Array(N);let c=0;
 for(let i=N;i>=1;i--){c+=m[i];P[i-1]=100*c/T}return P;}
function split(m,a,e){ // screen at opening a (mm), efficiency e (0-1) -> [unders, overs]
 const u=zero(),o=zero();for(let i=0;i<=N;i++){const U=up(i),L=lo(i);let fine;
  if(U<=a)fine=1;else if(L>=a)fine=0;else fine=Math.log(a/L)/Math.log(U/L);
  u[i]=m[i]*fine*e;o[i]=m[i]-u[i];}return [u,o];}
const CR={jaw:{k1:.7,k2:2.0,phi:.22,g:.9,b:3.5},cone:{k1:.6,k2:1.6,phi:.28,g:.8,b:3.5},
 hsi:{k1:.15,k2:1.0,phi:.40,g:.7,b:3},vsi:{k1:.1,k2:.7,phi:.50,g:.6,b:2.5}};
function crush(f,type,set,fines=1){ // Whiten model, exact forward substitution
 const p=CR[type],K1=p.k1*set,K2=p.k2*set,phi=Math.min(.9,p.phi*fines);
 const C=i=>{const d=rep(i);return d<=K1?0:d>=K2?1:1-Math.pow((K2-d)/(K2-K1),2.3)};
 const Bc=(x,y)=>x>=y?1:x<=0?0:phi*Math.pow(x/y,p.g)+(1-phi)*Math.pow(x/y,p.b);
 const x=zero(),c=[];for(let i=0;i<=N;i++)c[i]=C(i);
 const bkj=(k,j)=>{const y=rep(j),U=k===j?Infinity:up(k),L=k===N?0:lo(k);return Bc(Math.min(U,y),y)-Bc(L,y)};
 for(let j=0;j<=N;j++){let s=f[j];for(let k=0;k<j;k++)s+=bkj(j,k)*c[k]*x[k];
  const d=1-bkj(j,j)*c[j];x[j]=d>1e-9?s/d:s;}
 return x.map((v,i)=>v*(1-c[i]));}
function wash(m,cutIdx,eff){const w=zero(),k=m.slice();for(let i=cutIdx+1;i<=N;i++){w[i]=m[i]*eff;k[i]-=w[i]}return [k,w];}
function runPlant(st,mats){ // returns {prods:{name:{m}},waste,recirc,warn[]}
 const warn=[],pl=st.plant,IN=25.4;let feed=zero();const ft=sum(pl.feed.map(r=>+r.pct||0));
 if(ft<=0)warn.push('Feed proportions sum to zero.');
 for(const r of pl.feed){const mt=mats.find(m=>m.id===r.mat);if(!mt||!(+r.pct))continue;
  feed=add(feed,toMass(fill(mt.P),pl.tph*(+r.pct)/ft));}
 const dests={};const P3=[pl.pn1,pl.pn2,pl.pn3];const addTo=(d,m)=>{dests[d]=dests[d]?add(dests[d],m):m.slice()};
 let sOver=feed,sUnder=zero();
 if(pl.sc.on){[sUnder,sOver]=split(feed,pl.sc.open*IN,pl.sc.eff/100)}
 const decks=pl.decks;let recirc=zero(),out=null,iters=0,washW=zero();
 const crOn=pl.cr.on;
 for(;iters<400;iters++){
  const cf=add(sOver,recirc);const cp=crOn?crush(cf,pl.cr.type,pl.cr.set*IN,pl.cr.fines):cf;
  let sf=pl.sc.on&&pl.sc.dest==='screen'?add(cp,sUnder):cp;
  if(pl.wa.on){[sf,washW]=wash(sf,LAB.indexOf(pl.wa.cut),pl.wa.eff/100)}
  let rem=sf;const fr=[];for(const d of decks){const [u,o]=split(rem,d.open*IN,d.eff/100);fr.push(o);rem=u}fr.push(rem);
  let nr=zero();fr.forEach((m,k)=>{let d=pl.routes[k]||'p1';if(d==='recirc'&&!crOn)d='waste';if(d==='recirc')nr=add(nr,m)});
  const diff=Math.abs(sum(nr)-sum(recirc));out={fr};recirc=nr;
  if(sum(recirc)>50*pl.tph){warn.push('Circuit does not close: recirculated material is finer than the crusher will break. Change the routing or the setting.');break}
  if(diff<1e-6*Math.max(1,pl.tph)&&iters>2)break;}
 if(!crOn&&pl.routes.includes('recirc'))warn.push('Crusher is off, so "recirculate" fractions are treated as waste.');
 out.fr.forEach((m,k)=>{let d=pl.routes[k]||'p1';if(d==='recirc'&&!crOn)d='waste';if(d!=='recirc')addTo(d,m)});
 if(pl.sc.on&&pl.sc.dest!=='screen')addTo(pl.sc.dest,sUnder);
 if(pl.wa.on)addTo('waste',washW);
 const prods={};['p1','p2','p3'].forEach((k,i)=>{if(dests[k])prods[k]={name:P3[i]||('Product '+(i+1)),m:dests[k]}});
 return {feed,prods,waste:dests.waste||zero(),recirc,iters,warn};}
function blendP(items){const t=sum(items.map(x=>x.pct));if(t<=0)return new Array(N).fill(NaN);
 const r=new Array(N).fill(0);items.forEach(x=>x.P.forEach((v,i)=>r[i]+=v*x.pct/t));return r;}
function projSimplex(v,z=100){const u=[...v].sort((a,b)=>b-a);let c=0,th=0;for(let i=0;i<u.length;i++){c+=u[i];const t=(c-z)/(i+1);if(u[i]-t>0)th=t}
 return v.map(x=>Math.max(0,x-th));}
function optimize(Ps,spec,strict){ // Ps: list of filled % passing arrays; returns pct array
 const rows=[];LAB.forEach((l,i)=>{const r=spec.rows[l];if(!r)return;const mn=r[0]===''?null:+r[0],mx=r[1]===''?null:+r[1];
  if(mn===null&&mx===null)return;let t=r[2]!==''&&r[2]!=null?+r[2]:mn!==null&&mx!==null?(mn+mx)/2:mn!==null?mn:mx;rows.push({i,mn,mx,t})});
 const skip=[];for(let q=rows.length-1;q>=0;q--){const r=rows[q];const v=Ps.map(P=>P[r.i]);
  if((r.mx!==null&&v.every(x=>x>r.mx+1e-9))||(r.mn!==null&&v.every(x=>x<r.mn-1e-9))){skip.push(LAB[r.i]);rows.splice(q,1)}}
 const n=Ps.length;let w=new Array(n).fill(100/n);
 const f=w=>{let s=0;const P=blendP(Ps.map((P,k)=>({P,pct:w[k]})));for(const r of rows){const v=P[r.i];s+=(v-r.t)**2;
  if(strict){if(r.mn!==null&&v<r.mn)s+=1e3*(r.mn-v)**2;if(r.mx!==null&&v>r.mx)s+=1e3*(v-r.mx)**2}}return s};
 let step=1,fw=f(w);for(let it=0;it<4000&&step>1e-6;it++){const g=w.map((_,k)=>{const e=w.slice();e[k]+=1e-4;return (f(e)-fw)/1e-4});
  const gn=Math.hypot(...g)||1;const nw=projSimplex(w.map((x,k)=>x-step*g[k]/gn));const fn=f(nw);
  if(fn<fw){w=nw;fw=fn;step*=1.2}else step*=0.5;}
 return {w,skip};}

const DEF={
 materials:[
  {id:'m1',name:'Example coarse aggregate (ASTM C33 Size No. 57, mid-band)',P:[null,null,null,null,100,97.5,null,42.5,null,5,2.5,null,null,null,null,null,null,null]},
  {id:'m2',name:'Example fine aggregate (ASTM C33, mid-band)',P:[null,null,null,null,null,null,null,null,100,97.5,90,null,67.5,42.5,null,17.5,5,null]},
  {id:'m3',name:'Example coarse aggregate (ASTM C33 Size No. 8, mid-band)',P:[null,null,null,null,null,null,null,100,92.5,20,5,null,2.5,null,null,null,null,null]},
  {id:'m4',name:'Example pit-run gravel (illustrative curve, not from a quarry)',P:[null,100,98,92,85,76,68,58,52,40,30,null,20,14,null,8,4,2]}],
 plant:{feed:[{mat:'m4',pct:100}],tph:250,sc:{on:true,open:0.375,eff:85,dest:'p2'},cr:{on:true,type:'cone',set:1.0,fines:1.0},
  wa:{on:false,eff:80,cut:'No. 200'},decks:[{open:1.5,eff:90},{open:0.25,eff:85}],routes:['recirc','p1','p2'],pn1:'Base rock',pn2:'Screenings / sand',pn3:'Product 3'},
 blend:{items:[{src:'m:m4',pct:80},{src:'m:m2',pct:20}],spec:'faa209'},
 specs:{
  'c33-57':{name:'ASTM C33 Size No. 57 (1 in. to No. 4)',note:'Grading limits from ASTM C33/C33M Table 2. The Target column is the mid-band, for the optimizer only; it is not a specification requirement.',
   rows:{'1-1/2"':[100,100,100],'1"':[95,100,97.5],'1/2"':[25,60,42.5],'No. 4':[0,10,5],'No. 8':[0,5,2.5]}},
  'c33-67':{name:'ASTM C33 Size No. 67 (3/4 in. to No. 4)',note:'Grading limits from ASTM C33/C33M Table 2. The Target column is the mid-band, for the optimizer only; it is not a specification requirement.',
   rows:{'1"':[100,100,100],'3/4"':[90,100,95],'3/8"':[20,55,37.5],'No. 4':[0,10,5],'No. 8':[0,5,2.5]}},
  'c33-8':{name:'ASTM C33 Size No. 8 (3/8 in. to No. 8)',note:'Grading limits from ASTM C33/C33M Table 2. The Target column is the mid-band, for the optimizer only; it is not a specification requirement.',
   rows:{'1/2"':[100,100,100],'3/8"':[85,100,92.5],'No. 4':[10,30,20],'No. 8':[0,10,5],'No. 16':[0,5,2.5]}},
  'c33-fa':{name:'ASTM C33 fine aggregate',note:'Grading limits from ASTM C33/C33M section 6.1. The Target column is the mid-band, for the optimizer only; it is not a specification requirement. The 45 % retained-on-one-sieve rule and the fineness-modulus limits (2.3 to 3.1) are not checked here.',
   rows:{'3/8"':[100,100,100],'No. 4':[95,100,97.5],'No. 8':[80,100,90],'No. 16':[50,85,67.5],'No. 30':[25,60,42.5],'No. 50':[5,30,17.5],'No. 100':[0,10,5]}},
  faa209:{name:'FAA P-209 crushed aggregate base (AC 150/5370-10H)',note:'Design range from FAA Advisory Circular 150/5370-10H, Item P-209. The No. 200 fraction should also be no more than 2/3 of the No. 40 fraction (not checked here). For non-frost-susceptible base the No. 200 maximum is 5.',
   rows:{'2"':[100,100,''],'1-1/2"':[95,100,''],'1"':[70,95,''],'3/4"':[55,85,''],'No. 4':[30,60,''],'No. 40':[10,30,''],'No. 200':[0,10,'']}},
  faa154:{name:'FAA P-154 subbase, aggregate (AC 150/5370-10H)',note:'Design range from FAA Advisory Circular 150/5370-10H, Item P-154, for aggregate subbase.',
   rows:{'3"':[100,100,''],'3/4"':[70,100,''],'No. 10':[20,100,''],'No. 40':[5,60,''],'No. 200':[0,15,'']}}}};

function boot(){
let st;const KEY='cci-gradsim-v1';
try{st=JSON.parse(localStorage.getItem(KEY))}catch(e){}
if(!st||!st.materials)st=JSON.parse(JSON.stringify(DEF));
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
const $=id=>document.getElementById(id), h=(t,a={},...c)=>{const e=document.createElement(t);for(const k in a){if(k.startsWith('on'))e[k]=a[k];else e.setAttribute(k,a[k])}
 c.flat().forEach(x=>e.append(x instanceof Node?x:document.createTextNode(x)));return e};
const f1=v=>isFinite(v)?v.toFixed(1):'–';
const COLORS=['#16457a','#8d4a2f','#2e8b57','#d68910','#7d3c98','#17a2b8','#555'];
document.querySelectorAll('#grad-tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#grad-tabs button, #grad-app section').forEach(x=>x.classList.remove('on'));
 b.classList.add('on');$(b.dataset.t).classList.add('on');render()});
// ---------- chart ----------
function chart(cv,series,band,leg){const r=cv.getBoundingClientRect(),dpr=window.devicePixelRatio||1;cv.width=r.width*dpr;cv.height=r.height*dpr;
 const c=cv.getContext('2d');c.scale(dpr,dpr);const W=r.width,H=r.height,L=46,R=12,T=12,B=40;
 let xmax=0;series.forEach(s=>s.P.forEach((v,i)=>{if(v<99.95&&isFinite(v))xmax=Math.max(xmax,i>0?S[i-1]:S[0])}));
 if(band)LAB.forEach((l,i)=>{if(band.rows[l])xmax=Math.max(xmax,S[i])});xmax=Math.max(xmax*1.3,12.5);const xmin=0.075;
 const X=d=>L+(W-L-R)*Math.log(d/xmin)/Math.log(xmax/xmin),Y=p=>T+(H-T-B)*(1-p/100);
 const th=(()=>{try{const cs=getComputedStyle(document.documentElement);const g=n=>((cs.getPropertyValue(n)||'').trim());return {line:g('--line')||'#ddd',ink:g('--muted')||'#444',band:'rgba(22,69,122,.14)'};}catch(e){return {line:'#ddd',ink:'#444',band:'rgba(22,69,122,.14)'};}})();
 c.font='11px sans-serif';c.strokeStyle=th.line;c.fillStyle=th.ink;
 for(let p=0;p<=100;p+=10){c.beginPath();c.moveTo(L,Y(p));c.lineTo(W-R,Y(p));c.stroke();c.fillText(p,L-26,Y(p)+4)}
 S.forEach((d,i)=>{if(d>xmax)return;c.beginPath();c.moveTo(X(d),T);c.lineTo(X(d),H-B);c.stroke();
  c.save();c.translate(X(d)+4,H-B+6);c.rotate(Math.PI/4);c.fillText(LAB[i].replace('No. ','#'),0,0);c.restore()});
 c.save();c.translate(12,H/2+30);c.rotate(-Math.PI/2);c.fillText('% passing',0,0);c.restore();
 if(band){const pts=[];LAB.forEach((l,i)=>{const b=band.rows[l];if(b&&b[0]!==''&&b[1]!==''&&S[i]<=xmax)pts.push([S[i],+b[0],+b[1]])});
  if(pts.length>1){c.fillStyle=th.band;c.beginPath();pts.forEach((p,k)=>k?c.lineTo(X(p[0]),Y(p[2])):c.moveTo(X(p[0]),Y(p[2])));
   [...pts].reverse().forEach(p=>c.lineTo(X(p[0]),Y(p[1])));c.closePath();c.fill()}}
 series.forEach((s,k)=>{c.strokeStyle=s.color||COLORS[k%7];c.lineWidth=2.2;c.setLineDash(s.dash?[6,4]:[]);c.beginPath();let st0=false;
  S.forEach((d,i)=>{const v=s.P[i];if(!isFinite(v)||d>xmax)return;st0?c.lineTo(X(d),Y(v)):c.moveTo(X(d),Y(v));st0=true});c.stroke();
  c.setLineDash([]);c.fillStyle=c.strokeStyle;S.forEach((d,i)=>{const v=s.P[i];if(isFinite(v)&&d<=xmax){c.beginPath();c.arc(X(d),Y(v),2.5,0,7);c.fill()}})});
 leg.innerHTML='';series.forEach((s,k)=>leg.append(h('span',{},h('i',{style:'background:'+(s.color||COLORS[k%7])}),s.name)));
 if(band)leg.append(h('span',{},h('i',{style:'background:rgba(22,69,122,.25);height:10px'}),'Spec band'));}
// ---------- materials ----------
function renderMat(){const t=$('matTbl');t.innerHTML='';const hr=h('tr',{},h('th',{class:'l'},'Sieve'),h('th',{},'mm'));
 st.materials.forEach(m=>hr.append(h('th',{},h('input',{value:m.name,style:'width:190px',onchange:e=>{m.name=e.target.value;save()}}),' ',
  h('button',{class:'btn s g',onclick:()=>{if(confirm('Delete '+m.name+'?')){st.materials=st.materials.filter(x=>x!==m);save();render()}}},'×'))));
 t.append(hr);const fl=st.materials.map(m=>fill(m.P));
 LAB.forEach((l,i)=>{const tr=h('tr',{},h('td',{class:'l'},l),h('td',{},S[i]));st.materials.forEach((m,k)=>{
  tr.append(h('td',{},h('input',{class:'p',value:m.P[i]??'',placeholder:f1(fl[k][i]),onchange:e=>{const v=e.target.value.trim();m.P[i]=v===''?null:+v;save();renderMat()}})))});t.append(tr)});}
$('addMat').onclick=()=>{st.materials.push({id:'m'+Date.now(),name:'New material',P:new Array(N).fill(null)});save();render()};
// ---------- plant ----------
const matOpts=(sel)=>st.materials.map(m=>h('option',Object.assign({value:m.id},m.id===sel?{selected:''}:{}),m.name));
function destOpts(sel,withScreen){const pl=st.plant;const o=[];if(withScreen)o.push(['screen','Screen (with crusher product)']);
 o.push(['recirc','Recirculate to crusher'],['p1',pl.pn1||'Product 1'],['p2',pl.pn2||'Product 2'],['p3',pl.pn3||'Product 3'],['waste','Waste']);
 return o.filter(x=>!(withScreen&&x[0]==='recirc')).map(([v,t])=>h('option',Object.assign({value:v},v===sel?{selected:''}:{}),t));}
function bindNum(id,obj,key,cb){const e=$(id);e.value=obj[key];e.onchange=()=>{obj[key]=+e.value;save();cb&&cb();renderPlant()}}
function bindChk(id,obj,key){const e=$(id);e.checked=obj[key];e.onchange=()=>{obj[key]=e.checked;save();renderPlant()}}
function renderPlant(){const pl=st.plant;
 const fr=$('feedRows');fr.innerHTML='';pl.feed.forEach((r,k)=>fr.append(h('div',{class:'row'},
  h('select',{onchange:e=>{r.mat=e.target.value;save();renderPlant()}},matOpts(r.mat)),h('input',{class:'n',value:r.pct,onchange:e=>{r.pct=+e.target.value;save();renderPlant()}}),'%',
  h('button',{class:'btn s g',onclick:()=>{pl.feed.splice(k,1);save();renderPlant()}},'×'))));
 bindNum('tph',pl,'tph');bindChk('scOn',pl.sc,'on');bindNum('scOpen',pl.sc,'open');bindNum('scEff',pl.sc,'eff');
 const sd=$('scDest');sd.innerHTML='';sd.append(...destOpts(pl.sc.dest,true));sd.onchange=()=>{pl.sc.dest=sd.value;save();renderPlant()};
 bindChk('crOn',pl.cr,'on');$('crType').value=pl.cr.type;$('crType').onchange=e=>{pl.cr.type=e.target.value;save();renderPlant()};
 bindNum('crSet',pl.cr,'set',()=>{$('crSlide').value=pl.cr.set});$('crSlide').value=pl.cr.set;
 $('crSlide').oninput=e=>{pl.cr.set=+e.target.value;$('crSet').value=pl.cr.set;save();renderPlant()};bindNum('crFines',pl.cr,'fines');
 bindChk('waOn',pl.wa,'on');bindNum('waEff',pl.wa,'eff');const wc=$('waCut');if(!wc.options.length)['No. 50','No. 100','No. 200'].forEach(x=>wc.append(h('option',{value:x},x)));
 wc.value=pl.wa.cut;wc.onchange=()=>{pl.wa.cut=wc.value;save();renderPlant()};
 ['pn1','pn2','pn3'].forEach(k=>{$(k).value=pl[k];$(k).onchange=e=>{pl[k]=e.target.value;save();renderPlant()}});
 const dr=$('deckRows');dr.innerHTML='';
 pl.decks.forEach((d,k)=>dr.append(h('div',{class:'row'},'Deck '+(k+1)+' opening',h('input',{class:'n',value:d.open,onchange:e=>{d.open=+e.target.value;save();renderPlant()}}),'in  eff',
  h('input',{class:'n',value:d.eff,onchange:e=>{d.eff=+e.target.value;save();renderPlant()}}),'%  overs →',
  h('select',{onchange:e=>{pl.routes[k]=e.target.value;save();renderPlant()}},destOpts(pl.routes[k]||'p1')),
  h('button',{class:'btn s g',onclick:()=>{pl.decks.splice(k,1);pl.routes.splice(k,1);save();renderPlant()}},'×'))));
 const D=pl.decks.length;dr.append(h('div',{class:'row'},'Throughs of bottom deck →',h('select',{onchange:e=>{pl.routes[D]=e.target.value;save();renderPlant()}},destOpts(pl.routes[D]||'p1'))));
 pl.routes.length=D+1;
 const R=runPlant(st,st.materials);$('plantWarn').innerHTML='';R.warn.forEach(w=>$('plantWarn').append(h('div',{class:'warn'},w)));
 const cols=[['Feed',R.feed]];Object.values(R.prods).forEach(p=>cols.push([p.name,p.m]));if(sum(R.waste)>1e-6)cols.push(['Waste',R.waste]);
 if(sum(R.recirc)>1e-6)cols.push(['Recirculating load',R.recirc]);
 const t=$('plantTbl');t.innerHTML='';t.append(h('tr',{},h('th',{class:'l'},'Sieve'),cols.map(c=>h('th',{},c[0]))));
 t.append(h('tr',{},h('td',{class:'l'},'tph'),cols.map(c=>h('td',{},f1(sum(c[1]))))));
 const PP=cols.map(c=>toPass(c[1]));LAB.forEach((l,i)=>{if(PP.every(P=>!(P[i]<99.95)))return;t.append(h('tr',{},h('td',{class:'l'},l),PP.map(P=>h('td',{},f1(P[i])))))});
 const out=sum(Object.values(R.prods).map(p=>sum(p.m)))+sum(R.waste);
 $('balance').textContent=`Feed ${f1(pl.tph)} tph → out ${f1(out)} tph · recirculating load ${f1(100*sum(R.recirc)/pl.tph)} % of new feed`;
 const ov=$('overlay'),ovv=ov.value||pl.overlay||'';ov.innerHTML='';ov.append(h('option',{value:''},'(none)'),...matOpts(ovv));ov.value=ovv;
 ov.onchange=()=>{pl.overlay=ov.value;save();renderPlant()};
 const ser=cols.filter(c=>c[0]!=='Recirculating load').map((c,k)=>({name:c[0],P:toPass(c[1])}));$('fitTxt').textContent='';
 if(ovv){const m=st.materials.find(x=>x.id===ovv);if(m){const P=fill(m.P);ser.push({name:'Measured: '+m.name,P,dash:true,color:(getComputedStyle(document.documentElement).getPropertyValue('--ink')||'').trim()||'#1e1c19'});
  const p1=Object.values(R.prods)[0];if(p1){const Q=toPass(p1.m);let s=0,n=0;LAB.forEach((l,i)=>{if(m.P[i]!==null&&m.P[i]!==''){s+=(Q[i]-P[i])**2;n++}});
   $('fitTxt').textContent=`RMS difference vs ${p1.name}: ${f1(Math.sqrt(s/Math.max(n,1)))} pts on ${n} measured sieves`}}}
 requestAnimationFrame(()=>chart($('plantChart'),ser,null,$('plantLeg')));}
$('addFeed').onclick=()=>{st.plant.feed.push({mat:st.materials[0].id,pct:0});save();renderPlant()};
$('addDeck').onclick=()=>{const pl=st.plant;pl.decks.push({open:0.1875,eff:85});pl.routes.splice(pl.decks.length-1,0,'p2');save();renderPlant()};
// ---------- blend ----------
function sources(){const R=runPlant(st,st.materials),o=[];st.materials.forEach(m=>o.push(['m:'+m.id,m.name,fill(m.P)]));
 Object.entries(R.prods).forEach(([k,p])=>o.push(['p:'+k,'Plant: '+p.name,toPass(p.m)]));return o;}
function renderBlend(){const b=st.blend,src=sources(),rows=$('blendRows');rows.innerHTML='';
 b.items.forEach((it,k)=>rows.append(h('div',{class:'row'},h('select',{style:'max-width:300px',onchange:e=>{it.src=e.target.value;save();renderBlend()}},
  src.map(s=>h('option',Object.assign({value:s[0]},s[0]===it.src?{selected:''}:{}),s[1]))),
  h('input',{class:'n',value:+(+it.pct).toFixed(1),onchange:e=>{it.pct=+e.target.value;save();renderBlend()}}),'%',
  h('button',{class:'btn s g',onclick:()=>{b.items.splice(k,1);save();renderBlend()}},'×'))));
 const tot=sum(b.items.map(i=>+i.pct||0));$('blendTot').textContent=f1(tot);
 const ss=$('blendSpec');ss.innerHTML='';Object.entries(st.specs).forEach(([k,s])=>ss.append(h('option',Object.assign({value:k},k===b.spec?{selected:''}:{}),s.name)));
 ss.onchange=()=>{b.spec=ss.value;save();renderBlend()};
 const spec=st.specs[b.spec];const comp=b.items.map(it=>{const s=src.find(x=>x[0]===it.src);return s?{name:s[1],P:s[2],pct:+it.pct||0}:null}).filter(Boolean);
 const P=blendP(comp);const t=$('blendTbl');t.innerHTML='';
 t.append(h('tr',{},h('th',{class:'l'},'Sieve'),comp.map(c=>h('th',{},c.name.slice(0,22))),h('th',{},'Blend'),h('th',{},'Min'),h('th',{},'Max'),h('th',{},'Target'),h('th',{},'')));
 let nf=0;LAB.forEach((l,i)=>{const r=spec&&spec.rows[l];if(comp.every(c=>c.P[i]>=99.95)&&!r)return;
  const mn=r&&r[0]!==''?+r[0]:null,mx=r&&r[1]!==''?+r[1]:null;const bad=(mn!==null&&P[i]<mn-0.05)||(mx!==null&&P[i]>mx+0.05);if(bad)nf++;
  t.append(h('tr',{},h('td',{class:'l'},l),comp.map(c=>h('td',{},f1(c.P[i]))),h('td',{class:r?(bad?'fail':'pass'):''},f1(P[i])+(r?(bad?' ✗':' ✓'):'')),
   h('td',{},mn??''),h('td',{},mx??''),h('td',{},r?(r[2]!==''&&r[2]!=null?r[2]:''):''),h('td',{class:'muted'},r?'':'n/s')))});
 $('blendVerdict').innerHTML='';if(spec)$('blendVerdict').append(h('p',{class:nf?'fail':'pass'},nf?`${nf} sieve(s) outside the band`:'All spec sieves inside the band'));
 if(Math.abs(tot-100)>0.05)$('blendVerdict').append(h('p',{class:'muted'},'Proportions are normalized to 100 % for the calculation.'));
 const ser=comp.map(c=>({name:c.name+' ('+f1(c.pct)+'%)',P:c.P,dash:true}));ser.push({name:'Blend',P,color:(getComputedStyle(document.documentElement).getPropertyValue('--ink')||'').trim()||'#1e1c19'});
 requestAnimationFrame(()=>chart($('blendChart'),ser,spec,$('blendLeg')));}
$('addBlend').onclick=()=>{st.blend.items.push({src:'m:'+st.materials[0].id,pct:0});save();renderBlend()};
$('optBtn').onclick=()=>{const b=st.blend,src=sources(),spec=st.specs[b.spec];if(!spec||!b.items.length)return;
 const Ps=b.items.map(it=>(src.find(x=>x[0]===it.src)||[0,0,new Array(N).fill(100)])[2]);const {w,skip}=optimize(Ps,spec,$('optStrict').checked);
 b.items.forEach((it,k)=>it.pct=+w[k].toFixed(1));save();$('optTxt').textContent='Optimized: '+b.items.map(i=>f1(i.pct)+'%').join(' / ')+
  (skip.length?' · No blend of these components can meet: '+skip.join(', ')+' (left out of the fit)':'');renderBlend()};
// ---------- specs ----------
function renderSpec(){const ss=$('specSel');const cur=ss.value&&st.specs[ss.value]?ss.value:Object.keys(st.specs)[0];ss.innerHTML='';
 Object.entries(st.specs).forEach(([k,s])=>ss.append(h('option',{value:k},s.name)));ss.value=cur;ss.onchange=renderSpec;
 const sp=st.specs[cur];if(!sp)return;$('specName').value=sp.name;$('specName').onchange=e=>{sp.name=e.target.value;save();renderSpec()};
 $('specNote').textContent=sp.note||'';const t=$('specTbl');t.innerHTML='';t.append(h('tr',{},h('th',{class:'l'},'Sieve'),h('th',{},'Min'),h('th',{},'Max'),h('th',{},'Target')));
 LAB.forEach(l=>{const r=sp.rows[l]||['','',''];t.append(h('tr',{},h('td',{class:'l'},l),[0,1,2].map(j=>h('td',{},h('input',{class:'p',value:r[j]??'',
  onchange:e=>{const v=e.target.value.trim();const rr=sp.rows[l]||['','',''];rr[j]=v===''?'':+v;if(rr.every(x=>x===''))delete sp.rows[l];else sp.rows[l]=rr;save()}})))))});}
$('specNew').onclick=()=>{const k='s'+Date.now();st.specs[k]={name:'New spec',rows:{}};save();$('specSel').innerHTML='';renderSpec();$('specSel').value=k;renderSpec()};
$('specDel').onclick=()=>{const k=$('specSel').value;if(Object.keys(st.specs).length>1&&confirm('Delete spec?')){delete st.specs[k];save();$('specSel').innerHTML='';renderSpec()}};
// ---------- file ----------
$('exp').onclick=()=>{const a=h('a',{href:URL.createObjectURL(new Blob([JSON.stringify(st,null,1)],{type:'application/json'})),download:'gradation-scenario.json'});a.click()};
$('imp').onchange=e=>{const f=e.target.files[0];if(!f)return;f.text().then(t=>{try{const o=JSON.parse(t);if(!o.materials||!o.plant)throw 0;st=o;save();render();alert('Loaded.')}catch(x){alert('Not a simulator file.')}})};
$('reset').onclick=()=>{if(confirm('Reset everything to defaults?')){st=JSON.parse(JSON.stringify(DEF));save();render()}};
function render(){const onEl=document.querySelector('#grad-app section.on');if(!onEl)return;const on=onEl.id;if(on==='grad-mat')renderMat();if(on==='grad-plant')renderPlant();if(on==='grad-blend')renderBlend();if(on==='grad-spec')renderSpec()}
window.addEventListener('resize',render);render();

}
if (typeof document !== "undefined") {
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
}

const api = {
  SIEVES, S, N, LAB, DEF, fill, toMass, toPass, split, crush, wash,
  runPlant, blendP, projSimplex, optimize, sum, add, zero, scl, CR
};
if (typeof module !== "undefined" && module.exports) module.exports = api;
else root.Gradation = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
