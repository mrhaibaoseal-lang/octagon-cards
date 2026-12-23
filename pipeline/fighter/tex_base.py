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

from scipy.ndimage import uniform_filter as UF
from skimage.color import rgb2lab, lab2rgb
u=np.load('uv.npz'); B=np.load('base.npz'); M=np.load('mask.npz'); D=np.load('v2/disp.npz'); AL=np.load('v2/alb.npz'); lm=B['lm']; T,uv=u['T'],u['uv']; tri,W,ys,xs=u['tri'],u['W'],u['ys'],u['xs']; lc=lm[48:60].mean(0)
def vnorm(v,T):
    n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); o=np.zeros_like(v); [np.add.at(o,T[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
v0=B['v'].copy()
for sg,(o1,o2) in ((-1,(36,42)),(1,(42,48))):   # 眼皮壓低：繞眼球中心往下轉
    q=lm[o1:o2].mean(0); c=np.array([q[0],.3051,.0975]); d_=v0-c; el=np.arctan2(d_[:,1],d_[:,2]); rr=np.hypot(d_[:,1],d_[:,2]); sk_=(B['left_eye']+B['right_eye']<.5)&(rr<.032)&(rr>.0143)&(d_[:,2]>0)
    lat=ss(.017,.009,np.abs(d_[:,0])); w=sk_*lat*ss(.0215,.0170,rr)*(.15*ss(.0,.16,el)*ss(.85,.35,el)-.05*ss(-.12,-.26,el)*ss(-.9,-.4,el)); e2=el-w; v0[:,1]=c[1]+rr*np.sin(e2)*1.0; v0[:,2]=c[2]+rr*np.cos(e2)
v=v0+vnorm(v0,T)*D['d'][:,None]; nv=vnorm(v,T); p=(v[tri]*W[...,None]).sum(1); hair,brow=M['hair'].astype(float),M['brow'].astype(float)
m=np.zeros((S,S),bool); m[ys,xs]=1; idx=EDT(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((S,S)+a.shape[1:],np.float32); g[ys,xs]=a; return g[idx[0],idx[1]]
C=AL['C'].copy(); rm=AL['rm']
# 脖子以下：統一成乾淨膚色，只留正面拍得到的刺青
yb=lm[8,1]; yo=.020*ss(.06,.02,p[:,2]); nk=ss(yb-.004+yo,yb-.016+yo,p[:,1])*(1-ss(.3,.7,hair)); tat=ss(yb-.052,yb-.060,p[:,1])*0*ss(.02,.05,p[:,2])
flat=np.stack([rm[0]-3+2.5*fbm(p,40,3),rm[1]-2+1.2*fbm(p,55,2),rm[2]-3+1.2*fbm(p,50,2)],1); ink=np.clip((rm[0]-4-C[:,0])/32,0,1)*tat; flat=flat+(np.array([30,3,6])-flat)*(.85*ink)[:,None]
C=C+(flat-C)*nk[:,None]
ch_=np.hypot(C[:,1],C[:,2]); lim=np.where((hair>.6)&(C[:,0]<48),7,99); C[:,1:]*=np.minimum(1,lim/np.maximum(ch_,1e-3))[:,None]
okg=GF(grid(AL['ok']*1.),28)[ys,xs]; hq=(hair>.9)&(p[:,1]>lm[24,1]+.05)&AL['ok']; hm=np.median(C[hq],0) if hq.any() else np.zeros(3); fl=hm+np.stack([7*fbm(p*[1,1,.12],900,2),0*hair,0*hair],1); kk=(ss(.97,.55,okg)*ss(.5,.9,hair)*ss(lm[24,1]+.02,lm[24,1]+.045,p[:,1])*hq.any())[:,None]; C=C+(fl-C)*kk
C[:,1:]*=(1-.13*(hair<.4))[:,None]
L=grid(C[:,0]); sk=grid((hair<.1)*(brow<.1)*1.)
# 去打光：把大範圍明暗拉平一半，留下臉頰凹陷
bl=GF(L*sk,60)/np.maximum(GF(sk,60),.02); L2=np.where(GF(sk,8)>.02,L-(.38*(bl-rm[0]))*np.clip(GF(sk,20),0,1),L)
Gd=grid(C); Gd[...,0]=np.clip(L2,0,97); 
pore=np.zeros((S,S),np.float32); pr,_=cells(p,.0011); pore=grid(ss(.42,.1,pr)*(hair<.4)); Gd[...,0]-=1.3*pore
rgb=np.clip(lab2rgb(Gd),0,1); os_=lambda a,n,q=92:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'site/{n}.webp',quality=q)
os_(rgb,'Real_col')
hp=Gd[...,0]-GF(Gd[...,0],4); hgt=hp*np.where(grid(hair)+grid(brow)>.4,.000028,.000012)-.00003*pore; P=grid(p); N=np.zeros((S,S,3),np.float32); N[...,2]=1
for ax,k in((1,0),(0,1)):
    dP=np.linalg.norm(np.roll(P,-1,ax)-np.roll(P,1,ax),axis=2); ok=m&np.roll(m,2,ax)&np.roll(m,-2,ax)&(dP<.01)&(dP>1e-7); g=np.zeros((S,S)); g[ok]=-(np.roll(hgt,-1,ax)-np.roll(hgt,1,ax))[ok]/dP[ok]; N[...,k]=np.clip(g,-.6,.6)
N/=np.linalg.norm(N,axis=2)[...,None]; os_(N*.5+.5,'Real_nrm'); X=p.copy(); X[:,0]=abs(X[:,0]); oil=np.exp(-((X-lm[30])**2).sum(1)/.014**2)+np.exp(-((X-lm[27]-[0,.04,0])**2).sum(1)/.028**2)
os_(np.stack([np.ones((S,S)),grid(np.clip(.60-.10*oil+.32*np.clip(hair+brow,0,1),0,1)),np.zeros((S,S))],2)[::2,::2],'Real_orm',88)
# 手繪：保留照片的長相，用色塊濾鏡合併成筆觸，再推冷暖
def kuw(a,r):
    lum=a@[.3,.59,.11]; best=np.full(lum.shape,9.); out=a.copy()
    for sx,sy in((0,0),(0,1),(1,0),(1,1),(0,.5),(1,.5),(.5,0),(.5,1)):
        o=(int((sy-.5)*r),int((sx-.5)*r)); mu=np.stack([UF(a[...,c],r) for c in range(3)],2); m1=UF(lum,r); var=UF(lum*lum,r)-m1*m1; mu=np.roll(mu,o,(0,1)); var=np.roll(var,o,(0,1)); k=var<best; best[k]=var[k]; out[k]=mu[k]
    return out
from PIL import ImageDraw
src=rgb2lab(np.clip(GF(rgb.astype(np.float32),(2.2,2.2,0)),0,1)); l=src[...,0]; lv=np.array([6,17,30,44,57,69,80]); e=(lv[1:]+lv[:-1])/2; q=np.full(l.shape,float(lv[0]))
for i_,t_ in enumerate(e): q+=(lv[i_+1]-lv[i_])*ss(t_-3.5,t_+3.5,l)
t=np.clip(q/75,0,1.15); src[...,0]=.55*q+.45*l+3; src[...,1]=src[...,1]*1.15+(1-t)*5; src[...,2]=src[...,2]*1.12-(1-t)*8+np.clip(t-.8,0,1)*10
sm=GF(l,3); gy,gx=np.gradient(sm); Jx,Jy,Jq=GF(gx*gx,9),GF(gy*gy,9),GF(gx*gy,9); ang=.5*np.arctan2(2*Jq,Jx-Jy)+np.pi/2
det=GF(np.abs(l-GF(l,7)),5); im=Image.fromarray((np.clip(lab2rgb(np.dstack([GF(src[...,c],14) for c in range(3)])),0,1)*255).astype(np.uint8)); dr=ImageDraw.Draw(im)
def layer(n,Ln,Wd,th,jl):
    k=rg.integers(0,len(ys),n); k=k[det[ys[k],xs[k]]>=th]; y,x=ys[k],xs[k]; col=np.stack([GF(src[...,c],Wd*.45)[y,x] for c in range(3)],1); col[:,0]+=rg.normal(0,jl,len(k)); col[:,1]+=rg.normal(0,1.2,len(k)); col[:,2]+=rg.normal(0,1.6,len(k)); col=(np.clip(lab2rgb(col[None])[0],0,1)*255).astype(int)
    a_=ang[y,x]+rg.normal(0,.18,len(k)); L_=Ln*rg.uniform(.6,1.25,len(k)); W_=Wd*rg.uniform(.6,1.2,len(k)); cx,sx=np.cos(a_),np.sin(a_)
    sh=np.array([[-.5,-.22],[-.42,-.46],[.1,-.5],[.42,-.30],[.5,.02],[.40,.34],[0,.5],[-.45,.40]])
    Q=np.stack([x[:,None]+cx[:,None]*sh[:,0]*L_[:,None]-sx[:,None]*sh[:,1]*W_[:,None],y[:,None]+sx[:,None]*sh[:,0]*L_[:,None]+cx[:,None]*sh[:,1]*W_[:,None]],2)
    for q_,c_ in zip(Q,col): dr.polygon([tuple(z) for z in q_],fill=tuple(int(z) for z in c_))
layer(16000,62,19,0,1.6); layer(45000,36,10,.7,1.3); layer(80000,22,5.5,1.7,1.); layer(90000,12,3.2,3.0,.8)
pt=np.asarray(im).astype(float)/255; os_(pt,'Paint_col')
key=np.round(uv*1e5).astype(np.int64); al=np.c_[T.ravel(),key.reshape(-1,2)]; un,inv=np.unique(al,axis=0,return_inverse=True)
from trimesh.visual import TextureVisuals as TV; from trimesh.visual.material import PBRMaterial as PM
sc=trimesh.Scene()
def add(nm,V,F,N,UV): sc.add_geometry(trimesh.Trimesh(V,F,vertex_normals=N,process=False,visual=TV(uv=UV,material=PM(name=nm+'_'))),geom_name=nm,node_name=nm)
add('Skin',v[un[:,0]],inv.reshape(-1,3),nv[un[:,0]],un[:,1:]/1e5)
Hm,Bm=grid(hair),grid(brow); dark=ss(52,30,grid(C[:,0]))
def scatter(mask,count,sel):
    f=np.where(sel)[0]; Q=v[T[f]]; A=np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1); A/=A.sum(); k=rg.choice(len(f),count,p=A); w=rg.dirichlet((1,1,1),count); f=f[k]; U=(uv[f]*w[...,None]).sum(1); d=mask[((1-U[:,1])*S-.5).astype(int).clip(0,S-1),(U[:,0]*S-.5).astype(int).clip(0,S-1)]; ok=rg.random(count)<d
    nn=(nv[T[f]]*w[...,None]).sum(1); return ((v[T[f]]*w[...,None]).sum(1))[ok],nn[ok]/np.linalg.norm(nn[ok],axis=1,keepdims=True),d[ok],U[ok]
cen=v[T].mean(1); out=~((uv[:,:,0].min(1)>.86)&(uv[:,:,1].min(1)>.90))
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

def hs(nm,P_,N1,U,F,L,R,**k):   # 每根毛的顏色＝貼圖上毛根位置的顏色
    V,F_,NN,q=strands(P_,N1,F,L,R,**k); n=len(V)//len(P_); add(nm,V,F_,NN,np.repeat(U,n,0))
ok=out&(cen[:,1]>.12); mk=Hm*(.25+.75*dark)
P_,N1,d,U=scatter(mk,90000,ok); b=P_[:,1]<lm[30,1]+.008; ch=ss(lc[1]+.004,lm[8,1]+.01,P_[:,1])*(P_[:,2]>.03); L=np.where(b,.0018+.0040*d*ch+.001*d,.0009+.0024*d**2)*rg.uniform(.6,1.3,len(d)); hs('Strands',P_,N1,U,flow(P_),L,np.where(b,.00008,.00009),lift=np.where(b,.28,.55),bend=.5)
def browflow(P): s=np.sign(P[:,0]); x=np.clip((abs(P[:,0])-.012)/.04,0,1); return np.c_[s*(.55+x),.55*(1-x)-.25*x,-.3*x]
P_,N1,d,U=scatter(Bm*dark,150000,ok&(abs(cen[:,1]-lm[19,1])<.02)&(cen[:,2]>.06)); K=rg.permutation(len(P_))[:900]; hs('Brow',P_[K],N1[K],U[K],browflow(P_[K]),rg.uniform(.003,.0055,len(K)),.00007,lift=.10,bend=.3,jt=.12)
P_,N1,d,U=scatter(ss(.6,.9,Hm)*dark,3500,ok); b=(P_[:,1]<lm[57,1]-.004); P_,N1,U=P_[b],N1[b],U[b]; ch=ss(lc[1],lm[8,1]+.01,P_[:,1]); hs('Tufts',P_,N1,U,flow(P_),(.003+.0055*ch)*rg.uniform(.7,1.3,len(P_)),(.0006+.0004*ch),flat=.4,lift=.16,ns=4,bend=.7)
# 眼球：自己的球面＋角膜凸起，貼圖以視線為中心
for nm in('left_eye','right_eye'):
    I=np.where((B[nm]>.5)&(B['scleras']>.5))[0]; Q=v[I]; A=np.c_[2*Q,np.ones(len(Q))]; s=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None)[0]; C=s[:3]; R=np.sqrt(s[3]+C@C); I2=np.where((B[nm]>.5)&(B['irises']>.5))[0]; g=v[I2].mean(0)-C; g/=np.linalg.norm(g); print(nm,C.round(4),round(R,4),'gaze',g.round(2)); g=g*.4+np.array([0,.02,.6]); g/=np.linalg.norm(g)
    e1=np.cross([0,1,0],g); e1/=np.linalg.norm(e1); e2=np.cross(g,e1); th=np.linspace(0,1.9,34); ph=np.linspace(0,2*np.pi,49); a,b=np.meshgrid(th,ph,indexing='ij'); rr=R*.995+.0007*ss(.55,.2,a); Dv=np.cos(a)[...,None]*g+(np.sin(a)*np.cos(b))[...,None]*e1+(np.sin(a)*np.sin(b))[...,None]*e2; V=(C+Dv*rr[...,None]).reshape(-1,3); UVe=np.stack([.5+a/1.9*.5*np.cos(b),.5+a/1.9*.5*np.sin(b)],2).reshape(-1,2); i,j=np.meshgrid(range(33),range(48),indexing='ij'); q=(i*49+j).ravel(); F=np.r_[np.c_[q,q+49,q+50],np.c_[q,q+50,q+1]]; add('Eye_'+nm[0].upper(),V,F,Dv.reshape(-1,3),UVe)
y_,x_=np.mgrid[0:512,0:512]; x_=(x_+.5)/512-.5; y_=.5-(y_+.5)/512; a=np.hypot(x_,y_)*3.8; ph=np.arctan2(y_,x_); fib=np.stack([np.cos(ph)*.3,np.sin(ph)*.3,a.astype(float)*.02],2).reshape(-1,3); f1=(fbm(fib,60,3)*.5+.5).reshape(512,512)
def eye(nm,sc_,ir,ir2,pup,soft):
    c=np.tile(sc_,(512,512,1)); c=c*(1-.35*ss(.6,1.2,a))[...,None]; w=ss(.50+soft,.50-soft,a)[...,None]; I=ir+(ir2-ir)*(f1*ss(.5,.2,a))[...,None]; I=I*(1-.75*ss(.36,.50,a))[...,None]; c=c*(1-w)+I*w; w=ss(.20+soft,.20-soft,a)[...,None]; c=c*(1-w)+pup*w
    if soft<.02: k=(np.hypot(x_+.035,y_-.05)<.022)[...,None]; c=np.where(k,1.,c); c=np.where(((y_>.055)&(a<1.2))[...,None]&~k,c*.45,c)
    c=c*(1-.55*ss(.03,.13,y_))[...,None]
    Image.fromarray((srgb(np.clip(c,0,1))*255).astype(np.uint8)).save(f'site/{nm}.webp',quality=92)
eye('EyeReal',lin((176,160,150)),lin((34,19,12)),lin((92,54,30)),lin((6,5,5)),.03); eye('EyePaint',lin((200,176,166)),lin((34,18,20)),lin((104,58,36)),lin((14,8,14)),.012)
sc.export('head_raw.glb'); print({k:len(g.faces) for k,g in sc.geometry.items()})
