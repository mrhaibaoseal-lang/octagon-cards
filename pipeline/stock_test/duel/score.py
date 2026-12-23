from sm import *; import glob,os,json,sys
from multiprocessing import Pool
H=json.load(open('../hit.json')); T={h[0].split('/')[1][:-4]:h[1] for h in H}
def f(i):
    try:
        (Ga,A),(Gb,B)=two(i)
    except Exception as e: return None
    n=len(A)
    if n<150: return None
    ev=[]; sp=lambda x:np.r_[0,np.linalg.norm(np.diff(x,axis=0),axis=1)]*60
    for w,(P,Q,GQ) in enumerate(((A,B,Gb),(B,A,Ga))):
        for h in(20,21):
            v=sp(P[:,h]-P[:,9]); tip=P[:,h]; hd=Q[:,15]+GQ[:,15]@np.array([0,.06,.05]); d=np.linalg.norm(tip-hd,axis=1); m=np.linalg.norm(tip-Q[:,9],axis=1)
            k=0
            while k<n:
                j=slice(k,min(n,k+18)); a=k+int(np.argmin(d[j])); vm=v[max(0,a-12):a+3].max()
                if d[a]<.36 and vm>3.5 and (not ev or ev[-1][0]<a-12 or ev[-1][1]!=w): ev.append((a,w,h,round(float(d[a]),2),round(float(vm),1),round(float(sp(Q[:,15])[a:a+15].max()),1)))
                k+=18
    ev.sort(); jit=max(np.linalg.norm(np.diff(X,2,axis=0),axis=2).max() for X in(A,B))
    # 最佳 12 秒窗
    t=np.array([e[0] for e in ev]) if ev else np.array([]); best=max(((int(((t>=s)&(t<s+720)).sum()),s) for s in range(0,max(1,n-300),60)),default=(0,0))
    mv=np.linalg.norm(np.diff(((A[:,0]+B[:,0])/2)[::30],axis=0),axis=1).sum()/n*60; both=len({e[1] for e in ev if best[1]<=e[0]<best[1]+720})
    vm=np.mean([e[4] for e in ev]) if ev else 0; hs=np.mean([e[5] for e in ev]) if ev else 0
    return (best[0],both,i,n/60,best[1]/60,round(float(vm),1),round(float(hs),1),round(float(mv),2),round(float(jit),3))
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('../dl/m/*.pkl')]
    with Pool(4) as p: R=[r for r in p.imap_unordered(f,I,8) if r]
    R.sort(reverse=True); print('打中數 雙方 編號 秒 起點 拳速 頭速 移動 抖動'); [print(*r[:3],*[round(x,2) for x in r[3:]],T[r[2]][:70]) for r in R[:32]]; json.dump(R,open('../score.json','w'))
