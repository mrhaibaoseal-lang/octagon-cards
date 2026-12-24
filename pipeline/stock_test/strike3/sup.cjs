require('./dev.cjs')(async g=>{const r=await g.evaluate(()=>{const G=__g,o=[];for(const k of ['low','mid','high','block']){const D=G.MO.takes[k];for(const b of ['LeftToeBase','LeftFoot']){const L=[];for(let n=0;n<D.n;n+=6){G.set(k,n/60,0);const p=G.at(G.F[0],b);L.push([p.x,p.y,p.z].map(v=>(v*100).toFixed(0)).join(','))}o.push(k+' '+b+' '+L.join(' | '))}}return o});console.log(r.join('\n'));
// 對照：把紅方往藍方推近，穿模工具一定要量得到
});
