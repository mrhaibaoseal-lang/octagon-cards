"""真人雙人動捕（Harmony4D，連續一段、不拼接）→ grap 格式。mgm.py 的 h4=dict(...) 會呼叫
h4：clip 片段、a b 起迄格（20fps）、swap 原片的第二個人當紅方、plane 地面 [a,b,c]（z=ax+by+c，見 plane.py）"""
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf, minimum_filter1d as mf
from scipy.interpolate import CubicSpline
PA=[-1,0,0,0,1,2,3,4,5,6,7,8,9,9,9,12,13,14,16,17,18,19]; C=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
def cont(q):
    for f in range(1,len(q)): m=(q[f]*q[f-1]).sum(-1)<0; q[f][m]*=-1
    return q
def h4d(c):
    h=c['h4']; z=np.load(f"/tmp/w/d_{h['clip']}.npz"); a,b=h['a'],h['b']; N_=len(z['0_joints']); lo,hi=max(0,a-6),min(N_-1,b+6); s=slice(lo,hi+1); pl=h['plane']
    nr=np.array([-pl[0],-pl[1],1]); nr/=np.linalg.norm(nr); R0=Ro.align_vectors([[0,0,1]],[nr])[0].as_matrix(); P=lambda x:((x-[0,0,pl[2]])@R0.T)@C.T; S=[]
    m=hi-lo+1; t=np.arange(m)/20; T=np.arange((a-lo)/20,(b-lo)/20+1e-6,1/60)
    for w in ('10' if h.get('swap') else '01'):
        L=np.concatenate([z[w+'_global_orient'],z[w+'_body_pose'][:,:63]],1)[s].reshape(-1,3).astype(float); R=Ro.from_rotvec(L).as_matrix().reshape(m,22,3,3); G=[C@R0@R[:,0]]
        for j in range(1,22): G.append(G[PA[j]]@R[:,j])
        q=cont(Ro.from_matrix(np.stack(G,1).reshape(-1,3,3)).as_quat().reshape(m,22,4)); q=gf(q,.7,axis=0,mode='nearest'); q/=np.linalg.norm(q,axis=-1,keepdims=True)
        J=P(z[w+'_joints'][s][:,:24].astype(float)); low=P(z[w+'_vertices'][s].astype(float))[...,1].min(1)
        J[...,1]-=gf(mf(low,9),3)[:,None]   # 腳貼地；單腳跳起來的一兩格保留
        S.append((np.stack([Slerp(t,Ro.from_quat(q[:,j]))(T).as_quat() for j in range(22)],1),CubicSpline(t,gf(J,.7,axis=0,mode='nearest'),axis=0)(T)))
    # 鏡頭慢慢跟著兩人繞（th），保持側面；c['cam']＝跟得多慢（格）
    n=len(T); d=gf(S[1][1][:,0]-S[0][1][:,0],12,axis=0,mode='nearest'); ph=np.unwrap(np.arctan2(d[:,2],d[:,0])); th=np.radians(c['yaw'])+gf(ph,c.get('cam',40),mode='nearest'); Y=Ro.from_euler('y',th[:,None]).as_matrix(); cc=gf((S[0][1][:,0]+S[1][1][:,0])/2,25,axis=0,mode='nearest'); cc[:,1]=0
    O=dict(n=n,marks=[0],air=[],hit=0,gm=[],zoom=c['zoom'],tight=.8,snd=[],mat=1,name=c['name'],orb=c.get('orb',0),ot=c.get('ot',[0,1]),th=th.round(4).tolist(),c=cc[:,[0,2]].round(4).ravel().tolist(),f=[])
    for q,J in S:
        Q=cont((Ro.from_matrix(np.repeat(Y,22,0))*Ro.from_quat(q.reshape(-1,4))).as_quat().reshape(n,22,4)); j=np.einsum('nij,nkj->nki',Y,J-cc[:,None]); O['f'].append(dict(q=Q.round(4).ravel().tolist(),p=j[:,0].round(4).ravel().tolist(),j=[]))
    print('== 真人雙人',h['clip'],n,'格',round(n/60,2),'秒'); return O
