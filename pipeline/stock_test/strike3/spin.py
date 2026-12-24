# 全部片段找：骨盆短時間轉一整圈（轉身踢、轉身肘、轉身拳）＋跳起來膝蓋高（飛膝）
from sm import *; import os,json; from multiprocessing import Pool
def one(i):
    o=[]
    try: Z=two(i)
    except Exception as e: return [('err',i,repr(e)[:60])]
    fl=np.percentile(np.r_[Z[0][1][:,[7,8],1],Z[1][1][:,[7,8],1]],5)-.08
    for w in (0,1):
        X=Z[w][1]; Y=Z[1-w][1]; n=len(X)
        if n<60: continue
        pv=X[:,1]-X[:,2]; y=np.unwrap(np.arctan2(-pv[:,2],pv[:,0])); k=54; h=np.hypot(*(X[:,0]-Y[:,0])[:,[0,2]].T)
        d=y[k:]-y[:-k]; j=0
        while j<len(d):
            if abs(d[j])>4.0 and X[j:j+k,0,1].min()-fl>.7:
                e=j+int(np.argmax(np.abs(d[j:j+60]))); s=slice(e,e+k)
                foot=[np.linalg.norm(X[s,f]-Y[s,b],axis=1).min() for f in(7,8,10,11) for b in(3,9,15)]
                elb=min(np.linalg.norm(X[s,f]-Y[s,15],axis=1).min() for f in(18,19)); hnd=min(np.linalg.norm(X[s,f]-Y[s,15],axis=1).min() for f in(20,21))
                o.append(('spin',i,w,round(e/60,2),int(np.degrees(d[e])),round(h[s].min(),2),round(max(X[s,7,1].max(),X[s,8,1].max())-fl,2),round(min(foot),2),round(elb,2),round(hnd,2))); j=e+90
            else: j+=1
        low=np.minimum(np.minimum(X[:,7,1],X[:,10,1]+.05),np.minimum(X[:,8,1],X[:,11,1]+.05))-fl; kn=np.maximum(X[:,4,1],X[:,5,1])-X[:,0,1]
        j=0
        while j<n:
            if low[j]>.20 and kn[max(0,j-12):j+12].max()>-.05 and X[j,0,1]-fl>1.0: 
                s=slice(max(0,j-15),j+25); kd=min(np.linalg.norm(X[s,f]-Y[s,b],axis=1).min() for f in(4,5) for b in(0,3,9,15)); o.append(('jump',i,w,round(j/60,2),round(low[s].max(),2),round(kn[s].max(),2),round(h[s].min(),2),round(kd,2))); j+=90
            else: j+=1
    return o
if __name__=='__main__':
    L=sorted(p[:-4] for p in os.listdir('/tmp/w/dl/m')); 
    with Pool(4) as p: R=[x for r in p.imap_unordered(one,L,8) for x in r]
    json.dump(R,open('/tmp/w/spin.json','w')); print(len(L),{k:sum(x[0]==k for x in R) for k in('spin','jump','err')})
    print('\n'.join(map(str,sorted([x for x in R if x[0]=='spin' and x[5]<1.6],key=lambda x:min(x[7],x[8]))[:70])))
    print('\n'.join(map(str,sorted([x for x in R if x[0]=='jump'],key=lambda x:x[7])[:40])))
