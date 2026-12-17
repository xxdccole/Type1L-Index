// Usage: node evaldata.js FILE.tsx [out.json]  — evaluates the data/decode part (everything before `export default function App`)
// and dumps the decoded resources + rendering-relevant derived data (per-resource topic tags, AXIS, TOPICS, EXTRA cards).
const fs=require('fs'),esbuild=require('esbuild');
let s=fs.readFileSync(process.argv[2],'utf8'); s=s.slice(s.indexOf('import '));
const cut=s.indexOf('export default function App'); if(cut<0) throw new Error('no App');
let code=s.slice(0,cut).replace(/^import [^\n]*\n/,'');
code+='\n;module.exports={RES,AXIS,TOPICS,EXTRA,tagged};';
const js=esbuild.transformSync(code,{loader:'ts',format:'cjs'}).code;
const m={exports:{}}; new Function('module','exports',js)(m,m.exports);
const {RES,AXIS,TOPICS,EXTRA,tagged}=m.exports;
const out={
 res:RES.map(r=>[r.id,r.t,r.pub,r.type,r.date,r.topics,r.href]),
 tags:RES.map(r=>TOPICS.filter(x=>tagged(r,x.key)).map(x=>x.key)),
 axis:AXIS.map(a=>[a.key,a.label,a.ids,a.take]),
 topics:TOPICS.map(t=>[t.key,t.label]),
 extra:EXTRA.map(r=>[r.id,r.t,r.pub,r.type,r.date,r.topics,r.href]),
};
if(process.argv[3]) fs.writeFileSync(process.argv[3],JSON.stringify(out));
const ids=out.res.map(r=>r[0]); const u=new Set(ids);
console.log(process.argv[2].split('/').pop(),'RES',ids.length,'unique',u.size,'axis',AXIS.length,'topics',TOPICS.length);
