# 只重套一招並放進 site：bash one.sh 招 d_檔.json
K=$1; W=64 H=64 node refit.cjs fit_$K.json $2 && python3 - $K <<'P'
import json,sys
k=sys.argv[1];f='site/duo_takes.json';A=json.load(open(f));N=json.load(open(f'fit_{k}.json'));O=json.load(open('good.json'))
for x,v in N['takes'].items(): A['takes'][x]={**{a:b for a,b in O['takes'].get(x,{}).items() if a=='snd'},**v}
json.dump(A,open(f,'w'))
P
W=64 H=64 node drop.cjs ${K}_m ${K}_t; W=64 H=64 node dumpn.cjs dn_$K.json ${K}_m ${K}_t; python3 rom.py dn_$K.json
