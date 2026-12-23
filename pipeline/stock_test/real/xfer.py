"""把一位選手的高面數身體資料搬到另一位（同一個身體、左右鏡像、體型略不同）：先把表面慢慢貼合，再逐像素查。python3 xfer.py t"""
import numpy as np,sys
from scipy.spatial import cKDTree
from scipy import sparse as sp
from texlib import geo
from bbake import ras
K=sys.argv[1]; R=2048
z=np.load('body_maps.npz'); hit=z['hit']; L=z['l'][hit].copy(); H=z['h'][hit].copy(); L[:,0]*=-1; L[:,3]*=-1; H[:,6]*=-1; H[:,0]*=-1
L[:,3:]/=np.linalg.norm(L[:,3:],axis=1,keepdims=True)+1e-9
p,n,u,T=geo(K+'_Body'); n=n/np.linalg.norm(n,axis=1,keepdims=True)
key=np.round(p,5); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); m=w.max()+1; t=w[T]; e=np.r_[t[:,:2],t[:,1:],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)); A.data[:]=1; W=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
P=np.zeros((m,3)); P[w]=p; N=np.zeros((m,3)); N[w]=n; s=.04; ix=np.random.default_rng(0).choice(len(L),400000,replace=False); tr=cKDTree(np.c_[L[ix,:3],L[ix,3:]*s]); D=np.zeros((m,3))
for it in range(14):
    d,i=tr.query(np.c_[P+D,N*s],workers=-1); g=L[ix][i,:3]-(P+D); D=D+g*(np.minimum(1,.03/np.maximum(np.linalg.norm(g,axis=1),1e-9)))[:,None]
    for _ in range(max(2,40-3*it)): D=.5*D+.5*(W@D)
    if it%4==1: print(it,'距離',np.percentile(np.linalg.norm(g,axis=1),[50,95,99]).round(4))
d,i=tr.query(np.c_[P+D,N*s],workers=-1); far=np.linalg.norm(L[ix][i,:3]-(P+D),axis=1); print('最後',np.percentile(far,[50,95,99,100]).round(4)); bad=far>.02; print('太遠',bad.sum(),P[bad].min(0) if bad.any() else '',P[bad].max(0) if bad.any() else '')
q=(P+D)[w]; l,hT=ras(T,u[T],np.c_[p,n,q].astype(np.float32),R); nn=l[...,3:6]/(np.linalg.norm(l[...,3:6],axis=-1,keepdims=True)+1e-9)
tr=cKDTree(np.c_[L[:,:3],L[:,3:]*s]); from scipy import ndimage as nd; M=nd.binary_dilation(hT,iterations=3); d,i=tr.query(np.c_[l[...,6:9][M],nn[M]*s],k=3,eps=.3,workers=-1); a=1/(d+1e-4); a/=a.sum(1,keepdims=True); h=np.zeros((R,R,H.shape[1]),np.float32); h[M]=(H[i]*a[...,None]).sum(1); I=nd.distance_transform_edt(~M,return_distances=False,return_indices=True); h=h[tuple(I)]
r=h[...,6:9]; dr=np.linalg.norm(np.gradient(r,axis=1),axis=-1)[hT]; print('相鄰像素跳動',np.percentile(dr,[50,99,99.9]).round(4)); np.savez(f'body_maps_{K}.npz',h=h,l=l[...,:6],hit=hT); print('手臂在 r.x',r[hT][:,0].min(),r[hT][:,0].max())
