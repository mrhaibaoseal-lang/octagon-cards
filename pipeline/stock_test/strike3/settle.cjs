// 倒地後身體浮著時：把身體放到墊子上，腳踝留在原位（大腿、小腿用兩段 IK 補回）。SITE=資料夾 node settle.cjs 招 人 起秒 滿秒 公分 [輸出]
const fs=require('fs');require('./dev.cjs')(async g=>{const [,,k,w,t0,t1,cm,out]=process.argv,file=process.env.SITE+'/takes.json',J=JSON.parse(fs.readFileSync(file));
const R=await g.evaluate(([k,w,t0,t1,cm])=>{const G=__g,F=G.F[w],D=G.MO.takes[k];G.set(k,0,0);const V=G.at(F,'Hips').constructor,N={};F.o.traverse(b=>{if(b.isBone)N[b.name.replace(/.*mixamorig:?/,'')]??=b});const Q=N.Hips.quaternion.constructor;
const wp=b=>b.getWorldPosition(new V()),wq=b=>b.getWorldQuaternion(new Q()),setw=(b,q)=>{b.quaternion.copy(wq(b.parent).invert().multiply(q));b.updateMatrixWorld(true)},turn=(b,a,c)=>setw(b,new Q().setFromUnitVectors(a.clone().normalize(),c.clone().normalize()).multiply(wq(b)));
const names=['LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot'],o=[];
for(let n=0;n<D.n;n++){const u=Math.min(1,Math.max(0,(n/60-t0)/(t1-t0))),d=u*u*(3-2*u)*cm/100;if(!d)continue;G.set(k,n/60,0);const keep={};for(const s of['Left','Right'])keep[s]=[wp(N[s+'Foot']),wq(N[s+'Foot'])];
 const h=N.Hips,p0=h.position.clone(),W=wp(h);W.y-=d;h.position.copy(h.parent.worldToLocal(W));h.updateMatrixWorld(true);const dp=h.position.clone().sub(p0);
 for(const s of['Left','Right']){const A=N[s+'UpLeg'],B=N[s+'Leg'],C=N[s+'Foot'],T=keep[s][0],a=wp(A),b=wp(B),c=wp(C),l1=a.distanceTo(b),l2=b.distanceTo(c),L=Math.min(a.distanceTo(T),(l1+l2)*.999);
  const dir=T.clone().sub(a).normalize(),pole=b.clone().sub(a);pole.addScaledVector(dir,-pole.dot(dir)).normalize();const x=(l1*l1-l2*l2+L*L)/(2*L),y=Math.sqrt(Math.max(0,l1*l1-x*x)),K=a.clone().addScaledVector(dir,x).addScaledVector(pole,y);
  turn(A,b.clone().sub(a),K.clone().sub(a));const b2=wp(B);turn(B,wp(C).sub(b2),T.clone().sub(b2));setw(C,keep[s][1])}
 o.push([n,dp.toArray(),names.map(x=>N[x].quaternion.toArray())])}return{o,names}},[k,+w,+t0,+t1,+cm]);
const T=J.takes[k].f[w],m=J.bones.length,ix=R.names.map(x=>J.bones.findIndex(b=>b.replace(/.*mixamorig:?/,'')==x));if(ix.includes(-1))throw 'bone';
for(const [n,dp,q] of R.o){dp.forEach((v,c)=>T.p[n*3+c]=+(T.p[n*3+c]+v).toFixed(4));q.forEach((v,j)=>{const a=(n*m+ix[j])*4;let s=0;for(let c=0;c<4;c++)s+=v[c]*T.q[a+c];v.forEach((z,c)=>T.q[a+c]=Math.round(z*1e4)*(s<0?-1:1))})}
fs.writeFileSync(out||file,JSON.stringify(J));console.log('改了',R.o.length,'格')});
