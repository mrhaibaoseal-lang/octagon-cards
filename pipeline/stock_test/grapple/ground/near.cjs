// 手腳頭互相碰撞（骨架膠囊，含倒地後），以及穿模工具的對照組
require("./devr.cjs")(async g=>{for(const k of process.argv.slice(2)){console.log(k,await g.evaluate(k=>{const G=__g,D=G.MO.takes[k],A=(i,b)=>G.at(G.F[i],b),V=A(0,'Hips').constructor;
const L=[];for(const s of['Left','Right'])L.push([s+'UpLeg',s+'Leg',.075],[s+'Leg',s+'Foot',.05],[s+'Foot',s+'ToeBase',.04],[s+'Arm',s+'ForeArm',.05],[s+'ForeArm',s+'Hand',.04],[s+'Hand',s+'HandMiddle1',.045]);L.push(['Neck','Head',.1],['Hips','Spine1',.12],['Spine1','Neck',.14]);
const pts=(i,[a,b,r])=>{const p=A(i,a),q=A(i,b);return[0,.25,.5,.75,1].map(t=>p.clone().lerp(q,t))};const R={};
for(let n=0;n<D.n;n+=2){G.set(k,n/60,0);const P=[0,1].map(i=>L.map(l=>pts(i,l)));L.forEach((a,x)=>L.forEach((b,y)=>{let m=9;for(const p of P[0][x])for(const q of P[1][y])m=Math.min(m,p.distanceTo(q));const o=(a[2]+b[2]-m)*100;if(o>1.5){const z='紅'+a[0]+'×藍'+b[0],e=R[z]||(R[z]={m:0,a:n/60});if(o>e.m){e.m=o;e.t=n/60}e.b=n/60}}))}
return Object.entries(R).map(([z,e])=>`${z} ${e.m.toFixed(1)}cm@${e.t.toFixed(2)} (${e.a.toFixed(2)}-${e.b.toFixed(2)})`).join('\n   ')},k))}});
