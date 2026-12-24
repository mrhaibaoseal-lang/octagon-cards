import numpy as np,json,struct
from texlib import geo
from scipy.spatial import cKDTree
b=open('/mnt/project-files/fighters/makhachev_work/v2_hair/bold.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
print(J.get('extensionsUsed'),[ (m['name'],[ (k,J['accessors'][v]['componentType'],J['accessors'][v]['count'],J['accessors'][v].get('normalized')) for k,v in m['primitives'][0]['attributes'].items()]) for m in J['meshes']]); print(J['nodes'][:6])
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; return np.frombuffer(B,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
A=J['meshes'][0]['primitives'][0]['attributes']; P=acc(A['POSITION']).astype(float); U=acc(A['TEXCOORD_0']).astype(float)
p,n,u,T=geo('m_Head'); d,i=cKDTree(U).query(u); ok=d<2e-4; print('uv match',ok.mean(),P.min(0),P.max(0))
X=np.c_[p[ok],np.ones(ok.sum())]; Y=P[i[ok]]; w=np.ones(len(X),bool)
for _ in range(6):
    M,*_r=np.linalg.lstsq(X[w],Y[w],rcond=None); r=np.linalg.norm(X@M-Y,axis=1); w=r<np.percentile(r[w],90)
print('residual med/95',np.median(r),np.percentile(r,95)); np.save('head2gnm.npy',M); print(M)
for q in ('Head','Body'):
    h=np.load(f'/tmp/body/mk/bw/out/hi_{q}.npz'); print(q,{k:h[k].shape for k in h}); g=geo('m_'+q); print(len(g[0]),len(g[3]))
