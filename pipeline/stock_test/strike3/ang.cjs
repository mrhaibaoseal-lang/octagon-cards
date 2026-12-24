// 紅方肩膀角度（胸廓座標）：鎖骨比站姿抬幾度、上臂抬高、手肘彎曲、手肘有沒有往側邊折（人體應接近 0）。PG=r 成品、PG=s 原始動捕
require('./dev.cjs')(async g=>{console.log(await g.evaluate(ts=>{const G=__g,o=[];const V=G.F[0].B.Hips.position.constructor,Q=G.F[0].B.Hips.quaternion.constructor;const f=G.F[0];let sk;f.o.traverse(x=>{if(x.isSkinnedMesh&&!sk&&x.skeleton.bones.includes(f.B.LeftArm)&&x.skeleton.bones.includes(f.B.LeftHand))sk=x.skeleton});
const bp=n=>{const m=sk.boneInverses[sk.bones.indexOf(f.B[n])].clone().invert(),p=new V(),q=new Q();m.decompose(p,q,new V());return{p,q}};
for(const t of ts){G.set('back',t,0);for(const s of['Left','Right']){const el=(up,a,b)=>90-b.clone().sub(a).angleTo(up)*57.3;
 const now=n=>G.at(f,n),up=now('Neck').sub(now('Spine1')),up0=bp('Neck').p.sub(bp('Spine1').p);
 const c=el(up,now(s+'Shoulder'),now(s+'Arm')),c0=el(up0,bp(s+'Shoulder').p,bp(s+'Arm').p);
 const ua=now(s+'ForeArm').sub(now(s+'Arm')),fa=now(s+'Hand').sub(now(s+'ForeArm'));
 // 手肘轉軸：綁定時的彎曲平面法線，跟著上臂走
 const A=bp(s+'Arm'),E=bp(s+'ForeArm'),H=bp(s+'Hand'),n0=E.p.clone().sub(A.p).cross(H.p.clone().sub(E.p)).normalize().applyQuaternion(A.q.clone().invert());const n=n0.applyQuaternion(f.B[s+'Arm'].getWorldQuaternion(new Q()));
 o.push(`${t} ${s} 鎖骨比站姿抬 ${(c-c0).toFixed(0)}　上臂離身側 ${(ua.angleTo(up.clone().negate())*57.3).toFixed(0)}　手肘彎 ${(ua.angleTo(fa)*57.3).toFixed(0)}　手肘側折 ${(90-fa.angleTo(n)*57.3).toFixed(0)}`)}}return o.join('\n')},process.argv.slice(2).map(Number)))});
