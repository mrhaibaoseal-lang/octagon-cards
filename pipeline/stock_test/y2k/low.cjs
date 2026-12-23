// 減面：只換索引、不動頂點，所以骨架權重、脖子修正、動作全部照舊。輸出 low.bin + low.json
const fs=require('fs');(async()=>{const {MeshoptSimplifier:M}=await import('/tmp/npm/node_modules/meshoptimizer/index.js');await M.ready;
const T=process.env.TIER=='7'?{Body:9000,Head:6000,GloveL:1500,GloveR:1500,Shorts:3000,Eye_L:480,Eye_R:480,PipingL:520,PipingR:520}:{Body:2600,Head:1900,GloveL:420,GloveR:420,Shorts:620,Eye_L:72,Eye_R:72,PipingL:140,PipingR:140};const F=(s,C)=>{const b=Buffer.from(s,'base64');return new C(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const idx={},all=[];let off=0;for(const f of fs.readdirSync('geo')){const k=f.slice(0,-5),part=k.slice(2);if(!T[part])continue;const g=JSON.parse(fs.readFileSync('geo/'+f)),p=F(g.p,Float32Array),n=F(g.n,Float32Array),u=F(g.u,Float32Array),i=F(g.i,Uint32Array),w=F(g.w,Float32Array),jt=F(g.j,Float32Array);
 // 屬性：法線、UV、主要骨頭權重（關節多留面）
 const N=g.N,A=new Float32Array(N*5);for(let v=0;v<N;v++)A.set([n[v*3],n[v*3+1],n[v*3+2],u[v*2],u[v*2+1]],v*5);let tgt=T[part]*(k=='m_Shorts'?1.4:1);
 let [o,e]=M.simplifyWithAttributes(i,p,3,A,5,[.35,.35,.35,.9,.9],null,Math.round(tgt)*3,1,[]);if(o.length>tgt*3*1.25){const x=M.simplify(i,p,3,Math.round(tgt)*3,1,[]);console.log(k,'屬性減面卡在',o.length/3,'改用位置',x[0].length/3);if(x[0].length<o.length)[o,e]=x}
 idx[k]=[off,o.length];off+=o.length;all.push(Uint16Array.from(o));console.log(k,i.length/3,'→',o.length/3,e.toFixed(4))}
fs.writeFileSync((process.env.TIER=='7'?'mid':'low')+'.bin',Buffer.concat(all.map(a=>Buffer.from(a.buffer))));fs.writeFileSync((process.env.TIER=='7'?'mid':'low')+'.json',JSON.stringify(idx));for(const a of 'mt')console.log(a,Object.entries(idx).filter(([k])=>k[0]==a).reduce((s,[,v])=>s+v[1]/3,0))})();
