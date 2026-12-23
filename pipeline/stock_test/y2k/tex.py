"""主機風貼圖：python3 tex.py。臉用照片貼圖，身體把手繪筆觸抹掉、換成自然膚色、烤進肌肉凹凸，全部縮到 512 以下並壓成 256 色。"""
import numpy as np, json, base64, os
from PIL import Image, ImageFilter
from scipy import ndimage as nd, sparse as sp
S='/home/user/w/site/'; O='out/'; os.makedirs(O,exist_ok=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lab(im): return np.asarray(im.convert('RGB'),np.float32)/255
def toLab(r):
    r=np.where(r>.04045,((r+.055)/1.055)**2.4,r/12.92); x=r@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.95047,1,1.08883]); f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def toRGB(l):
    y=(l[...,0]+16)/116; f=np.stack([y+l[...,1]/500,y,y-l[...,2]/200],-1); x=np.where(f>6/29,f**3,3*(6/29)**2*(f-4/29))*np.array([.95047,1,1.08883]); r=x@np.array([[3.2406,-.9689,.0557],[-1.5372,1.8758,-.204],[-.4986,.0415,1.057]]); r=np.clip(r,0,1); return np.where(r>.0031308,1.055*r**(1/2.4)-.055,12.92*r)
def save(a,n,size,colors=256):
    im=Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((size,size),Image.Resampling.BOX).filter(ImageFilter.UnsharpMask(.8,70,0)); im=im.quantize(colors,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG).convert('RGB'); im.save(O+n+'.webp',lossless=True); print(n,size,os.path.getsize(O+n+'.webp')//1024,'KB')
def geo(k):
    g=json.load(open(f'geo/{k}.json')); f=lambda q,t:np.frombuffer(base64.b64decode(g[q]),t); return f('p','f4').reshape(-1,3).astype(float),f('n','f4').reshape(-1,3).astype(float),f('u','f4').reshape(-1,2).astype(float),f('i','u4').reshape(-1,3)
def bake(k,R):
    """每個頂點的凹凸（肌肉線條）＋一點上光，畫到展開圖"""
    p,n,u,T=geo(k); key=np.round(p/(np.ptp(p,axis=0).max())*2e4).astype(int); _,rep=np.unique(key,axis=0,return_inverse=True); rep=rep.ravel(); m=rep.max()+1; P=np.zeros((m,3)); P[rep]=p; Nn=np.zeros((m,3)); np.add.at(Nn,rep,n); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9
    t=rep[T]; e=np.r_[t[:,:2],t[:,1:],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)); A.data[:]=1; D=sp.diags(1/np.maximum(A.sum(1).A1,1)); W=D@A; q=P.copy(); c=np.zeros(m); L=np.ptp(P,axis=0).max()
    for it in range(1,41):
        q=.4*q+.6*(W@q)
        if it in(4,14,40): d=((P-q)*Nn).sum(1)/L; c+=d/np.percentile(np.abs(d),92)
    c=np.clip(c/3,-1.2,1.2)[rep]; out=np.zeros((R,R)); hit=np.zeros((R,R),bool); xy=u*R-.5
    for a in T:
        q=xy[a]; x0,y0=np.maximum(np.floor(q.min(0)),0).astype(int); x1,y1=np.minimum(np.ceil(q.max(0)),R-1).astype(int)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        l0=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; l1=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; l2=1-l0-l1; ok=(l0>-.02)&(l1>-.02)&(l2>-.02); v=l0*c[a[0]]+l1*c[a[1]]+l2*c[a[2]]; out[Y[ok],X[ok]]=v[ok]; hit[Y[ok],X[ok]]=1
    ix=nd.distance_transform_edt(~hit,return_distances=False,return_indices=True); return nd.gaussian_filter(out[tuple(ix)],1.0)
SKIN={'t':np.array([66.,15.5,26.]),'m':np.array([69.,14.5,23.])}   # 自然膚色（Lab），取自各自的照片
R=1024; rng=np.random.default_rng(3)
for k in 'tm':
    H=toLab(lab(Image.open(S+k+'_BodyH.webp').filter(ImageFilter.MedianFilter(9)).resize((R,R),Image.Resampling.BOX))); s=SKIN[k]; C=np.hypot(H[...,1],H[...,2]); c=ss(8,36,C); skin=ss(45,60,H[...,0])*c
    L=s[0]+(H[...,0]-80)*np.where(H[...,0]>55,.30,.30)+np.minimum(H[...,0]-62,0)*1.05; b=bake(k+'_Body',R); fine=nd.gaussian_filter(rng.normal(size=(R,R)),1.2)
    L=L+np.where(b>0,b*9,b*22)+fine*4*skin; red=ss(-.1,-.9,b)*4*skin; ink=1-.62*ss(62,38,H[...,0]); c=c*ink; o=np.stack([L,s[1]*c+red,s[2]*c+red*.5],-1); save(toRGB(o),f'{k}y_Body',512)
