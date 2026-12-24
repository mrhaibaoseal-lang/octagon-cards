# 轉身肘：邊轉身、手肘（不是拳頭）掃到對手頭
from sm import *; import os; from multiprocessing import Pool
def one(i):
    o=[]; Z=two(i)
    for w in(0,1):
        X=Z[w][1]; Y=Z[1-w][1]; n=len(X)
        if n<60: continue
        for nm,(a,b) in (('hip',(1,2)),('sho',(16,17))):
            pv=X[:,a]-X[:,b]; y=np.unwrap(np.arctan2(-pv[:,2],pv[:,0])); hd=Y[:,15]
            if nm=='hip': yh=y
            else: ys=y
        d=(hd-X[:,0])[:,[0,2]]; dist=np.linalg.norm(d,axis=1)
        for s,e,h in(('L',18,20),('R',19,21)):
            de=np.linalg.norm(X[:,e]-hd,axis=1); mid=np.linalg.norm((X[:,e]*.6+X[:,h]*.4)-hd,axis=1); m=np.minimum(de,mid); j=20
            while j<n-10:
                if m[j]<.42 and m[j]==m[max(0,j-10):j+10].min():
                    t=ys[min(n-1,j+4)]-ys[max(0,j-36)]; v=np.linalg.norm(X[j,e]-X[j-3,e])*20-0
                    if abs(t)>1.9 and v>1.5: o.append((i,w,s,round(j/60,2),int(np.degrees(t)),round(float(v),1),round(float(m[j]),2),round(float(np.linalg.norm(X[j,h]-hd[j])),2),round(float(dist[j]),2)))
                j+=1
    return o
if __name__=='__main__':
    L=sorted(p[:-4] for p in os.listdir('/tmp/w/dl/m'))
    with Pool(4) as p: R=[x for r in p.imap_unordered(one,L,8) for x in r]
    print(len(R)); print('\n'.join(map(str,sorted(R,key=lambda x:-abs(x[4])*x[5])[:40])))
