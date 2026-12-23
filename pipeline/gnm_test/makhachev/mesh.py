import numpy as np
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); d=np.load('fit.png.npz')
I=d['identity'].reshape(-1); E=d['expression'].reshape(6,383); Rr=d['rotations'].reshape(6,4,3); T=d['translation'].reshape(6,3)
print('id max',np.abs(I).max().round(1),'n>3',(np.abs(I)>3).sum()); print(np.round(T,2)); print(np.round(np.degrees(Rr[:,:2]),0).tolist())
o={'neutral':g(identity=I)}
for k in range(6): o[f'c{k}']=g(identity=I,expression=E[k],rotations=Rr[k],translation=T[k])
print(o['c0'].min(0),o['c0'].max(0)); np.savez('mesh.npz',tri=g.triangles,**o); 
import trimesh; trimesh.Trimesh(o['neutral'],g.triangles,process=False).export('makhachev_head.glb')
