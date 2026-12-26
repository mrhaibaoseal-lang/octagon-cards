"""真人雙人動捕（Harmony4D）當底：骨盆、胸、頭、腳步的節奏照真人，手腳落點照我們選手的身體重新對準，再由 kf.solve 算。
段落檔（例 hlift.py）呼叫 make()；MOC 指到放 d_<片段>.npz、plane.npy 的資料夾（不在 repo）。"""
import os,sys,json,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial.transform import Rotation as Ro
from kf import Rig,rot,un,fr,slerp
MOC=os.environ.get('MOC','/tmp/w'); cw=os.getcwd(); av=sys.argv; sys.argv=['x']; os.chdir(MOC); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../grapple')); import gexp; sys.argv=av
def load(S,D):
    os.chdir(MOC); A=gexp.seg(*S[0]); mk=[0]
    for s in S[1:]: mk.append(len(A[0][1])); A=gexp.join(A,gexp.seg(*s),D)
    os.chdir(cw); return A,mk
def rigs():
    SRC=os.environ.get('SRC','/tmp/kf/src'); b=json.load(open(SRC+'/takes.json'))['bones']; r=[Rig(p,b) for p in os.environ.get('BODY',SRC+'/bold.glb').split(',')]; return r if len(r)>1 else r*2
class Tr:
    """每秒 60 格的軌跡，t 是秒"""
    def __init__(s,a): s.a=np.asarray(a,float)
    def __call__(s,t):
        x=min(max(t*60,0),len(s.a)-1); i=int(x); j=min(i+1,len(s.a)-1); return s.a[i]+(s.a[j]-s.a[i])*(x-i)
