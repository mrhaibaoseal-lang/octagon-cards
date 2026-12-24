# 把指定招剩下的手臂穿模讓開，但打中前後那隻出手的手臂不動
cp site/duo_takes.json pre_push.json; for r in 1 2; do W=64 H=64 PUSH=1 bash chk.sh .0334 $* >/dev/null; node -e "
const fs=require('fs'),D=JSON.parse(fs.readFileSync('site/duo_takes.json')).takes;for(const k of process.argv.slice(1)){const f='ck/'+k+'.push',hs=(D[k].hits||[]).filter(h=>!h.bl);let P=JSON.parse(fs.readFileSync(f));P=P.filter(p=>!hs.some(h=>p.i==h.w&&h.l.startsWith(p.s)&&/Hand|Elbow/.test(h.l)&&Math.abs(p.t-h.t)<.35));fs.writeFileSync(f,JSON.stringify(P))}" $*
W=64 H=64 ST=.1 node apply.cjs $*; done; python3 armsm.py pre_push.json site/duo_takes.json $*
