"""被擊倒：倒下途中上身折過頭（99 度）。多折的一部分改由骨盆前傾分擔、一部分讓胸口抬回來；腳踝和手的位置照原本。
python3 ko.py 動作檔.json dn.json 輸出.json 招...   （dn.json＝同一份動作用 dumpn.cjs 倒出來的）"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from rom import tw
from romfix import soft
from pose import Man,PAR,un
LIM,HIP=float(os.environ.get('LIM',84)),float(os.environ.get('HIP',.6)) # 上限；骨盆分擔多少
def aim(m,n,s,goal): # 手肘角度微調＋整條手臂轉向，讓手回到原位
    a,f,h=[s+x for x in('Arm','ForeArm','Hand')]; ix=m.ix; hand=m.Q[h][n]
    for _ in range(4):
        A,E,H=[m.P[n,ix[x]] for x in(a,f,h)]; r=np.linalg.norm(goal-A); L1,L2=np.linalg.norm(E-A),np.linalg.norm(H-E); r=np.clip(r,abs(L1-L2)*1.05,(L1+L2)*.995)
        c=lambda d:np.degrees(np.arccos(np.clip((L1*L1+L2*L2-d*d)/(2*L1*L2),-1,1))); ax=np.cross(E-A,H-E); ax=un(ax if np.linalg.norm(ax)>1e-4 else m.D('Spine2',n).apply([1,0,0]))
        g=c(np.linalg.norm(H-A))-c(r); m.Q[f][n]=R.from_rotvec(ax*g,degrees=True)*m.Q[f][n]; m.fk(n)
        A,H=m.P[n,ix[a]],m.P[n,ix[h]]; u,v=un(H-A),un(goal-A); x=np.cross(u,v); l=np.linalg.norm(x)
        if l>1e-6: r=R.from_rotvec(x/l*np.arctan2(l,u@v)); m.Q[a][n]=r*m.Q[a][n]; m.Q[f][n]=r*m.Q[f][n]
        m.Q[h][n]=hand; m.fk(n)
if __name__=='__main__':
    A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']; arms=[s+x for s in('Left','Right') for x in('Shoulder','Arm','ForeArm','Hand')]
    for k in sys.argv[4:]:
        T=d['takes'][k]; m=Man(T,1,B,UP[T['who'][1]]); n=m.n; ar=lambda b:R.from_quat([r.as_quat() for r in m.D0[b]])
        H,C=ar('Hips'),ar('Spine2'); t,x,z=tw(H.inv()*C); e=G1(np.maximum(x-soft(x,LIM,.8),0)*1.06,3,mode='nearest'); worst=0
        for j in np.where(e>.05)[0]:
            old=m.P0[j]; h=H[j]*R.from_euler('x',e[j]*HIP,degrees=True); rel=H[j].inv()*C[j]; new=R.from_rotvec([x[j]-e[j],0,z[j]],degrees=True)*R.from_euler('y',t[j],degrees=True); dl=(new*rel.inv()).as_rotvec()
            chest=h*new; mv=chest*C[j].inv(); m.setD('Hips',j,h)
            for b,w in(('Spine',.34),('Spine1',.67)): m.setD(b,j,h*R.from_rotvec(dl*w)*H[j].inv()*m.D0[b][j])
            m.setD('Spine2',j,chest)
            for b in['Neck','Head']+arms: m.setD(b,j,mv*m.D0[b][j])
            m.fk(j)
            for s in('Left','Right'):
                q=lambda b:old[m.ix[s+b]]; kp=q('Leg')-(q('UpLeg')+q('Foot'))/2; ft,to=m.Q0[s+'Foot'][j],m.Q0[s+'ToeBase'][j]; m.leg(j,s,q('Foot'),un(kp)); m.Q[s+'Foot'][j]=ft; m.Q[s+'ToeBase'][j]=to; m.fk(j); aim(m,j,s,q('Hand'))
            worst=max(worst,max(np.linalg.norm(m.P[j,m.ix[s+b]]-old[m.ix[s+b]]) for s in('Left','Right') for b in('Foot','Hand')))
        q=np.array(A['takes'][k]['f'][1]['q'],float).reshape(n,len(B),4); W={b:R.from_quat([r.as_quat() for r in m.Q[b]]) for b in B}
        for i,b in enumerate(B):
            if b=='Hips': o=R.from_quat(q[:,i]); L=o*R.from_quat([r.as_quat() for r in m.Q0[b]]).inv()*W[b]
            else: L=W[PAR[b]].inv()*W[b]
            L=L.as_quat(); L*=np.sign((L*q[:,i]).sum(1))[:,None]; g=np.where(e>.05)[0]; q[g,i]=L[g]*1e4
        A['takes'][k]['f'][1]['q']=np.round(q).astype(int).reshape(-1).tolist(); print(k,f"最多收回 {e.max():.0f} 度，{(e>.05).sum()} 格，手腳最多偏 {worst*100:.1f} 公分")
    json.dump(A,open(sys.argv[3],'w'))
