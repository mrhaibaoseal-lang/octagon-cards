import numpy as np
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); d=np.load('o/fit.png.npz'); print({k:d[k].shape for k in d})
I=d['identity'].reshape(-1,253); print('identity 各張差', np.abs(I-I[0]).max(), 'max |係數|',np.abs(I).max())
E=d['expression'].reshape(-1,383)
a=g(identity=I[0].astype(np.float32)); z=g(); x=g(identity=I[0].astype(np.float32),expression=E[2].astype(np.float32))
c=(a.min(0)+a.max(0))/2; print(a.min(0),a.max(0))
np.savez('head.npz',tri=g.triangles,mean=z-c+[0,1,0],fit=a-c+[0,1,0],smile=x-c+[0,1,0])
