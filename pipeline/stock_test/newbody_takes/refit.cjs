// 定案動作 → 兩位新身體。node refit.cjs 輸出.json dump1.json dump2.json ...
// 每招兩個版本：_t＝Topuria 出手（照原本），_m＝Makhachev 出手（整個畫面左右鏡像，他是左架）。兩人的相對位置、節奏、接觸關係完全照定案版。
// 只補身材差異：骨盆高度照腿長比例，腳踝釘在原本的位置，打中那一下跟著對方被打的部位移幾公分。
const fs=require('fs');require('./dev.cjs')(async g=>{const [,,out,...IN]=process.argv,UP=JSON.parse(fs.readFileSync(__dirname+'/upright.json')),all={bones:null,takes:{}};
for(const file of IN){const S=JSON.parse(fs.readFileSync(file));for(const k in S.takes){const r=JSON.parse(await g.evaluate(([k,T,U,UP])=>{const G=__g,MO=G.MO,V=(x=0,y=0,z=0)=>new (G.at(G.F[0],'Hips').constructor)(x,y,z),QC=G.F[0].B.Hips.quaternion.constructor,Q=a=>a?new QC(...a):new QC(),nU=U.length,N=T.n,cl=(v,a,b)=>Math.max(a,Math.min(b,v)),sm=(a,b,v)=>{v=cl((v-a)/(b-a),0,1);return v*v*(3-2*v)};
 const sw=s=>s.replace('Left','#').replace('Right','Left').replace('#','Right'),SD=['Left','Right'],res={};const UI=Object.fromEntries(U.map((b,i)=>[b,i]));
 // 原本身體的腿長、腳踝高度（世界座標）
 const oh=UP.old;const loOld=['UpLeg','Leg','Foot'].map(b=>oh['Left'+b]);
 for(const ver of ['m','t']){const mir=ver=='m',who=mir?['m','t']:['t','m'];
  const sb=b=>mir?sw(b):b;
  const oq=(i,b,n)=>{const a=(n*nU+UI[sb(b)])*4,q=Q(T.f[i].q.slice(a,a+4)).normalize();const o=q.multiply(Q(UP.t[sb(b)]).invert());/* 相對站直的轉動 */if(!mir)return o;const z=Q([-o.x,-o.y,o.z,o.w]).multiply(Q([0,1,0,0]));/* 單人招再轉半圈，臉才會朝鏡頭 */return T.solo?Q([0,1,0,0]).multiply(z):z};
  const op=(i,b,n)=>{const a=(n*nU+UI[sb(b)])*3,p=T.f[i].p;return V(mir&&T.solo?-p[a]:p[a],p[a+1],mir&&!T.solo?-p[a+2]:p[a+2])};
  const hits=T.hits.map(h=>mir?{...h,l:sw(h.l)}:h),miss=(T.miss||[]).map(h=>mir?{...h,l:sw(h.l)}:h);
  const D={...T,f:null,g:undefined,who,hits,miss,orb:T.orb?(mir?-T.orb:T.orb):undefined,mz:T.mz&&T.mz.map(v=>mir&&!T.solo?-v:v),mx:T.mx&&T.mx.map(v=>mir&&T.solo?-v:v)};delete D.g;
  const f0=T.f.map((x,i)=>({q:new Array(N*nU*4).fill(0),p:new Array(N*3).fill(0),...(T.g[i]?{g:mir?T.g[i].map((_,a)=>T.g[i][a^1]):T.g[i]}:{})}));for(const x of f0)for(let a=3;a<x.q.length;a+=4)x.q[a]=1;D.f=f0;
  MO.takes['_x']=D;G.set('_x',0,0);const F=G.F;
  const B2=F.map(f=>{const W=(a,b)=>f.pos(f.B[a]).sub(f.pos(f.B[b])).multiply(f.sv).length();return{len:(W('LeftUpLeg','LeftLeg')+W('LeftLeg','LeftFoot'))}});
  const rep={hip:0,leg:0,hit:[]};const lenO=T.f.map((_,i)=>op(i,'LeftUpLeg',0).distanceTo(op(i,'LeftLeg',0))+op(i,'LeftLeg',0).distanceTo(op(i,'LeftFoot',0)));
  const ankO=UP.old.ank;
  const base=(i,n)=>{const f=F[i],r=B2[i].len/lenO[i],ankN=UP.old.ankh*f.sv.y*UP[f.k+'K'],ho=op(i,'Hips',n);const h=V(ho.x,ankN+(ho.y-ankO)*r,ho.z);
   for(const b of U){if(b=='Hips'){f.setq(f.B.Hips,oq(i,b,n).multiply(Q(UP[f.k][b])));f.setHip(f.local(h))}else f.setq(f.B[b],oq(i,b,n).multiply(Q(UP[f.k][b])))}
   SD.forEach(s=>{const q1=f.rq(f.B[s+'Foot']),q2=f.rq(f.B[s+'ToeBase']),a=op(i,s+'Foot',n);a.y+=ankN-ankO;const A=f.pos(f.B[s+'UpLeg']),kn=f.pos(f.B[s+'Leg']).sub(A);const t=f.local(a);f.ik(f.B[s+'UpLeg'],f.B[s+'Leg'],f.B[s+'Foot'],t,kn);rep.leg=Math.max(rep.leg,f.pos(f.B[s+'Foot']).distanceTo(t));f.setq(f.B[s+'Foot'],q1);f.setq(f.B[s+'ToeBase'],q2)});f.w.updateMatrixWorld(true)};
  // 打中那一下：對方被打的部位在新身體上移了多少，出手的手腳就跟著移多少
  const HS=T.solo?[]:hits.concat(miss.map(h=>({...h,ms:1}))).filter(h=>h.l).map(h=>{const n=Math.round(h.t*60);base(0,n);base(1,n);const e=h.l.replace('Knee','Leg').replace('Elbow','ForeArm'),o=op(h.w,e,n);let bb=null,bd=9;for(const b of U)if(!(h.p=='head'&&!/Head|Neck/.test(b))&&!(h.p=='body'&&!/Spine|Hips/.test(b))){const d=op(1-h.w,b,n).distanceTo(o);if(d<bd){bd=d;bb=b}}
    const d=G.at(F[1-h.w],bb).sub(op(1-h.w,bb,n)),own=G.at(F[h.w],e).sub(o),mv=d.sub(own);if(h.ms)mv.multiplyScalar(.5);rep.hit.push(h.l+'→'+bb+' '+mv.toArray().map(v=>(v*100).toFixed(1)).join(','));return{...h,mv}});
  for(let n=0;n<N;n++){[0,1].forEach(i=>{base(i,n);const f=F[i];for(const h of HS)if(h.w==i){const u=n/60-h.t,w=sm(-.22,-.02,u)*(1-sm(.04,.28,u));if(w<.002)continue;const m=h.l.match(/^(Left|Right)(.*)$/),d=h.mv.clone().multiplyScalar(w),s=m[1];const L=/Foot|Knee|Toe/.test(m[2])?['UpLeg','Leg','Foot']:['Arm','ForeArm','Hand'];if(/Knee|Elbow/.test(m[2])){/* 膝、肘打人：關節移過去，小腿（前臂）方向不變 */const a=f.B[s+L[0]],b=f.B[s+L[1]],A0=f.pos(a),v=f.pos(b).sub(A0),t=f.local(f.world(f.pos(b)).add(d)).sub(A0),qb=f.rq(b),qa=f.rq(a);f.setq(a,Q().setFromUnitVectors(v.normalize(),t.normalize()).multiply(qa));f.setq(b,qb);continue}const c=f.B[s+L[2]],q=f.rq(c),t=f.local(f.world(f.pos(c)).add(d)),kn=f.pos(f.B[s+L[1]]).sub(f.pos(f.B[s+L[0]]));f.ik(f.B[s+L[0]],f.B[s+L[1]],c,t,kn);f.setq(c,q)}
    U.forEach((b,j)=>{const q=f.B[b].quaternion.clone().normalize(),a=(n*nU+j)*4,x=f0[i].q;let v=q.toArray();if(n&&v.reduce((z,y,c)=>z+y*x[a-nU*4+c],0)<0)v=v.map(y=>-y);v.forEach((y,c)=>x[a+c]=Math.round(y*1e4))});f.B.Hips.position.toArray().forEach((y,c)=>f0[i].p[n*3+c]=+y.toFixed(4))});
   }
  for(const x of f0){/* setq 之後姿勢還沒被當成動作讀回，無須再平滑 */}
  res[k+'_'+ver]=D;res['rep_'+ver]='腿伸不到 '+(rep.leg*100).toFixed(1)+'cm；'+rep.hit.join('；')}
 delete MO.takes['_x'];return JSON.stringify(res)},[k,S.takes[k],S.bones,UP]));for(const x in r)if(x.startsWith('rep_'))console.log(k,x.slice(4),r[x]);else all.takes[x]=r[x]}}
fs.writeFileSync(out,JSON.stringify(all))});
