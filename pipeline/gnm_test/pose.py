# 用關節目標位置反推 GNM 身體姿勢（架式、直拳、高踢），輸出頂點給 Blender 出灰模
import numpy as np
from scipy.optimize import least_squares
from gnm.shape import gnm_numpy as G, gnm_utils as U
b=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.BODY); J=list(b.joint_names); ix=U.region_to_component_indices_map(U.BasisType.IDENTITY,b)
idn=np.zeros(b.identity_dim,np.float32); idn[ix['body'][0]]=-1.1; idn[ix['body'][1]]=.9
big=np.zeros(b.identity_dim,np.float32); big[ix['body'][0]]=1.6
P0=np.asarray(b.joint_positions_bind_pose(idn),float); par=np.asarray(b.joint_parent_indices); 
from scipy.spatial.transform import Rotation as R
def fk(r):
    A=[None]*64;p=np.zeros((64,3))
    for j in range(64):
        L=R.from_rotvec(r[j])
        if par[j]<0: A[j]=L;p[j]=P0[j]
        else: A[j]=A[par[j]]*L;p[j]=p[par[j]]+A[par[j]].apply(P0[j]-P0[par[j]])
    return p
def solve(t,fixed={},free=('arm','elbow','leg','knee')):
    f=[J.index(s+'_'+k) for s in('left','right') for k in free]; r0=np.zeros((64,3))
    for k,v in fixed.items(): r0[J.index(k)]=v
    for s,q in(('left',1),('right',-1)):
        for fi in('index','middle','ring','pinky','thumb'):
            for n in(1,2,3): r0[J.index(f'{s}_hand_{fi}_{n}')]=np.array([0,0,-1.2*q]) if fi!='thumb' else np.array([0,-.35*q,-.25*q])
    ti=[J.index(k) for k in t]; T=np.array(list(t.values()))
    def e(x):
        r=r0.copy(); r[f]=x.reshape(-1,3); return np.r_[(fk(r)[ti]-T).ravel()*10,x*.03]
    s=least_squares(e,np.zeros(len(f)*3)); r=r0.copy(); r[f]=s.x.reshape(-1,3); print('err cm',np.round(np.abs((fk(r)[ti]-T)).max()*100,1)); return r
def V(r,i): 
    q=b.world_aligned_to_bone_aligned_rotations(r.astype(np.float32)); return b(identity=i,rotations=q)
p=dict(zip(J,P0)); print({k:np.round(p[k],2) for k in('left_arm','left_elbow','left_hand','left_leg','left_knee','left_foot')})
tw={'spine_1':[0,-.25,0],'spine_2':[.06,-.2,0],'neck':[0,.3,0]}
guard=solve(dict(left_elbow=[.17,1.12,.22],left_hand=[.10,1.35,.38],right_elbow=[-.2,1.08,.08],right_hand=[-.08,1.36,.22],left_foot=[.12,.10,.30],right_foot=[-.2,.12,-.28],left_knee=[.14,.5,.32],right_knee=[-.2,.5,-.02]),tw)
jab=solve(dict(right_elbow=[-.10,1.38,.30],right_hand=[.02,1.42,.55],left_elbow=[.2,1.1,.12],left_hand=[.12,1.36,.22],left_foot=[.12,.10,.30],right_foot=[-.2,.12,-.28],left_knee=[.14,.5,.32],right_knee=[-.15,.5,.0]),{'spine_1':[0,.35,0],'spine_2':[.08,.3,0],'neck':[0,-.35,0]})
kick=solve(dict(right_knee=[-.36,1.12,.28],right_foot=[-.12,1.36,.6],left_foot=[.1,.08,0],left_knee=[.1,.5,.03],left_elbow=[.25,1.1,.1],left_hand=[.14,1.35,.2],right_elbow=[-.35,1.15,-.1],right_hand=[-.5,.95,-.2]),{'spine_1':[0,0,-.2],'spine_2':[0,0,-.15]})
z=np.zeros((64,3)); sm=b.joint_names
out={'apose':V(z,idn),'heavy':V(z,big),'guard':V(guard,idn),'cross':V(jab,idn),'kick':V(kick,idn)}
np.savez('body.npz',tri=b.triangles,**out)
