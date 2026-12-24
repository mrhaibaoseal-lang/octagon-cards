from sm import *; import json,glob,os
from multiprocessing import Pool
def f(i):
    try: R=two(i)
    except Exception: return []
    o=[]
    for w in(0,1):
        P,Q=R[w][1],R[1-w][1]; m=min(len(P),len(Q)); fl=np.percentile(P[:m,[7,8],1],3)-.08; h=P[:m,15,1]-fl; hq=Q[:m,15,1]-fl; k=20
        while k<m:
            if h[k]<.6 and h[max(0,k-90):k].max()>1.25:
                a=k-90 if k>90 else 0; st=a+int(np.where(h[a:k]>1.25)[0][-1]); v=-(h[k]-h[st])/(max(1,k-st)/60); gap=np.linalg.norm((P[k,0]-Q[k,0])*[1,0,1]); e=min(m,k+90)
                o.append((i,w,round(st/60,2),round(k/60,2),round(v,2),round(float(gap),2),round(float(h[k:e].min()),2),round(float(hq[st:e].min()),2),round(m/60,1)))
                k+=120
            k+=1
    return o
if __name__=='__main__':
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')],8) for x in r]
    A=[a for a in A if a[7]>1.1]; A.sort(key=lambda a:-a[4]); print(len(A))
    for a in A[:45]: print(*a,'|',open(f'/tmp/w/dl/an/annots/{a[0]}.txt').readline()[:150].strip())
