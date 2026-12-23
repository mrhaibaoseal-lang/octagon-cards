# 找踢擊：腳相對骨盆快、離地高，腳/小腿靠近對手
from sm import *; import os,json,glob
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d as gf
def segd(p,a,b):
    ab=b-a; t=np.clip(((p-a)*ab).sum(1)/((ab*ab).sum(1)+1e-9),0,1); return np.linalg.norm(p-(a+ab*t[:,None]),axis=1)
def f(i):
    try: R=two(i)
    except Exception: return []
    out=[]
    for w in(0,1):
        P,Q=R[w][1],R[1-w][1]; n=len(P); m=min(n,len(Q)); P=P[:m];Q=Q[:m]
        if m<90: continue
        fl=np.percentile(np.r_[P[:,[7,8],1].ravel(),Q[:,[7,8],1].ravel()],3)-.08
        fwd=(Q[:,0]-P[:,0])*[1,0,1]; gap=np.linalg.norm(fwd,axis=1); fwd/=np.maximum(gap,.05)[:,None]
        for s,(h,k,a,t) in enumerate(((1,4,7,10),(2,5,8,11))):
            v=np.linalg.norm(np.gradient(gf(P[:,a]-P[:,0],1,axis=0),axis=0),axis=1)*60
            tip=(P[:,a]+P[:,t])/2; ht=tip[:,1]-fl
            D={}
            D['leg']=np.min([segd(tip,Q[:,x],Q[:,y]) for x,y in((1,4),(4,7),(2,5),(5,8))],0)
            D['body']=np.minimum(segd(tip,Q[:,0],Q[:,9]),np.min([segd(tip,Q[:,x],Q[:,y]) for x,y in((16,18),(18,20),(17,19),(19,21))],0))
            D['head']=np.linalg.norm(tip-Q[:,15]-[0,.06,0],axis=1)
            ex=np.linalg.norm(P[:,a]-P[:,h],axis=1)
            r=np.cross(fwd,[0,1,0])
            for c in range(24,m-30):
                if v[c]<4.5 or v[c]<v[c-15:c+16].max(): continue
                z=slice(c-2,c+14); b={k2:(float(D[k2][z].min()),c-2+int(D[k2][z].argmin())) for k2 in D}
                best=min(b,key=lambda q:b[q][0]); d,e=b[best]
                # 掃踢 vs 前踢：命中前速度方向側向比例
                vel=(P[e,a]-P[max(0,e-5),a])-(P[e,0]-P[max(0,e-5),0]); vel=vel/(np.linalg.norm(vel)+1e-6); side=abs(float(vel@r[e])); up=float(vel[1])
                hd=P[:,[20,21]]; guard=np.linalg.norm(hd[max(0,e-20):e+5]-P[max(0,e-20):e+5,15][:,None],axis=2).mean()
                jump=(np.minimum(P[c-12:c+13,7,1],P[c-12:c+13,8,1]).max()-fl-.08)
                kb=float(((Q[min(m-1,e+18),15]-Q[e,15])@fwd[e])); low=float(Q[e:min(m,e+90),15,1].min()-fl)
                out.append(dict(i=i,w=w,s='LR'[s],t=round(e/60,2),v=round(float(v[c]),1),h=round(float(ht[e]),2),z=best,d=round(d,2),side=round(side,2),up=round(up,2),gap=round(float(gap[e]),2),ex=round(float(ex[e]),2),g=round(float(guard),2),j=round(float(jump),2),kb=round(kb,2),low=round(low,2),n=round(m/60,1)))
    return out
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    json.dump(A,open('/tmp/w/kicks.json','w')); print(len(A))
