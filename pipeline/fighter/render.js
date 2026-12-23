// node render.js <工作資料夾> <輸出前綴> '<[[az,el,距離,看的高度],…]>' [cam]   加 cam 會另外用照片 0、1 的鏡頭各拍一張（c0.png、c1.png）
// three.js 不進 repo：THREE_DIR 指到 npm 的 three 套件資料夾
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [work,pre,list,cam]=process.argv.slice(2),T=process.env.THREE_DIR||'/tmp/three/package',J=T+'/examples/jsm/';
const find=n=>[path.join(__dirname,'view',n),path.join(work,'v3',n),path.join(work,'site2',n),path.join(work,'view',n),path.join(T,'build',n),path.join(J,'loaders',n),path.join(J,'utils',n)].find(f=>fs.existsSync(f));
const srv=http.createServer((q,r)=>{const f=find(path.basename(q.url));if(!f){r.statusCode=404;return r.end()}r.setHeader('content-type',{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(r)});
srv.listen(0,async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
await p.goto(`http://localhost:${srv.address().port}/${process.env.PAGE||"index"}.html`);await p.waitForFunction('window.READY',null,{timeout:60000});
const save=(n,u)=>fs.writeFileSync(path.join(work,n),Buffer.from(u.split(',')[1],'base64'));
let i=0;for(const [az,el,D,Y] of JSON.parse(list))save(`${pre}${i++}.jpg`,await p.evaluate(([a,e,D,Y])=>{window.D=D;window.Y=Y;return shot(a,e)},[az,el,D,Y]));
if(cam)for(const k of ['0','1','2','3','4','5'])save(`${pre}c${k}.png`,await p.evaluate(k=>cam_(k),k));
await b.close();srv.close()});
