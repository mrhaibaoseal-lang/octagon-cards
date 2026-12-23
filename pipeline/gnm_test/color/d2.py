import numpy as np; from PIL import Image
from scipy.ndimage import map_coordinates as MC, gaussian_filter as GF, distance_transform_edt as EDT
from scipy.spatial import cKDTree as KD
from skimage.color import rgb2lab, lab2rgb
u=np.load('uv.npz'); m=np.load('mesh.npz'); b=np.load('base.npz'); M=np.load('mask.npz'); T,tri,W,ys,xs=[u[k] for k in('T','tri','W','ys','xs')]; lm=b['lm']; S=2048
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1)
def vn(v): 
    n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); o=np.zeros_like(v); [np.add.at(o,T[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
v=b['v']; rg=np.random.default_rng(0); s=rg.choice(len(M['p']),200000,False); dd,j=KD(M['p'][s]).query(v,k=6); H=M['hair'][s][j].mean(1); H[dd[:,0]>.004]=0
y,z=v[:,1],v[:,2]; mid=lm[57]; bd=H*ss(lm[30,1]+.0,lm[33,1]-.006,y)*ss(-.02,.05,z)*(1-b['ears']); chin=np.exp(-((v-lm[8]-[0,.004,0])**2).sum(1)/.022**2)
db=bd*(.0005+.0050*chin+.0010*ss(lm[57,1],lm[8,1],y)); d=np.load('v2/dhair.npy')+db; np.savez('v2/disp.npz',d=d,db=db,H=H)
p=at(v); G=np.zeros((S,S)); k1=np.zeros((S,S)); k1[ys,xs]=1
smp=[]; fcs=[]
for k in range(6):
    P=m[f'c{k}'].astype(float); n0=vn(P); dk=d if k in(0,1,2,4) else db+.6*np.load('v2/dhair.npy'); P=P+n0*dk[:,None]; n=vn(P); q=at(P); N=at(n); N/=np.linalg.norm(N,axis=1,keepdims=True); fc=-(N*q).sum(1)/np.linalg.norm(q,axis=1)
    x=11520*q[:,0]/q[:,2]+768; Y=11520*q[:,1]/q[:,2]+960; gx=(x/8).astype(int).clip(0,191); gy=(Y/8).astype(int).clip(0,239); zb=np.full((240,192),9.); np.minimum.at(zb,(gy,gx),q[:,2]); vis=(q[:,2]<zb[gy,gx]+.010)&(fc>.12)&(x>2)&(x<1533)&(Y>2)&(Y<1917)
    A=np.array(Image.open(f'v2/p{k}.png')).astype(float)/255; al=GF((A[...,3]>.98).astype(float),3); C=np.stack([MC(A[...,c],[Y,x],order=1,mode='nearest') for c in range(3)],1); w=np.where(vis&(MC(al,[Y,x],order=1)>.97),np.clip(fc,0,1),0)
    g=np.zeros((S,S)); g[ys,xs]=w>0; g=np.minimum(EDT(np.pad(g,1))[1:-1,1:-1]/22,1); smp.append(rgb2lab(C[None])[0]); fcs.append(w*g[ys,xs])
smp=np.stack(smp); fcs=np.stack(fcs); yy=p[:,1]; zz=p[:,2]
# 對色：都對到照片 1 的正面皮膚
yy=p[:,1]; zz=p[:,2]; skin=(M['hair']<.05)&(M['brow']<.05)&~M['lip'].astype(bool)&(yy>lm[57,1])&(yy<lm[24,1]+.03)&(np.abs(p[:,0])>.02)&(zz>.04)&(M['ear']<.1)
ref=smp[1][skin&(fcs[1]>.6)]; rm,rs=np.median(ref,0),ref.std(0); print('ref',rm.round(1),rs.round(1))
for k in range(6):
    r=smp[k][skin&(fcs[k]>.5)]; mm=np.median(r,0); print(k,mm.round(1),len(r)); raw=smp[k].copy(); f=np.clip(raw[:,0]/mm[0],0,1.1); smp[k][:,0]=raw[:,0]*rm[0]/mm[0]; smp[k][:,1:]=raw[:,1:]+(rm-mm)[1:]*f[:,None]
    if k>1:
        cl=(yy<lm[4,1]+.004)&((raw[:,2]<mm[2]*.45)|(raw[:,0]>90))&(M['hair']<.35); g=np.zeros((S,S)); g[ys,xs]=cl; g=GF(g,9)[ys,xs]; fcs[k]*=ss(.10,.02,g)
# 權重：正面用 1、0；側面、耳朵、鬢角用 3、5；攝影棚紫邊光避開
front=ss(.045,.085,zz); top=ss(lm[24,1]+.035,lm[24,1]+.050,yy)
base=np.array([.5,1.0,.10,.75,.12,.35]); w=np.stack([base[k]*fcs[k]**3 for k in range(6)])
w[[0,1]]*=.02+.98*np.maximum(front,top)*(1-M['ear']); w[2]*=front*(1-top); w[[3,5]]*=(1-.97*front)*(1-top); w[4]*=(1-front)
rim=np.clip((smp[:2,:,2].min(0)*0),0,1)
for k in(0,1): w[k]*=ss(rm[2]-22,rm[2]-10,smp[k][:,2]+ (100-smp[k][:,0])*.45)   # 偏紫偏亮＝邊光
neck=(yy<lm[8,1]-.02)&(zz>.0); w[2]*=~neck; w[4]*=~neck; w[[3,5]]*=1-ss(.03,.06,zz)*neck; chest=yy<lm[8,1]-.035; w[2:]*=~chest; w[0]*=np.where(chest,.03,1)
# 鏡像補洞
h=rg.choice(len(p),300000,False); _,j=KD(p[h]+rg.normal(0,1e-6,(len(h),3))).query(p*[-1,1,1],eps=.2,workers=4); mi=h[j]
w=w**2.2; wm=w[:,mi]*np.where(np.abs(p[:,0])>.03,.05,.004); num=(w[...,None]*smp).sum(0)+(wm[...,None]*smp[:,mi]).sum(0); den=w.sum(0)+wm.sum(0); ok=den>1e-5; C=np.zeros((len(p),3)); C[ok]=num[ok]/den[ok][:,None]
# 沒拍到的：頭頂後側取頭髮、頸後取皮膚
hs=ok&(M['hair']>.9)&(yy>lm[24,1]+.045); q=p*[1,2.2,.6]+rg.normal(0,1e-6,p.shape); src=rg.choice(np.where(ok)[0],60000,False); _,j=KD(q[src]).query(q[~ok],k=8,eps=.3,workers=4); C[~ok]=C[src][j].mean(1)
pick=np.where(hs)[0]; bk=~ok&(M['hair']>.6); r=rg.choice(pick,bk.sum()); C[bk]=.5*C[bk]+.5*(np.median(C[pick],0)+(C[r]-np.median(C[pick],0))*.6)
face=~M['lip'].astype(bool)&(yy>lm[8,1]-.012); L=C[:,0]; ex=rm[1:]*(np.clip(L/rm[0],0,1)[:,None])**1.0*np.where(M['hair']>.5,.45,.95)[:,None]
eye=np.min([np.linalg.norm(p-lm[36:42].mean(0),axis=1),np.linalg.norm(p-lm[42:48].mean(0),axis=1)],0); low=np.clip((ex[:,1]-C[:,2])/8,0,1)*face*ss(.012,.018,eye)*(1-np.clip(M['brow']*2,0,1)); C[:,1:]+=(ex-C[:,1:])*(.9*low)[:,None]
C[:,1:]*=np.clip((1.35*np.hypot(*ex.T)+6)/np.maximum(np.hypot(C[:,1],C[:,2]),1e-3),None,1)[:,None]**np.where(face|(L<45),1,0)[:,None]
np.savez('v2/alb.npz',C=C,ok=ok,den=den,rm=rm)
g=np.zeros((S,S,3)); g[ys,xs]=np.clip(lab2rgb(C[None])[0],0,1); Image.fromarray((g*255).astype(np.uint8)).save('v2/alb.png'); Image.fromarray((g*255).astype(np.uint8)).resize((1200,1200)).save('alb.jpg')
