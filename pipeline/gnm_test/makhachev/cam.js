const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const dir=process.argv[2];
const srv=http.createServer((q,r)=>{const f=path.join(dir,path.basename(q.url));if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(r)});
srv.listen(0,async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.READY',null,{timeout:60000});
for(const k of ['0','1']){const u=await p.evaluate(k=>cam_(k),k);fs.writeFileSync(`${dir}/c${k}.png`,Buffer.from(u.split(',')[1],'base64'))}
await b.close();srv.close()});
