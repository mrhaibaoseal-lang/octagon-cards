"""把幾段動作（動捕、自己擺的都行）接成一段：每段先解成世界座標的姿勢軌跡，再邊播邊淡入下一段，腳用踏步換位置。
seq([段…],n)：段＝dict(E=ext(模組),at=lambda t:該段播到第幾秒)；交接寫在 X=[dict(b={誰:(開始,結束)},feet={(誰,'L'):(離地,落地,抬多高)},hands={(誰,'L'):(開始,結束)})]。"""
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial.transform import Rotation as Ro
from kf import solve,rot,un,ch
from mocap import Tr,smoothstep
M3=np.diag([1.,1.,-1.]); VEC=('P','FLp','FRp','WL','WR'); ROT=('Pd','C','H','S0','S1','NK','FLa','FRa','FLt','FRt','ML','MR'); DIR=('KL','KR','eL','eR'); NUM=('SH','gL','gR')
def ext(RG,K,T,fps=60):
    """整段解出來，換成可以混合的量（世界座標）"""
    return _pack(RG,[solve(RG,K,f/fps) for f in range(int(round(T*fps))+1)],lambda i,f:ch(K[i]['SH'],f/fps)[0] if 'SH' in K[i] else 0)
def _pack(RG,fr_,sg):
    o=[{k:[] for k in VEC+ROT+DIR+NUM} for _ in(0,1)]
    for f,O in enumerate(fr_):
        for i in(0,1):
            r=RG[i]; p,R,e=O[i]['p']*r.S,O[i]['R'],o[i]; B=lambda b:R[r.i[b]]@r.A[b]; q=lambda b:p[r.i[b]]
            e['P'].append(q('Hips')); e['Pd'].append(B('Hips')); e['C'].append(B('Spine2')); e['H'].append(B('Head')); e['S0'].append(B('Spine')); e['S1'].append(B('Spine1')); e['NK'].append(B('Neck')); e['SH'].append([sg(i,f)])
            for z,s in(('L','Left'),('R','Right')):
                h,k,a=q(s+'UpLeg'),q(s+'Leg'),q(s+'Foot'); e['F'+z+'p'].append(a); e['F'+z+'a'].append(B(s+'Foot')); e['F'+z+'t'].append(B(s+'ToeBase'))
                u=un(a-h); w=(k-h)-u*((k-h)@u); e['K'+z].append(un(w)); h,k,a=q(s+'Arm'),q(s+'ForeArm'),q(s+'Hand'); u=un(a-h); w=(k-h)-u*((k-h)@u); e['e'+z].append(un(w)); e['W'+z].append(a); e['M'+z].append(B(s+'Hand')); e['g'+z].append(O[i]['fg'][s])
    return [{k:np.array(v,float) for k,v in e.items()} for e in o]
def mirror(E):
    """左右鏡像（沿 z 翻）"""
    o=[]
    for e in E:
        n={}
        for k,v in e.items():
            j=k.translate(str.maketrans('LR','RL')) if k[-1] in 'LR' or k[:2] in('FL','FR') else k
            n[j]=v*[1,1,-1] if k in VEC+DIR else M3@v@M3 if k in ROT else v
        o.append(n)
    return o
def move(E,a,t):
    """繞 y 轉 a 度再平移"""
    R=rot([0,1,0],a); return [{k:(v@R.T+(t if k in VEC else 0)) if k in VEC+DIR else R@v if k in ROT else v for k,v in e.items()} for e in E]
def rmix(A,B,w): # （前,上,左）是左手系，先把第三軸翻正再混
    g=np.sign(np.linalg.det(A))[:,None]; f=lambda M:np.concatenate([M[...,:2],M[...,2:]*g[:,None]],-1); a=Ro.from_matrix(f(A)); return f((Ro.from_rotvec((Ro.from_matrix(f(B))*a.inv()).as_rotvec()*w[:,None])*a).as_matrix())
