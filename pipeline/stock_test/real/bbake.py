"""高面數身體 → 展開圖：高面數的位置、法線、凹陷"""
import numpy as np,sys
from scipy import ndimage as nd
from texlib import geo
def ras(T,uv,A,R):
    o=np.zeros((R,R,A.shape[1]),np.float32); hit=np.zeros((R,R),bool); XY=uv*R-.5
    for t,q in zip(T,XY):
        x0,y0=np.maximum(np.floor(q.min(0)),0).astype(int); x1,y1=np.minimum(np.ceil(q.max(0)),R-1).astype(int)
        if x1<x0 or y1<y0: continue
        X=np.arange(x0,x1+1)[None]; Y=np.arange(y0,y1+1)[:,None]; d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        l0=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; l1=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; l2=1-l0-l1; ok=(l0>-.02)&(l1>-.02)&(l2>-.02)
        if not ok.any(): continue
        v=l0[...,None]*A[t[0]]+l1[...,None]*A[t[1]]+l2[...,None]*A[t[2]]; o[y0:y1+1,x0:x1+1][ok]=v[ok]; hit[y0:y1+1,x0:x1+1][ok]=1
    ix=nd.distance_transform_edt(~hit,return_distances=False,return_indices=True); return o[tuple(ix)],hit
if __name__=='__main__':
    h=np.load('/tmp/body/mk/bw/out/hi_Body.npz'); 
    for k in('v','r','cav','zone'): print(k,h[k].min(0),h[k].max(0))
    uv=h['uv']; T=h['T']; print('uv',uv.min(),uv.max()); p,n,u,_=geo('m_Body'); from scipy.spatial import cKDTree
    F=uv.reshape(-1,2).astype(float)
    for fl in(0,1):
        G=F.copy(); 
        if fl: G[:,1]=1-G[:,1]
        d,i=cKDTree(G).query(u); print('flip',fl,'uv中位距',np.median(d))
        if np.median(d)<1e-3:
            vi=T.reshape(-1)[i]
            for k in('v','r'):
                X=np.c_[h[k][vi],np.ones(len(p))]; w=np.ones(len(p),bool)
                for _ in range(4): M=np.linalg.lstsq(X[w],p[w],rcond=None)[0]; r=np.linalg.norm(X@M-p,axis=1); w=r<=np.percentile(r,85)
                print(k,'對到低面數的誤差',np.percentile(r,[50,95]),M.round(3).tolist())
    A=np.c_[h['v'],h['n'],h['r'],h['cav'],h['zone']].astype(np.float32); G=uv.astype(float).copy()
    np.savez('hiB_in.npz',A=A,T=T,G=G)
