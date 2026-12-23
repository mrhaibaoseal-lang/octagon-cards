#!/bin/bash
# 手腕扭轉與彎折檢查：上臂扭超過 110、腕超過 90 或彎超過 95 度就列出（bash tw.sh [段名…]）
cd /tmp/w/strike; export PG=r DEVJS=./devr.cjs; K="${*:-dbl spr grd mnt brk gnp up tap}"; for k in $K; do STEP=1 node twa.cjs $k > c_t_$k & done; wait
python3 - $K <<'P'
import re,sys
for k in sys.argv[1:]:
    M={};bad={}
    for l in open('/tmp/w/strike/c_t_'+k):
        if l[:2]=='==':continue
        t=l.split()[0]
        for m in re.finditer(r'(..) 肩(-?\d+) 肘(-?\d+) 腕(-?\d+) 彎(\d+)',l):
            for n,v,L in(('肩',abs(int(m[2])),110),('腕',abs(int(m[4])),90),('彎',int(m[5]),95)):
                M[m[1]+n]=max(M.get(m[1]+n,0),v)
                if v>L: bad.setdefault(m[1]+n,[]).append(t)
    print(k,'最大',' '.join(f'{a}{b}' for a,b in M.items()),'｜超過',{a:(b[0],b[-1],len(b)) for a,b in bad.items()} or '無')
P
