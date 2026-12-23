# 寫實與手繪兩套貼圖、毛髮幾何、眼球 → glb。座標：x 左右、y 上、z 前（公尺）
import numpy as np, bpy, trimesh, sys
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from PIL import Image; from scipy.ndimage import map_coordinates, distance_transform_edt as EDT, gaussian_filter as GF
S=2048; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); lin=lambda c:((np.array(c)/255+.055)/1.055)**2.4
srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055); mix=lambda c,t,w:c+(np.asarray(t)-c)*np.clip(w,0,1)[:,None]
rg=np.random.default_rng(5); LAT=rg.random((64,64,64)).astype(np.float32)
vn=lambda p,f,o=0.:map_coordinates(LAT,((p+o)*f).T%64,order=1,mode='grid-wrap')*2-1
fbm=lambda p,f,n=4:sum(.5**i*vn(p,f*2**i,i*3.7) for i in range(n))/sum(.5**i for i in range(n))
def cells(p,size,want=False):
    q=p/size; b=np.floor(q).astype(int); d=np.full(len(p),9.); r=np.zeros(len(p)); C=np.zeros_like(p)
    for o in np.ndindex(3,3,3):
        c=b+np.array(o)-1; i=c%64; h=np.stack([LAT[i[:,0],i[:,1],i[:,2]],LAT[i[:,1],i[:,2],i[:,0]],LAT[i[:,2],i[:,0],i[:,1]]],1); cc=c+.5+.85*(h-.5); e=((cc-q)**2).sum(1); m=e<d; d[m]=e[m]; r[m]=(h[m,0]*7.13+h[m,1]*3.7)%1; C[m]=cc[m]*size
    return (np.sqrt(d),r,C) if want else (np.sqrt(d),r)
