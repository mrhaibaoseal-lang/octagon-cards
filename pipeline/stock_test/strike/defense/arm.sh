#!/bin/bash
# 手臂扭轉（每一格）：最大角度＋連續累計範圍。累計用相鄰格差展開，慢慢轉一圈也抓得到。bash arm.sh [招名…]
cd /tmp/w/strike; export PG=r; K="${*:-left right slip check wob}"; for k in $K; do STEP=1 node arm.cjs $k > /tmp/w/arm_$k & done; wait
python3 - $K <<'P'
import re,sys
for k in sys.argv[1:]:
    S={}
    for l in open('/tmp/w/arm_'+k):
        for m in re.finditer(r'(..) 肩(-?\d+) 肘(-?\d+) 腕(-?\d+) 彎(\d+)',l):
            for n,v in zip('肩肘腕',m.groups()[1:4]): S.setdefault(m[1]+n,[]).append(int(v))
            S.setdefault(m[1]+'彎',[]).append(int(m[5])); S.setdefault(m[1]+'合',[]).append(int(m[3])+int(m[4]))
    o=[]
    for a,L in S.items():
        u=[L[0]]
        for v in L[1:]: d=(v-u[-1]+180)%360-180; u.append(u[-1]+d)
        o.append((a,max(map(abs,L)),max(u)-min(u),max(abs((q-p+180)%360-180) for p,q in zip(L,L[1:]))))
    lim={'肩':110,'肘':110,'腕':90,'彎':95,'合':150}; bad=[f'{a} 最大{m} 累計{c} 單格{s}' for a,m,c,s in o if m>lim[a[-1]] or c>150 or s>25]
    print(k,'過' if not bad else '✗ '+' ; '.join(bad)); print('   ',' '.join(f'{a}{m}/{c}' for a,m,c,s in o))
P
