import numpy as np, scipy.sparse as sp
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD)
d=dict(np.load('mesh.npz')); t=d['tri']; n=len(d['neutral'])
skin=np.asarray(g.vertex_group_mask('skin_exterior'))>0.5
e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]
A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); deg=np.asarray(A.sum(1)).ravel()
def folded(v):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); f/=np.linalg.norm(f,axis=1,keepdims=True)+1e-12
    edge={}; bad=np.zeros(n,bool)
    for i,tr in enumerate(t):
        for a,b in ((tr[0],tr[1]),(tr[1],tr[2]),(tr[2],tr[0])):
            j=edge.pop((b,a),None)
            if j is None: edge[(a,b)]=i
            elif f[i]@f[j]<.4: bad[[a,b]]=True
    return bad
v=d['neutral']
# neck only: skin below the chin line and behind it, away from ears and face
ears=np.asarray(g.vertex_group_mask('ears'))>0.5
face=np.zeros(n,bool)
for r in ('upper_lip_region','lower_lip_region','nose_region','left_orbital_region','right_orbital_region'): face|=np.asarray(g.vertex_group_mask(r))>0.5
chin=v[np.asarray(g.vertex_group_mask('chin_region'))>0.5]; eary=v[ears,1].min()
neck=skin&~ears&~face&(v[:,1]<eary+.01)&(v[:,1]>chin[:,1].min()-.05)
bad=folded(v)&neck
for _ in range(5): bad=bad|((A@bad>0)&neck)
print('smoothing',bad.sum(),'of',neck.sum())
# smooth the offset from the mean head, so the neck keeps its natural shape
mean=np.asarray(g())
off=v-mean; o=off.copy()
for _ in range(300): o[bad]=(A@o)[bad]/deg[bad,None]
delta=o-off
for k in list(d):
    if k=='tri': continue
    if k=='neutral': d[k]=d[k]+delta
    else:
        # posed meshes: rotate the correction with the best rigid fit
        a=v-v.mean(0); b=d[k]-d[k].mean(0); U,_,Vt=np.linalg.svd(a.T@b); R=U@Vt; d[k]=d[k]+delta@R
np.savez('mesh.npz',**d); print('folded after',(folded(d['neutral'])&neck).sum())
np.save('delta.npy',delta)
