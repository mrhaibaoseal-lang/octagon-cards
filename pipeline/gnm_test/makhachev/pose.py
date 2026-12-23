import numpy as np, json
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD)
v=np.load('base_fit.npz')['v']; m=np.load('mesh.npz'); skin=np.asarray(g.vertex_group_mask('skin_exterior'))>.5
# rigid part only, on the upper face, so expression and neck do not tilt it
sel=skin&(v[:,1]>.245)&(v[:,2]>.06); out={}
for k in range(6):
    c=m[f'c{k}'].astype(float); a=v[sel]-v[sel].mean(0); b=c[sel]-c[sel].mean(0); U,_,Vt=np.linalg.svd(a.T@b); R=(U@Vt).T; t=c[sel].mean(0)-R@v[sel].mean(0)
    F=np.diag([1,-1,-1.]); M=np.eye(4); M[:3,:3]=F@R; M[:3,3]=F@t; out[str(k)]=M.T.ravel().tolist()
json.dump(out,open('view/pose.json','w'))
