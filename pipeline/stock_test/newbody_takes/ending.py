"""收尾修順：結尾手腳還在動就突然定住的招，最後 0.2 秒放慢成 0.4 秒停下來；高踢開頭頭頓一下抹平。python3 ending.py 動作檔 輸出 招..."""
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G1
A=json.load(open(sys.argv[1])); NB=len(A['bones']); B=[b.replace('mixamorig','') for b in A['bones']]
for k in sys.argv[3:]:
    D=A['takes'][k]; n=D['n']; L=12; s=np.arange(1,2*L+1)/(2*L); x=np.r_[np.arange(n-L),n-1-L+L*(2*s-s*s)]; a=np.minimum(x.astype(int),n-2); z=x-a
    def rs(v,w,quat=False,nd=4):
        v=np.array(v,float).reshape(n,-1,w); p,q=v[a],v[a+1]
        if quat: q=q*np.where((p*q).sum(-1,keepdims=True)<0,-1,1)
        r=p*(1-z)[:,None,None]+q*z[:,None,None]
        if quat: r*=1e4/np.linalg.norm(r,axis=-1,keepdims=True); return np.round(r).astype(int).reshape(-1).tolist()
        return r.round(nd).reshape(-1).tolist()
    for f in D['f']:
        f['q']=rs(f['q'],4,True); f['p']=rs(f['p'],3)
        for e in f:
            if e not in('q','p') and isinstance(f[e],list) and len(f[e])%n==0 and f[e]: f[e]=rs(f[e],1,nd=2)
    for e in('mx','mz'):
        if e in D: D[e]=rs(D[e],1)
    D['n']=len(x); print(k,n,'→',D['n'],[e for e in D if isinstance(D[e],list) and len(D[e])==n],[e for e in D['f'][0]])
F=A['takes']['high_m']['f'][0]; q=np.array(F['q'],float).reshape(-1,NB,4); w=np.zeros(len(q)); w[1:18]=np.sin(np.pi*np.arange(1,18)/18)**.5
for b in('Spine','Spine1','Spine2','Neck','Head'):
    c=B.index(b); q[:,c]+=(G1(q[:,c],2.5,axis=0,mode='nearest')-q[:,c])*w[:,None]; q[:,c]*=1e4/np.linalg.norm(q[:,c],axis=1)[:,None]
F['q']=np.round(q).astype(int).reshape(-1).tolist(); json.dump(A,open(sys.argv[2],'w'))
