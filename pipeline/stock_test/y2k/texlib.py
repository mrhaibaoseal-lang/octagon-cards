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
