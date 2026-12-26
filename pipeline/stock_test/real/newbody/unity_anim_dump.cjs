// 動作取樣：九招每一格的骨頭角度，已含試看頁的站姿修正（posture、stdOn）。SITE=DEV頁面 HASH=t-h node unity_anim_dump.cjs t 輸出.json
process.env.PG=process.env.PG||'index';const fs=require('fs');require('/tmp/strike_dev.cjs')(async g=>{const [,,k,out]=process.argv;await g.evaluate(()=>{window.NOR=1;__g.style(3)});
const r=await g.evaluate(k=>__g.tune(`(()=>{const O={takes:{}};const f0=ALL[Object.keys(ALL).find(x=>x[0]=='${k}')];O.bones=f0.nb.skeleton.bones.slice(0,52).map(b=>b.name.replace(/^mixamorig:?/,'')); /* 連手指：動作原檔只有大關節，握拳是頁面算的 */

for(const t in MO.takes){const D_=MO.takes[t],i=D_.who.indexOf('${k}');if(i<0)continue;const q=[],p=[],c=[];let root=null,ps=null,dv=0,sv=0;for(let n=0;n<D_.n;n++){__g.set(t,n/60,0);const f=F[i];f.w.updateMatrixWorld(true);
for(const b of O.bones){const B=f.B[b];q.push(...B.quaternion.toArray().map(v=>+v.toFixed(6)));sv=Math.max(sv,Math.abs(B.scale.x-1),Math.abs(B.scale.y-1),Math.abs(B.scale.z-1))}p.push(...f.B.Hips.position.toArray().map(v=>+v.toFixed(5)));
const P=O.bones.map(b=>f.B[b].position.toArray());P[O.bones.indexOf('Hips')]=[0,0,0];if(!ps)ps=P;P.forEach((a,j)=>a.forEach((v,z)=>dv=Math.max(dv,Math.abs(v-ps[j][z]))));const m=f.B.Hips.parent.matrixWorld.toArray();if(!root)root=m;m.forEach((v,j)=>dv=Math.max(dv,Math.abs(v-root[j])));
if(n%10==0)c.push([n,...['LeftHand','RightHand','LeftFoot','RightFoot','Head'].map(b=>f.B[b].getWorldPosition(V()).toArray())])}
O.takes[t]={n:D_.n,role:i,q,p,ps,root,dv,sv,check:c,hits:D_.hits,floor:D_.floor}}return O})()`),k);fs.writeFileSync(out,JSON.stringify(r));for(const t in r.takes){const x=r.takes[t];if(x.dv>1e-4||x.sv>1e-3)console.log('△',t,'骨頭位置不固定',x.dv,x.sv)}console.log(Object.keys(r.takes).length,'段')});
