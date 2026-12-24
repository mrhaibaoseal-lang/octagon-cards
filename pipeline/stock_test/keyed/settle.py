from cage import *
"""摔倒後的收尾：上面的人塌下來，胸口貼住對方肚子、髖部放低、兩腿往後伸，膝蓋和腳尖著地。
bx＝躺著那人的骨盆 x；t0＝開始換掉的時間；t1＝塌到底的時間；t2＝段尾"""
PY,CL,HD=.235,74,(0,62,0,60) # 骨盆高、胸口前傾、頭（最後一項是臉往側邊轉）
def put(k,f,t0,L): k[f]=[x for x in k[f] if x[0]<t0-1e-6]+L
def settle(k,bx,t0,t1,T):
    e=lambda v:[(t1,v),(round(t1+.22,2),v),(T,v)]
    put(k,'P',t0,[(t1,(bx-.34,PY-.005,.03)),(round(t1+.14,2),(bx-.33,PY+.015,.03)),(round(t1+.32,2),(bx-.33,PY,.03)),(T,(bx-.33,PY,.03))])
    put(k,'Pd',t0,e((0,74,0))); put(k,'C',t0,e((2,CL,0))); k['H']=[(t,(*v,0)) if len(v)==3 else (t,v) for t,v in k['H']]; put(k,'H',t0,e(HD)) # 臉側過來，臉頰貼在對方胸口
    put(k,'FL',t0,e((bx-1.10,.245,-.20,0,66))); put(k,'FR',t0,e((bx-1.04,.245,.27,0,66)))
    put(k,'KL',t0,e((.5,-1,-.25))); put(k,'KR',t0,e((.5,-1,.45)))
    put(k,'HL',t0,[mat(round(t1+.04,2),bx+.12,-.44,1,0),mat(T,bx+.12,-.44,1,0)]); put(k,'HR',t0,[mat(round(t1+.08,2),bx+.14,.42,-1,0),mat(T,bx+.14,.42,-1,0)])
