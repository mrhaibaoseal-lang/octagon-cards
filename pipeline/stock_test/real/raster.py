"""把每個頂點的資料內插到展開圖的每個像素"""
import numpy as np
from texlib import geo
from scipy import ndimage as nd
def raster(k,R):
    p,n,u,T=geo(k); o=np.zeros((R,R,6),np.float32); hit=np.zeros((R,R),bool); xy=u*R-.5; A=np.c_[p,n].astype(np.float32)
    for a in T:
        q=xy[a]; x0,y0=np.maximum(np.floor(q.min(0)),0).astype(int); x1,y1=np.minimum(np.ceil(q.max(0)),R-1).astype(int)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        l0=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; l1=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; l2=1-l0-l1; ok=(l0>-.02)&(l1>-.02)&(l2>-.02)
        o[Y[ok],X[ok]]=l0[ok][:,None]*A[a[0]]+l1[ok][:,None]*A[a[1]]+l2[ok][:,None]*A[a[2]]; hit[Y[ok],X[ok]]=1
    ix=nd.distance_transform_edt(~hit,return_distances=False,return_indices=True); return o[tuple(ix)],hit
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as x: r=list(x.map(raster,['m_Head','m_Body'],[2048,2048]))
    for k,(o,h) in zip(['m_Head','m_Body'],r): np.savez(k+'_pos.npz',o=o,h=h); print(k,h.mean(),o[h][:,:3].min(0),o[h][:,:3].max(0))