def tmix(A,B,w):
    """整段一起混：兩邊差角接近 180 度時，逐格算最短路會左右翻面，所以整段固定走同一邊"""
    g=np.sign(np.linalg.det(A))[:,None]; f=lambda M:np.concatenate([M[...,:2],M[...,2:]*g[:,None]],-1); a=Ro.from_matrix(f(A)); q=(Ro.from_matrix(f(B))*a.inv()).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]*=-1
    if q[np.abs(w-.5).argmin(),3]<0: q=-q
    v=np.linalg.norm(q[:,:3],axis=1); r=q[:,:3]/(v[:,None]+1e-12)*(2*np.arctan2(v,q[:,3]))[:,None]
    return f((Ro.from_rotvec(r*w[:,None])*a).as_matrix())
def seq(S,X,n):
    """S：[(E,at)…]；X：相鄰兩段的交接。手的位置、手肘、手掌都用自己胸口的座標混合，不會落在身體後面"""
    t=np.arange(n)/60; out=[]
    for i in(0,1):
        L=[]
        for E,at in S:
            u=np.clip(np.array([at(x) for x in t])*60,0,len(E[i]['P'])-1); a=u.astype(int); b=np.minimum(a+1,len(E[i]['P'])-1); w=u-a; L.append({k:rmix(v[a],v[b],w) if k in ROT else v[a]+(v[b]-v[a])*w[:,None] for k,v in E[i].items()})
        def local(e):
            c=e['C']; d=dict(e); q=e['P']
            for z in 'LR':
                d['W'+z]=np.einsum('nji,nj->ni',c,e['W'+z]-q); d['e'+z]=np.einsum('nji,nj->ni',c,e['e'+z]); d['M'+z]=np.einsum('nji,njk->nik',c,e['M'+z])
            return d
        L=[local(e) for e in L]; c=L[0]
        for e,x in zip(L[1:],X):
            sw=lambda ab:smoothstep((t-ab[0])/(ab[1]-ab[0])); s=sw(x['b'][i]); m={}
            for k in c:
                w=s
                if k[0]=='F' and k[:2] in('FL','FR'):
                    a,b,h=x['feet'][i,k[1]]; w=sw((a,b))
                elif k in('KL','KR') and (i,k) in x.get('knee',{}): w=sw(x['knee'][i,k])
                elif k[-1] in 'LR' and k[0] in 'WMeg' and (i,k[-1]) in x.get('hands',{}): w=sw(x['hands'][i,k[-1]])
                m[k]=tmix(c[k],e[k],w) if k in ROT else c[k]+(e[k]-c[k])*w[:,None]
                if k in('FLp','FRp'): m[k][:,1]+=h*np.sin(np.pi*np.clip((t-a)/(b-a),0,1))**2
            c=m
        out.append(c)
    return out
def tracks(E,fix=None,sh=2.5):
    """混合好的軌跡換成 kf.solve 吃的 K；fix 是 relax.py 的微調；sh 是手掌相對胸口的抹平（格），去掉一兩格的翻手"""
    K=[]; n=len(E[0]['P'])
    for i,e in enumerate(E):
        F=fix[i] if fix else {}; z3=np.zeros((n,3)); rv=lambda k,M:Ro.from_rotvec(F[k],degrees=True).as_matrix()@M if k in F else M
        P=e['P']+F.get('P',z3); C=rv('C',e['C']); flat=lambda M:M.reshape(n,9); k=dict(P=Tr(P),dense=1,Pd=Tr(flat(rv('Pd',e['Pd']))),C=Tr(flat(C)),H=Tr(flat(rv('H',e['H']))),SH=Tr(e['SH']),SP=Tr(np.concatenate([flat(rv('Pd',e['S0'])),flat(rv('C',e['S1'])),flat(rv('H',e['NK']))],1)))
        for z in 'LR':
            k['F'+z]=Tr(np.c_[e['F'+z+'p']+F.get('F'+z,z3),flat(e['F'+z+'a']),flat(e['F'+z+'t'])]); kp=e['K'+z]+F.get('K'+z,z3); k['K'+z]=Tr(gf(kp/np.linalg.norm(kp,axis=1,keepdims=True),1.5,axis=0,mode='nearest'))
            L3=e['M'+z]*[1,1,-1]; q=Ro.from_matrix(L3).as_quat()
            for f in range(1,n):
                if q[f]@q[f-1]<0: q[f]*=-1
            M=C@(Ro.from_quat(gf(q,sh,axis=0,mode='nearest')).as_matrix()*[1,1,-1]); W=np.einsum('nij,nj->ni',C,e['W'+z])+P+F.get('W'+z,z3); el=np.einsum('nij,nj->ni',C,e['e'+z]); el=gf(el,2,axis=0,mode='nearest')+F.get('E'+z,z3)
            k['H'+z]=[(f/60,('w',W[f]),un(el[f]),M[f][:,0],M[f][:,1],e['g'+z][f]) for f in range(n)]
        K.append(k)
    return K
