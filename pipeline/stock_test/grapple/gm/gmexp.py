"""GrappleMap 關鍵姿勢 → 我們骨架用的旋轉。輸出格式與 gexp.py 相同。python3 gm/gmexp.py"""
import sys,json; sys.path[:0]=['/tmp/w/gm','/tmp/w']
from gm import *
from gexp import N,Ro,gf
from scipy.interpolate import PchipInterpolator
E=[e for e in load() if len(e[2])>1]
ix={n:i for i,n in enumerate(J)}
def align(a,b):
    """b 轉成和 a 的最後姿勢重合"""
    best=None
    for s,m,_ in variants(b[0]):
        q=b[:,::-1] if s else b
        if m: q=q[:,:,MIR]*np.array([-1,1,1])
        e=np.abs(sig(a)-sig(q[0])).max()
        if best is None or e<best[0]: best=(e,q,s,m)
    e,q,s,m=best; x=q[0].reshape(-1,3); y=a.reshape(-1,3); cx,cy=x.mean(0),y.mean(0); u,v=x-cx,y-cy
    t=np.arctan2((u[:,2]*v[:,0]-u[:,0]*v[:,2]).sum(),(u[:,0]*v[:,0]+u[:,2]*v[:,2]).sum()); R=Ro.from_euler('y',t).as_matrix(); o=cy-R@cx; o[1]=0
    q=q@R.T+o; print('  接點差 cm',round(np.linalg.norm(q[0]-a,axis=-1).max()*100,1),'交換',s,'鏡像',m); return q
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def basis(p,s):  # 主軸 p、次軸參考 s → 正交基底（欄向量）
    p=nz(p); s=nz(s-(s*p).sum(-1,keepdims=True)*p); return np.stack([p,s,np.cross(p,s)],-1)
def fr(p,s,rp,rs): return basis(p,s)@basis(np.array(rp,float),np.array(rs,float)).T
def rots(X):
    g=lambda n:X[:,ix[n]]; n=len(X); O={}
    lr=nz(g('LHip')-g('RHip')); mh=(g('LHip')+g('RHip'))/2; sh=nz(g('LSho')-g('RSho')); ms=(g('LSho')+g('RSho'))/2
    pel=fr(lr,g('Core')-mh,[1,0,0],[0,1,0]); ch=fr(sh,g('Neck')-g('Core'),[1,0,0],[0,1,0])
    mix=lambda a,b,w:(Ro.from_matrix(a)*Ro.from_rotvec((Ro.from_matrix(a).inv()*Ro.from_matrix(b)).as_rotvec()*w)).as_matrix()
    O['Hips']=pel; O['LowerBack']=mix(pel,ch,.33); O['Spine']=mix(pel,ch,.67); O['Spine1']=ch
    hd=fr(g('Head')-g('Neck'),ch[:,:,0],[0,1,0],[1,0,0]); O['Head']=mix(ch,hd,.8); O['Neck']=mix(ch,hd,.45)
    for s,sg in (('L',1),('R',-1)):
        S={'L':'Left','R':'Right'}[s]; h,k,a=g(s+'Hip'),g(s+'Knee'),g(s+'Ank'); d1,d2=nz(k-h),nz(a-k); c=np.cross(d1,d2); w=np.clip((np.linalg.norm(c,axis=-1,keepdims=True)-.1)/.35,0,1); hx=nz(c)*w+pel[:,:,0]*(1-w)*.6
        hx=gf(hx,4,axis=0,mode='nearest'); O[S+'UpLeg']=fr(-d1,hx,[0,1,0],[1,0,0]); L=fr(-d2,hx,[0,1,0],[1,0,0]); O[S+'Leg']=L
        f=fr(g(s+'Toe')-g(s+'Heel'),a-(g(s+'Heel')*.7+g(s+'Toe')*.3),[0,0,1],[0,1,0]); O[S+'Foot']=f; O[S+'ToeBase']=f
        p,e,r=g(s+'Sho'),g(s+'Elb'),g(s+'Wri'); d1,d2=nz(e-p),nz(r-e); c=np.cross(d1,d2)*(-sg); w=np.clip((np.linalg.norm(c,axis=-1,keepdims=True)-.1)/.35,0,1)
        hy=gf(nz(c)*w+ch[:,:,1]*(1-w)*.6,4,axis=0,mode='nearest'); src=[.9903*sg,-.139,0]; O[S+'Shoulder']=ch; O[S+'Arm']=fr(d1,hy,src,[0,1,0]); O[S+'ForeArm']=fr(d2,hy,src,[0,1,0]); O[S+'Hand']=O[S+'ForeArm']
    return Ro.from_matrix(np.stack([O[b] for b in N],1).reshape(-1,3,3)).as_quat().reshape(n,22,4)
