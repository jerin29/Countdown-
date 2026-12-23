import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const {chromium}=createRequire('/')('playwright');
const a=Object.fromEntries(process.argv.slice(2).map(s=>s.split('=')));const root=process.cwd();
const mt={'.js':'text/javascript','.html':'text/html','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const sv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0);
await new Promise(r=>sv.on('listening',r));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();
p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall|fallback/.test(m.text()))console.log(m.text().slice(0,1500))});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${sv.address().port}/index.html?w=${a.w||1920}&v=${a.v||0}`);await p.waitForFunction('window.ready',null,{timeout:120000});
const get=async t=>Buffer.from((await p.evaluate(t=>window.frame(t),t)).split(',')[1],'base64');
if(a.ts){for(const t of a.ts.split(',')){const s=Date.now();fs.writeFileSync(`${a.o}/f${(+t).toFixed(2).padStart(5,'0')}.jpg`,await get(+t));console.log(t,Date.now()-s)}}
else{const f0=+a.from,f1=+a.to;for(let i=f0;i<f1;i++){const f=`${a.o}/${String(i).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;fs.writeFileSync(f+'.t',await get(i/30));fs.renameSync(f+'.t',f)}}
await b.close();sv.close();
