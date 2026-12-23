"""Harmony4D 雙人片段 → 我們的骨架用的旋轉（60fps、Y 朝上、兩人沿 x 軸）。python gexp.py"""
import json,numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import CubicSpline
PA=[-1,0,0,0,1,2,3,4,5,6,7,8,9,9,9,12,13,14,16,17,18,19]; N=['Hips','LeftUpLeg','RightUpLeg','LowerBack','LeftLeg','RightLeg','Spine','LeftFoot','RightFoot','Spine1','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
C=np.array([[1,0,0],[0,0,1],[0,-1,0.]]); pl=np.load('plane.npy')
nrm=np.array([-pl[0],-pl[1],1]); nrm/=np.linalg.norm(nrm); TILT=Ro.align_vectors([[0,0,1]],[nrm])[0].as_matrix()
def smooth(q,s):
    q=q.copy()
    for f in range(1,len(q)): m=(q[f]*q[f-1]).sum(-1)<0; q[f][m]*=-1
    q=gf(q,s,axis=0,mode='nearest'); return q/np.linalg.norm(q,axis=-1,keepdims=True)
def seg(name,a,b,air=()):
    """a..b（含）格；air＝藍方離地的格"""
    z=np.load(f'd_{name}.npz'); n=len(z['0_transl']); lo,hi=max(0,a-6),min(n-1,b+6); s=slice(lo,hi+1); out=[]
    for w in '01':
        L=np.concatenate([z[w+'_global_orient'],z[w+'_body_pose'][:,:63]],1)[s].reshape(-1,22,3); m=len(L); R=Ro.from_rotvec(L.reshape(-1,3).astype(float)).as_matrix().reshape(m,22,3,3); G=[C@TILT@R[:,0]]
        for j in range(1,22): G.append(G[PA[j]]@R[:,j])
        q=smooth(Ro.from_matrix(np.stack(G,1).reshape(-1,3,3)).as_quat().reshape(m,22,4),.75)
        P=lambda x:((x-[0,0,pl[2]])@TILT.T)@C.T
        J=P(z[w+'_joints'][s][:,:24].astype(float)); mn=P(z[w+'_vertices'][s].astype(float))[...,1].min(1)
        g=np.ones(m,bool); 
        if w=='1':
            for x in air: g[x-lo]=False
        e=np.interp(np.arange(m),np.arange(m)[g],mn[g]); e=gf(e,1.6,mode='nearest'); J[...,1]-=e[:,None]; J=gf(J,.75,axis=0,mode='nearest')
        t=np.arange(m)/20; T=np.arange((a-lo)/20,(b-lo)/20+1e-6,1/60); u=np.clip(T,0,t[-1])
        Q=np.stack([Slerp(t,Ro.from_quat(q[:,j]))(u).as_quat() for j in range(22)],1); out.append((Q,CubicSpline(t,J,axis=0)(u)))
    return out
yaw=lambda a:Ro.from_euler('y',a)
def xf(S,a,t): r=yaw(a); return [(((r*Ro.from_quat(q.reshape(-1,4))).as_quat()).reshape(q.shape),J@r.as_matrix().T+t) for q,J in S]
def join(A,B,D=.4):
    """B 對齊 A 的最後一格，差值在 D 秒內收掉"""
    pa=np.concatenate([J[-1] for _,J in A]); pb=np.concatenate([J[0] for _,J in B]); ca,cb=pa.mean(0),pb.mean(0); x=(pb-cb); y=(pa-ca); a=np.arctan2((x[:,2]*y[:,0]-x[:,0]*y[:,2]).sum(),(x[:,0]*y[:,0]+x[:,2]*y[:,2]).sum()); r=yaw(a).as_matrix(); t=ca-r@cb; t[1]=0; B=xf(B,a,t); out=[]
    n=len(B[0][1]); u=np.clip(np.arange(1,n)/60/D,0,1); w=1-u**3*(u*(6*u-15)+10); e=0
    for (qa,Ja),(qb,Jb) in zip(A,B):
        # 兩邊速度也一起接
        va=(Ja[-1]-Ja[-4])/3; vb=(Jb[3]-Jb[0])/3; d0=Ja[-1]-Jb[0]; k=np.arange(1,n); off=d0[None]*w[:,None,None]+(va-vb)[None]*(k*np.exp(-k/6))[:,None,None]*.8
        dq=(Ro.from_quat(qa[-1])*Ro.from_quat(qb[0]).inv()).as_rotvec(); Q=np.stack([(Ro.from_rotvec(dq*w[i-1])*Ro.from_quat(qb[i])).as_quat() for i in range(1,n)]); out.append((np.concatenate([qa,Q]),np.concatenate([Ja,Jb[1:]+off]))); e+=np.linalg.norm(d0,axis=1).mean()*50
    print('接縫平均差 cm',round(e,1),'轉',round(np.degrees(a))); return out
TAKES={'lift':([('017_mma4',14,48,()),('010_mma4',1,24,range(5,14))],.40),'trip':([('001_mma4',98,120,()),('022_mma4',0,25,range(8,13)),('023_mma4',0,3,())],.55)}
import sys
VO={'trip':float(sys.argv[1]) if len(sys.argv)>1 else 0,'lift':float(sys.argv[2]) if len(sys.argv)>2 else 0}; META={'lift':dict(hit=2.36,snd=[[1.0,'s',.3],[2.0,'e',.5],[2.05,'w1',.5],[2.36,'b21',1],[2.38,'h20',.45],[2.42,'o',.3]]),'trip':dict(hit=2.10,snd=[[.1,'s',.3],[.45,'s',.3],[1.25,'e',.5],[1.6,'w1',.45],[1.94,'b11',.8],[2.10,'b20',.95],[2.15,'o',.25]])}; AIR={'lift':[[118,137]]}
if __name__=='__main__':
    out={'bones':N,'h0':.976,'takes':{}}
    for k,(S,D) in TAKES.items():
        A=seg(*S[0]); marks=[0]
        for s in S[1:]: marks.append(len(A[0][1])); A=join(A,seg(*s),D if s[0]!='023_mma4' else .1)
        n=len(A[0][1]); a,b=A[0][1][:,0],A[1][1][:,0]; d=b-a; d=gf(d,30,axis=0,mode='nearest'); th=gf(np.unwrap(np.arctan2(d[:,2],d[:,0])),30,mode='nearest'); c=gf((a+b)/2,22,axis=0,mode='nearest'); c[:,1]=0
        th=th+np.radians(VO.get(k,0)); Y=Ro.from_euler('y',th[:,None]).as_matrix(); T={'n':n,'marks':marks,'air':AIR.get(k,[]),**META[k],'th':th.round(4).tolist(),'c':c[:,[0,2]].round(4).ravel().tolist(),'f':[]}
        for q,J in A:
            Q=(Ro.from_matrix(np.repeat(Y,22,0))*Ro.from_quat(q.reshape(-1,4))).as_quat().reshape(n,22,4)
            for f in range(1,n): m=(Q[f]*Q[f-1]).sum(1)<0; Q[f][m]*=-1
            j=np.einsum('nij,nkj->nki',Y,J-c[:,None]); T['f'].append({'q':Q.round(4).ravel().tolist(),'p':j[:,0].round(4).ravel().tolist(),'j':j.round(3).ravel().tolist()})
        out['takes'][k]=T; print(k,n,'格',round(n/60,2),'秒',marks,'轉',np.degrees(th[[0,n//2,-1]]).round())
    json.dump(out,open('site/grap.json','w'),separators=(',',':'))
