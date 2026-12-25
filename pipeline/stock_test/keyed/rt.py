"""把超過真人範圍的腿、腰拉回來：python3 rt.py 段 秒數上限 誰:哪些欄位:t0:t1 …
例：python3 rt.py tap 40 0:KL,FL,KR,FR,P,Pd:.1:1.0
每個關鍵格各自微調。只看骨架（不算外皮），所以很快；互相重疊用膠囊量，只罰比原本更深的。結果接在段的檔尾，再用 run.py c、romk.py、check.cjs 驗。"""
import os,sys,time,copy,importlib,json,numpy as np
os.environ['OPENBLAS_NUM_THREADS']='1'
from multiprocessing import Pool
from kf import *; from cage import adj; from scipy.spatial.transform import Rotation as Q
D_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../newbody_takes'); av,sys.argv=sys.argv,['x','-']; sys.path.insert(0,D_); import rom; sys.argv=av
name=sys.argv[1]; LIM=float(sys.argv[2]); m=importlib.import_module(name); SRC=os.environ.get('SRC','/home/user/groundpub'); rig=Rig(os.environ.get('BODY',SRC+'/bold.glb'),json.load(open(SRC+'/takes.json'))['bones'])
FA=float(os.environ.get('FA',.14)); AMP={'K':[.9,.9,.9],'F':[FA,min(FA,.10),FA],'P':[.07,.07,.07],'Pd':[0,14,0],'C':[0,12,0]}
if os.environ.get('YAW'): AMP['Pd']=[float(os.environ['YAW']),14,0]
V=[]; W=[]
for a in sys.argv[3:]:
    w,fs,t0,t1=a.split(':'); w=int(w); t0,t1=float(t0),float(t1); W.append((t0,t1))
    for f in fs.split(','):
        amp=AMP[f] if f in AMP else AMP[f[0]]
        for k in m.K[w][f]:
            if not t0-1e-6<=k[0]<=t1+1e-6: continue
            for j,r in enumerate(amp):
                if r==0 or f[0]=='F' and j==1 and k[1][1]<.105: continue # 踩在地上的腳不離地
                V.append((w,f,k[0],j,r))
        any(v[:2]==(w,f) for v in V) or print(w,f,'窗內沒有關鍵格')
N=len(V); T0,T1=max(0,min(a for a,_ in W)-.15),min(m.T,max(b for _,b in W)+.15); TS=np.arange(T0,T1+.001,max(1/30,(T1-T0)/22))
Z=np.array([[0,0,1.],[0,1,0],[1,0,0]]); BN=('Hips','Spine2','Head','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot')
UP={b:Q.from_matrix(Z@rig.A[b].T).as_quat() for b in BN}; B=list(UP)+['Spine','Spine1']+[s+n for s in('Left','Right') for n in('Arm','ForeArm','Hand')]
SEG=[(s+a,s+b,r) for s in('Left','Right') for a,b,r in(('UpLeg','Leg',.075),('Leg','Foot',.05),('Foot','ToeBase',.04))]+[('Hips','Spine2',.12),('Neck','Head',.09)]
FULL='FULL' in os.environ # 連手臂一起算（慢），腿和手臂靠很近的段用
if FULL: SEG+=[(s+a,s+b,r) for s in('Left','Right') for a,b,r in(('Arm','ForeArm',.045),('ForeArm','Hand',.04),('Hand','HandMiddle1',.04))]
U=np.linspace(0,1,6)
def tw(x):
    o={}
    for (w,f,t,j,r),v in zip(V,x): o.setdefault((w,f,t),{})[j]=round(float(v*r),3)
    return [(w,f,t,t,d) for (w,f,t),d in o.items()]
def pose(x): K=adj(m.K,tw(x)); return [solve(rig,K,t,body_only=not FULL) for t in TS]
def ov(O): # 兩人之間、自己腿和軀幹的膠囊重疊
    X=np.array([[[o[i]['p'][[rig.i[a],rig.i[b]]]*S_ for a,b,_ in SEG] for i in(0,1)] for o in O]); P=X[...,0,:][...,None,:]+(X[...,1,:]-X[...,0,:])[...,None,:]*U[:,None]; r=np.array([s[2] for s in SEG]); out=[]
    for i,j in((0,1),(0,0),(1,1)):
        d=np.sqrt(((P[:,i][:,:,None,:,None]-P[:,j][:,None,:,None,:])**2).sum(-1)).min((-1,-2)); q=np.maximum(0,r[:,None]+r-d)
        if i==j: q=q*np.array([[a<3<=b<6 for b in range(len(SEG))] for a in range(len(SEG))]) # 自己只看左腿碰右腿
        out.append(q)
    return np.stack(out)
