# 從一段對打找：待機循環、前後移動、出拳。python3 find.py <編號>
from sm import *; import sys
from scipy.ndimage import gaussian_filter1d as gf
i=sys.argv[1]; R=two(i); n=len(R[0][1]); print('總長',n/60)
for w in(0,1):
    (G,P),(_,Q)=R[w],R[1-w]; f=(Q[:,0]-P[:,0])*[1,0,1]; gap=np.linalg.norm(f,axis=1); f=gf(f/gap[:,None],10,axis=0); f/=np.linalg.norm(f,axis=1)[:,None]; r=np.cross(f,[0,1,0])
    L=P-P[:,:1]*[1,0,1]; L=np.stack([np.einsum('nkj,nj->nk',L,f),L[...,1],np.einsum('nkj,nj->nk',L,r)],-1)
    v=np.stack([np.r_[0,np.linalg.norm(np.diff(L[:,h]-L[:,9],axis=0),axis=1)]*60 for h in(20,21)],1).max(1); act=gf((v>2.2).astype(float),4)>.05
    root=P[:,0]*[1,0,1]; V_=gf(np.gradient(L,axis=0)*60,2,axis=0); best=[]
    J=[0,3,9,12,15,4,5,7,8,16,17,18,19,20,21]; X=L[:,J]; VX=V_[:,J]
    for a in range(0,n-70,3):
        for b in range(a+66,min(n,a+200),3):
            if act[a:b].any(): break
            d=np.linalg.norm(X[a]-X[b],axis=1).mean()+.08*np.linalg.norm(VX[a]-VX[b],axis=1).mean(); mv=np.linalg.norm(root[b]-root[a]); best.append((d+.25*mv,a/60,b/60,d,mv,np.linalg.norm(X[a:b].std(0),axis=1).mean()))
    best.sort(); print('紅藍'[w],'待機'); seen=[]
    for x in best:
        if all(abs(x[1]-y[1])>.5 or abs(x[2]-y[2])>.5 for y in seen): seen.append(x); print('  ',*[round(float(z),3) for z in x])
        if len(seen)>5: break
    # 前後移動：0.5～1 秒內朝對手方向位移
    S=[]
    for a in range(0,n-60,2):
        for d in(36,48,60):
            if act[a:a+d].any(): continue
            m=(root[a+d]-root[a])@f[a]; s=(root[a+d]-root[a])@r[a]; q=np.linalg.norm(X[a]-X[a+d],axis=1).mean(); S.append((abs(m)-2*q-.6*abs(s),a/60,d/60,m,s,q))
    for sg,nm in((1,'前進'),(-1,'後退')):
        T=sorted([x for x in S if x[3]*sg>.15],reverse=True); seen=[]
        for x in T:
            if all(abs(x[1]-y[1])>.4 for y in seen): seen.append(x); print('  ',nm,*[round(float(z),2) for z in x[1:]])
            if len(seen)>3: break
    ext=np.linalg.norm(P[:,20:22]-P[:,16:18],axis=2)
    for h in(0,1):
        for a in range(10,n-10):
            if ext[a,h]>=ext[max(0,a-14):a+15,h].max() and v[max(0,a-14):a+1].max()>3.5 and ext[a,h]>.40: print('  拳','左右'[h],round(a/60,2),'伸%.2f 速%.1f 距%.2f 前%.2f 高%.2f 頭低%.2f'%(ext[a,h],v[max(0,a-14):a+1].max(),gap[a],L[a,20+h,0],L[a,20+h,1],L[a-20:a+20,15,1].min()))
