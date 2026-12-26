"""人體活動範圍檢查（擺關鍵格版）：python3 romk.py 段…   規則在 ../newbody_takes/rom.py；V=1 A=1 印全部
直接拿算好的姿勢丟給 rom.py，不用開瀏覽器。站直的基準用骨架自己量的軸。"""
import os,sys,importlib,numpy as np; ks=sys.argv[1:]; sys.argv[1:]=[ks[0],'-'] if ks else []
D=os.environ.get('ROM',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../newbody_takes')); sys.path.insert(0,D)
import run,rom; from kf import *; from scipy.spatial.transform import Rotation as Q
r=run.rig; RG=pair(r) # 兩人可以是不同身體
Z=np.array([[0,0,1.],[0,1,0],[1,0,0]]) # 站直、面向 z：前、上、左
UP=[{b:Q.from_matrix(Z@g.A[b].T).as_quat() for b in('Hips','Spine2','Head','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot')} for g in RG]
B=list(UP[0])+['Spine','Spine1']+[s+n for s in('Left','Right') for n in('Arm','ForeArm','Hand')]
for k in ks:
    m=importlib.import_module(k); ts=np.arange(0,m.T,1/30); O=[solve(r,m.K,t) for t in ts]; bad=[]; near=[]
    for i in(0,1):
        g=RG[i]; f=dict(q=np.concatenate([Q.from_matrix(np.array([o[i]['R'][g.i[b]] for b in B])).as_quat().ravel() for o in O]),p=np.concatenate([(o[i]['p'][[g.i[b] for b in B]]*g.S).ravel() for o in O]))
        for a,v in rom.angles(dict(n=len(ts),f=[f]),0,B,UP[i]).items():
            if a[0]=='_': continue
            y,x=rom.LIM[a.lstrip('左右')]; j=int(v.argmax()); s=f"{'紅藍'[i]} {a} {v[j]:.0f}度@{ts[j]:.2f}（上限{x}，超過 {(v>x).mean()*m.T:.2f} 秒）"
            (bad if v[j]>x else near if v[j]>y or 'V' in os.environ else []).append(s)
    print('==',k,'✗' if bad else '✓'); [print('  ✗',s) for s in bad]; 'A' in os.environ and [print('  △',s) for s in near]