ax=lambda G:np.stack([G[...,:,2],G[...,:,1],G[...,:,0]],-1) # SMPL（左,上,前）→（前,上,左）
def ortho(M): u,_,v=np.linalg.svd(M); return u@v
def smoothstep(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def window(n,t0,t1,i,o): t=np.arange(n)/60; return smoothstep((t-t0+i)/i)*smoothstep((t1+o-t)/o)
def pin(P,win,e=.10):
    """踩住的時段把腳釘在那段的平均位置，進出各 e 秒漸變"""
    P=P.copy(); n=len(P); t=np.arange(n)/60; off=np.zeros((n,3)); k=[]
    for a,b in win:
        i,j=int(a*60),min(n-1,int(b*60)); c=P[i:j+1].mean(0); off[i:j+1]=c-P[i:j+1]; k+=list(range(i,j+1))
    k=np.array(sorted(set(k)))
    if not len(k): return P
    free=np.setdiff1d(np.arange(n),k)
    for c in(0,2): off[free,c]=np.interp(free,k,off[k,c])
    P[:,0]+=off[:,0]; P[:,2]+=off[:,2]; return P
def klim(p,d): # 推膝蓋不能把膝蓋推到反方向（髖會轉半圈）：去掉往後的分量，偏離不超過約 35 度
    if d is None: return p
    L=np.linalg.norm(p,axis=1,keepdims=True); u=p/L; d=d-u*(d*u).sum(1,keepdims=True); w=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; return p+d*np.minimum(1,.5*L/w)
def make(S,D,grips,stance,scale=1.08,fix=None,soft=None):
    """grips：(誰,左右,對方骨頭,沿骨比例,方向(對方骨頭座標),離皮膚,t0,t1,進,出)；stance：{(誰,左右):[(t0,t1),…]} 踩實的時段；soft：{誰:頭往胸口方向收回的比例}"""
    A,mk=load(S,D); R=rigs(); n=len(A[0][1]); K=[]
    G=[Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(n,22,3,3) for q,_ in A]; J=[j.copy() for _,j in A]
    a,b=J[0][:,0],J[1][:,0]; d=(b-a)[0]; Y=gexp.yaw(np.arctan2(d[2],d[0])).as_matrix(); c0=a[0]*[1,0,1]
    for i in(0,1): J[i]=np.einsum('ij,nkj->nki',Y,J[i]-c0); G[i]=np.einsum('ij,nkjl->nkil',Y,G[i])
    for i in(0,1):
        r=R[i]; j=J[i]; g=ax(G[i]); r_=lambda *k:sum(np.linalg.norm(j[0][x]-j[0][y]) for x,y in zip(k,k[1:])); L=lambda *k:sum(np.linalg.norm((r.bp[r.i[x]]-r.bp[r.i[y]])*r.S) for x,y in zip(k,k[1:]))
        s=L('LeftUpLeg','LeftLeg','LeftFoot')/r_(1,4,7); sa=L('LeftArm','LeftForeArm','LeftHand')/r_(16,18,20); W=np.array([scale,s,scale])
        mid=(r.bp[r.i['LeftUpLeg']]+r.bp[r.i['RightUpLeg']])/2-r.bp[r.i['Hips']]; md=r.A['Hips'].T@r.B[r.i['Hips']].T@mid
        # 骨盆：兩邊髖關節中點對齊
        hp=np.array([(j[f,1]+j[f,2])/2*W-g[f,0]@md*r.S[1] for f in range(n)]); F=fix[i] if fix else {}
        hp[:,1]-=.022; # 真人腳踝比我們選手高約 2 公分
        hp=hp+F.get('P',0); k=dict(P=Tr(hp),dense=1); q=lambda f,b:g[f,b]
        rv=lambda key,f:Ro.from_rotvec(F[key][f],degrees=True).as_matrix() if key in F else np.eye(3) # 微調：世界座標的旋轉
        k['Pd']=Tr([(rv('Pd',f)@q(f,0)).ravel() for f in range(n)]); k['C']=Tr([(rv('C',f)@q(f,9)).ravel() for f in range(n)]); k['H']=Tr([slerp(rv('H',f)@q(f,15),rv('C',f)@q(f,9),(soft or {}).get(i,0)).ravel() for f in range(n)])
        for z,(h,kn,an,sh,el,wr,X) in dict(L=(1,4,7,16,18,20,1),R=(2,5,8,17,19,21,-1)).items():
            sd=dict(L='Left',R='Right')[z]; hj=r.bp[r.i[sd+'UpLeg']]-r.bp[r.i['Hips']]; hl=r.A['Hips'].T@r.B[r.i['Hips']].T@(hj*r.S)
            ank=np.array([hp[f]+g[f,0]@hl+(j[f,an]-j[f,h])*s for f in range(n)]); w=np.zeros(n)
            for t0,t1 in stance.get((i,sd),[]): w=np.maximum(w,window(n,t0,t1,.08,.08))
            ank=pin(ank,stance.get((i,sd),[])); ank[:,1]=(1-w)*np.maximum(ank[:,1],.078)+w*.078; sp_=np.linalg.norm(np.gradient(gf(ank[:,[0,2]],2,axis=0),axis=0),axis=1)*60; ank[:,1]+=gf((1-w)*.055*np.clip(sp_/1.2-.2,0,1)*np.clip((.20-ank[:,1])/.08,0,1),2.5,mode='nearest'); ank+=F.get('F'+z,0) # 踏步時腳抬高一點，不貼地拖
            pole=[un(np.cross(un(ank[f]-hp[f]-g[f,0]@hl),rv('Pd',f)@g[f,h][:,2])) for f in range(n)] # 膝蓋朝向照真人大腿的左右軸，腿快伸直時也不會翻面
            ft=[]
            for f in range(n):
                M=g[f,an]; fl=fr([M[0,0],0,M[2,0]] if abs(M[1,0])<.95 else M[:,1]*[1,0,1],[0,1,0]); M=ortho((1-w[f])*M+w[f]*fl); ft.append(np.r_[ank[f],(M@rot([0,0,1],-17)).ravel(),M.ravel()])
            k['F'+z]=Tr(ft); k['K'+z]=Tr(gf(klim(np.array(pole),F.get('K'+z)),1.5,axis=0,mode='nearest'))
            # 手：肩膀到手腕照真人；抓住的時段改成貼在對方身上
            ch0=j[:,9]; sp=(j[:,wr]-j[:,sh])*sa; H=[]
            for f in range(n):
                e=un(j[f,el]-(j[f,sh]+j[f,wr])/2); pm=-(G[i][f,el]@[0,1.,0]); tg=('arm',i,sd,sp[f]+F.get('W'+z,np.zeros((n,3)))[f]); fg=.55; fd='f'
                for (who,s2,bone,al,dr,gap,t0,t1,ti,to,*xt) in grips: # xt：(手肘往哪邊彎, 手指朝哪[, 手心朝哪])，對方骨頭座標（手肘可以寫 ('自己',前,上,左) 用自己胸口的座標）；從另一側繞過去抱時要給，不然手肘會跑到錯的一邊
                    if (who,s2)!=(i,sd): continue
                    u=float(window(n,t0,t1,ti,to)[f])
                    if bone=='自己': tg=('mix',u,tg,('c',i,dr)) if u>0 else tg; continue # 空中的手放到自己胸口座標的位置
                    if u>0: e_=e; tg=('mix',u,tg,('b',1-i,bone,al,dr,gap)); BR=g_of(J,G,1-i,bone)[f]; pm=(1-u)*un(pm)+u*un(BR@-un(dr)); e=un(un(e)*(1-.7*u)+u*BR@np.array([0 if dr[0]<-.5 else .8,-.35,np.sign(dr[2])])); fg=.55+.25*u; fd=('f+',.85*u,un(BR@(np.array([-.25,.1,-np.sign(dr[2])]) if dr[0]<-.5 else np.array([-1,.1,0]))))
                    if u>0 and xt: e=un(un(e_)*(1-u)+u*(g_of(J,G,i,'Spine2')[f] if xt[0][0]=='自己' else BR)@un(np.array(xt[0][-3:],float))); pm=un(un(pm)*(1-u)+u*BR@un(np.array(xt[2],float))) if len(xt)>2 else pm; fd=('f+',.85*u,un(BR@np.array(xt[1],float))) # 抱背：手肘從對方身側繞過去
                H.append((f/60,tg,e+F.get('E'+z,np.zeros((n,3)))[f],fd,pm,fg))
            e=gf(np.array([un(h[2]) for h in H]),3,axis=0,mode='nearest'); k['H'+z]=[(*h[:2],e[f],*h[3:]) for f,h in enumerate(H)] # 手肘朝向抹平，換抓法時不抖
        K.append(k)
    return K,(n-1)/60,mk
def g_of(J,G,i,b): return ax(G[i][:,{'Hips':0,'Head':15}.get(b,9)])