def feat(O):
    e=0; D={}
    for i in(0,1):
        f=dict(q=np.concatenate([Q.from_matrix(np.array([o[i]['R'][rig.i[b]] for b in B])).as_quat().ravel() for o in O]),p=np.concatenate([(o[i]['p'][[rig.i[b] for b in B]]*S_).ravel() for o in O]))
        for a,v in rom.angles(dict(n=len(O),f=[f]),0,B,UP).items():
            if a[0]=='_' or '臂' in a or '肘' in a or '頭' in a: continue
            x=rom.LIM[a.lstrip('左右')][1]; e+=np.maximum(0,v-x*.95).sum(); v.max()>x and D.__setitem__('紅藍'[i]+a,round(float(v.max())))
    return e,D
def base():
    O=pose(np.zeros(N)); return ov(O),np.array([[o[i]['p'] for i in(0,1)] for o in O])
def cost(x,verb=False):
    O=pose(x); e,D=feat(O); q=ov(O); worse=np.maximum(0,q-np.maximum(Q0,.012)); X=np.array([[o[i]['p'] for i in(0,1)] for o in O]); dv=X-X0
    ac=np.linalg.norm(np.diff(X,2,axis=0),axis=-1).max(-1); a0=np.linalg.norm(np.diff(X0,2,axis=0),axis=-1).max(-1); miss=sum(max(0,v-m0.get((n,i,k),0)-.01) for n,o in enumerate(O) for i in(0,1) for k,v in o[i]['miss'].items()) # 腿構不到
    low=np.maximum(0,.03-X[...,1]*S_[1]-np.maximum(0,.03-X0[...,1]*S_[1])).sum()
    s=e*1.0+worse.sum()*180+np.maximum(0,ac-np.maximum(a0,.02)).sum()*400+miss*150+low*150+np.linalg.norm(dv,axis=-1).mean()*400+.4*float((x**2).sum())
    return (s,D,round(float(worse.max()*100),1),round(float(miss*100))) if verb else s
Q0,X0=base(); m0={(n,i,k):v for n,o in enumerate(pose(np.zeros(N))) for i in(0,1) for k,v in o[i]['miss'].items()}
if __name__=='__main__':
    t=time.time(); rg=np.random.default_rng(1); b=np.zeros(N); s,*r=cost(b,1); print(name,'變數',N,'原本',round(s),*r,flush=True)
    with Pool(int(os.environ.get('J',2))) as P:
        lam=24; mu=10; w=np.log(mu+.5)-np.log(np.arange(1,mu+1)); w/=w.sum(); me=1/(w**2).sum(); cs=(me+2)/(N+me+5); ds=1+cs; cc=4/(N+4); c1=2/((N+1.3)**2+me); cm=max(min(1-c1,2*(me-2+1/me)/((N+2)**2+me)),.02); xn=N**.5; x=b.copy(); C=np.eye(N); pc=np.zeros(N); ps=np.zeros(N); sg=.15; n=0
        while time.time()-t<LIM:
            if n%5==0: ev,E=np.linalg.eigh(C); d=np.sqrt(np.maximum(ev,1e-10))
            X=np.clip(x+sg*(rg.normal(size=(lam,N))*d)@E.T,-1,1); R=np.array(P.map(cost,list(X),chunksize=3)); o=np.argsort(R); n+=1
            if R[o[0]]<s: s,b=R[o[0]],X[o[0]]
            Y=(X[o[:mu]]-x)/sg; y=w@Y; x=x+sg*y; ps=(1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(E@((E.T@y)/d)); sg*=np.exp((cs/ds)*(np.linalg.norm(ps)/xn-1)); pc=(1-cc)*pc+np.sqrt(cc*(2-cc)*me)*y; C=(1-c1-cm)*C+c1*np.outer(pc,pc)+cm*(Y.T*w)@Y
    s,*r=cost(b,1); print(name,'輪數',n,'後來',round(s),*r); src=open(name+'.py').read()
    if 'import adj' not in src: src=src.rstrip()+'\nfrom cage import adj'
    open(name+'.py','w').write(src.rstrip()+'\n# 關節拉回真人範圍（rt.py）\nK=adj(K,'+repr(tw(b))+')\n')
