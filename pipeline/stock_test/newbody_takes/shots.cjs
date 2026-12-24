// 給人看的大圖。node shots.cjs 輸出資料夾
const N={back:'轉身後踢',high:'高踢',teep:'前踢',fly:'飛膝',hook:'勾拳',upper:'上勾拳',heel:'後旋踢',feint:'假動作'};
require('./dev.cjs')(async g=>{const D=process.argv[2],fs=require('fs');
const go=async(name,cols,tiles)=>{const r=await g.evaluate(([cols,tiles])=>{const G=__g,W=640,c=document.createElement('canvas');c.width=W*cols;c.height=W*Math.ceil(tiles.length/cols);const x=c.getContext('2d');x.font='bold 22px sans-serif';
tiles.forEach(([k,t,a,cu,lab],n)=>{const o=a/57.3;G.set(k,t,0);G.cam.clearViewOffset();let m,w;
if(cu==null){m=G.at(G.F[0],'Hips').add(G.at(G.F[1],'Hips')).multiplyScalar(.5);m.y=.95;w=k=='back_m'||k=='heel_m'?3.0:2.4}else{const f=G.F[cu];m=G.at(f,'LeftHand').add(G.at(f,'RightHand')).multiplyScalar(.5).add(G.at(f,'Spine2')).multiplyScalar(.5);w=1.15}
const d=w/Math.tan(G.cam.fov*Math.PI/360)/2;G.cam.position.set(m.x+Math.sin(o)*d,m.y+d*.08,m.z+Math.cos(o)*d);G.cam.lookAt(m);G.SB.userData.side.forEach(y=>y.visible=false);G.R.render(G.SB,G.cam);
const X=n%cols*W,Y=(n/cols|0)*W;x.drawImage(G.R.domElement,X,Y,W,W);x.fillStyle='#000a';x.fillRect(X,Y,W,34);x.fillStyle='#fff';x.fillText(lab,X+8,Y+25)});return c.toDataURL('image/jpeg',.9)},[cols,tiles]);
fs.writeFileSync(D+'/'+name+'.jpg',Buffer.from(r.split(',')[1],'base64'));console.log(name)};
for(const t of [.3,.54,.8,1.4]){const L=s=>`轉身後踢 ${t.toFixed(2)} 秒 ${s}`;await go('轉身後踢_'+t.toFixed(2),3,[['back_m',t,0,null,L('側面')],['back_m',t,90,null,L('正面（90 度）')],['back_m',t,-60,null,L('另一側')],['back_m',t,0,0,L('Makhachev 手')],['back_m',t,0,1,L('Topuria 手')],['back_m',t,180,1,L('Topuria 手，背側')]])}
for(const [k,a,b] of [['high',.45,.729],['teep',.35,.577],['fly',.5,.774],['hook',.35,.599],['upper',.55,.734],['heel',.5,.844],['feint',.42,.822]]){const L=(t,s)=>`${N[k]} ${t.toFixed(2)} 秒 ${s}`,P=k=='feint'?['假動作（最大）','真的打中']:['起手','打中'];await go(N[k],2,[[k+'_m',a,0,null,L(a,P[0])],[k+'_m',b,0,null,L(b,P[1])],[k+'_m',a,180,null,L(a,P[0]+'，另一側')],[k+'_m',b,180,null,L(b,P[1]+'，另一側')]])}
});
