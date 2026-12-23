import numpy as np
from gnm.shape import gnm_numpy as G, gnm_landmarks as L
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); d=np.load('fit.png.npz')
I=d['identity'].reshape(-1); E=d['expression'].reshape(6,383); v=np.asarray(g(identity=I,expression=(.5*(E[0]+E[1])).astype(np.float32)),float)
c=L.load_landmarks(L.GNMLandmarksType.HEAD_SPARSE_68) if hasattr(L.GNMLandmarksType,'HEAD_SPARSE_68') else L.load_landmarks(list(L.GNMLandmarksType)[0])
lm=(v[c.indices]*c.weights[...,None]).sum(1)
grp={k:np.asarray(g.vertex_group(k)) for k in('ears','mouth_sock','eye_sockets','upper_lip','lower_lip','scleras','irises','left_eye','right_eye','nose_region')}
np.savez('base.npz',v=v,lm=lm,**grp); print(np.round(lm[[8,27,30,33,36,39,48,51,54,57,62,66,17,21]],3))
