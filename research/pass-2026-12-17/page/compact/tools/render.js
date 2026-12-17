// node render.js FILE.tsx -> prints sha256 + length of the server-rendered HTML (stub components serialise every prop)
const esbuild=require('esbuild'),fs=require('fs'),path=require('path'),crypto=require('crypto');
let s=fs.readFileSync(process.argv[2],'utf8'); s=s.slice(s.indexOf('import '));
const tmp='/tmp/render-'+path.basename(process.argv[2]); fs.writeFileSync(tmp,s);
const out=esbuild.buildSync({entryPoints:[tmp],bundle:true,write:false,format:'cjs',platform:'node',jsx:'automatic',alias:{'grok/canvas':__dirname+'/tc/stub-canvas.js'},nodePaths:[__dirname+'/node_modules'],external:['react','react/jsx-runtime','react-dom']}).outputFiles[0].text;
const m={exports:{}}; new Function('module','exports','require',out)(m,m.exports,(x)=>require(x==='grok/canvas'?__dirname+'/tc/stub-canvas.js':x));
const React=require('react'),RDS=require('react-dom/server');
const html=RDS.renderToStaticMarkup(React.createElement(m.exports.default));
if(process.argv[3]) fs.writeFileSync(process.argv[3],html);
console.log(path.basename(process.argv[2]),'html',html.length,'sha256',crypto.createHash('sha256').update(html).digest('hex').slice(0,16));
