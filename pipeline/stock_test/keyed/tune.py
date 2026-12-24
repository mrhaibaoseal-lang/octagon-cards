"""小幅度找一組比較不互穿的姿勢：python3 tune.py 段 時間,… 秒數上限 ‹誰:欄位:t0:t1:哪幾項:幅度›…
欄位 P/C/H/FL… 哪幾項是數值序號；手用 HL.p（落點方向）HL.g（間隙）HL.e（手肘方向）HL.a（沿骨比例）"""
import os,sys,copy,time,importlib,json
from multiprocessing import Pool
from kf import *
name=sys.argv[1]; TS=[float(x) for x in sys.argv[2].split(',')]; LIM=float(sys.argv[3]); SP=[]
for a in sys.argv[4:]:
    w,f,t0,t1,ix,r=a.split(':'); SP.append((int(w),f,float(t0),float(t1),[int(i) for i in ix.split(',')],float(r)))
m=importlib.import_module(name); SRC=os.environ.get('SRC','/home/user/groundpub'); BD=os.environ.get('BODY',SRC+'/bold.glb').split(','); rig=[Rig(b,json.load(open(SRC+'/takes.json'))['bones']) for b in BD]; RG=pair(rig if len(rig)>1 else rig[0]); rig=RG[0]; N=sum(len(s[4]) for s in SP)
from cage import adj
def tw(x):
    c=0; o=[]
    for w,f,t0,t1,ix,r in SP: o.append((w,f,t0,t1,{z:round(float(x[c+j]*r),4) for j,z in enumerate(ix)})); c+=len(ix)
    return o
