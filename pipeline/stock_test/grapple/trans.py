import numpy as np,glob
Z={p[2:-9]:np.load(p) for p in sorted(glob.glob('d_*_mma4.npz'))}
def loc(z):
    J=np.concatenate([z['0_joints'][:,:24],z['1_joints'][:,:24]],1).astype(float); c=J[:,[0,24]].mean(1); d=J[:,24]-J[:,0]; a=np.arctan2(d[:,1],d[:,0]); R=np.stack([np.stack([np.cos(a),np.sin(a)],1),np.stack([-np.sin(a),np.cos(a)],1)],1); P=J.copy(); P[...,:2]=np.einsum('nij,nkj->nki',R,J[...,:2]-c[:,None,:2]); P[...,2]-=P[...,2].min(1)[:,None]; return P
L={k:loc(z) for k,z in Z.items()}
print({k:len(v) for k,v in L.items()})
def swap(P): Q=np.concatenate([P[:,24:],P[:,:24]],1).copy(); Q[...,:2]*=-1; return Q
for tgt,rng in(('022',range(0,9)),('010',range(0,8))):
    for sw in(0,1):
        R=[]
        for k,P in L.items():
            if k==tgt: continue
            Q=swap(P) if sw else P
            for s in rng:
                d=np.linalg.norm(Q-L[tgt][s],axis=2).mean(1)
                for i in np.argsort(d)[:3]: R.append((round(d[i]*100,1),k,int(i),s))
        print(tgt,'交換' if sw else '同色',sorted(R)[:8])
print('--- 落地後接哪裡')
import glob
A={p[2:-4]:np.load(p) for p in sorted(glob.glob('d_*.npz'))}
LL={k:loc(z) for k,z in A.items()}
T=LL['010_mma4']
for sw in(0,1):
    R=[]
    for k,P in LL.items():
        if k=='010_mma4': continue
        Q=swap(P) if sw else P; low=np.minimum(Q[:,0,2],Q[:,24,2])<.5
        for s in range(13,24):
            d=np.linalg.norm(Q-T[s],axis=2).mean(1)+(~low)*9
            i=int(d.argmin()); R.append((round(float(d[i]*100),1),k,i,s))
    print('交換' if sw else '同色',sorted(R)[:10])
# 地面上兩人都低、又靠近的連續片段
for k,P in LL.items():
    h=np.minimum(P[:,0,2],P[:,24,2]); dd=np.linalg.norm(P[:,0]-P[:,24],axis=1); ok=(h<.45)&(dd<.9)
    st=None
    for i,o in enumerate(list(ok)+[False]):
        if o and st is None: st=i
        if not o and st is not None:
            if i-st>8: print(k,st,i,'格',round((i-st)/20,1),'秒')
            st=None
