"""寫實版身體貼圖：高面數模型的真凹凸 → 法線圖；乾淨膚色（3D 雜訊，不受展開圖拉扯）＋毛孔、紅潤、痣、體毛、乳頭 → 底色。python3 body_real.py bake|paint"""
import numpy as np,sys,os
from scipy import ndimage as nd
from PIL import ImageDraw
from texlib import *
from bbake import ras
R=2048; G=nd.gaussian_filter; O='out_real/'
def baking():
    z=np.load('hiB_in.npz'); g=z['G'].copy(); g[...,1]=1-g[...,1]; h,_=ras(z['T'],g,z['A'],R)
    p,n,u,T=geo('m_Body'); l,hit=ras(T,u[T],np.c_[p,n].astype(np.float32),R); np.savez('body_maps.npz',h=h,l=l,hit=hit)
def n3(P,cell,seed,octv=2):
    """3D 雜訊，cell＝顆粒大小（公尺）"""
    o=0; w=0
    for k in range(octv):
        lat=np.random.default_rng(seed+k).normal(size=(48,48,48)).astype('f4'); q=(P/(cell/2**k)).reshape(-1,3).T+17.3*k
        o=o+nd.map_coordinates(lat,q,order=1,mode='grid-wrap').reshape(P.shape[:2])*.6**k; w+=.36**k
    return o/np.sqrt(w)/.6
def frame(P,N,hit):
    """three.js 法線圖用的座標軸（和 getTangentFrame 相同）"""
    ok=nd.binary_erosion(hit,iterations=2); Pu=np.gradient(P,axis=1)*R; Pv=np.gradient(P,axis=0)*R; Gu=np.cross(Pv,N); Gv=np.cross(N,Pu); d=(Pu*Gu).sum(-1,keepdims=True); d=np.where(np.abs(d)<1e-9,1e-9,d); Gu/=d; Gv/=d
    m=np.maximum(np.linalg.norm(Gu,axis=-1),np.linalg.norm(Gv,axis=-1)); m=np.where(ok,m,np.median(m[ok])); return np.minimum(m,np.percentile(m[ok],99.5)),ok
def bump(h,m,ok,lim=.9):
    """高度（公尺）→ 法線圖"""
    a=-np.gradient(h,axis=1)*R*m; b=-np.gradient(h,axis=0)*R*m; s=np.hypot(a,b); k=np.where(ok,np.tanh(s/lim)*lim/np.maximum(s,1e-9),0); q=np.stack([a*k,b*k,np.ones_like(a)],-1); q/=np.linalg.norm(q,axis=-1,keepdims=True); ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); return q[tuple(ix)]*.5+.5
