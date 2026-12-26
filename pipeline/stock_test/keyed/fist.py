"""拳頭檢查：握拳時手背要跟前臂一直線，也不要半開著往前伸。
python fist.py 動作檔.json 招[,招…] [秒,秒…]；沒給秒數就整段掃，只列有問題的時段。成品檔（takes.json 或 duo_takes.json）都能量；要先設 BODY、MOC（看 README）"""
import json,sys
from comp import *
from kf import q2m
import mocap
LIM=15 # 握拳時手腕最多折幾度。使用者認可的站架頭尾大多 3～14 度；19 度定住不動他一眼就看出來。定案砸拳揮拳途中會短暫到 24 度，那種快速帶過的可以放行
def hands(r,x,f,bones):
    """第 f 格兩手：(手腕折幾度, 往手背折嗎, 前臂仰角, 手指開合 0 握拳～1 張開)"""
    m=len(bones); q=np.array(x['q'][f*m*4:(f+1)*m*4],float).reshape(m,4); q/=np.linalg.norm(q,axis=1,keepdims=True); R={}
    ix=[r.i[b if b in r.i else b.replace('mixamorig','')] for b in bones]
    for k in sorted(range(m),key=lambda k:r.order.index(ix[k])):
        a=r.par[ix[k]]; R[r.J[ix[k]]]=q2m(q[k]) if a<0 else R[r.J[a]]@q2m(q[k])
    p,W=r.fk({'p':np.array(x['p'][f*3:f*3+3]),'R':R}); o=[]
    for j,s in enumerate(('Left','Right')):
        u=un(p[r.i[s+'Hand']]-p[r.i[s+'ForeArm']]); M=W[r.i[s+'Hand']]@r.A[s+'Hand']; g=(x.get('g') or [])[f*10+j*5:f*10+j*5+5] or [0] # 沒有手指資料的站立招就是握拳
        o.append((np.degrees(np.arccos(np.clip(u@M[:,0],-1,1))),u@M[:,1]>0,np.degrees(np.arcsin(np.clip(u[1],-1,1))),np.mean(g)/100))
    return o
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); RG=mocap.rigs()
    for key in sys.argv[2].split(','):
        T=d['takes'][key]; bad={}
        if len(sys.argv)>3:
            for t in map(float,sys.argv[3].split(',')):
                for i in(0,1): print(key,f'{t:.2f}','紅藍'[i],' | '.join(f"{z} 折{a:.0f}往手{'背' if b else '心'} 前臂仰{e:.0f} 指{g:.2f}" for z,(a,b,e,g) in zip('左右',hands(RG[i],T['f'][i],min(round(t*60),T['n']-1),d['bones']))))
            continue
        for f in range(0,T['n'],3):
            for i in(0,1):
                for z,(a,b,e,g) in zip('左右',hands(RG[i],T['f'][i],f,d['bones'])):
                    if g<.1 and a>LIM: bad.setdefault('紅藍'[i]+z+'拳',[]).append((f/60,round(a)))
        print(key,'✓' if not bad else '✗ '+'；'.join(f"{k} {v[0][0]:.2f}～{v[-1][0]:.2f} 秒，最多折 {max(x[1] for x in v)} 度" for k,v in bad.items()))