def guardhand(K,i,z,ab,roll=40):
    """站架的拳頭：手背跟前臂一直線（手腕不折）、拳心朝內再往下轉 roll 度；ab＝幾秒開始淡回原本的手、幾秒淡完"""
    for f,h in enumerate(K[i]['H'+z]):
        w=1-float(smoothstep((h[0]-ab[0])/(ab[1]-ab[0])))
        if w<=0: break
        C=K[i]['C'].a[f].reshape(3,3); fw=un(C[:,0]*[1,0,1]); n=np.cross([0,1,0],fw)*(-1 if z=='L' else 1); g=n*np.cos(np.radians(roll))-np.array([0,np.sin(np.radians(roll)),0])
        K[i]['H'+z][f]=(h[0],h[1],h[2],('f+',1-w,h[3]),un(h[4]*(1-w)+g*w),h[5])
def straight(K,i,z,a,b,fa,fb,g=None):
    """握拳時手腕打直：a～b 秒手背跟前臂一直線，fa、fb 是淡入淡出；拳心朝哪不改。g 給了就把手指收到這麼緊"""
    for f,h in enumerate(K[i]['H'+z]):
        w=float(smoothstep((h[0]-a+fa)/fa)*smoothstep((b+fb-h[0])/fb))
        if w>0: K[i]['H'+z][f]=(*h[:3],('f+',1-w,h[3]),h[4],h[5] if g is None else h[5]*(1-w)+np.minimum(h[5],g)*w)
def extb(RG,take):
    """已經烘好的動作（takes.json 的一段）也拿來接：回傳同樣的軌跡"""
    from kf import q2m
    n=take['n']; fr_=[]
    for f in range(n):
        O=[]
        for i,r in enumerate(RG):
            d=take['f'][i]; m=len(r.keys); q=np.array(d['q'][f*m*4:(f+1)*m*4]).reshape(m,4); q/=np.linalg.norm(q,axis=1,keepdims=True); R={}
            for k in sorted(range(m),key=lambda k:r.order.index(r.i[r.keys[k]])):
                j=r.i[r.keys[k]]; a=r.par[j]; R[r.keys[k]]=q2m(q[k]) if a<0 else R[r.J[a]]@q2m(q[k])
            p,W=r.fk({'p':np.array(d['p'][f*3:f*3+3]),'R':R}); g=np.array(d['g'][f*10:f*10+10])/100; O.append(dict(p=p,R=W,fg=dict(Left=g[:5],Right=g[5:])))
        fr_.append(O)
    return _pack(RG,fr_,lambda i,f:0)
