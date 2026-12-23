const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const dir=process.argv[2];
const srv=http.createServer((q,r)=>{const f=path.join(dir,path.basename(q.url)||'index.html');if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(r)});
srv.listen(0,async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.READY',null,{timeout:60000});
let i=0;for(const [az,el] of (process.argv[3]?JSON.parse(process.argv[3]):[[0,3],[-35,4],[-90,2],[35,-6]])){const u=await p.evaluate(([a,e])=>shot(a,e),[az,el]);fs.writeFileSync(`${dir}/${process.argv[4]||"r"}${i++}.jpg`,Buffer.from(u.split(',')[1],'base64'))}
await b.close();srv.close()});
