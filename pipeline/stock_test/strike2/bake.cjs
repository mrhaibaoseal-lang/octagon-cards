// ONE=招名 只解一招，寫到 part_招名.json；五招同時跑，再用 merge.py 合起來
process.env.PG='s';const fs=require('fs'),K=process.env.ONE;require('./dev.cjs')(async g=>{console.log(K,JSON.stringify(await g.evaluate(k=>{const T=__g.MO.takes;for(const q in T)if(q!=k)delete T[q];return __dev.solve(k)},K)));fs.writeFileSync('/tmp/w/part_'+K+'.json',await g.evaluate(()=>JSON.stringify(__dev.bake())))});