def splice(t,g,f0,s0,a,tr,fade,S,keep={}): # keep：{誰:不要換的骨頭在 bones 裡的序號}
    """烘好的 t 從第 f0 格起換回 g 原本的骨頭角度（從 g 的第 s0 格），fade 格漸變；a、tr 是擺放的轉角和平移（公尺）。定案的動作不會被重算改掉"""
    R=Ro.from_euler('y',a,degrees=True)
    for i in(0,1):
        A,B=t['f'][i],g['f'][i]; m=len(B['q'])//g['n']//4; q=np.array(A['q'],float).reshape(-1,m,4); b=np.array(B['q'],float).reshape(-1,m,4); p=np.array(A['p'],float).reshape(-1,3); v=np.array(B['p'],float).reshape(-1,3); h=np.array(A['g'],float).reshape(-1,10); u=np.array(B['g'],float).reshape(-1,10)
        for f in range(f0,min(t['n'],f0+g['n']-s0)):
            w=float(smoothstep((f-f0)/fade)); j=f-f0+s0; x=b[j].copy(); x[0]=(R*Ro.from_quat(x[0])).as_quat()*1e4; y=q[f]; x*=np.where((x*y).sum(1)<0,-1,1)[:,None]; v_=np.full((m,1),w); v_[list(keep.get(i,()))]=0; y=y*(1-v_)+x*v_; q[f]=y/np.linalg.norm(y,axis=1,keepdims=True)*1e4
            p[f]=p[f]*(1-w)+(R.apply(v[j]*S[i])+tr)/S[i]*w; h[f]=h[f]*(1-w)+u[j]*w
        for f in range(1,len(q)): q[f]*=np.where((q[f]*q[f-1]).sum(1)<0,-1,1)[:,None]
        A['q'],A['p'],A['g']=q.round(1).ravel().tolist(),p.round(4).ravel().tolist(),h.round().ravel().tolist()
    return t

ax_=lambda M:M[...,0]
def calm(E,i,z,t0,t1,sig,edge=.12):
    """某段時間把一隻手的位置、手肘、手掌抹平（格），去掉動捕被擋住時的亂跳"""
    from mocap import window
    e=E[i]; n=len(e['P']); w=window(n,t0,t1,edge,edge)
    for k in('W'+z,'e'+z): e[k]=e[k]+(gf(e[k],sig,axis=0,mode='nearest')-e[k])*w[:,None]
    q=Ro.from_matrix(e['M'+z]*[1,1,-1]).as_quat()
    for f in range(1,n):
        if q[f]@q[f-1]<0: q[f]*=-1
    e['M'+z]=rmix(e['M'+z],Ro.from_quat(gf(q,sig,axis=0,mode='nearest')).as_matrix()*[1,1,-1],w)
def neck(E,i,lim=45,k=.35):
    """頭相對胸口最多折 lim 度，超過的只留 k 成；脖子跟著擺在中間"""
    e=E[i]; g=np.array([1,1,-1.]); a=Ro.from_matrix(e['C']*g); v=(Ro.from_matrix(e['H']*g)*a.inv()).as_rotvec(degrees=True); L=np.linalg.norm(v,axis=1)+1e-9; s=np.where(L>lim,(lim+(L-lim)*k)/L,1.); s=gf(s,3,mode='nearest'); D=(Ro.from_rotvec(v*s[:,None],degrees=True)*a*Ro.from_matrix(e['H']*g).inv()).as_rotvec()
    e['H']=(Ro.from_rotvec(D)*Ro.from_matrix(e['H']*g)).as_matrix()*g; e['NK']=(Ro.from_rotvec(D*.5)*Ro.from_matrix(e['NK']*g)).as_matrix()*g
def gaze(E,i,t0,t1,k=.6,edge=.2):
    """站著的時候眼睛看對手：頭轉向對方的頭，補差角的 k 成"""
    from mocap import window
    e=E[i]; o=E[1-i]; n=len(e['P']); w=window(n,t0,t1,edge,edge)*k; up=np.array([0,1.,0]); hd=lambda x:x['P']+x['C'][...,1]*.60
    for f in range(n):
        if w[f]<=0: continue
        d=un(hd(o)[f]-hd(e)[f]); c=e['H'][f][:,0]; ax=np.cross(c,d); s=np.linalg.norm(ax); ang=np.degrees(np.arctan2(s,c@d)); R=rot(ax/(s+1e-9),ang*w[f]) if s>1e-6 else np.eye(3); e['H'][f]=R@e['H'][f]; e['NK'][f]=slerp_(np.eye(3),R,.5)@e['NK'][f]
