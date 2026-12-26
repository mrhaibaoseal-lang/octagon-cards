// 量躺低的人每個部位動多少（公分/秒、幾乎不動的時間比例）：node low.cjs <試看頁資料夾> [段名…]
const pages=require('./page.cjs');const [,,dir,...k]=process.argv;
pages(dir,'index.html',k,(g,k)=>g.evaluate(k=>{const G=__g;G.R.render=()=>{};const N=G.MO.takes[k].n,B=['Hips','Spine2','LeftHand','RightHand','LeftFoot','RightFoot'],P=[[],[]];
for(let n=0;n<N;n+=3){G.set(k,n/60,0);[0,1].forEach(i=>P[i].push(B.map(b=>G.at(G.F[i],b).clone())))}
return [0,1].map(i=>{const L=P[i],low=L.map(f=>f[1].y<.45);let t=0,s=B.map(()=>0),still=B.map(()=>0);for(let n=1;n<L.length;n++)if(low[n]){t++;B.forEach((b,j)=>{const d=L[n][j].distanceTo(L[n-1][j])*2000;s[j]+=d/100*1;if(d<6)still[j]++})}
return t<8?'':`${k} ${'紅藍'[i]} 躺低${(t/20).toFixed(1)}秒 平均速度cm/s `+['骨盆','胸','左手','右手','左腳','右腳'].map((b,j)=>b+Math.round(s[j]/t*100)).join(' ')+` 幾乎不動% `+still.map(x=>Math.round(x/t*100)).join('/')}).filter(Boolean).join('\n')},k)).then(r=>console.log(r.filter(Boolean).join('\n')));
