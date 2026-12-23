const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [dir,list,pre]=process.argv.slice(2);
const srv=http.createServer((q,r)=>{const f=path.join(dir,path.basename(q.url));if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(r)});
srv.listen(0,async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.READY',null,{timeout:60000});
let i=0;for(const [az,el,D,Y] of JSON.parse(list)){const u=await p.evaluate(([a,e,D,Y])=>{window.D=D;window.Y=Y;return shot(a,e)},[az,el,D,Y]);fs.writeFileSync(`${dir}/${pre}${i++}.jpg`,Buffer.from(u.split(',')[1],'base64'))}
await b.close();srv.close()});
