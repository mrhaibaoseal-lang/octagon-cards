"""把動捕段落的穿模推開：python3 relax.py 段 輪數
每格用真正外皮量手臂、軀幹、頭插進對方或自己多深、該往哪推，推的量在時間上抹平後記成微調（MOC/<段>_fix.npz），重複幾輪。
節奏和重心不變，只動幾公分。NEW=1 從零開始。"""
import os,sys,importlib,numpy as np
os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); name,N=sys.argv[1],int(sys.argv[2]); FX=os.environ.get('MOC','/tmp/w')+f'/{name}_fix.npz'
if os.environ.get('NEW') and os.path.exists(FX): os.unlink(FX)
from multiprocessing import Pool
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
from kf import *; import mocap
RG=mocap.rigs(); m=importlib.import_module(name); n=int(round(m.T*60))+1
TR=('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder')
def prep(r):
    if hasattr(r,'rx'): return
    d=r.dom.astype(str); r.rx=1; r.tk=np.isin(d,TR+('LeftUpLeg','RightUpLeg')); r.sb=np.where(np.isin(d,TR))[0][::12]; r.lg=np.where(np.isin(d,('LeftUpLeg','RightUpLeg','LeftLeg','RightLeg')))[0][::12]
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for c in range(3): np.add.at(N,F[:,c],a)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def push(P,rad,V,Nm,T): # 每點要往外推多少（向量）
    d,k=T.query(P,k=4); w=1/(d+.004); w/=w.sum(1,keepdims=True); nn=(Nm[k]*w[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; s=(((P[:,None]-V[k])*w[...,None]).sum(1)*nn).sum(1); s=np.where(s>0,np.maximum(s,d[:,0]*.7),s); return np.clip(rad-s,0,.16)[:,None]*nn
def frame(f):
    O=solve(RG,m.K,f/60); o={}; 
    for r in RG: prep(r)
    M=[RG[i].mesh(O[i]['p'],O[i]['R']) for i in(0,1)]; NN=[nrm(M[i],RG[i].F) for i in(0,1)]; TT=[cKDTree(v) for v in M]
    for i in(0,1):
        r=RG[i]; j=1-i; tk=np.where(r.tk)[0]; Ts=cKDTree(M[i][tk])
        for z,sd in(('L','Left'),('R','Right')):
            S,E,H,F3=[O[i]['p'][r.i[sd+x]]*r.S for x in('Arm','ForeArm','Hand','HandMiddle1')]; g=max([float(mocap.window(n,q[6],q[7],q[8],q[9])[f]) for q in m.GR if (q[0],q[1])==(i,sd)]+[0])
            U=np.linspace(.3,1,4)[:,None]; A=S+(E-S)*U; B=E+(H-E)*np.linspace(.15,.9,4)[:,None]; C=np.array([H,(H+F3)/2,F3])
            pa=push(A,.05,M[j],NN[j],TT[j]); pb=push(B,.04,M[j],NN[j],TT[j]); pc=push(C,.03,M[j],NN[j],TT[j])*(1-g)
            qa=push(A[2:],.045,M[i][tk],NN[i][tk],Ts); qb=push(B,.038,M[i][tk],NN[i][tk],Ts); qc=push(C,.03,M[i][tk],NN[i][tk],Ts)
            wr=(pb*np.linspace(.15,.9,4)[:,None]).mean(0)*1.2+pc.mean(0)+(qb*np.linspace(.15,.9,4)[:,None]).mean(0)*1.2+qc.mean(0); el=(pa*U).mean(0)*1.5+(pb*(1-np.linspace(.15,.9,4)[:,None])).mean(0)*1.2+np.r_[qa].mean(0)+(qb*(1-np.linspace(.15,.9,4)[:,None])).mean(0)*1.2
            o[i,'W'+z]=wr; o[i,'E'+z]=el/.13
            o[i,'m'+z]=max(np.linalg.norm(x,axis=1).max() for x in(pa,pb,pc,qb,qc))
            o[i,'P'+z]=pa.mean(0) # 上臂靠身體太近：順便把兩人拉開一點
        X=push(M[i][r.sb],0.0,M[j],NN[j],TT[j]); w=np.linalg.norm(X,axis=1); o[i,'P']=X[w.argsort()[-8:]].mean(0); o[i,'mP']=w.max()
        hd=r.dom[r.sb]=='Head'; o[i,'Hd']=X[hd][w[hd].argsort()[-5:]].mean(0); o[i,'mH']=w[hd].max()
        o[i,'fwd']=O[i]['p'][r.i['Head']]*r.S-O[i]['p'][r.i['Neck']]*r.S; o[i,'low']=M[i][:,1].min()
        ms=0; o[i,'mL']=0
        for z,sd in(('L','Left'),('R','Right')): # 腿：膝蓋和腳踝推開；踩實的腳不動，腿不夠長就把骨盆放低
            h,k,a,b=[O[i]['p'][r.i[sd+x]]*r.S for x in('UpLeg','Leg','Foot','ToeBase')]; U=np.linspace(.35,1,4)[:,None]; q=push(h+(k-h)*U,.065,M[j],NN[j],TT[j]); c=push(np.r_[k+(a-k)*np.linspace(.2,1,4)[:,None],[b]],.045,M[j],NN[j],TT[j]); st=max([float(mocap.window(n,x,y,.08,.08)[f]) for x,y in m.ST.get((i,sd),[])]+[0])
            o[i,'F'+z]=c[2:].mean(0)*1.3*(1-st); o[i,'K'+z]=(q[1:].mean(0)+c[:3].mean(0))/.12; o[i,'mL']=max(o[i,'mL'],np.linalg.norm(q,axis=1).max(),np.linalg.norm(c,axis=1).max()); ms=max(ms,O[i]['miss'][sd+'腿']*max(st,.0))
        o[i,'ms']=ms
    # 兩人的腿交叉：骨頭太近時一律沿「紅方骨盆 → 藍方骨盆」推開，不看最近的皮膚（穿過一半時皮膚方向會左右跳）
    B=[lambda b,i=i:O[i]['p'][RG[i].i[b]]*RG[i].S for i in(0,1)]; d=(B[1]('Hips')-B[0]('Hips'))*[1,0,1]; d/=np.linalg.norm(d); u=np.linspace(0,1,21)[:,None]; o['leg']=0
    # LEGS＝[(起,迄)] 或 [(起,迄,方向,(紅腿,藍腿))]：給方向（世界座標，紅往藍）時只推這一對腿，靠近髖部的重疊改成挪骨盆
    lg=[x for x in getattr(m,'LEGS',[]) if x[0]<=f/60<=x[1]]; dr=lg[0][2:] if lg else (); d=un(np.array(dr[0],float)) if dr else d; o[0,'LP'],o[1,'LP']=np.zeros(3),np.zeros(3)
    if lg:
        for i in(0,1):
            for z in 'LR': o[i,'F'+z]=np.zeros(3); o[i,'K'+z]=np.zeros(3)
        for z,s in(('L','Left'),('R','Right')):
            for y,q in(('L','Left'),('R','Right')):
                if dr and (z,y)!=dr[1]: continue
                for a,b,ra in(('UpLeg','Leg',.08),('Leg','Foot',.055)):
                    for c,e,rb in(('UpLeg','Leg',.08),('Leg','Foot',.055)):
                        X=B[0](s+a)*(1-u)+B[0](s+b)*u; Y=B[1](q+c)*(1-u)+B[1](q+e)*u; D=np.linalg.norm(X[:,None]-Y[None],axis=2); I,J=np.unravel_index(D.argmin(),D.shape)
                        rr=(ra+rb)*(.82 if dr else 1) # 兩條大腿壓緊會扁
                        if D[I,J]>=rr: continue
                        v=Y[J]-X[I]; k=v@d; w=v-d*k; need=np.sqrt(max(rr**2-w@w,0))-k; o['leg']=max(o['leg'],need)
                        for i,zz,seg,t,g in((0,z,a,u[I,0],-.35),(1,y,c,u[J,0],.65)):
                            if seg=='UpLeg':
                                o[i,'K'+zz]+=d*need*g*t/.12
                                if dr: o[i,'LP']+=d*need*(-.35 if i==0 else .35)*(1-t)
                            else: o[i,'K'+zz]+=d*need*g*(1-t)/.12; o[i,'F'+zz]+=d*need*g*t*1.2
    return o
SG=float(os.environ.get('SG',4))
def sm(a): return gf(np.asarray(a),SG,axis=0,mode='nearest')
def spread(a,s=None): # 抹平後不要變太小：先把附近最大的量撐開
    a=np.asarray(a); k=np.linalg.norm(a,axis=1); b=mf(k,7)/(gf(k,2)+1e-4); return sm(a*np.clip(b,1,2)[:,None])
if __name__=='__main__':
    fx=[{k:v for k,v in ((q[1:],z[q]) for q in z.files if q[0]==str(i))} for z in [np.load(FX)] for i in(0,1)] if os.path.exists(FX) else [{},{}]
    G=lambda i,k:fx[i].setdefault(k,np.zeros((n,3)))
    for it in range(N):
        np.savez(FX,**{str(i)+k:v for i in(0,1) for k,v in fx[i].items()}); importlib.reload(m)
        with Pool(4) as P: L=[f for f in range(n) if not hasattr(m,'MASK') or max(v[f] for v in m.MASK.values())>0]; Q=dict(zip(L,P.map(frame,L,chunksize=5))); z0={k:v*0 for k,v in Q[L[0]].items()}; O=[Q.get(f,z0) for f in range(n)]
        print(it,'腿交叉',round(max(o['leg'] for o in O)*100,1),*[f"{'紅藍'[i]}左手{max(o[i,'mL' if 0 else 'mL']*0+o[i,'m'+'L'] for o in O)*100:.0f}" for i in()],*[f"{'紅藍'[i]}{t} 最深{np.max(q)*100:.1f} 平均{np.mean(q)*100:.2f}@{np.argmax(q)/60:.2f}" for i in(0,1) for t,k in(('手L','mL_'),('手R','mR'),('身','mP'),('頭','mH'),('腿','mL'),('搆','ms')) for q in [[o[i,k] if k!='mL_' else np.linalg.norm(o[i,'WL']) for o in O]]],flush=True)
        old=[{k:v.copy() for k,v in x.items()} for x in fx]
        for i in(0,1):
            for k in('WL','WR'): G(i,k)[:]+=.7*spread([o[i,k] for o in O])
            for k in('EL','ER'): G(i,k)[:]+=.5*spread([o[i,k] for o in O])
            p=np.array([o[i,'P']-o[1-i,'P']+.3*((o[i,'PL']+o[i,'PR'])-(o[1-i,'PL']+o[1-i,'PR'])) for o in O]); p[:,1]*=.2; lp=.6*spread([o[i,'LP'] for o in O]); G(i,'P')[:]+=.4*spread(p)+lp; G(i,'C')[:]+=np.degrees(np.cross([0,1,0],-lp*[1,0,1])/.42) # 骨盆挪開時上身往回傾，胸口和手留在原位
            for k in('FL','FR','KL','KR'): G(i,k)[:]+=.6*spread([o[i,k] for o in O])
            y=-np.array([o[i,'ms'] for o in O]); lo=np.array([o[i,'low'] for o in O]); y=y-np.array([np.interp(f/60,*m.DOWN[i])*lo[f] if i in m.DOWN else 0 for f in range(n)]); G(i,'P')[:,1]+=.7*gf(y,3,mode='nearest')
            h=np.array([np.degrees(np.cross(un(o[i,'fwd']),o[i,'Hd']))/.16 for o in O]); G(i,'H')[:]+=.5*spread(h)
        for (i,k),q in getattr(m,'LIM',{}).items(): v=G(i,k); v*=np.minimum(1,q/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)) # 這幾項最多只准推這麼多（例如手肘方向，推太多會往內翻）
        if hasattr(m,'MASK'): # 只准動某些時段、某些部位：MASK＝{(誰,欄位):每格 0～1}
            for i in(0,1):
                for k,v in fx[i].items(): o_=old[i].get(k,np.zeros((n,3))); v[:]=o_+(v-o_)*(m.MASK[i,k][:,None] if (i,k) in m.MASK else 0)
    np.savez(FX,**{str(i)+k:v for i in(0,1) for k,v in fx[i].items()})
