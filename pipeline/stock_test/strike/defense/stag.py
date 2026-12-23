import glob,os; from multiprocessing import Pool
from sm import *
from scipy.ndimage import gaussian_filter1d as gf
def f(i):
    try: R=two(i)
    except Exception: return []
    X=[r[1] for r in R]; m=min(map(len,X)); X=[x[:m] for x in X]; o=[]
    if m<110: return o
    fl=np.percentile(np.r_[X[0][:,[7,8],1].ravel(),X[1][:,[7,8],1].ravel()],3)-.08
    for w in(0,1):
        P,Q=X[w],X[1-w]; hd=np.linalg.norm(P[:,[20,21]]-P[:,[15]],axis=2).min(1); tr=gf(P[:,12]-P[:,0],2,axis=0); tr/=np.linalg.norm(tr,axis=1)[:,None]; tilt=np.degrees(np.arccos(tr[:,1].clip(-1,1)))
        dh=np.min([np.linalg.norm(Q[:,j]-P[:,15],axis=1) for j in(20,21,7,8,10,11)],0); hv=np.r_[0,np.linalg.norm(np.diff(gf(P[:,15],1.5,axis=0),axis=0),axis=1)]*60
        av=np.stack([np.r_[0,np.linalg.norm(np.diff(gf(P[:,j],1.5,axis=0)[:,[0,2]],axis=0),axis=1)]*60 for j in(7,8)],1).max(1)
        for k in range(20,m-85,3):
            if dh[k]>.3 or dh[k]>dh[max(0,k-9):k+10].min()+1e-9: continue
            z=slice(k,k+80); u=(P[k,0]-Q[k,0])*[1,0,1]; u/=np.linalg.norm(u)+1e-6; back=float((P[z,0]-P[k,0])@u @ np.eye(80)[-1]) if 0 else float(((P[z,0]-P[k,0])@u).max()); h=P[z,15,1]-fl
            if h.min()<.95 or back<.45: continue
            # 上身晃動：水平的上身傾斜向量路徑長
            path=np.linalg.norm(np.diff(tr[z][:,[0,2]],axis=0),axis=1).sum(); low=np.percentile(hd[z],60); st=(av[z]>1).mean(); oq=np.linalg.norm(np.diff(gf(Q[z][:,[20,21]]-Q[z][:,[9]],1,axis=0),axis=0),axis=2).max()*60
            o.append((round(float(path*1.2+back*.8+low*1.5+tilt[z].max()/40+hv[k:k+15].max()*.2-oq*.05),2),i,w,round(k/60,2),'路',round(float(path),2),'退',round(back,2),'手離頭',round(float(low),2),'最大傾',round(float(tilt[z].max())),'頭速',round(float(hv[k:k+15].max()),1),'最低頭',round(float(h.min()),2)))
    return o
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    A.sort(reverse=True); seen=set(); k=0
    for x in A:
        if x[1] in seen: continue
        seen.add(x[1]); print(*x); k+=1
        if k>34: break
