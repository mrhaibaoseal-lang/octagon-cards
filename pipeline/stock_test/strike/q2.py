from sm import *; import json,glob,os
from kick import segd
from multiprocessing import Pool
A=json.load(open('/tmp/w/kicks.json'))
def mid(x):
    R=two(x['i']); P,Q=R[x['w']][1],R[1-x['w']][1]; e=int(x['t']*60); s=0 if x['s']=='L' else 1; a,k=(7,4) if s==0 else (8,5); best=(9,0)
    for f in range(max(0,e-8),min(len(P),len(Q),e+10)):
        # 小腿下半段到脊椎
        for u in(.6,.8,1.):
            p=P[f,k]*(1-u)+P[f,a]*u; d=min(segd(p[None],Q[f:f+1,y],Q[f:f+1,z])[0] for y,z in((0,3),(3,6),(6,9)))
            arm=min(segd(p[None],Q[f:f+1,y],Q[f:f+1,z])[0] for y,z in((16,18),(18,20),(17,19),(19,21)))
            if d<best[0]: best=(round(float(d),2),round(f/60,2),round(float(arm),2),round(float(p[1]-min(P[:,7,1].min(),P[:,8,1].min())+.0),2))
    return best,x
def fall(i):
    try: R=two(i)
    except Exception: return []
    o=[]
    for w in(0,1):
        P,Q=R[w][1],R[1-w][1]; m=min(len(P),len(Q)); fl=np.percentile(P[:m,[7,8],1],3)-.08; h=P[:m,15,1]-fl; hp=P[:m,0,1]-fl; low=(h<.42)&(hp<.42)
        k=30
        while k<m-12:
            if low[k:k+12].all() and h[max(0,k-90):k].max()>1.3:
                a=max(0,k-90); st=a+int(np.where(h[a:k]>1.3)[0][-1]); z=slice(max(0,st-45),st+8); d=min(np.linalg.norm(Q[z,j]-P[z,15],axis=1).min() for j in(20,21)); v=max(np.linalg.norm(np.diff(Q[z,j]-Q[z,9],axis=0),axis=1).max()*60 for j in(20,21))
                fd=P[st+0,15]-P[st,0]; bk=(P[k,15]-P[k,0]); ch=np.cross(P[st,1]-P[st,2],[0,1,0]); ch/=np.linalg.norm(ch)
                o.append((round((k-st)/60,2),i,w,round(st/60,2),round(float(d),2),round(float(v),1),round(float(bk@ch),2),round(float(Q[st:k+12,15,1].min()-fl),2),round(m/60,1))); k+=100
            k+=1
    return o
if __name__=='__main__':
    with Pool(4) as p:
        L=[r for r in p.map(mid,[x for x in A if .75<x['h']<1.4 and x['v']>5.5 and x['j']<.13 and x['side']>.5 and len(x['i'])==4],32) if r[0][0]<.24]
        L.sort(key=lambda r:r[0][0]*4-r[1]['v']*.1); print('mid'); [print(*b,*[x[c] for c in('i','w','s','t','v','h','side','g')]) for b,x in L[:26]]
        F=[x for r in p.imap_unordered(fall,[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')],8) for x in r if x[4]<.4 and x[7]>.9]; F.sort(key=lambda x:x[0]-.05*x[5]); print('fall 秒 i w 起 手頭距 手速 朝(負=仰)'); [print(*x,'|',open(f'/tmp/w/dl/an/annots/{x[1]}.txt').readline()[:110].strip()) for x in F[:30]]