u=np.load('uv.npz'); B=np.load('base.npz'); M=np.load('mask.npz'); v,lm=B['v'].copy(),B['lm']; T,uv=u['T'],u['uv']; tri,W,ys,xs=u['tri'],u['W'],u['ys'],u['xs']
at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1)
# 嘴唇略加厚
lc=lm[48:60].mean(0); e=np.exp(-((v[:,0]-lc[0])/.017)**2)*(v[:,2]>lc[2]-.022)*(1-B['mouth_sock']); v[:,2]+=e*(.0007*np.exp(-((v[:,1]-(lm[66,1]-.0045))/.0045)**2)+.0003*np.exp(-((v[:,1]-(lm[62,1]+.0035))/.0032)**2))
def vnorm(v,T): 
    n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); o=np.zeros_like(v); [np.add.at(o,T[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
nv=vnorm(v,T); used=np.unique(T)
bv=BVHTree.FromPolygons(v.tolist(),T.tolist()); ao=np.ones(len(v)); dirs=rg.normal(size=(40,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
for i in used:
    if v[i,1]<.1: continue
    n=nv[i]; o=Vector(v[i]+n*.0006); k=0
    for d in dirs:
        dd=d+n*1.0; h=bv.ray_cast(o,Vector(dd/np.linalg.norm(dd)),.05)[3]; k+=h is None
    ao[i]=k/40
ao=at(ao); p=at(v); n=at(nv); n/=np.linalg.norm(n,axis=1,keepdims=True); hair,brow,lip,ear=[M[k].astype(float) for k in('hair','brow','lip','ear')]
X=p.copy(); X[:,0]=abs(X[:,0]); bl=lambda c,r:np.exp(-((X-c)**2).sum(1)/r**2); m=np.zeros((S,S),bool); m[ys,xs]=1
eyeC=lm[42:48].mean(0); nose=lm[30]; chk=lm[45]+[0,-.030,-.004]
lipline=np.abs(p[:,1]-np.interp(p[:,0],lm[[48,60,61,62,63,64,54],0],(lm[[48,60,61,62,63,64,54],1]+lm[[48,60,67,66,65,64,54],1])/2)); mouth=np.exp(-(lipline/.0011)**2)*(abs(p[:,0])<.027)*(p[:,2]>lc[2]-.02)
lash=np.zeros(len(p)); 
for E in (lm[36:42],lm[42:48]):
    pts=[np.array([np.interp(t,np.arange(4),E[:4,k]) for k in range(3)]) for t in np.linspace(0,3,16)]; lash=np.maximum(lash,np.exp(-(np.min([np.linalg.norm(p-q,axis=1) for q in pts],0)/.0016)**2))
idx=EDT(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((S,S)+a.shape[1:],np.float32); g[ys,xs]=a; return g[idx[0],idx[1]]
def save(nm,c,h=None,r=None):
    Image.fromarray((grid(srgb(np.clip(c,0,1)))*255+.5).astype(np.uint8)).save(f'site/{nm}_col.webp',quality=90)
    if h is None: return
    H=grid(h); P=grid(p); N=np.zeros((S,S,3),np.float32); N[...,2]=1
    for ax,k in((1,0),(0,1)):
        dP=np.linalg.norm(np.roll(P,-1,ax)-np.roll(P,1,ax),axis=2); ok=m&np.roll(m,2,ax)&np.roll(m,-2,ax)&(dP<.01)&(dP>1e-7); g=np.zeros((S,S)); g[ok]=-(np.roll(H,-1,ax)-np.roll(H,1,ax))[ok]/dP[ok]; N[...,k]=np.clip(g,-1.4,1.4)
    N/=np.linalg.norm(N,axis=2)[...,None]; Image.fromarray(((N*.5+.5)*255+.5).astype(np.uint8)).save(f'site/{nm}_nrm.webp',quality=90)
    O=np.stack([grid(ao**1.1),grid(np.clip(r,0,1)),np.zeros((S,S))],2); Image.fromarray((O*255).astype(np.uint8)).resize((1024,1024)).save(f'site/{nm}_orm.webp',quality=88)
import os; os.makedirs('site',exist_ok=True)
# ── 寫實 ──
q=p+.012*np.stack([vn(p,60,1),vn(p,60,2),vn(p,60,3)],1); a=fbm(q,14); N_=len(p)
c=np.tile(lin((208,156,113)),(N_,1)); c*=(1+.10*a)[:,None]; c=mix(c,lin((202,122,94)),.30*ss(-.1,.6,fbm(q,45,3)+.1)); c=mix(c,lin((222,176,132)),.25*ss(0,.6,fbm(p+5,26,3)))
red=lin((198,98,74)); c=mix(c,red,.50*bl(nose+[0,-.004,-.004],.015)+.32*bl(chk,.022)+.55*ear); c=mix(c,lin((140,84,68)),.55*bl(eyeC+[0,-.007,.002],.012)+.60*bl(eyeC+[-.013,.004,.004],.010))
pr,_=cells(p,.00115); fd,fi=cells(p,.0065); c*=(1-.10*ss(.32,.1,pr))[:,None]; c=mix(c,c*.62,.5*ss(.22,.1,fd)*(fi>.94)); c*=(.55+.45*ao)[:,None]
h=-.00005*ss(.42,.08,pr)+.00003*fbm(p,900,2)+.00008*fbm(p,190,2); r=.50+.05*a
fr=ss(.030,.0,abs(p[:,0]))*0
for yy,w in((lm[21,1]+.021,.0011),(lm[21,1]+.031,.0011)):   # 淺抬頭紋
    d=np.abs(p[:,1]-yy-.0025*np.cos(p[:,0]*70)-.0012*vn(p*[1,.1,.1],90)); h-=.00022*np.exp(-(d/w)**2)*ss(.036,.018,abs(p[:,0]))*(p[:,2]>.08)
c=mix(c,lin((186,116,100)),.62*lip); c=mix(c,lin((70,32,28)),.8*mouth); h+=lip*.00004*np.sin(p[:,0]*3600+2*vn(p,300)); r-=.13*lip
fz=vn(p,1700,9)*.5+.5; c=mix(c,lin((19,14,13)),np.clip(hair*(.82+.22*fz),0,.965)); c=mix(c,lin((26,18,16)),.90*brow); c=mix(c,lin((30,20,18)),.85*lash); r+=.22*hair
r-=.10*np.clip(bl(lm[27]+[0,.045,0],.03)+bl(nose,.014),0,1); save('Real',c,h,r)
# ── 手繪：光影直接畫進顏色，分色塊，用筆觸打散邊緣 ──
_,ci,cc=cells(p*[1,.62,1],.0062,True); cc=cc/[1,.62,1]; jit=np.stack([vn(cc,37,1),vn(cc,37,2),vn(cc,37,3)],1); str_=fbm(p*[1,.35,1]+jit*.02,170,2)
Nd=n+.20*jit+.10*str_[:,None]; Nd/=np.linalg.norm(Nd,axis=1,keepdims=True); Lk=np.array([-.55,.62,.56]); Lk/=np.linalg.norm(Lk); t=(Nd@Lk)*.62+.38; t=t*(.45+.55*ss(.25,.95,ao+.10*jit[:,0]))
P=[lin(x) for x in((98,58,74),(146,80,76),(188,112,80),(224,156,112),(247,198,150))]; c=np.tile(P[0],(N_,1)); sf=.022
for k,th in enumerate((.20,.40,.62,.86)): c=mix(c,P[k+1],ss(th-sf,th+sf,t+.035*str_))
lit=ss(.3,.6,t); c=mix(c,lin((214,92,70)),(.55*bl(nose+[0,-.004,-.006],.017)+.42*bl(chk,.024)+.55*ear)*(.6+.4*(ci>.35)))
c=mix(c,lin((238,190,120)),.28*bl(lm[27]+[0,.040,-.004],.040)*lit); c=mix(c,lin((96,84,112)),.34*ss(.03,.0,np.abs(p[:,1]-lm[6,1]-.004))*(p[:,2]>.02)*(1-lit*.5)); c=mix(c,lin((104,56,70)),.60*bl(eyeC+[0,-.006,.002],.011)+.45*bl(eyeC+[-.012,.005,.004],.010))
c*=(1+.10*(ci-.5)+.08*str_)[:,None]; c=mix(c,lin((172,88,80)),.80*lip); c=mix(c,lin((216,136,114)),.5*lip*ss(.0035,.0015,np.abs(p[:,1]-(lm[66,1]-.0055)))*(abs(p[:,0])<.014)); c=mix(c,lin((52,20,30)),.95*mouth)
hl=(np.exp(-(p[:,0]/.0028)**2)*(p[:,1]<lm[27,1])*(p[:,1]>nose[1]+.002)*(p[:,2]>.12)+bl(nose+[0,.002,0],.0045)); c=mix(c,lin((255,224,186)),.75*hl*ss(.2,.5,t+.1*str_))
hs=hair+.16*jit[:,1]+.10*str_; hb=ss(.30,.40,hs)*.55+ss(.58,.68,hs)*.45; hc=np.where((t+.12*str_>.60)[:,None],lin((74,56,62)),lin((36,26,38))); hc=np.where((t<.38)[:,None],lin((24,18,32)),hc); c=mix(c,hc,.96*hb)
c=mix(c,lin((34,22,30)),.97*ss(.35,.55,brow+.15*str_)); c=mix(c,lin((26,14,24)),.95*ss(.35,.6,lash)); save('Paint',c)
# ── 網格 ──
key=np.round(uv*1e5).astype(np.int64); al=np.c_[T.ravel(),key.reshape(-1,2)]; un,inv=np.unique(al,axis=0,return_inverse=True); vv=v[un[:,0]]; vu=un[:,1:]/1e5
from trimesh.visual import TextureVisuals as TV; from trimesh.visual.material import PBRMaterial as PM
sc=trimesh.Scene()
def add(nm,V,F,N,UV): sc.add_geometry(trimesh.Trimesh(V,F,vertex_normals=N,process=False,visual=TV(uv=UV,material=PM(name=nm+'_'))),geom_name=nm,node_name=nm)
add('Skin',vv,inv.reshape(-1,3),nv[un[:,0]],vu)
G=lambda a:grid(a)
Hm,Bm=grid(hair),grid(brow)
def scatter(mask,count,sel):
    f=np.where(sel)[0]; Q=v[T[f]]; A=np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1); A/=A.sum(); k=rg.choice(len(f),count,p=A); w=rg.dirichlet((1,1,1),count); f=f[k]; UVp=(uv[f]*w[...,None]).sum(1); d=mask[((1-UVp[:,1])*S-.5).astype(int).clip(0,S-1),(UVp[:,0]*S-.5).astype(int).clip(0,S-1)]; ok=rg.random(count)<d
    nn=(nv[T[f]]*w[...,None]).sum(1); return ((v[T[f]]*w[...,None]).sum(1))[ok],nn[ok]/np.linalg.norm(nn[ok],axis=1,keepdims=True),d[ok]
cen=v[T].mean(1); out=u['uv'][:,:,0].min(1)<.86; nt=nv[T].mean(1)
def flow(P):
    f=np.zeros_like(P); top=P[:,1]>lm[24,1]+.012; f[:]=[0,-1,.15]; f[top]=[0,-.1,1]; mu=(abs(P[:,0])<.034)&(P[:,1]>lc[1]+.002)&~top; f[mu]=np.c_[np.sign(P[mu,0])*.6,-np.ones(mu.sum()),np.full(mu.sum(),.2)]; s=(P[:,2]<.06)&top; f[s]=np.c_[np.zeros(s.sum()),-.6*np.ones(s.sum()),np.full(s.sum(),.55)]; return f
def strands(P,N,F,L,R,flat=1.,lift=.6,ns=3,bend=.4,jt=.22):
    k=len(P); F=F-(F*N).sum(1,keepdims=True)*N; F/=np.linalg.norm(F,axis=1,keepdims=True).clip(1e-6); F=F+rg.normal(0,jt,F.shape); D=N*np.reshape(lift,(-1,1))+F; D/=np.linalg.norm(D,axis=1,keepdims=True); sd=np.cross(D,N); sd/=np.linalg.norm(sd,axis=1,keepdims=True).clip(1e-6); up=np.cross(sd,D); L=L[:,None]; R=np.reshape(R,(-1,1))*np.ones((k,1))
    b=P-N*.0006; mid=b+D*L*.55; tip=mid+(D*(1-bend)+F*bend)*L*.45; V=[];NN=[]
    for c0,rr in((b,R*.8),(mid,R)):
        for i in range(ns): a=2*np.pi*i/ns; w=np.cos(a)*sd+np.sin(a)*up*flat; V.append(c0+w*rr); q=np.cos(a)*sd*flat+np.sin(a)*up; NN.append(q/np.linalg.norm(q,axis=1,keepdims=True)*.5+N*.5)
    V.append(tip);NN.append(N); V=np.stack(V,1);NN=np.stack(NN,1); f=[]
    for i in range(ns): j=(i+1)%ns; f+=[(i,j,ns+j),(i,ns+j,ns+i),(ns+i,ns+j,2*ns)]
    F_=(np.array(f)[None]+np.arange(k)[:,None,None]*(2*ns+1)).reshape(-1,3); sh=rg.random(k)[:,None]*np.ones((1,2*ns+1)); g=np.r_[np.zeros(ns),np.full(ns,.55),1.][None]*np.ones((k,1)); NN/=np.linalg.norm(NN,axis=2,keepdims=True)
    return V.reshape(-1,3),F_,NN.reshape(-1,3),np.stack([sh,g],2).reshape(-1,2)
ok=out&(cen[:,1]>.12); be=lambda P:P[:,1]<lm[30,1]+.008
P_,N1,d=scatter(Hm**1.2,84000,ok); b=be(P_); ch=ss(lc[1]+.004,lm[8,1]+.01,P_[:,1])*(P_[:,2]>.03); L=np.where(b,.0022+.0058*d*ch+.0012*d,.0010+.0042*d**2)*rg.uniform(.7,1.25,len(d)); add('Strands',*strands(P_,N1,flow(P_),L,np.where(b,.000085,.00011),lift=np.where(b,.35,.55),bend=.5))
def browflow(P): s=np.sign(P[:,0]); x=np.clip((abs(P[:,0])-.012)/.04,0,1); return np.c_[s*(.55+x),.55*(1-x)-.25*x,-.3*x]
P_,N1,d=scatter(Bm,150000,ok&(abs(cen[:,1]-lm[19,1])<.02)&(cen[:,2]>.06)); K=rg.permutation(len(P_))[:2600]; add('Brow',*strands(P_[K],N1[K],browflow(P_[K]),rg.uniform(.0035,.0062,len(K)),.00009,lift=.10,bend=.3,jt=.10))
P_,N1,d=scatter(ss(.45,.7,Hm),7000,ok); b=be(P_); ch=ss(lc[1]+.004,lm[8,1]+.01,P_[:,1])*(P_[:,2]>.03); L=np.where(b,.0045+.0095*ch,.0065)*rg.uniform(.75,1.3,len(d)); R=np.where(b,.0011+.0008*ch,.0016)*rg.uniform(.8,1.3,len(d)); q=list(strands(P_,N1,flow(P_),L,R,flat=.45,lift=np.where(b,.30,.20),ns=4,bend=.7)); q[3][:,0]*=np.repeat(np.where(b,1.,.35),9); q[3][:,1]*=np.repeat(np.where(b,1.,.5),9); add('Tufts',*q)
P_,N1,d=scatter(ss(.4,.8,Bm),90000,ok&(abs(cen[:,1]-lm[19,1])<.02)&(cen[:,2]>.06)); K=rg.permutation(len(P_))[:150]; add('BrowTufts',*strands(P_[K],N1[K],browflow(P_[K]),rg.uniform(.007,.011,len(K)),.0009,flat=.4,lift=.14,ns=4,bend=.3))
# 眼球：自己的球面＋角膜凸起，貼圖以視線為中心
for nm in('left_eye','right_eye'):
    I=np.where((B[nm]>.5)&(B['scleras']>.5))[0]; Q=v[I]; A=np.c_[2*Q,np.ones(len(Q))]; s=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None)[0]; C=s[:3]; R=np.sqrt(s[3]+C@C); I2=np.where((B[nm]>.5)&(B['irises']>.5))[0]; g=v[I2].mean(0)-C; g/=np.linalg.norm(g); print(nm,C.round(4),round(R,4),'gaze',g.round(2)); g=g*.4+np.array([0,.02,.6]); g/=np.linalg.norm(g)
    e1=np.cross([0,1,0],g); e1/=np.linalg.norm(e1); e2=np.cross(g,e1); th=np.linspace(0,1.9,34); ph=np.linspace(0,2*np.pi,49); a,b=np.meshgrid(th,ph,indexing='ij'); rr=R*.995+.0007*ss(.55,.2,a); Dv=np.cos(a)[...,None]*g+(np.sin(a)*np.cos(b))[...,None]*e1+(np.sin(a)*np.sin(b))[...,None]*e2; V=(C+Dv*rr[...,None]).reshape(-1,3); UVe=np.stack([.5+a/1.9*.5*np.cos(b),.5+a/1.9*.5*np.sin(b)],2).reshape(-1,2); i,j=np.meshgrid(range(33),range(48),indexing='ij'); q=(i*49+j).ravel(); F=np.r_[np.c_[q,q+49,q+50],np.c_[q,q+50,q+1]]; add('Eye_'+nm[0].upper(),V,F,Dv.reshape(-1,3),UVe)
y_,x_=np.mgrid[0:512,0:512]; x_=(x_+.5)/512-.5; y_=.5-(y_+.5)/512; a=np.hypot(x_,y_)*3.8; ph=np.arctan2(y_,x_); fib=np.stack([np.cos(ph)*.3,np.sin(ph)*.3,a.astype(float)*.02],2).reshape(-1,3); f1=(fbm(fib,60,3)*.5+.5).reshape(512,512)
def eye(nm,sc_,ir,ir2,pup,soft):
    c=np.tile(sc_,(512,512,1)); c=c*(1-.35*ss(.6,1.2,a))[...,None]; w=ss(.50+soft,.50-soft,a)[...,None]; I=ir+(ir2-ir)*(f1*ss(.5,.2,a))[...,None]; I=I*(1-.75*ss(.36,.50,a))[...,None]; c=c*(1-w)+I*w; w=ss(.20+soft,.20-soft,a)[...,None]; c=c*(1-w)+pup*w
    if soft<.02: k=(np.hypot(x_+.035,y_-.05)<.022)[...,None]; c=np.where(k,1.,c); c=np.where(((y_>.055)&(a<1.2))[...,None]&~k,c*.45,c)
    Image.fromarray((srgb(np.clip(c,0,1))*255).astype(np.uint8)).save(f'site/{nm}.webp',quality=92)
eye('EyeReal',lin((214,202,192)),lin((26,16,12)),lin((66,40,24)),lin((6,5,5)),.03); eye('EyePaint',lin((222,204,196)),lin((34,18,20)),lin((104,58,36)),lin((14,8,14)),.012)
sc.export('head_raw.glb'); print({k:len(g.faces) for k,g in sc.geometry.items()})
