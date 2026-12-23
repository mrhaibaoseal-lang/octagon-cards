# 每個貼圖像素對到網格（全身各部位）
import numpy as np,sys
n,S=sys.argv[1],int(sys.argv[2]); D=np.load(f'bw/out/hi_{n}.npz'); T,uv=D['T'],D['uv']; idx=np.full((S,S),-1,np.int32); W=np.zeros((S,S,3),np.float32); P=np.c_[uv.reshape(-1,2)[:,0]*S-.5,(1-uv.reshape(-1,2)[:,1])*S-.5].reshape(-1,3,2)
lo=np.floor(P.min(1)).astype(int).clip(0,S-1); hi=np.ceil(P.max(1)).astype(int).clip(0,S-1); a,b,c=P[:,0],P[:,1],P[:,2]; den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); sz=(hi-lo).max(1)+1
for k in range(1,int(sz.max())+1):                       # 同樣大小的三角形一起算
    g=np.nonzero((sz==k)&(np.abs(den)>1e-9))[0]
    if not len(g): continue
    for s in range(0,len(g),200000//(k*k)+1):
        t=g[s:s+200000//(k*k)+1]; oy,ox=np.mgrid[0:k,0:k]; x=lo[t,0][:,None]+ox.ravel(); y=lo[t,1][:,None]+oy.ravel(); q=lambda v:v[t][:,None]
        w0=((q(b[:,1]-c[:,1]))*(x-q(c[:,0]))+q(c[:,0]-b[:,0])*(y-q(c[:,1])))/q(den); w1=(q(c[:,1]-a[:,1])*(x-q(c[:,0]))+q(a[:,0]-c[:,0])*(y-q(c[:,1])))/q(den); w2=1-w0-w1; ok=(np.minimum(np.minimum(w0,w1),w2)>-.02)&(x<S)&(y<S); tt=np.broadcast_to(t[:,None],x.shape)
        idx[y[ok],x[ok]]=tt[ok]; W[y[ok],x[ok]]=np.stack([w0[ok],w1[ok],w2[ok]],1)
ys,xs=np.nonzero(idx>=0); np.savez(f'v3/tex_{n}.npz',tri=T[idx[ys,xs]],W=W[ys,xs],ys=ys,xs=xs); print(n,len(ys),round(len(ys)/S/S,2))
