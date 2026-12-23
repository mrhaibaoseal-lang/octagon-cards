#!/bin/bash
# 手臂轉圈檢查，每一格都量：上臂、前臂、手腕的扭轉與手腕彎折有沒有超過人體範圍，以及整段累積轉了幾度（展開 360 度跳接，慢慢轉也抓得到）
cd /tmp/m; export PG=r DEVJS=./devr.cjs; K="${*:-dbl spr grd mnt brk gnp up tap}"; for k in $K; do STEP=1 node tw.cjs $k > c_t_$k & done; wait; for k in $K; do node spin.cjs $k > c_s_$k & done; wait
python3 - $K <<'P'
import re,sys,numpy as np
# 上臂看 spin.cjs：手肘朝向在 -130～120 度內、整段自轉不超過 170 度（手橫過頭或撐在身後時，舊的「肩」量法會跳，不用）
LIM={'肩':999,'肘':95,'腕':90,'彎':95}; bad_any=0
for k in sys.argv[1:]:
    S={}
    for l in open('/tmp/m/c_t_'+k):
        if l[:2]=='==':continue
        t=float(re.match(r'[\d.]+',l.split()[0])[0])
        for m in re.finditer(r'(..) 肩(-?\d+) 肘(-?\d+) 腕(-?\d+) 彎(\d+)',l):
            for n,v in zip('肩肘腕彎',m.groups()[1:]): S.setdefault(m[1]+n,[]).append((t,int(v)))
    bad=[];rng=[]
    for n,a in S.items():
        a=np.array(a); x=np.abs(a[:,1]); L=LIM[n[-1]]
        if x.max()>L: bad.append(f'{n}{x.max():.0f}度@{a[x.argmax(),0]}')
        if n[-1]!='彎':
            r=np.ptp(np.unwrap(a[:,1],period=360)); rng.append((r,n)) if n[-1]!='肩' else None
            if r>170 and n[-1]!='肩': bad.append(f'{n}累積轉{r:.0f}度')
    for l in open('/tmp/m/c_s_'+k):
        m=re.match(r'(..) 手肘朝向 (-?\d+)@\S+ ～ (-?\d+)@\S+｜累積自轉範圍 (\d+) 每格最多 ([\d.]+)',l)
        if m and (int(m[2])<-130 or int(m[3])>120 or int(m[4])>170 or float(m[5])>13): bad.append('上臂 '+l.strip())
    print(k,len(a),'格 最大',max(int(np.abs(np.array(a)[:,1]).max()) for n,a in S.items() if n[-1]!='肩'),'累積最多',*max(rng),'｜','不過：'+' '.join(bad) if bad else '過'); bad_any|=bool(bad)
sys.exit(bad_any)
P