# dt＝每個關鍵姿勢間的秒數：蓄力慢、發力快
TAKES={'rnc':dict(e=[(441,None),(636,None)],dt=[[.26,.20,.13,.11,.11,.13],[.16,.12,.10,.09,.09,.10,.12]],hold=[.42,3.3],yaw=float(sys.argv[1]) if len(sys.argv)>1 else 0,red=0,zoom=[1.3,1.5]),
       'tri':dict(e=[(103,None),(78,None)],dt=[[.16,.15,.13,.12,.12,.12,.14],[.13,.11,.13]],hold=[.22,2.6],yaw=float(sys.argv[2]) if len(sys.argv)>2 else 0,red=1,zoom=[0,1.5])}
out={'bones':N,'h0':.976,'takes':{}}
for k,c in TAKES.items():
    print(k); K=None;t=[0.]
    P0=.3; t=[0.]; marks=[]
    for (e,m),dt,h in zip(c['e'],c['dt'],c['hold']):
        q=E[e][2][:m]
        if K is None: K=[q[0]]+list(q); t+=[P0]+list(P0+np.cumsum(dt))
        else: q=align(K[-1],q); K+=list(q[1:]); t+=list(t[-1]+np.cumsum(dt))
        marks.append(round(t[-1],3))
        if h: K.append(K[-1]); t.append(t[-1]+h)
    K=np.array(K); T=np.arange(0,t[-1]+1e-6,1/60); X=PchipInterpolator(t,K,axis=0)(T); X=gf(X,2.4,axis=0,mode='nearest')
    if c['red']: X=X[:,::-1]
    X[...,1]-=gf(X[...,1].min((1,2)),4)[:,None,None]
    n=len(X); pel=[(X[:,w,8]+X[:,w,9])/2 for w in (0,1)]; a,b=pel; d=gf(b-a,30,axis=0,mode='nearest')
    y0=np.radians(c['yaw']); cc=gf(X.mean((1,2)),25,axis=0,mode='nearest'); cc[:,1]=0; th=np.full(n,y0); Y=Ro.from_euler('y',y0).as_matrix()
    R=dict(n=n,marks=[0],air=[],hit=0,gm=marks,zoom=c['zoom'],tight=.8,snd=[],th=th.round(4).tolist(),c=cc[:,[0,2]].round(4).ravel().tolist(),f=[])
    for w in (0,1):
        Q=(Ro.from_matrix(Y)*Ro.from_quat(rots(X[:,w]).reshape(-1,4))).as_quat().reshape(n,22,4)
        for f in range(1,n): m=(Q[f]*Q[f-1]).sum(1)<0; Q[f][m]*=-1
        Q=gf(Q,1.6,axis=0,mode='nearest'); Q/=np.linalg.norm(Q,axis=-1,keepdims=True); j=(X[:,w]-cc[:,None])@Y.T
        R['f'].append(dict(q=Q.round(4).ravel().tolist(),p=((j[:,8]+j[:,9])/2+[0,.04,0]).round(4).ravel().tolist(),j=[]))
    out['takes'][k]=R; print(' ',marks,n,'格',round(n/60,2),'秒')
json.dump(out,open('/tmp/w/site/grap.json','w'),separators=(',',':'))