def head(k,ph):
    a=toLab(ph); P=toLab((lab(Image.open(S+k+'_HeadL.webp'))+lab(Image.open(S+k+'_HeadR.webp')))/2); return a,P
# Topuria：照片合成貼圖本來就完整，縮小即可
ph=lab(Image.open('src/t_head_photo.webp').resize((2048,2048))); a=toLab(ph); Y,X=np.mgrid[0:2048,0:2048]/2048
nk=ss(.60,.72,Y); sk=nk*ss(40,60,a[...,0]); a=a*(1-sk[...,None])+(SKIN['t']+np.stack([(a[...,0]-66)*.5,0*Y,0*Y],-1))*sk[...,None]
save(toRGB(a),'ty_Head',512)
# Makhachev：臉和耳朵用照片，頭髮、鬍子範圍照使用者定案的手繪版，脖子補乾淨膚色
ph=lab(Image.open('src/m_head_photo.png')); a,P=head('m',ph)
Pb=nd.gaussian_filter(P,(9,9,0)); hair=np.maximum(ss(30,20,Pb[...,0]),ss(24,14,np.hypot(Pb[...,1],Pb[...,2]))*ss(66,54,Pb[...,0])*ss(.44,.36,Y)); hair[(Y<.13)|((Y<.22)&(np.abs(X-.5)<.12))]=1; back=ss(.36,.44,Y)*ss(.30,.36,np.abs(X-.5)); hair*=1-back; hair[(Y>.40)&(np.abs(X-.5)>.27)]=0; hair[(Y>.50)&(np.abs(X-.5)>.215)]=0; hair*=1-ss(.60,.68,Y); hair=nd.gaussian_filter(hair,9)
n2=nd.gaussian_filter(rng.normal(size=(2048,2048)),(3,1.2))*6; Hc=np.stack([15+n2*2.2,2.5+0*Y,4+0*Y],-1); base=np.stack([SKIN['m'][0]+0*Y,SKIN['m'][1]+0*Y,SKIN['m'][2]+0*Y],-1); base=base*(1-hair[...,None])+Hc*hair[...,None]
e=lambda cx,cy,rx,ry,f:ss(1,1-f,np.hypot((X-cx)/rx,(Y-cy)/ry)); w=np.maximum(e(.5,.44,.225,.30,.22),np.maximum(e(.195,.42,.05,.10,.3),e(.795,.42,.05,.10,.3))); w=w*(ph.sum(2)>.02)
o=base*(1-w[...,None])+a*w[...,None]; save(toRGB(o),'my_Head',512)
for k,sd in(('t','L'),('t','R'),('m','R')):
    for p,z in(('Shorts',512),('GloveL',256),('GloveR',256)):
        f=f'{S}{k}_{p}{sd}'; h=lab(Image.open(f+'H.webp').resize((1024,1024),Image.Resampling.BOX)); q=lab(Image.open(f+'S.webp').resize((1024,1024),Image.Resampling.BOX)); m=toLab(h*.85+q*.15); m[...,1:]*=.92
        try: b=bake(f'{k}_{p}',1024); m[...,0]+=np.where(b>0,b*6,b*11)*(.6 if p=='Shorts' else 1)
        except Exception as x: print(x)
        save(toRGB(m),f'{k}y_{p}{sd}',z)
v=Image.open('src/eye_photo.webp').convert('RGB').resize((64,64),Image.Resampling.BOX); v.save(O+'y_Eye.webp',lossless=True)
L=['ty_Body','my_Body','ty_Head','my_Head','ty_ShortsL','my_ShortsR','ty_GloveLL','my_GloveRR']; c=Image.new('RGB',(2048,1024))
for i,n in enumerate(L): c.paste(Image.open(O+n+'.webp').resize((512,512),0),(i%4*512,i//4*512))
c.save('/tmp/tx.jpg',quality=92)
