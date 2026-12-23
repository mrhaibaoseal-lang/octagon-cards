"""主機風貼圖：python3 tex.py。臉用照片貼圖，身體把手繪筆觸抹掉、換成自然膚色、烤進肌肉凹凸，全部縮到 512 以下並壓成 256 色。"""
import numpy as np, json, base64, os, sys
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
# 每位選手的設定在 fighters.json：python3 tex.py [代號…]，不給代號就全部做
CF=json.load(open('fighters.json')); KS=sys.argv[1:] or list(CF)
R=1024; Y,X=np.mgrid[0:2048,0:2048].astype('f4')/2048
def body(k,c):
    rng=np.random.default_rng(3); s=np.array(c['skin'],float)
    H=toLab(lab(Image.open(S+k+'_BodyH.webp').filter(ImageFilter.MedianFilter(9)).resize((R,R),Image.Resampling.BOX))); C=np.hypot(H[...,1],H[...,2]); q=ss(8,36,C); b=bake(k+'_Body',R); fine=nd.gaussian_filter(rng.normal(size=(R,R)),1.2)
    if c['tattoo']: skin=ss(45,60,H[...,0])*q; L=s[0]+(H[...,0]-80)*.30+np.minimum(H[...,0]-62,0)*1.05; q=q*(1-.62*ss(62,38,H[...,0]))
    else: skin=1; q=1+0*C; L=s[0]+np.clip(nd.gaussian_filter(H[...,0],4)-80,-14,10)*.22   # 沒刺青的人：手繪陰影和鬍子色不可以留在身上
    L=L+np.where(b>0,b*9,b*(22 if c['tattoo'] else 16))+fine*4*skin; red=ss(-.1,-.9,b)*4*skin; save(toRGB(np.stack([L,s[1]*q+red,s[2]*q+red*.5],-1)),f'{k}y_Body',512)
def head(k,c):
    rng=np.random.default_rng(3); s=np.array(c['skin'],float); a=toLab(lab(Image.open(c['photo']).resize((2048,2048)))); one=np.ones_like(Y)
    if c['hair']=='photo':   # 照片貼圖連頭髮鬍子都完整：只把脖子換成乾淨膚色
        sk=ss(.60,.72,Y)*ss(40,60,a[...,0]); return save(toRGB(a*(1-sk[...,None])+(s+np.stack([(a[...,0]-s[0])*.5,0*Y,0*Y],-1))*sk[...,None]),f'{k}y_Head',512)
    if c['hair']=='alb':   # 量產工具 pipeline/fighter 的 alb.jpg：頭髮已經畫好、沒有光影；脖子是照片拉長的，全部換成乾淨膚色
        A=np.abs(X-.5); sk=np.maximum(ss(.60,.67,Y),ss(-.03,.03,Y-(.50-.42*np.maximum(A-.25,0)))*ss(.22,.27,A)); sk=np.maximum(sk,(a[...,0]<1)*ss(.3,.4,Y)); base=np.stack([s[0]*one,s[1]*one,s[2]*one],-1); return save(toRGB(a*(1-sk[...,None])+base*sk[...,None]),f'{k}y_Head',512)
    # hair='paint'：臉和耳朵用照片，頭髮、鬍子的範圍照定案的手繪版
    P=toLab((lab(Image.open(S+k+'_HeadL.webp'))+lab(Image.open(S+k+'_HeadR.webp')))/2); Pb=nd.gaussian_filter(P,(9,9,0)); A=np.abs(X-.5)
    hair=np.maximum(ss(30,20,Pb[...,0]),ss(24,14,np.hypot(Pb[...,1],Pb[...,2]))*ss(66,54,Pb[...,0])*ss(.44,.36,Y)); hair[(Y<.13)|((Y<.22)&(A<.12))]=1; hair*=1-ss(.36,.44,Y)*ss(.30,.36,A); hair[(Y>.40)&(A>.27)]=0; hair[(Y>.50)&(A>.215)]=0; hair*=1-ss(.60,.68,Y)
    # 髮線：後頸拉出漸層再用雜訊咬邊，不會像剪一刀
    st=nd.gaussian_filter(rng.normal(size=Y.shape).astype('f4'),(6,3)); st/=st.std(); soft=np.where(A>.27,nd.gaussian_filter(hair,46),nd.gaussian_filter(hair,9)); g=np.where(A>.27,.34,.42); hair=ss(.5-g,.5+g,soft+st*.10*ss(0,.3,soft)*ss(1,.7,soft))
    n2=nd.gaussian_filter(rng.normal(size=Y.shape),(3,1.2))*6; base=np.stack([s[0]*one,s[1]*one,s[2]*one],-1)*(1-hair[...,None])+np.stack([15+n2*2.2,2.5*one,4*one],-1)*hair[...,None]
    e=lambda cx,cy,rx,ry,f:ss(1,1-f,np.hypot((X-cx)/rx,(Y-cy)/ry)); w=np.maximum(e(.5,.43,.225,.28,.28),np.maximum(e(.195,.42,.05,.10,.3),e(.795,.42,.05,.10,.3)))*(a[...,0]>1); save(toRGB(base*(1-w[...,None])+a*w[...,None]),f'{k}y_Head',512)
for k in KS:
    c=CF[k]
    if 'skin' not in c:   # 沒填膚色：量額頭中間，寫回設定檔
        p=toLab(lab(Image.open(c['photo']).resize((512,512))))[107:140,205:307].reshape(-1,3); c['skin']=[round(float(x),1) for x in np.minimum(np.median(p[p[:,0]>40],0)-[8,1,0],[72,99,99])]
    if 'neck' not in c: c['neck']='#%02x%02x%02x'%tuple(int(x*255+.5) for x in toRGB(np.array(c['skin'],float)+[2,3,1])); json.dump(CF,open('fighters.json','w'),indent=1,ensure_ascii=False); print(k,'膚色',c['skin'],c['neck'])
    head(k,c)
    if c.get('head_only'): continue   # 還沒接身體的選手先只做頭
    body(k,c)
    for p,z in [(p,z) for p,z in(('Shorts',512),('GloveL',256),('GloveR',256))]:
      for sd in c['corners']:
          f=f'{S}{k}_{p}{sd}'; h=lab(Image.open(f+'H.webp').resize((1024,1024),Image.Resampling.BOX)); q=lab(Image.open(f+'S.webp').resize((1024,1024),Image.Resampling.BOX)); m=toLab(h*.85+q*.15); m[...,1:]*=.92
          try: b=bake(f'{k}_{p}',1024); m[...,0]+=np.where(b>0,b*6,b*11)*(.6 if p=='Shorts' else 1)
          except Exception as x: print(x)
          save(toRGB(m),f'{k}y_{p}{sd}',z)
v=Image.open('src/eye_photo.webp').convert('RGB').resize((64,64),Image.Resampling.BOX); v.save(O+'y_Eye.webp',lossless=True)