app=lambda x:adj(m.K,tw(x))
from scipy.spatial import cKDTree
for g in RG:
    g.hand=np.char.find(g.dom.astype(str),'Hand')>=0; g.body=np.array([any(x in q for x in('Hips','Spine','Neck','Head','Leg')) and 'Hand' not in q for q in g.dom.astype(str)])
    g.TV=np.where(np.isin(g.dom,('Spine1','Spine2','Hips','Spine')))[0][::45]; g.KA=np.where(~g.hand)[0][::3]; g.KB=np.where(g.body)[0][::3]; g.HV=np.where(g.dom=='Head')[0][::60 if os.environ.get('EXACT') else 25]
    q=np.round(g.V/.016).astype(int); _,k,iv=np.unique(np.c_[q,np.unique(g.part,return_inverse=True)[1]],axis=0,return_index=True,return_inverse=True); f=k[iv.ravel()][g.F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; f=np.unique(f,axis=0) # 併成 1.6 公分一格，繞數快很多
    g.fw=f[~g.hand[f[:,0]]]
    g.thr=[float(np.mean([g.skin('LeftUpLeg',al,d) for d in((1,0,0),(-1,0,0),(0,0,1),(0,0,-1))])) for al in(.15,.3,.5,.7,.9)]
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.stack([np.bincount(F.ravel(),np.repeat(n[:,c],3),len(V)) for c in range(3)],1); return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
SGN=None
def sdist(X,T,V,N):
    d,i=T.query(X,k=5); v=((X[:,None]-V[i])*N[i]).sum(2).mean(1); return np.where((v<0)&(d[:,0]<.085),-d[:,0],d[:,0])
def fast(O):
    M=[RG[i].mesh(o['p'],o['R']) for i,o in enumerate(O)]; G=[]; r=[]; s=0
    for g,V in zip(RG,M):
        N=normals(V,g.F); G.append(tuple((cKDTree(V[q]),V[q],N[q]) for q in (g.KA,g.KB)))
    for i,o in enumerate(O):
        for sd,z in(('Left','左'),('Right','右')):
            for n,a,b,st in(('上臂','Arm','ForeArm',.6),('前臂','ForeArm','Hand',0),('手','Hand','HandMiddle1',0),('大腿','UpLeg','Leg',.3),('小腿','Leg','Foot',0)):
                P,Q=[o['p'][rig.i[sd+x]]*g.S for x in(a,b)]
                for who in(i,1-i):
                    if who==i and n in('大腿','小腿'): continue
                    a0=st if who==i else .1; X=P+(Q-P)*(a0+(1-a0)*(np.arange(7)+.5)/7)[:,None]; d=sdist(X,*G[who][1 if who==i else 0]); mg=.015 if n=='手' else .055 if (os.environ.get('CHOKE') and i==0 and z=='右' and n=='前臂') else .03
                    s+=np.maximum(0,mg-d).sum()*60+(np.maximum(0,.014-d).sum()*600 if mg==.055 else np.maximum(0,.01-d).sum()*200); q=-d.min()*100
                    if q>.5: r.append((f"{'紅藍'[i]}{z}{n}→{'自己' if who==i else '對方'}",round(q,1)))
        H=M[i][RG[i].HV]; d=sdist(H,*G[1-i][0]); d=np.where(d<-.07,.02,d); s+=np.maximum(0,.0-d).sum()*30; q=-d.min()*100
        if q>1: r.append((f"{'紅藍'[i]}頭皮→對方",round(q,1)))
        d=sdist(M[i][RG[i].TV],*G[1-i][1]); s+=np.maximum(0,-.02-d).sum()*25; q=-d.min()*100
        if q>4: r.append((f"{'紅藍'[i]}軀幹→對方",round(q,1)))
    return s,r,[m[:,1].min()*100 for m in M]
if os.environ.get('EXACT'): # 用繞數判斷裡外：身體交纏、最近頂點的法線不可靠時用這個（慢一點，結果和 run.py c 一致）
    def fast(O):
        M=[RG[i].mesh(o['p'],o['R']) for i,o in enumerate(O)]; TR=[cKDTree(m) for m in M]; r=[]; s=0
        def dp(X,who):
            w=inside(X,M[who],RG[who].fw,TR[who]); d=TR[who].query(X)[0]; d=np.where(w,-d,d); g=RG[who]; o=O[who]
            for sd in('Left','Right'): # 短褲有內外兩層、裡面的腿又切掉了，繞數會抵銷：大腿另外用量出來的粗細當圓柱算
                P,Q=[o['p'][g.i[sd+x]]*g.S for x in('UpLeg','Leg')]; L=Q-P; u=np.clip((X-P)@L/(L@L),0,1); r=np.interp(u,(.15,.3,.5,.7,.9),g.thr); e=np.linalg.norm(X-P-u[:,None]*L,axis=1)-r*.95; d=np.minimum(d,np.where((u>.02)&(u<1),e,9))
            return d
        for i,o in enumerate(O):
            g=RG[i]
            for sd,z in(('Left','左'),('Right','右')):
                for n,a,b in(('上臂','Arm','ForeArm'),('前臂','ForeArm','Hand'),('手','Hand','HandMiddle1'),('大腿','UpLeg','Leg'),('小腿','Leg','Foot')):
                    P,Q=[o['p'][g.i[sd+x]]*g.S for x in(a,b)]; d=dp(P+(Q-P)*(.1+.9*(np.arange(6)+.5)/6)[:,None],1-i); mg=.01 if n=='手' else .035; s+=np.maximum(0,mg-d).sum()*200
                    if d.min()<0: r.append((f"{'紅藍'[i]}{z}{n}→對方",round(-d.min()*100,1)))
            d=dp(M[i][g.HV],1-i); s+=np.maximum(0,-d).sum()*60
            if d.min()<-.01: r.append((f"{'紅藍'[i]}頭皮→對方",round(-d.min()*100,1)))
        return s,r,[m[:,1].min()*100 for m in M]
def twist(o,sd,rig=rig):
    a=rig.i[sd+'UpLeg']; h=rig.i['Hips']; Q=(o['R'][h].T@o['R'][a])@(rig.B[h].T@rig.B[a]).T; ax=rig.B[h].T@un(rig.bp[rig.i[sd+'Leg']]-rig.bp[a]); q=m2q(Q); return (np.degrees(2*np.arctan2(np.dot(q[:3],ax),q[3]))+180)%360-180
def cost(x,verb=False):
    K=app(x); s=0; [g.__dict__.pop('handref',None) for g in RG]; D={}
    for t in TS:
        O=solve(RG,K,t); q,r,low=fast(O); s+=q
        for a,b in r: D[a]=max(D.get(a,0),b)
        if os.environ.get('CHOKE') and t>.65: # 右前臂要橫在對方脖子正前方
            o=O[1]; f=(o['R'][rig.i['Spine2']]@rig.A['Spine2'])[:,0]; q=(o['p'][rig.i['Neck']]*.45+o['p'][rig.i['Head']]*.55)*RG[1].S+f*float(os.environ['CHOKE']); a,b=[O[0]['p'][rig.i['Right'+x]]*RG[0].S for x in('ForeArm','Hand')]; u=np.clip(np.dot(q-a,b-a)/np.dot(b-a,b-a),.2,.75); e=np.linalg.norm(a+(b-a)*u-q)*100; s+=max(0,e-2.5)**1.5*6; D['勒脖差']=max(D.get('勒脖差',0),round(e,1))
            if t>1.1: l=(o['R'][rig.i['Spine2']]@rig.A['Spine2'])[:,2]; c=float(np.dot(b-a,l)/np.linalg.norm(b-a)); s+=max(0,.85-c)*220; D['橫過']=min(D.get('橫過',1),round(c,2))
        for i,o in enumerate(O):
            for sd in('Left','Right'):
                v=abs(twist(o,sd,RG[i])); s+=max(0,v-75)*.6
                if v>80: D[f'{i}{sd}大腿轉']=round(max(v,D.get(f'{i}{sd}大腿轉',0)))
            for k,v in o['miss'].items(): s+=max(0,v*100-2)*2; v>.03 and D.__setitem__(f'{i}{k}差',max(D.get(f'{i}{k}差',0),round(v*100)))
            for k,v in o['tw'].items(): s+=max(0,abs(v)-85)*1.0
        s+=sum(max(0,-l-3)*3 for l in low)
    s+=6*float((x**2).sum())
    return (s,D) if verb else s
if __name__=='__main__':
    T0=time.time(); os.environ['OPENBLAS_NUM_THREADS']='1'; rg=np.random.default_rng(1); b=np.zeros(N)
    with Pool(4) as P:
        s,D=cost(b,1); print('原本',round(s),{k:float(v) for k,v in D.items()},flush=True); sg=.5
        if os.environ.get('RAND'):
            for sg in (.7,.7,.45,.45,.3,.3):
                X=[np.clip(b+rg.normal(size=N)*sg,-1,1) for _ in range(40)]; R=P.map(cost,X); i=int(np.argmin(R))
                if R[i]<s: s,b=R[i],X[i]
        # CMA-ES
        n=0; lam=int(os.environ.get('LAM',20)); mu=lam*2//5; w=np.log(mu+.5)-np.log(np.arange(1,mu+1)); w/=w.sum(); me=1/(w**2).sum(); cs=(me+2)/(N+me+5); dsg=1+cs; cc=4/(N+4); c1=2/((N+1.3)**2+me); cm=min(1-c1,2*(me-2+1/me)/((N+2)**2+me)); cm=max(cm,.05); xn=N**.5*(1-1/(4*N)+1/(21*N*N))
        x=b.copy(); C=np.eye(N); pc=np.zeros(N); ps=np.zeros(N); sg=.18
        while time.time()-T0<LIM:
            ev,B=np.linalg.eigh(C); D_=np.sqrt(np.maximum(ev,1e-10)); Y=(rg.normal(size=(lam,N))*D_)@B.T; X=np.clip(x+sg*Y,-1,1); R=np.array(P.map(cost,list(X),chunksize=1)); o=np.argsort(R); n+=1
            if R[o[0]]<s: s,b=R[o[0]],X[o[0]]
            Ys=(X[o[:mu]]-x)/sg; y=w@Ys; x=x+sg*y; ps=(1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B@((B.T@y)/D_)); sg*=np.exp((cs/dsg)*(np.linalg.norm(ps)/xn-1)); pc=(1-cc)*pc+np.sqrt(cc*(2-cc)*me)*y; C=(1-c1-cm)*C+c1*np.outer(pc,pc)+cm*(Ys.T*w)@Ys
    print('輪數',n); s,D=cost(b,1); print('後來',round(s),{k:float(v) for k,v in D.items()}); open(name+'.py','a').write('K=adj(K,'+repr(tw(b))+')\n')
