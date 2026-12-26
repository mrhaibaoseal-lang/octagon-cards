"""自己擺關鍵格做雙人動作：骨盆、胸、頭給角度，手腳給落點，其餘用反向運動算。
接觸點寫「貼在誰的哪根骨頭、哪一側」，皮膚粗細從模型量，換身體後重跑就會重算。
座標：公尺，x 往前、y 往上；朝向 0 度＝面向 +x，左手邊是 -z。"""
from scipy.spatial.transform import Rotation as Rot
import json,struct
import numpy as np
SG=1
S_=np.array([.912,.929,.925]); un=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def q2m(q):
    x,y,z,w=np.asarray(q,float)/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def m2q(m):
    K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3
    w,v=np.linalg.eigh(K); return v[:,-1]
def rot(a,d):
    a=un(a); d=np.radians(d); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(d)*K+(1-np.cos(d))*K@K
def fr(f,u): # 由前方、上方做出 (前,上,左) 三軸；上方優先
    u=un(u); f=un(np.asarray(f)-u*np.dot(f,u)); return np.stack([f,u,np.cross(u,f)],1)
def head(h): h=np.radians(h); return np.array([np.cos(h),0,np.sin(h)])
def body(yaw,lean,roll=0,turn=0,*m): # 朝向、前傾、往左側倒、繞自己的脊椎往右轉（躺著轉頭轉肩用）
    if m: return np.array([yaw,lean,roll,turn,*m]).reshape(3,3) # 動捕軌跡直接給九個數（前,上,左 三軸）
    f=head(yaw); u=np.array([0,1.,0]); l=np.cross(u,f); R=rot(l,lean); M=fr(R@f,R@u)
    if roll: M=M@rot([1,0,0],-roll)
    return M@rot([0,1,0],turn) if turn else M
def slerp(a,b,t):
    r=a.T@b; c=np.clip((np.trace(r)-1)/2,-1,1); g=np.degrees(np.arccos(c))
    if g<1e-4: return a
    ax=np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]]); return a@rot(ax,g*t)
