import bpy, numpy as np
SC=np.array([.912,.925,.929])
def setup(side):
    """回傳轉身角度與選手座標裡的主光、冷光方向。鏡頭在 -Y，左邊的選手面向 +X。"""
    s=1 if side=='L' else -1; yaw=np.radians(64)*s; k=np.array([.42*s,-.60,.72]); c=np.array([-.86*s,.42,.16]); R=np.array([[np.cos(yaw),-np.sin(yaw),0],[np.sin(yaw),np.cos(yaw),0],[0,0,1]]); u=lambda v:R.T@(v/np.linalg.norm(v)); return yaw,u(k),u(c)
def light(n,D,side,KEY):
    """每個頂點的 AO 與投影（全身一起擋光）。"""
    import os; fn=f'v3/lit_{n}_{side}.npz'
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V,F=[],[]; o=0
    for p in('Body','Shorts','GloveL','GloveR','Head'):
        d=np.load(f'bw/out/hi_{p}.npz'); t=d['T']
        if p=='Head': q=d['r'][:,2]-.35*(d['r'][:,1]+.06); t=t[q[t].min(1)>1.61]   # 頭的底邊貼著脖子，不拿來擋光
        V.append(d['v']); F.append(t+o); o+=len(d['v'])
    bvh=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist()); v,nv=D['v'],D['n']; rg=np.random.default_rng(2); dirs=rg.normal(size=(12,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); ao=np.ones(len(v)); sh=np.ones(len(v)); g=np.round(D['r']/.006).astype(int); _,fi,inv=np.unique(g,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); A=np.zeros(len(fi)); S=np.zeros(len(fi))
    for k,i in enumerate(fi):
        p=v[i]+nv[i]*.004; q=Vector(p); d=np.where((dirs@nv[i])[:,None]<0,-dirs,dirs); w=(d*nv[i]).sum(1); h=[bvh.ray_cast(q,Vector(x),.16)[0] is None for x in d]; A[k]=(w*h).sum()/w.sum(); S[k]=sum(bvh.ray_cast(q,Vector(KEY+np.array(j)),1.)[0] is None for j in((.04,0,0),(-.04,0,0),(0,0,.05)))/3
    ao,sh=A[inv],S[inv]; T=D['T']; import scipy.sparse as sp; m=len(v); a=np.r_[T[:,0],T[:,1],T[:,2]]; b=np.r_[T[:,1],T[:,2],T[:,0]]; M=sp.coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),shape=(m,m)).tocsr(); M=sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    for _ in range(6): ao=.4*ao+.6*(M@ao); sh=.4*sh+.6*(M@sh)
    return ao,sh
