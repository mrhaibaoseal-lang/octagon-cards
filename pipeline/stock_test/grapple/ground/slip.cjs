// 用場地座標（跟著擂台走，不是跟著鏡頭）量踩地的腳滑多少
const wp=require('/home/user/octagon-cards/pipeline/stock_test/check/page.cjs');const [,,dir,...ks]=process.argv;
wp(dir,'index.html',ks,(g,k)=>g.evaluate(k=>{const G=__g,D=G.MO.takes[k],N=D.n,C=G.SB.userData.cage;G.R.render=()=>{};const P=[];for(let n=0;n<N;n++){G.set(k,n/60,0);G.SB.updateMatrixWorld(true);const m=C.matrixWorld.clone().invert();P.push(G.F.map(f=>['LeftToeBase','RightToeBase','LeftFoot','RightFoot','Hips'].map(b=>{const v=G.at(f,b),w=v.clone().applyMatrix4(m);return[w.x,v.y,w.z,v.x,v.z]})))}
const H=[...new Set([C.position.x.toFixed(2),C.rotation.y.toFixed(2)])];
const r=[0,1].map(i=>{let a=0,b=0,t=0,w=[0,0],worst=0;for(const j of[0,1]){let run=0,s=0;for(let n=1;n<N;n++){const p=P[n-1][i][j],q=P[n][i][j];if(p[1]<.045&&q[1]<.045){const d=Math.hypot(q[0]-p[0],q[2]-p[2])*100;a+=d;b+=Math.hypot(q[3]-p[3],q[4]-p[4])*100;t+=1/60;if(d>.35){run+=d}else{worst=Math.max(worst,run);run=0}}else{worst=Math.max(worst,run);run=0}}worst=Math.max(worst,run)}return `場地 ${a.toFixed(0)}cm(${(a/Math.max(t,.02)).toFixed(0)}/秒 最長一次${worst.toFixed(0)}) 畫面 ${b.toFixed(0)}`});
return k+' '+r.join(' | ')},k)).then(r=>console.log(r.join('\n')));
