import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg; CF=cfg.load()
# pull the two eye areas towards each other: keep a little of his own asymmetry
import numpy as np
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); mi=np.asarray(g.mirror_indices)
c=dict(np.load('cari.npz')); v=c['vb']; lm=c['lmb']
def openings(lm): return [round(float((lm[[a+1,a+2],1].mean()-lm[[a+4,a+5],1].mean())*1e3),2) for a in (36,42)]
print('opening mm before',openings(lm))
cen=[lm[36:42].mean(0),lm[42:48].mean(0)]
def weight(p): return np.clip(1.4*np.exp(-np.minimum(((p-cen[0])**2).sum(1),((p-cen[1])**2).sum(1))/.022**2),0,1)
S=CF['head']['eye_symmetry']
sym=.5*(v+v[mi]*[-1,1,1]); w=weight(v)[:,None]*S; vn=v+(sym-v)*w
np.save('mirror.npy',mi)
order=[45,44,43,42,47,46]                     # mirror of landmarks 36..41
l=lm.copy()
for i,j in zip(range(36,42),order):
    m=.5*(lm[i]+lm[j]*[-1,1,1]); l[i]=lm[i]+(m-lm[i])*S; l[j]=lm[j]+(m*[-1,1,1]-lm[j])*S
print('opening mm after',openings(l),'moved mm max',round(float(np.linalg.norm(vn-v,axis=1).max()*1e3),2))
c['vb']=vn; c['lmb']=l; np.savez('cari.npz',**c)
