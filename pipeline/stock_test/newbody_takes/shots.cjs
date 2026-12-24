// 給人看的大圖。node shots.cjs 輸出資料夾 [只拍這幾招，逗號隔開]
const N={back:'轉身後踢',high:'高踢',teep:'前踢',fly:'飛膝',hook:'勾拳',upper:'上勾拳',heel:'後旋踢',feint:'假動作',low:'低踢',mid:'中踢',ko:'被擊倒',block:'格擋',spinelb:'轉身肘'};
require('./dev.cjs')(async g=>{const D=process.argv[2],fs=require('fs');
const go=async(name,cols,tiles)=>{const r=await g.evaluate(([cols,tiles])=>{const G=__g,W=640,c=document.createElement('canvas');c.width=W*cols;c.height=W*Math.ceil(tiles.length/cols);const x=c.getContext('2d');x.font='bold 22px sans-serif';
tiles.forEach(([k,t,a,cu,lab],n)=>{const o=a/57.3;G.set(k,t,0);G.cam.clearViewOffset();let m,w;
if(cu==null){m=G.at(G.F[0],'Hips').add(G.at(G.F[1],'Hips')).multiplyScalar(.5);m.y=.95;w=k=='back_m'||k=='heel_m'?3.0:2.4}else{const f=G.F[cu%10];m=cu>19&&cu<30?(q=>(q.y-=.2,q))(G.at(f,'Hips')):cu>9?G.at(f,cu>30?'Spine1':'Head'):G.at(f,'LeftHand').add(G.at(f,'RightHand')).multiplyScalar(.5).add(G.at(f,'Spine2')).multiplyScalar(.5);w=cu>9?.95:1.15}
const d=w/Math.tan(G.cam.fov*Math.PI/360)/2;G.cam.position.set(m.x+Math.sin(o)*d,m.y+d*.08,m.z+Math.cos(o)*d);G.cam.lookAt(m);G.SB.userData.side.forEach(y=>y.visible=false);G.R.render(G.SB,G.cam);
const X=n%cols*W,Y=(n/cols|0)*W;x.drawImage(G.R.domElement,X,Y,W,W);x.fillStyle='#000a';x.fillRect(X,Y,W,34);x.fillStyle='#fff';x.fillText(lab,X+8,Y+25)});return c.toDataURL('image/jpeg',.9)},[cols,tiles]);
fs.writeFileSync(D+'/'+name+'.jpg',Buffer.from(r.split(',')[1],'base64'));console.log(name)};
const ONLY=process.argv[3];for(const t of ONLY?[]:[.3,.54,.8,1.4]){const L=s=>`轉身後踢 ${t.toFixed(2)} 秒 ${s}`;await go('轉身後踢_'+t.toFixed(2),3,[['back_m',t,0,null,L('側面')],['back_m',t,90,null,L('正面（90 度）')],['back_m',t,-60,null,L('另一側')],['back_m',t,0,0,L('Makhachev 手')],['back_m',t,0,1,L('Topuria 手')],['back_m',t,180,1,L('Topuria 手，背側')]])}
const F=1/60;for(const [k,a,b,z] of [['high',.45,.733,11],['teep',.35,.583,31],['hook',.35,.6,11],['heel',.5,.85,11],['feint',.42,.817,11],['spinelb',.25,.5,11],['low',.7,.85,21],['ko',.45,.633,31],['block',.9,1.238,11],['mid',.5,.677,31],['back',.3,.5,31]].filter(x=>!ONLY||ONLY.split(',').includes(x[0]))){const L=(t,s)=>`${N[k]} ${t.toFixed(2)} 秒 ${s}`,m=k+'_m';
await go(N[k]+(k=='back'?'_打中':''),4,[[m,a,0,null,L(a,k=='feint'?'假動作':'起手')],[m,b-2*F,0,null,L(b-2*F,'打中前')],[m,b,0,null,L(b,'打中')],[m,b+3*F,0,null,L(b+3*F,'打中後')],[m,a,180,null,L(a,'另一側')],[m,b-2*F,0,z,L(b-2*F,'近拍')],[m,b,0,z,L(b,'近拍')],[m,b+3*F,0,z,L(b+3*F,'近拍')],[m,b,180,null,L(b,'打中，另一側')],[m,b-2*F,180,z,L(b-2*F,'近拍，另一側')],[m,b,180,z,L(b,'近拍，另一側')],[m,b+3*F,180,z,L(b+3*F,'近拍，另一側')]])}
});