class Rig:
    def __init__(s,path,bones):
        path,_,sc=path.partition('@'); s.S=np.array([float(x) for x in sc.split(':')]) if sc else S_ # 這位選手的整體縮放：m.glb@.94:.97:.95，沒寫用預設
        b=open(path,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+L]); o=20+L; B=b[o+8:]; N=g['nodes']
        def acc(i):
            a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]; T={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
            of=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); sz=np.dtype(T).itemsize*c
            if st and st!=sz: r=np.stack([np.frombuffer(B,T,c,of+k*st) for k in range(a['count'])])
            else: r=np.frombuffer(B,T,a['count']*c,of).reshape(-1,c)
            r=r.astype(float)
            if a.get('normalized'): r/= {5121:255,5123:65535}[a['componentType']]
            return r
        nm=lambda i:N[i]['name'].replace('mixamorig:',''); par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
        J=g['skins'][0]['joints']; s.J=[nm(j) for j in J]; ix={j:k for k,j in enumerate(J)}
        s.par=[ix.get(par.get(j),-1) for j in J]; s.t=np.array([N[j].get('translation',[0,0,0]) for j in J],float); s.r=[q2m(N[j].get('rotation',[0,0,0,1])) for j in J]
        s.order=[]; 
        def dep(k): return 0 if s.par[k]<0 else 1+dep(s.par[k])
        s.order=sorted(range(len(J)),key=dep); s.i={n:k for k,n in enumerate(s.J)}; s.keys=[x.replace('mixamorig','') for x in bones]
        IB=acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); s.IB=IB; BW=np.linalg.inv(IB); s.B=BW[:,:3,:3]; s.B=np.array([np.stack([un(m[:,c]) for c in range(3)],1) for m in s.B]); s.bp=BW[:,:3,3]
        s.IBs=[acc(k['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[[k['joints'].index(j) for j in J]] for k in g['skins']]; jm=[np.array([J.index(j) for j in k['joints']]) for k in g['skins']]; V=[];JJ=[];W=[];F=[];SK=[];s.part=[];n=0
        for x in N:
            if 'mesh' not in x or x['name'].startswith(('Eye','Tufts','Piping')): 
                if x.get('name','').startswith('Eye'): p=acc(g['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']); setattr(s,x['name'],p.mean(0))
                continue
            for p in g['meshes'][x['mesh']]['primitives']:
                a=p['attributes']; v=acc(a['POSITION']); V.append(v); JJ.append(jm[x['skin']][acc(a['JOINTS_0']).astype(int)]); SK+=[x['skin']]*len(v); W.append(acc(a['WEIGHTS_0'])); F.append(acc(p['indices']).astype(int).reshape(-1,3)+n); n+=len(v); s.part+=[x['name']]*len(v)
        s.V=np.concatenate(V); s.SK=np.array(SK); s.JJ=np.concatenate(JJ); s.W=np.concatenate(W); s.W/=s.W.sum(1,keepdims=True); s.F=np.concatenate(F); s.dom=np.array(s.J)[s.JJ[np.arange(len(s.V)),s.W.argmax(1)]]
        P=lambda n:s.bp[s.i[n]]; y=np.array([0,1.,0]); s.A={} # 每根骨頭的解剖軸（前,上,左），存成骨頭自己的座標
        def put(n,M): s.A[n]=s.B[s.i[n]].T@M
        hl=P('LeftUpLeg')-P('RightUpLeg'); sl=P('LeftArm')-P('RightArm')
        T=lambda l,up:(lambda l,u:np.stack([np.cross(l,u),u,l],1))(un(l),un(np.asarray(up)-un(l)*np.dot(up,un(l)))) # 左 × 上 ＝ 前
        put('Hips',T(hl,y)); put('Spine2',T(sl,P('Neck')-P('Spine'))); put('Head',T(s.Eye_L-s.Eye_R,y))
        s.sp={}
        for sd in('Left','Right'):
            h,k,a,t=[P(sd+n) for n in('UpLeg','Leg','Foot','ToeBase')]
            hx=un(np.cross(k-h,a-k)) # 膝蓋彎的軸
            for n,d in((sd+'UpLeg',k-h),(sd+'Leg',a-k)): d=un(d); l=un(hx-d*np.dot(hx,d)); u=-d; put(n,np.stack([np.cross(l,u),u,l],1))
            d=un(t-a); l=un(np.cross(y,d)); put(sd+'Foot',np.stack([d,np.cross(d,l),l],1)); put(sd+'ToeBase',fr([d[0],0,d[2]],y))
            h,k,a=[P(sd+n) for n in('Arm','ForeArm','Hand')]; hx=un(np.cross(k-h,a-k))
            for n,d in((sd+'Arm',k-h),(sd+'ForeArm',a-k)): d=un(d); l=un(hx-d*np.dot(hx,d)); s.A[n]=s.B[s.i[n]].T@np.stack([d,np.cross(l,d),l],1)
            W0=P(sd+'Hand'); d=un(P(sd+'HandMiddle1')-W0); c=P(sd+'HandIndex1')-P(sd+'HandPinky1'); c=un(c-d*np.dot(c,d)); n=np.cross(c,d); n=n if np.dot(n,P(sd+'HandThumb3')-P(sd+'HandIndex1'))>0 else -n
            s.A[sd+'Hand']=s.B[s.i[sd+'Hand']].T@np.stack([d,n,np.cross(d,n)],1) # 手：(指向,掌心,側)
            s.A[sd+'Shoulder']=s.B[s.i[sd+'Shoulder']].T@s.B[s.i['Spine2']]@s.A['Spine2']
        for n in('Spine','Spine1','Neck'): s.A[n]=s.B[s.i[n]].T@s.B[s.i['Spine2']]@s.A['Spine2']
        s.len={n:np.linalg.norm(s.t[s.i[c]]) for n,c in(('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('RightArm','RightForeArm'),('RightForeArm','RightHand'))}
        s.rel=lambda c,p: s.B[s.i[p]].T@s.B[s.i[c]]
        s.ch={'Hips':'Spine','Spine':'Spine1','Spine2':'Neck','LeftUpLeg':'LeftLeg','RightUpLeg':'RightLeg','LeftLeg':'LeftFoot','RightLeg':'RightFoot','Head':None,'LeftArm':'LeftForeArm','RightArm':'RightForeArm'}
        s.rc={}; s.V0=s.mesh(s.bp,s.B)/s.S
    def skin(s,bone,al,d): # 皮膚離骨頭多遠（從模型量）
        k=(bone,round(al,2),tuple(np.round(d,2)))
        if k not in s.rc:
            R=s.B[s.i[bone]]@s.A[bone]; p=s.bp[s.i[bone]]; L=.24 if bone in('Head',) else np.linalg.norm(s.t[s.i[s.ch[bone]]]); ax=np.array([0,1,0]) if bone in('Hips','Spine','Spine2','Head') else np.array([0,-1,0])
            near={'Hips':('Hips','Spine','LeftUpLeg','RightUpLeg'),'Spine2':('Spine2','Spine1','LeftShoulder','RightShoulder','Neck')}.get(bone,(bone,)); m=np.isin(s.dom,near); v=(s.V0[m]-p)@R-ax*al*L; h=np.abs(v@ax)<.035; v=v[h]; v-=np.outer(v@ax,ax); r=np.linalg.norm(v,axis=1); c=(v@un(d))/(r+1e-9); q=r[c>.93]; s.rc[k]=float(np.percentile(q,85)) if len(q)>3 else (float(np.percentile(r,50)) if len(r) else .06)
        return s.rc[k]
    def fk(s,G): # G：骨頭世界旋轉；回傳位置
        p=np.zeros((len(s.J),3)); R=[None]*len(s.J)
        for k in s.order:
            a=s.par[k]
            if a<0: p[k]=G['p']; R[k]=G['R'][s.J[k]]; continue
            R[k]=G['R'].get(s.J[k]); 
            if R[k] is None: R[k]=R[a]@s.r[k]
            p[k]=p[a]+R[a]@s.t[k]
        return p,R
    def mesh(s,p,R):
        M=np.array([[(np.c_[R[k],p[k]]@I[k]) for k in range(len(s.J))] for I in s.IBs]); h=np.c_[s.V,np.ones(len(s.V))]; o=np.zeros((len(s.V),3))
        for c in range(4): o+=s.W[:,c:c+1]*np.einsum('nij,nj->ni',M[s.SK,s.JJ[:,c]],h)
        return o*s.S
def pchip(T,Y,t):
    T=np.asarray(T,float); Y=np.asarray(Y,float)
    if len(T)==1: return Y[0]
    t=min(max(t,T[0]),T[-1]); h=np.diff(T); d=np.diff(Y,axis=0)/h[:,None]; m=np.zeros_like(Y)
    for i in range(1,len(T)-1):
        a,b=d[i-1],d[i]; w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=a*b>0; m[i][ok]=((w1+w2)/(w1/a[ok]+w2/b[ok]))
    i=min(np.searchsorted(T,t,'right')-1,len(T)-2); x=(t-T[i])/h[i]
    return (1+2*x)*(1-x)**2*Y[i]+x*(1-x)**2*h[i]*m[i]+x*x*(3-2*x)*Y[i+1]+x*x*(x-1)*h[i]*m[i+1]
ch=lambda K,t:K(t) if callable(K) else pchip([k[0] for k in K],[np.ravel(k[1]) for k in K],t) # 軌跡也可以是函式（mocap.py）
_SO=np.array([-2,-1.5,-1,-.5,0,.5,1,1.5,2]); _SW=np.exp(-_SO**2/2); _SW/=_SW.sum()
def flow(k,f): # k['FLOW']：關鍵格之間不要每格煞車。整條軌跡在時間上抹平幾秒；'-' 列出不抹的（拍地、出拳這種要脆的）
    s=k.get('FLOW',0); return [(0,1.)] if not s or f in k.get('-',()) else list(zip(_SO*s,_SW))
def fch(k,f,t): return sum(w*np.asarray(ch(k[f],t+d),float) for d,w in flow(k,f))
def limb(a,b,c,L1,L2,pole,mx=.995): # a 起點、c 目標；回傳中間關節與終點；mx 是最多伸到全長的幾成
    d=c-a; D=np.linalg.norm(d); D2=min(D,(L1+L2)*mx); D2=max(D2,abs(L1-L2)*1.05); d=un(d); x=(L1*L1-L2*L2+D2*D2)/(2*D2); h=np.sqrt(max(L1*L1-x*x,0)); n=pole-d*np.dot(pole,d); return a+d*x+un(n)*h, a+d*D2, D-D2
ZX=np.array([[0,0,1.],[0,1,0],[1,0,0]]) # (前,上,左) 換成 (左,上,前)
def ankle(L,F): # 腳掌相對小腿轉過頭時，拉回真人腳踝的範圍；回傳要多轉多少（世界座標）
    q=Rot.from_matrix(ZX@L.T@F@ZX).as_quat(); t=2*np.degrees(np.arctan2(q[1],q[3])); t=(t+180)%360-180
    x,y,z=(Rot.from_matrix(ZX@L.T@F@ZX)*Rot.from_euler('y',-t,degrees=True)).as_rotvec(degrees=True)
    g,h=[min(1,(180-v)/70) for v in(abs(t),min(180,np.hypot(x,z)))] # 接近反方向時慢慢歸零，免得左右翻面
    a,b,c=np.clip(t,-42,42)*g,np.clip(x,-41,63)*h,np.clip(z,-33,33)*h
    if abs(a-t)+abs(b-x)+abs(c-z)<1e-6: return np.eye(3)
    return L@ZX@(Rot.from_rotvec([b,0,c],degrees=True)*Rot.from_euler('y',a,degrees=True)).as_matrix()@ZX@F.T
pair=lambda r:tuple(r) if isinstance(r,(list,tuple)) else (r,r) # 兩個人可以是不同身體：[紅方 Rig, 藍方 Rig]
def solve(rig,K,t,log=None,ref=False,body_only=False):
    """K[i]：每個人的關鍵格。先算兩人的軀幹和腿，再算手（手可貼在任何人的任何骨頭上）"""
    O=[]; RG=pair(rig)
    for i,k in enumerate(K):
        rig=RG[i]; R={}; A=rig.A; hp=fch(k,'P',t); Rp=body(*fch(k,'Pd',t)); Rc=body(*fch(k,'C',t)); Rh=body(*fch(k,'H',t)); RX=None
        if 'RX' in k: # 整個人繞 x 軸滾：(角度, 軸心 y, 軸心 z, 滾完軸心在 y, z)；骨盆、胸、頭、腳、膝蓋方向都寫滾之前的樣子
            x=ch(k['RX'],t); RX=rot([1,0,0],x[0]); mv=lambda q:RX@(np.asarray(q,float)-[0,x[1],x[2]])+[0,x[3],x[4]]; hp=mv(hp); Rp,Rc,Rh=RX@Rp,RX@Rc,RX@Rh
        p0=hp/rig.S
        R['Hips']=Rp@A['Hips'].T
        bS=[rig.rel(n,'Hips') for n in('Spine','Spine1','Spine2')]; c0=R['Hips']@bS[2]; c1=Rc@A['Spine2'].T
        for n,w,b in zip(('Spine','Spine1','Spine2'),(.33,.7,1),bS): R[n]=slerp(c0,c1,w)@bS[2].T@b
        n0=R['Spine2']@rig.rel('Head','Spine2'); h1=Rh@A['Head'].T; R['Neck']=slerp(n0,h1,.5)@rig.rel('Head','Neck').T; R['Head']=h1
        if 'SP' in k: # 接段落用（comp.py）：下脊、中脊、脖子直接給三軸，彎法跟原段落一樣
            for n,m in zip(('Spine','Spine1','Neck'),ch(k['SP'],t).reshape(3,3,3)): R[n]=m@A[n].T
        sg=fch(k,'SH',t)[0] if 'SH' in k else 0
        for s in('Left','Right'): R[s+'Shoulder']=rot((R['Spine2']@A['Spine2'])[:,0],sg*(1 if s=='Left' else -1)*SG)@R['Spine2']@rig.rel(s+'Shoulder','Spine2') # 聳肩
        g={'p':p0,'R':R}; p,_=rig.fk(g); miss={}
        for s in('Left','Right'):
            f=fch(k,'F'+s[0],t); a=p[rig.i[s+'UpLeg']]; pole=fch(k,'K'+s[0],t); fp=f[:3]
            if RX is not None: pole=RX@pole; fp=mv(fp)
            kn,an,m=limb(a,None,fp/rig.S,rig.len[s+'UpLeg'],rig.len[s+'Leg'],pole); miss[s+'腿']=m
            for n,u,v in((s+'UpLeg',a,kn),(s+'Leg',kn,an)):
                d=un(v-u); h=un(np.cross(kn-a,an-kn)); 
                if np.linalg.norm(np.cross(un(kn-a),un(an-kn)))<.03: h=un(np.cross(d,-un(pole)))
                l=un(h-d*np.dot(h,d)); M=np.stack([np.cross(l,-d),-d,l],1); R[n]=M@A[n].T
            hd=head(f[3]); up=np.array([0,1.,0]); l=np.cross(up,hd); FF=rot(l,17+f[4])  # 平放時腳背往下斜 17 度
            Rf=FF@fr(hd,up)
            if len(f)==6: Rf=Rf@rot([1,0,0],f[5])
            RT=np.eye(3) if RX is None else RX; R[s+'Foot']=RT@Rf@A[s+'Foot'].T; R[s+'ToeBase']=RT@(rot(l,f[4] if f[4]>95 or f[4]<=0 else max(0,min(f[4],90)-55))@fr(hd,up)@(rot([1,0,0],f[5]) if len(f)==6 else np.eye(3)))@A[s+'ToeBase'].T
            if len(f)==21: R[s+'Foot']=f[3:12].reshape(3,3)@A[s+'Foot'].T; R[s+'ToeBase']=f[12:].reshape(3,3)@A[s+'ToeBase'].T # 動捕：腳掌、腳趾直接給三軸
            W=ankle(R[s+'Leg']@A[s+'Leg'],R[s+'Foot']@A[s+'Foot']); R[s+'Foot']=W@R[s+'Foot']; R[s+'ToeBase']=W@R[s+'ToeBase']
        p,Rw=rig.fk(g); O.append(dict(g=g,p=p,R=Rw,miss=miss))
    if body_only: return O
    top=O
    def tgt(x,O=None):
        kind=x[0]; O=top if O is None else O
        if kind=='c': # 某人骨頭座標裡的一點（公尺；前,上,左），站架、舉拳這種沒碰到東西的手用
            _,who,v=x; o=O[who]; rig=RG[who]; return o['p'][rig.i['Spine2']]*rig.S+o['R'][rig.i['Spine2']]@rig.A['Spine2']@np.array(v,float)
        if kind=='cb': # 同 c，但可以指定骨頭：(誰,骨頭,那根骨頭座標裡的一點)，手貼在對方腿上用
            _,who,bn,v=x; o=O[who]; rig=RG[who]; return o['p'][rig.i[bn]]*rig.S+o['R'][rig.i[bn]]@rig.A[bn]@np.array(v,float)
        if kind=='f': # 停在某一刻的位置：拳頭打中後不跟著對方的頭跑
            c=RG[0].__dict__.setdefault('frz',{}); k=(id(K[0]),x[1])
            if k not in c: c[k]=solve(RG,K,x[1],body_only=True)
            return tgt(x[2],c[k])
        if kind=='e': # 肘擊：(手肘落點, 前臂方向)，換算成手腕位置
            return tgt(x[1],O)+un(dirv(x[2],None,O))*RG[0].len['LeftForeArm']*.925
        if kind=='w': return np.array(x[1],float)
        if kind=='arm': # 自己的肩膀往外多少（世界座標），動捕的空手用
            _,who,sd,v=x; return O[who]['p'][RG[who].i[sd+'Arm']]*RG[who].S+np.array(v,float)
        if kind=='mix': return (1-x[1])*tgt(x[2],O)+x[1]*tgt(x[3],O) # 兩個落點依比例混合（動捕的手慢慢貼上對方）
        if kind=='off': return tgt(x[2],O)+x[1]*(tgt(x[3],O)-tgt(x[4],O)) # 沿用別段的拳路，只平移：(比例, 原路徑現在, 新落點, 原路徑的落點)。用 mix 會提早把拳頭拉過去，拳速變快
        if kind=='a': # 抓在別人的前臂上：(誰,左右,沿前臂比例,方向（那人胸口座標）,離骨頭多遠)
            _,who,sd,al,d,gap=x; o=O[who]; rig=RG[who]; e,q=[o['p'][rig.i[sd+z]] for z in('ForeArm','Hand')]; return (e+(q-e)*al)*rig.S+o['R'][rig.i['Spine2']]@rig.A['Spine2']@un(d)*gap
        _,who,bone,al,d,gap=x; o=O[who]; rig=RG[who]; R=o['R'][rig.i[bone]]@rig.A[bone]; q=o['p'][rig.i[bone]]; c=rig.ch.get(bone); L=.24 if bone=='Head' else np.linalg.norm(rig.t[rig.i[c]]); ax=np.array([0,1,0]) if bone in('Hips','Spine','Spine2','Head') else np.array([0,-1,0])
        d=un(d); return (q+R@(ax*al*L+d*(rig.skin(bone,al,d)+gap)))*rig.S
    def dirv(v,o,O=None): # 方向：直接給世界向量，或 (誰,骨頭,向量)
        O=top if O is None else O
        return O[v[0]]['R'][RG[v[0]].i[v[1]]]@RG[v[0]].A[v[1]]@np.array(v[2],float) if isinstance(v[0],int) and isinstance(v[1],str) else np.array(v,float)
    for i,k in enumerate(K):
        rig=RG[i]; o=O[i]; R=o['g']['R']; A=rig.A; o['fg']={}
        for s in('Left','Right'):
            H=k['H'+s[0]]; T=[h[0] for h in H]; j=min(max(np.searchsorted(T,t,'right')-1,0),len(T)-1); n=min(j+1,len(T)-1); w=0 if n==j else np.clip((t-T[j])/(T[n]-T[j]),0,1); xo=H[n][6] if len(H[n])>6 else {}; w=w**xo.get('ease',1); w=w*w*(3-2*w)
            def one(t,f,arc=0): # 某一刻的混合值
                j=min(max(np.searchsorted(T,t,'right')-1,0),len(T)-1); n=min(j+1,len(T)-1); w=0 if n==j else np.clip((t-T[j])/(T[n]-T[j]),0,1); xo=H[n][6] if len(H[n])>6 else {}; w=w**xo.get('ease',1); w=w*w*(3-2*w)
                return (1-w)*f(H[j])+w*f(H[n])+(np.sin(np.pi*w)*(o['R'][rig.i['Spine2']]@rig.A['Spine2']@np.array(xo.get('arc',(0,0,0)),float)) if arc else 0)
            mix=lambda f,arc=0:sum(q*one(t+dt,f,arc) for dt,q in flow(k,'H'+s[0])); wp=mix(lambda h:tgt(h[1]),1)/rig.S; # 手的關鍵格可加第七項：arc＝途中往胸口座標的哪邊繞（公尺）、ease＝大於 1 會晚一點才加速
            sa=rig.fk(o['g'])[0][rig.i[s+'Arm']]*rig.S; el=mix(lambda h:un(tgt(h[1][2][1] if h[1][0]=='f' else h[1][1])-sa) if isinstance(h[2],str) else un(dirv(h[2],o))); o['fg'][s]=mix(lambda h:np.array(h[5] if hasattr(h[5],'__len__') else [h[5]]*5,float))
            sh=rig.i[s+'Shoulder']; ar=rig.i[s+'Arm']
            if 'CL' in k: R[s+'Shoulder']=R['Spine2']@A['Spine2']@k['CL'](t,s)@A[s+'Shoulder'].T # 鎖骨直接照參考段（gptarm.clav），不用算的
            else:
                p,Rw=rig.fk(o['g']); a=p[ar]; c=p[sh]; reach=(rig.len[s+'Arm']+rig.len[s+'ForeArm']); d=np.linalg.norm(wp-a); ax=np.cross(un(a-c),un(wp-c)); ang=np.degrees(np.arcsin(min(1,np.linalg.norm(ax)))); amt=min(25,ang)*np.clip((d/reach-.55)/.4,0,1)
                if amt>.1: R[s+'Shoulder']=rot(ax,amt)@R[s+'Shoulder']
                if 'SM' in k: # 鎖骨跟著上臂走：上臂離開原本方向多少，肩胛先轉三成（最多 28 度），剩下才由肩關節轉
                    p,Rw=rig.fk(o['g']); e=limb(p[ar],None,wp,rig.len[s+'Arm'],rig.len[s+'ForeArm'],el)[0]; u=un(R[s+'Shoulder']@rig.rel(s+'Arm',s+'Shoulder')@rig.t[rig.i[s+'ForeArm']]); v=un(e-p[ar]); R[s+'Shoulder']=rot(np.cross(u,v)+1e-9,min(28,k['SM']*np.degrees(np.arccos(np.clip(u@v,-1,1)))))@R[s+'Shoulder']
            p,Rw=rig.fk(o['g']); a=p[ar]; e,wr,m=limb(a,None,wp,rig.len[s+'Arm'],rig.len[s+'ForeArm'],el,.955 if 'SM' in k else .995); o['miss'][s+'手']=m
            for n2,u,v in((s+'Arm',a,e),(s+'ForeArm',e,wr)):
                d=un(v-u); h=np.cross(e-a,wr-e); h=un(h) if np.linalg.norm(h)>1e-3 else un(np.cross(d,-el)); l=un(h-d*np.dot(h,d)); R[n2]=np.stack([d,np.cross(l,d),l],1)@A[n2].T
            if 'SM' in k: # 上臂自轉超過 40 度的部分只留四成，其餘讓手肘附近的皮分擔，腋下才不會絞破
                ax=un(rig.t[rig.i[s+'ForeArm']]); q=Rot.from_matrix((R[s+'Shoulder']@rig.rel(s+'Arm',s+'Shoulder')).T@R[s+'Arm']).as_quat(); tw=(2*np.degrees(np.arctan2(q[:3]@ax,q[3]))+180)%360-180; R[s+'Arm']=R[s+'Arm']@rot(ax,-np.sign(tw)*max(0,abs(tw)-40)*k.get('RS',.6))
            f=un(wr-e); Hn=R[s+'ForeArm']@rig.rel(s+'Hand',s+'ForeArm')
            def hand(h): # 這個關鍵格的手掌，相對前臂拆成「彎」和「扭」；手腕最多彎 78 度
                hd=f if isinstance(h[3],str) else un((1-h[3][1])*f+h[3][1]*h[3][2]) if h[3][0]=='f+' else un(dirv(h[3],o)); pn=dirv(h[4],o); hn=un(pn-hd*np.dot(pn,hd)); M=np.stack([hd,hn,np.cross(hd,hn)],1); b=np.degrees(np.arccos(np.clip(np.dot(f,hd),-1,1)))
                if 'WM' in k and b>k['WM']: M=rot(np.cross(hd,f),(b-k['WM'])*.85)@M; b=k['WM']+(b-k['WM'])*.15 # 握拳時手背要跟前臂一直線：超過 WM 度的彎只留一成半
                if b>78: M=rot(np.cross(hd,f),b-78)@M
                Hw=M@A[s+'Hand'].T; q=m2q(Hw@Hn.T); tw=np.degrees(2*np.arctan2(np.dot(q[:3],f),q[3])); tw=(tw+180)%360-180
                return tw,rot(f,-tw)@Hw
            # 換動作的途中，手掌先照「各關鍵格當下、相對前臂的角度」混合，快到位才貼準目標：不會抄近路翻一圈，也不會跳
            lim=lambda x:np.clip(x,-85,85)
            def ori(t): # 某一刻的手掌：(顯示用扭角, 夾過的扭角, 相對前臂的手掌)
                j=min(max(np.searchsorted(T,t,'right')-1,0),len(T)-1); n=min(j+1,len(T)-1); w=0 if n==j else np.clip((t-T[j])/(T[n]-T[j]),0,1); w=w**(H[n][6] if len(H[n])>6 else {}).get('ease',1); w=w*w*(3-2*w)
                ta,Ha=hand(H[j]); hold=ref or 'dense' in k or w==0 or w==1 or H[j][1]==H[n][1]
                if hold: tb,Hb=hand(H[n]) if not ref else (ta,Ha)
                else:
                    tb,Hb=hand(H[n]); r=rig.__dict__.setdefault('handref',{}); q2=[]
                    for m,tw,HH,g2 in((j,ta,Ha,1-w),(n,tb,Hb,w)):
                        key=(id(H),m)
                        if key not in r: r[key]=solve(RG,K,T[m],ref=True)[i]['hr'][s]
                        t0,D0=r[key]; u=np.clip((g2-.5)/.5,0,1); u=u*u*(3-2*u); dt=(tw-t0+180)%360-180
                        q2.append((t0+u*dt,Hn@slerp(D0,Hn.T@HH,u)))
                    (ta,Ha),(tb,Hb)=q2
                if t==t_: o.setdefault('hr',{})[s]=(ta,Hn.T@Ha)
                return (1-w)*ta+w*tb,(1-w)*lim(ta)+w*lim(tb),slerp(Ha,Hb,w)
            t_=t; V=[(w,ori(t+d)) for d,w in ([(0,1.)] if ref else flow(k,'H'+s[0]))]; q0=m2q(V[len(V)//2][1][2]); qs=[m2q(v[2]) for _,v in V]
            q=sum(w*(x if x@q0>=0 else -x) for (w,_),x in zip(V,qs)); tc=sum(w*v[1] for w,v in V); o.setdefault('tw',{})[s]=sum(w*v[0] for w,v in V)
            Hw=rot(f,tc)@(V[0][1][2] if len(V)==1 else Rot.from_quat(q/np.linalg.norm(q)).as_matrix())
            R[s+'ForeArm']=rot(f,tc*.65)@R[s+'ForeArm']; R[s+'Hand']=Hw
        o['p'],o['R']=rig.fk(o['g'])
    return O
def wind(P,V,F):
    A,B,C=V[F[:,0]],V[F[:,1]],V[F[:,2]]; r=[]
    for q in P:
        a,b,c=A-q,B-q,C-q; la,lb,lc=[np.sqrt((x*x).sum(1)) for x in(a,b,c)]; n=(a*np.cross(b,c)).sum(1); d=la*lb*lc+(a*b).sum(1)*lc+(b*c).sum(1)*la+(c*a).sum(1)*lb; r.append(abs(np.arctan2(n,d).sum())/(2*np.pi))
    return np.array(r)
def depth(P,V): # 離皮膚最近頂點
    return np.array([np.sqrt(((V-q)**2).sum(1).min()) for q in P])
def inside(P,V,F,T): # 先用最近的頂點篩掉離皮膚 14 公分以上的點（身體裡不可能這麼深），剩下的才算繞數
    r=np.zeros(len(P),bool); near=T.query(P)[0]<.14
    if near.any(): r[near]=wind(P[near],V,F)>.5
    return r
def core(rig,O):
    RG=pair(rig)
    for rig in RG:
      if not hasattr(rig,'fw'): d=rig.dom[rig.F[:,0]]; h=np.char.find(d.astype(str),'Hand')>=0; rig.fw=rig.F[~h]; rig.fo=rig.F[np.array([any(x in q for x in('Hips','Spine','Neck','Head','UpLeg')) and 'Hand' not in q or q.endswith('Leg') for q in d])]
    M=[RG[i].mesh(o['p'],o['R']) for i,o in enumerate(O)]; r=[]
    from scipy.spatial import cKDTree
    TR=[cKDTree(m[::2]) for m in M]
    for i,o in enumerate(O):
        for s,z in(('Left','左'),('Right','右')):
            for n,a,b,st in(('上臂','Arm','ForeArm',.6),('前臂','ForeArm','Hand',0),('手','Hand','HandMiddle1',0),('大腿','UpLeg','Leg',.3),('小腿','Leg','Foot',0)):
                P,Q=[o['p'][rig.i[s+x]]*RG[i].S for x in(a,b)]; L=np.linalg.norm(Q-P)*100
                for who in(i,1-i):
                    if who==i and n in('大腿','小腿'): continue
                    a0=st if who==i else .1; X=P+(Q-P)*(a0+(1-a0)*(np.arange(6)+.5)/6)[:,None]; lo,hi=M[who].min(0),M[who].max(0)
                    if ((X<lo)|(X>hi)).any(1).all(): continue
                    w=inside(X,M[who],RG[who].fo if who==i else RG[who].fw,TR[who])
                    if w.any(): r.append((f"{'紅藍'[i]}{z}{n}→{'自己' if who==i else '對方'}",round(w.mean()*(1-a0)*L)))
        # 頭心、胸、骨盆離對方身體
    X=np.array([O[i]['p'][rig.i[n]]*RG[i].S for i in(0,1) for n in('Head','Spine2','Spine','Hips')])
    for i in(0,1):
        P=X[i*4:i*4+4]; w=inside(P,M[1-i],RG[1-i].fw,TR[1-i])
        for n,x in zip(('頭','胸','腰','骨盆'),w):
            if x: r.append((f"{'紅藍'[i]}{n}→對方",99))
    # 只量頭心會漏掉「額頭、臉插進對方肩膀」：再抽樣頭皮的點
    for rig in RG:
      if not hasattr(rig,'hv'): rig.hv=np.where(rig.dom=='Head')[0][::25]
    for i in(0,1):
        H=M[i][RG[i].hv]; j=M[1-i]
        if ((H>j.min(0))&(H<j.max(0))).all(1).any():
            x=inside(H,j,RG[1-i].fw,TR[1-i]).mean()*100
            if x>12: r.append((f"{'紅藍'[i]}頭皮→對方",round(x)))
    low=[m[:,1].min()*100 for m in M]
    return r,low,M
def bake(rig,K,T,name,meta):
    RG=pair(rig); n=int(round(T*60))+1; f=[dict(q=[],p=[],g=[],st=[]) for _ in K]; X=[]
    for t in range(n):
        O=solve(RG,K,t/60); X.append(O)
        for i,o in enumerate(O):
            rig=RG[i]
            for b in rig.keys:
                k=rig.i[b]; q=m2q(o['R'][k] if rig.par[k]<0 else o['R'][rig.par[k]].T@o['R'][k]); j=len(f[i]['q'])-len(rig.keys)*4
                if j>=0 and np.dot(q,f[i]['q'][j:j+4])<0: q=-q
                f[i]['q']+=[round(float(x)*1e4,1) for x in q]
            f[i]['st'].append(round(float(ch(K[i]['ST'],t/60)[0]),3) if 'ST' in K[i] else 0)
            f[i]['p']+=[round(float(x),4) for x in o['g']['p']]; f[i]['g']+=[round(float(x)*100) for s in('Left','Right') for x in o['fg'][s]]
    c=[np.mean([o['p'][RG[i].i['Hips']]*RG[i].S for i,o in enumerate(O)],0) for O in X]; z=[0]*n
    return dict(meta,n=n,th=z,c=[0]*(2*n),name=name,raw=1,mat=1,f=f),X
