// node verify.js  — proves ../canvas-2026-12-10-compact.tsx decodes to the same data as the uncompacted sources.
const fs=require('fs'),cp=require('child_process'),assert=require('assert');
const ev=(f,o)=>{cp.execFileSync('node',[__dirname+'/evaldata.js',f,o]);return JSON.parse(fs.readFileSync(o,'utf8'));};
const C=__dirname+'/..';
const cmp=ev(C+'/canvas-2026-12-10-compact.tsx','/tmp/v-cmp.json');
const ref=ev(C+'/reference-1210-fixed-expanded.tsx','/tmp/v-ref.json');
const over=ev(C+'/applied-1210-oversize.tsx','/tmp/v-over.json');
const J=JSON.stringify;
// 1. full equality with the repaired uncompacted reference (resources in order + every derived rendering input)
for(const k of ['res','tags','axis','topics','extra']){ assert.strictEqual(J(cmp[k]),J(ref[k]),k+' differs from reference'); }
console.log('compact == reference-1210-fixed-expanded: res, per-resource topic tags, AXIS (keys/labels/ids/takes), TOPICS, EXTRA all identical');
// 2. against applied-1210-oversize.tsx (as-is page + Dec 10 ops)
const ids=cmp.res.map(r=>r[0]); assert.strictEqual(ids.length,8030); assert.strictEqual(new Set(ids).size,8030);
const want=[]; for(let i=1;i<=8031;i++) if(i!==428) want.push('R'+i); assert.strictEqual(J(ids),J(want));
console.log('count',ids.length,'unique',new Set(ids).size,'= R1–R8031 except R428, in id order');
const seen=new Set(), overFirst=[]; for(const r of over.res){ if(!seen.has(r[0])){seen.add(r[0]);overFirst.push(r);} }
const byId=new Map(cmp.res.map(r=>[r[0],r]));
let same=0,diff=[]; for(const r of overFirst){ const c=byId.get(r[0]); if(J(c)===J(r)) same++; else diff.push([r,c]); }
const cmpFromOver=cmp.res.filter(r=>seen.has(r[0])).map(r=>r[0]);
assert.strictEqual(J(cmpFromOver),J(overFirst.map(r=>r[0])),'order differs');
console.log('oversize rows',over.res.length,'(unique',overFirst.length+'):',same,'identical in all 7 fields, same order;',diff.length,'differ:');
for(const [o,c] of diff) console.log('  ',o[0],'field diffs:',o.map((v,i)=>J(v)!==J(c[i])?`[${i}] ${J(v)} -> ${J(c[i])}`:'').filter(Boolean).join('; '));
const extra=ids.filter(i=>!seen.has(i)); console.log('present only in compact (restored D1209_D–L):',extra.length,extra[0]+'–'+extra[extra.length-1]);
const g=JSON.parse(fs.readFileSync(C+'/../../../pass-2026-12-09/page-d1209.json','utf8')).rows;
const gm=new Map(g.map(r=>[r[0],[r[0],r[1],r[2],r[3],r[4],r[5]?r[5].split(','):[],r[6]]]));
for(const i of extra) assert.strictEqual(J(byId.get(i)),J(gm.get(i)),i);
console.log('restored rows match pass-2026-12-09/page-d1209.json exactly');
// 3. JSX/render part textually unchanged
const tail=f=>{const s=fs.readFileSync(f,'utf8');return s.slice(s.indexOf('export default function App'));};
assert.strictEqual(tail(C+'/canvas-2026-12-10-compact.tsx'),tail(C+'/applied-1210-oversize.tsx')); console.log('App()/JSX section byte-identical to applied-1210-oversize.tsx');
const head=f=>{const s=fs.readFileSync(f,'utf8');return s.slice(s.indexOf('import '),s.indexOf('\n',s.indexOf('import ')));};
assert.strictEqual(head(C+'/canvas-2026-12-10-compact.tsx'),head(C+'/applied-1210-oversize.tsx')); console.log('import line identical');
const s=fs.readFileSync(C+'/canvas-2026-12-10-compact.tsx','utf8'); console.log('size',s.length,'chars',Buffer.byteLength(s),'bytes; starts with import:',s.startsWith('import '));
