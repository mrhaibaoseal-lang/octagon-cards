// 把定案動作的每一格骨頭方向和位置倒出來（跟身體無關）。SITE=<試看頁資料夾> node dump.cjs 輸出.json 招...
const fs=require('fs');process.env.PG=process.env.PG||'r';require('./devold.cjs')(async g=>{const [,,out,...KS]=process.argv;const r=await g.evaluate(KS=>{const G=__g,MO=G.MO,U=MO.bones.map(b=>b.replace('mixamorig','')),o={bones:U,takes:{}};
 for(const k of KS){const D=MO.takes[k],f=[0,1].map(()=>({q:[],p:[]}));for(let n=0;n<D.n;n++){G.set(k,n/60,0);G.F.forEach((x,i)=>{for(const b of U){f[i].q.push(...x.rq(x.B[b]).toArray().map(v=>+v.toFixed(5)));f[i].p.push(...G.at(x,b).toArray().map(v=>+v.toFixed(4)))}})}
  const {f:_,...meta}=D;o.takes[k]={...meta,g:D.f.map(x=>x.g||null),f}}return JSON.stringify(o)},KS);fs.writeFileSync(out,r)});