def sv(a,n,q=90):
    im=Image.fromarray((np.clip(a,0,1)*255).astype('u1')); im.save(O+n+'.webp',quality=q,method=4); print(n,im.size,os.path.getsize(O+n+'.webp')//1024,'KB')
SKIN={'m':(67.5,13.2,19.5,1.),'t':(62.5,14.6,24.,.45)}   # 膚色 Lab、體毛多寡
try:   # 照片流程的選手：膚色寫在 body.json
    import json; SKIN.update({k:tuple(v['skin']) for k,v in json.load(open('/tmp/bodies/body.json')).items() if isinstance(v,dict) and 'skin' in v})
except FileNotFoundError: pass
def paint(K='m',gain=2.2):
    z=np.load('body_maps.npz' if K=='m' else f'body_maps_{K}.npz'); h=z['h']; l=z['l']; hit=z['hit']; r=h[...,6:9]; cav=h[...,9]; N=l[...,3:]/np.maximum(np.linalg.norm(l[...,3:],axis=-1,keepdims=True),1e-6); m,ok=frame(l[...,:3],N,hit)
    x=np.abs(r[...,0]); y=r[...,1]; zz=r[...,2]; hand=ss(.60,.66,x); arm=ss(.24,.30,x)
    micro=n3(r,.004,40,2)*.00006
    H=G(cav,2.6)*gain*(1-.6*ss(.50,.56,x)); new='nm' in z.files; nm=bump(micro if new else H+micro,m,ok)
    if new: q=(nm*2-1)+(z['nm']-np.array([0,0,1.])); nm=q/np.linalg.norm(q,axis=-1,keepdims=True)*.5+.5   # 新底模：直接用高面數的法線
    kk=(ss(1.50,1.44,zz)*(1-(0 if new else .9)*np.exp(-((x-.40)/.035)**2)))[...,None]; sv(nm*kk+np.array([.5,.5,1.])*(1-kk),K+'r_BodyN',90)
    c=np.clip(cav/(.006 if new else .0025),-1,1)*(.6 if new else 1)
    mel=n3(r,.11,1,3); hem=n3(r,.045,5,3); fine=n3(r,.009,9,2)
    limb=lambda q,a,b:np.exp(-((q-a)/b)**2)
    elbow=limb(x,.40,.035)*(x<.5); knee=limb(zz,.49,.05)*(y<-.02)*(x<.3); foot=ss(.14,.05,zz)
    S0=SKIN[K[-1]]; c=c*(1-.9*np.exp(-((x-.40)/.035)**2)); L=S0[0]+mel*.9+fine*.45+np.where(c>0,c*1.6,c*4.2)-1.8*arm-2.*foot-2.2*elbow-1.6*knee
    a=S0[1]+hem*.95+fine*.3-np.where(c<0,c,0)*2.2+3.*elbow+2.6*knee+3.4*foot+3.*hand
    b=S0[2]+mel*.8-hem*.35+1.6*arm-1.*foot
    flat=np.stack([L,a,b],-1)
    # 乳頭
    for s in(-1,1):
        d=np.sqrt((r[...,0]-s*(.148 if new else .112))**2+((zz-(1.333 if new else 1.262))*1.12)**2+(0 if not new else 0)); front=y<-.02; w=ss(.0165,.0075,d+.0010*fine)*front; L-=w*10; a+=w*4.2; b+=w*1.5; w=ss(.0048,.003,d)*front; L-=w*4; a+=w*2
    # 痣、小斑
    g=np.random.default_rng(3); I=np.argwhere(ok); lab_=np.stack([L,a,b],-1)
    for i in I[g.integers(len(I),size=70)]:
        s=g.uniform(.6,1.5); y0,x0=i; Y,X=np.ogrid[-6:7,-6:7]; w=np.exp(-(X*X+Y*Y)/(2*s*s))*g.uniform(.35,.95); ys=slice(max(y0-6,0),y0+7); xs=slice(max(x0-6,0),x0+7); t=lab_[ys,xs]; w=w[-t.shape[0]:,-t.shape[1]:]; t[...,0]-=w*16; t[...,1]+=w*2
    # 體毛：小腿、前臂、胸口，順著往下長
    gx,gy=np.gradient(zz,axis=1),np.gradient(zz,axis=0); ax,ay=np.gradient(x,axis=1),np.gradient(x,axis=0)
    D=1.0*ss(.10,.18,zz)*ss(.62,.42,zz)*(x<.3)+.6*ss(.40,.46,x)*ss(.60,.56,x)+.42*np.exp(-(x/.075)**2-((zz-1.30)/.07)**2)*(y<-.03)+.35*np.exp(-(x/.018)**2)*ss(.95,1.0,zz)*ss(1.15,1.08,zz)*(y<-.03)
    D*=ok*S0[3]; pick=I[g.integers(len(I),size=150000)]; pick=pick[g.random(len(pick))<D[pick[:,0],pick[:,1]]]
    S=2; S_='/tmp/w/site/'; im=Image.new('L',(R*S,R*S),0); dr=ImageDraw.Draw(im)
    for yy,xx in pick:
        k=x[yy,xx]>.35; dx,dy=(ax[yy,xx],ay[yy,xx]) if k else (-gx[yy,xx],-gy[yy,xx]); t=np.arctan2(dy,dx)+g.normal(0,.35); q=g.uniform(4,9)*S; dr.line([xx*S-np.cos(t)*q/2,yy*S-np.sin(t)*q/2,xx*S+np.cos(t)*q/2,yy*S+np.sin(t)*q/2],fill=int(g.uniform(50,130)),width=1)
    w=np.asarray(im.resize((R,R),Image.Resampling.BOX),'f4')/255*ok; print('體毛',len(pick)); lab_[...,0]-=w*42; lab_[...,1]-=w*5; lab_[...,2]-=w*8
    if os.path.exists(f'ink_{K}.npz'):   # 刺青：ink_t.py 從官方照片攤好的（照片和成品都不進 repo）
        q=np.load(f'ink_{K}.npz'); w=q['w'][...,None]*.96; lab_=lab_*(1-w)+(q['C']*np.array([1,.86,.86])+np.array([2.,0,0]))*w
    if os.path.exists(f'photo_{K[-1]}.npz') and new:   # photoskin.py＋fillskin.py：刺青、肌肉線條、痣、體毛都取自本人照片
        q=np.load(f'photo_{K[-1]}.npz'); w=q['w'][...,None]; lab_=lab_*(1-w)+flat*w+q['D']*np.array([1,1.,1.]); lab_[...,0]=lab_[...,0].clip(6,92)
    sv(toRGB(lab_),K+'r_Body',92)
if __name__=='__main__': baking() if sys.argv[1]=='bake' else paint(sys.argv[2])
