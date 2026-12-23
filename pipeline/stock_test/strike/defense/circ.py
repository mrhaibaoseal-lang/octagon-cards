# 繞步候選：L/R 各列，不同片段
import find2,glob,os; from multiprocessing import Pool
from sm import *
from scipy.ndimage import gaussian_filter1d as gf
def f(i):
    try: R=two(i)
    except Exception: return []
    X=[r[1] for r in R]; m=min(map(len,X)); X=[x[:m] for x in X]; o=[]
    if m<900: return o
    fl=np.percentile(np.r_[X[0][:,[7,8],1].ravel(),X[1][:,[7,8],1].ravel()],3)-.08
    d=gf(X[1][:,0]-X[0][:,0],8,axis=0); th=np.unwrap(np.arctan2(d[:,2],d[:,0])); gap=np.hypot(d[:,0],d[:,2])
    hs=[np.stack([np.r_[0,np.linalg.norm(np.diff(gf(x[:,h]-x[:,9],1,axis=0),axis=0),axis=1)]*60 for h in(20,21)],1).max(1) for x in X]
    gd=[np.linalg.norm(x[:,[20,21]]-x[:,[15]],axis=2).mean(1) for x in X]; ank=np.max([x[:,j,1]-fl for x in X for j in(7,8)],0)
    # 誰在走：各自的側向位移
    for W in(110,150):
      for a in range(30,m-W-30,8):
        z=slice(a,a+W); r=th[a+W]-th[a]; mo=np.abs(np.diff(th[z][::10])); 
        if abs(r)<.35 or gap[z].min()<.85 or gap[z].max()>2.3 or ank[z].max()>.33: continue
        gv=max(gd[0][z].max(),gd[1][z].max()); v=max(np.percentile(hs[0][z],92),np.percentile(hs[1][z],92)); up=min((x[z,15,1]-fl).min() for x in X)
        if gv>.6 or up<1.2: continue
        mv=[np.linalg.norm((x[a+W,0]-x[a,0])[[0,2]]) for x in X]
        o.append((round(float(abs(r)*1.5-v*.25-gv*1.5),2),i,round(a/60,2),'LR'[int(r<0)],round(np.degrees(r)),round(float(v),1),round(float(gv),2),round(float(gap[z].mean()),2),np.round(mv,2).tolist(),W))
    return o
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')]; I=[i for i in I if i.isdigit() and 1556<int(i)<1895]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    for s in 'LR':
        n={}; L=sorted([x for x in A if x[3]==s],reverse=True); print(s,len(L)); k=0
        for x in L:
            if any(abs(x[2]-t)<1.5 for t in n.get(x[1],[])): continue
            n.setdefault(x[1],[]).append(x[2]); print(*x); k+=1
            if k>16: break
