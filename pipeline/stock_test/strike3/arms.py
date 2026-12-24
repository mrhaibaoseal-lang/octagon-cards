from sm import *; import os; from multiprocessing import Pool
def one(i):
    o=[]; Z=two(i); fl=min(np.percentile(X[:,[7,8],1],3) for G,X in Z)-.08
    for w in(0,1):
        X=Z[w][1]; Y=Z[1-w][1]; n=len(X); sp=X[:,0,1]-fl
        up=np.minimum(X[:,20,1],X[:,21,1])-X[:,15,1]; one_=np.maximum(X[:,20,1],X[:,21,1])-X[:,15,1]
        ok=(up>.02)&(sp>.75); run=0;best=(0,0)
        for j in range(n):
            run=run+1 if ok[j] else 0
            if run>best[0]: best=(run,j)
        if best[0]>25: j=best[1]-best[0]//2; o.append(('both',i,w,round(best[0]/60,2),round((best[1]-best[0])/60,2),round(float(up[best[1]-best[0]//2]),2),round(n/60,1),round(float(np.linalg.norm(X[j,0]-Y[j,0])),2)))
        # 轉身＋手打頭（轉身拳／肘）
        pv=X[:,16]-X[:,17]; y=np.unwrap(np.arctan2(-pv[:,2],pv[:,0]))
        for s,e,h in(('L',18,20),('R',19,21)):
            m=np.linalg.norm(X[:,h]-Y[:,15],axis=1); m2=np.linalg.norm(X[:,e]-Y[:,15],axis=1); mm=np.minimum(m,m2)
            for j in range(45,n-25):
                if mm[j]<.5 and mm[j]==mm[j-15:j+15].min():
                    # 往同方向連續轉
                    t=y[j+6]-y[j-42]; bk=((Y[j-24:j,0]-X[j-24:j,0])*np.stack([np.cos(y[j-24:j]+0),0*y[j-24:j],-np.sin(y[j-24:j])],1)).sum(1)
                    if abs(t)>2.8 and sp[j]>.7: o.append(('sp',i,w,s,round(j/60,2),int(np.degrees(t)),round(float(m[j]),2),round(float(m2[j]),2)))
    return o
if __name__=='__main__':
    L=sorted(p[:-4] for p in os.listdir('/tmp/w/dl/m'))
    with Pool(4) as p: R=[x for r in p.imap_unordered(one,L,8) for x in r]
    for x in sorted([x for x in R if x[0]=='both'],key=lambda x:-x[3])[:30]: print(x)
    for x in sorted([x for x in R if x[0]=='sp'],key=lambda x:-abs(x[5]))[:40]: print(x)
