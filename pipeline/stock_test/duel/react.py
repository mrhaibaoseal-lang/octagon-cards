# 找真人受擊：頭或軀幹突然加速，前後都接近我們的抱架
from sm import *; import glob,os,json
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d as gf
JJ=[0,3,9,12,15,16,17,18,19,20,21,4,5,7,8]
def loc(P,Q):
    f=(Q[:,0]-P[:,0])*[1,0,1]; g=np.linalg.norm(f,axis=1); f=gf(f/np.maximum(g,.05)[:,None],10,axis=0); f/=np.linalg.norm(f,axis=1)[:,None]; r=np.cross(f,[0,1,0]); L=P-P[:,:1]*[1,0,1]; return np.stack([np.einsum('nkj,nj->nk',L,f),L[...,1],np.einsum('nkj,nj->nk',L,r)],-1),f,g
R0=two('1800'); I0=loc(R0[1][1],R0[0][1])[0][483:582][:,JJ].mean(0)
def f(i):
    try: R=two(i)
    except Exception: return []
    out=[]
    for w in(0,1):
        P,Q=R[w][1],R[1-w][1]; n=len(P)
        if n<120: continue
        L,fw,gap=loc(P,Q); X=L[:,JJ]; X=X-[0,0,0]; pd=np.linalg.norm(X-I0,axis=2).mean(1); H=gf(P[:,15],1.5,axis=0); v=np.gradient(H,axis=0)*60; bk=-(v*fw).sum(1); T=gf(P[:,9],1.5,axis=0); vt=-(np.gradient(T,axis=0)*60*fw).sum(1); root=P[:,0]*[1,0,1]
        d=np.min([np.linalg.norm(Q[:,h]-P[:,15],axis=1) for h in(20,21)],0); db=np.min([np.linalg.norm(Q[:,h]-(P[:,3]*.5+P[:,9]*.5),axis=1) for h in(20,21)],0)
        for k in range(25,n-60):
            if bk[k]<1.0 or bk[k]<bk[k-15:k+16].max(): continue
            c=d[k-14:k+4].min(); cb=db[k-14:k+4].min(); a=k-18+int(np.argmin(pd[k-18:k-3])); e=k+20+int(np.argmin(pd[k+20:min(n,k+66)])); hy=P[k:min(n,k+50),15,1].min()
            mv=(root[e]-root[a])@fw[k]; sd=np.linalg.norm(root[e]-root[a]-mv*fw[k]); lean=(L[a,15,0]-L[k:k+25,15,0].min())
            out.append((round(float(pd[a]),3),round(float(pd[e]),3),i,w,round(k/60,2),round(a/60,2),round(e/60,2),round(float(bk[k]),2),round(float(vt[k]),2),round(float(c),2),round(float(cb),2),round(float(mv),2),round(float(sd),2),round(float(lean),2),round(float(hy),2)))
    return out
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('../dl/m/*.pkl')]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    print(len(A)); A=[x for x in A if x[0]<.24 and x[1]<.24 and x[14]>.8]; hdr='起差 迄差 編號 人 峰 起 迄 頭後速 胸後速 拳離頭 拳離腹 後移 側移 後仰 最低頭'; print(hdr)
    S=lambda x:x[7]+.8*x[8]+1.5*x[13]-6*(x[0]+x[1])-1.5*x[12]
    print('頭'); [print(*x) for x in sorted([x for x in A if x[9]<.34],key=S,reverse=True)[:16]]
    print('腹'); [print(*x) for x in sorted([x for x in A if x[10]<.30 and x[9]>.3],key=lambda x:-(x[14])*0+S(x)+3*(1.5-x[14]),reverse=True)[:12]]
    print('全部'); [print(*x) for x in sorted(A,key=S,reverse=True)[:16]]
