"""關節粗細檢查：彎到各角度時，沿著骨頭每一段的截面積跟綁定姿勢比（1＝一樣粗）。python3 girth.py 代號 → 直接混合／加修正"""
import numpy as np,json,sys
from scipy.spatial.transform import Rotation as Ro
from scipy.spatial import ConvexHull
K=sys.argv[1]; ix=json.load(open(f'site/nb_{K}.json')); b=open(f'site/nb_{K}.bin','rb').read(); rd=lambda k,t,c:np.frombuffer(b,t,ix[k][1],ix[k][0]).reshape(-1,c)
p=rd('p','<f4',3).astype(float); w=rd('w','<f4',4).astype(float); j=rd('j','u1',4).astype(int); T=rd('i','<u2',3).astype(int); B=ix['bones']; J={n:np.linalg.inv(np.array(m).reshape(4,4).T)[:3,3] for n,m in zip(B,ix['inv'])}
C=json.load(open(f'site/nc_{K}.json')); cb=open(f'site/nc_{K}.bin','rb').read()
def mor(m):
    o,n=m['at']; v=np.frombuffer(cb,'<u2',n,o); d=np.zeros_like(p); d[v]=np.frombuffer(cb,'<i2',n*3,o+n*2).reshape(-1,3)/1e5; return d
def sec(P,o,d,own):   # 平面切出來的截面，凸包周長
    s=(P-o)@d; t=T[own]; S=s[t]; q=[]
    for a,c in((0,1),(1,2),(2,0)):
        k=S[:,a]*S[:,c]<0; f=S[k,a]/(S[k,a]-S[k,c]); q.append(P[t[k,a]]*(1-f[:,None])+P[t[k,c]]*f[:,None])
    q=np.concatenate(q); e=np.cross(d,[.31,.7,.64]); e/=np.linalg.norm(e); g=np.cross(d,e)
    return ConvexHull(np.c_[q@e,q@g]).area if len(q)>5 else np.nan   # 2D 的 area＝周長
for S in('Left','Right'):
  for kd,names in(('knee',('UpLeg','Leg','Foot')),('elbow',('Arm','ForeArm','Hand'))):
    ms=[m for m in C if m['name'].startswith(f'{S}_{kd}')]; a0,c,e0=(J[S+n] for n in names); U=(c-a0)/np.linalg.norm(c-a0); D=(e0-c)/np.linalg.norm(e0-c); LU=np.linalg.norm(c-a0); LD=np.linalg.norm(e0-c)
    ch=[i for i,x in enumerate(B) if x.startswith((S+'ForeArm',S+'Hand') if kd=='elbow' else (S+'Leg',S+'Foot',S+'Toe'))]; up=[i for i,x in enumerate(B) if x.startswith((S+'Arm',S+'Sh') if kd=='elbow' else (S+'UpLeg',))]
    F=(w*np.isin(j,ch)).sum(1); G=(w*np.isin(j,up+ch)).sum(1); own=(G[T]>.15).all(1)&(np.sign(p[T][:,:,0])==np.sign(c[0])).all(1); ax=np.array(ms[0]['axis']); d1,d2=mor(ms[0]),mor(ms[1]); A,Z=ms[0]['ang'],ms[1]['ang']
    us=[-.45,-.35,-.25,-.18,-.12]; ds=[.12,.18,.25,.35,.5]; Fu=F[T].mean(1)<.5; base=[sec(p,c+U*LU*x,U,own&Fu) for x in us]+[sec(p,c+D*LD*x,D,own&~Fu) for x in ds]
    if S=='Left': print(kd,'離關節：',us,ds)
    for an in(0,15,30,45,65,90,110,130):
        if kd=='elbow' and an>110: continue
        R=Ro.from_rotvec(ax*np.radians(an)).as_matrix(); t=max(0,(an-A)/(Z-A)); w1=an/A if an<A else max(0,1-t); w2=min(1.1,t); o=[]
        for q in(p,p+w1*d1+w2*d2):
            P=(1-F)[:,None]*q+F[:,None]*((q-c)@R.T+c); Dn=R@D; Fu=F[T].mean(1)<.5; o.append([sec(P,c+U*LU*x,U,own&Fu) for x in us]+[sec(P,c+Dn*LD*x,Dn,own&~Fu) for x in ds])
        if S=='Left': print(f'{an:4d} 混合',*(f'{x/y:.2f}' for x,y in zip(o[0],base)),'\n     修正',*(f'{x/y:.2f}' for x,y in zip(o[1],base)))