def slerp_(a,b,t): return Ro.from_rotvec(Ro.from_matrix(b@a.T).as_rotvec()*t).as_matrix()@a
def posthand(E,i,z,t0,t1,k=1.,edge=.12):
    """撐在墊子上的手：手肘朝自己的髖、手指朝頭的方向，前臂才不會扭過頭；z 是哪隻手，k 是改幾成"""
    from mocap import window
    e=E[i]; n=len(e['P']); w=window(n,t0,t1,edge,edge)*k; s=-1 if z=='R' else 1
    for f in range(n):
        if w[f]<=0: continue
        C=e['C'][f]; h=un(C[:,1]*[1,0,1]); l=un(C[:,2]*[1,0,1])*s; d=un(h*.8+l*.6+[0,-.38,0]); p=np.array([0,-1.,0]); p=un(p-d*(p@d)); T=C.T@np.stack([d,p,np.cross(d,p)],1); e['e'+z][f]=un(e['e'+z][f]*(1-w[f])+w[f]*np.array([-.35,-.75,.55*s])); e['M'+z][f]=rmix(e['M'+z][f][None],T[None],w[f:f+1])[0]
def arch(E,i,t0,t1,deg=4,edge=.15):
    """腰有一節往後折太多時：下脊往前轉 deg 度、中脊轉兩倍，後仰分一點給胸椎（骨盆、胸口、手都不動）"""
    from mocap import window
    e=E[i]; w=window(len(e['P']),t0,t1,edge,edge)*deg
    for f in np.nonzero(w>0)[0]: R=rot(e['Pd'][f][:,2],w[f]); e['S0'][f]=R@e['S0'][f]; e['S1'][f]=R@R@e['S1'][f]
def plant(E,i,z,t0,t1,ref,edge=.09,h=.082):
    """動捕的腳常差幾公分才踩到地：t0～t1 秒把這隻腳壓到地面、釘住不滑、腳底放平（照 ref 秒踩平時的樣子，只留轉向）"""
    from mocap import window
    e=E[i]; n=len(e['P']); w=window(n,t0,t1,edge,edge); r=int(ref*60); a,b=e['F'+z+'a'],e['F'+z+'t']; hd=lambda M:np.arctan2(-M[2,0],M[0,0]); A,B=a[r].copy(),b[r].copy(); p=e['F'+z+'p']; o=p[int((t0+t1)*30)]*[1,0,1]+[0,h,0]
    for f in np.nonzero(w>0)[0]:
        R=rot([0,1,0],np.degrees(hd(b[f])-hd(B))); p[f]+=(o-p[f])*w[f]; a[f]=rmix(a[f][None],(R@A)[None],w[f:f+1])[0]; b[f]=rmix(b[f][None],(R@B)[None],w[f:f+1])[0]
def apart(E,t0,t1,d,hold=(),edge=.12):
    """兩人貼太深時把身體挪開：d＝(紅的位移,藍的位移)（公尺，世界座標）。hold 列出抓著對方的手 (誰,左右)，會跟著對方走；其他的手留在原地（例如撐在墊子上），腳不動"""
    from mocap import window
    w=window(len(E[0]['P']),t0,t1,edge,edge)[:,None]
    for i in(0,1):
        e=E[i]; e['P']=e['P']+w*np.array(d[i],float)
        for z in 'LR': e['W'+z]=e['W'+z]+np.einsum('nji,nj->ni',e['C'],w*(np.array(d[1-i] if (i,z) in hold else (0,0,0),float)-np.array(d[i],float)))
def handmove(E,i,z,t0,t1,to=None,by=None,edge=.1):
    """手腕用世界座標移動（E 裡的手腕是自己胸口的座標，不能直接加）：to＝釘在這個點（例如撐在墊子上），by＝逐格或固定的位移（公尺）"""
    from mocap import window
    e=E[i]; w=window(len(e['P']),t0,t1,edge,edge)[:,None]; p=e['P']+np.einsum('nij,nj->ni',e['C'],e['W'+z]); d=(np.array(to,float)-p if to is not None else np.asarray(by,float))*w; e['W'+z]=e['W'+z]+np.einsum('nji,nj->ni',e['C'],d)
