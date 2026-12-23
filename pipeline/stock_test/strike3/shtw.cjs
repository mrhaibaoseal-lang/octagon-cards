// 撫平之後：上臂自轉太多，肩頭的皮會被絞縮、肩膀塌掉。超過 18 度的部分壓縮、最多約 38 度，多的轉到前臂（前臂方向不變）。讀寫 site/takes.json
const fs=require('fs');require('./dev.cjs')(async g=>{const r=await g.evaluate(()=>{const G=__g,F=G.F,MO=G.MO,U=MO.bones,Qn=F[0].B.Hips.quaternion.constructor,Vn=F[0].B.Hips.position.constructor,rep=[];
 const rest=F.map(f=>['Left','Right'].map(s=>{const b=['Spine2',s+'Shoulder',s+'Arm',s+'ForeArm'].map(n=>f.B[n]);let sk;f.o.traverse(x=>{if(x.isSkinnedMesh&&!sk&&b.every(y=>x.skeleton.bones.includes(y)))sk=x.skeleton});
  const M=y=>{const m=sk.boneInverses[sk.bones.indexOf(y)].clone().invert(),p=new Vn(),q=new Qn(),c=new Vn();m.decompose(p,q,c);return{p,q}},S=M(b[0]),A=M(b[2]),E=M(b[3]),i=S.q.clone().invert();
  return{q:i.clone().multiply(A.q),d:E.p.clone().sub(A.p).applyQuaternion(i).normalize(),ax:E.p.clone().sub(A.p).applyQuaternion(A.q.clone().invert()).normalize()}}));
 for(const k in MO.takes){const T=MO.takes[k],m=U.length*4;T.f.forEach((x,i)=>{if(T.lie&&i)return;['Left','Right'].forEach((s,j)=>{const R=rest[i][j],id=n=>U.indexOf('mixamorig'+s+n),get=(n,u)=>new Qn(...[0,1,2,3].map(c=>x.q[n*m+u*4+c])).normalize(),put=(n,u,q)=>[q.x,q.y,q.z,q.w].forEach((v,c)=>x.q[n*m+u*4+c]=+(v*1e4).toFixed(1));let mx=0;
  for(let n=0;n<T.n;n++){const c=get(n,id('Shoulder')),a=get(n,id('Arm')),q=c.clone().multiply(a),d=R.ax.clone().applyQuaternion(q),sw=new Qn().setFromUnitVectors(R.d,d).multiply(R.q),D=q.clone().multiply(sw.invert());let t=2*Math.atan2(D.x*d.x+D.y*d.y+D.z*d.z,D.w);t=Math.atan2(Math.sin(t),Math.cos(t));const v=Math.abs(t)*57.3;mx=Math.max(mx,v);if(v<=18)continue;
   const to=(18+20*Math.tanh((v-18)/30))/57.3*Math.sign(t),w=new Qn().setFromAxisAngle(R.ax,to-t);put(n,id('Arm'),a.clone().multiply(w));put(n,id('ForeArm'),w.invert().multiply(get(n,id('ForeArm'))))}
  if(mx>45)rep.push(k+'紅藍'[i]+s+mx.toFixed(0))})})}
 return[JSON.stringify(MO),rep.join(' ')]});fs.writeFileSync('/tmp/w/site/takes.json',r[0]);console.log('上臂自轉收回',r[1])});
