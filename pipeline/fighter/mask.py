import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg
# 從照片量眉毛、嘴唇、毛髮範圍（mask.npz）。固定高度都先用 canon() 換算到基準臉
import numpy as np
from scipy.spatial import cKDTree as KD
from scipy.ndimage import gaussian_filter as GF
from PIL import Image
u=np.load('uv.npz'); b=np.load('base.npz'); v,lm=b['v'],b['lm']; tri,W=u['tri'],u['W']; at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1)
p=at(v); O=np.load('samp.npy'); S=2048; ys,xs=u['ys'],u['xs']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
X=np.abs(p[:,0]); lx=lm.copy()
def seg(q,P):
    r=np.full(len(q),9.)
    for a,c in zip(P[:-1],P[1:]): t=np.clip(((q-a)@(c-a))/((c-a)@(c-a)),0,1); r=np.minimum(r,np.linalg.norm(q-a-t[:,None]*(c-a),axis=1))
    return r
cheek=(np.linalg.norm(p-(lm[36]+[-.0,-.028,0]),axis=1)<.013)|(np.linalg.norm(p-(lm[45]+[0,-.028,0]),axis=1)<.013)
num=np.zeros(len(p)); den=np.zeros(len(p))+1e-9
for i,wt in enumerate((1.2,1.2,.5,1,.5,1)):
    Y=O[i,:,:3]@[.3,.59,.11]; f=O[i,:,3]; ref=np.median(Y[cheek&(f>.4)]) if (cheek&(f>.4)).sum()>50 else .6; print(i,round(float(ref),2)); w=wt*np.clip(f-.2,0,1)**2; num+=w*Y/ref; den+=w
have=den>.01; D=np.where(have,num/den,0); hy=lm[8,1]
rg=np.random.default_rng(0); q=(p*[1,2.5,1]+rg.normal(0,1e-6,p.shape)); h=rg.choice(np.where(have)[0],40000,False); t=KD(q[h]); _,j=t.query(q[~have],eps=.2,workers=4); D[~have]=D[h][j]
h=rg.choice(len(p),250000,False); _,m=KD(p[h]+rg.normal(0,1e-6,(len(h),3))).query(p*[-1,1,1],eps=.2,workers=4); D=.5*(D+D[h][m])
a=np.ones((S,S)); a[ys,xs]=D; k=np.zeros((S,S)); k[ys,xs]=1; D=(GF(a*k,1.5)/np.maximum(GF(k,1.5),1e-6))[ys,xs]
ear=ss(.2,.7,at(b['ears'])); top=lm[27,1]
brow=np.maximum(ss(.010,.006,seg(p,lm[17:22])),ss(.010,.006,seg(p,lm[22:27])))*ss(.80,.52,D)
eye=np.minimum(seg(p,lm[[36,37,38,39,40,41,36]]),seg(p,lm[[42,43,44,45,46,47,42]])); nose=seg(p,lm[27:31]); base=lm[33]
face=(np.abs(p[:,0])<.050)&(p[:,1]>base[1]-.002)&(p[:,1]<lm[24,1]+.038)&(p[:,2]>0)          # 臉中段沒有毛
from skimage.measure import points_in_poly
lp=lm[48:60]; lc=lp.mean(0); lip=points_in_poly(p[:,:2],(lc+(lp-lc)*np.where((lp-lc)[:,1:2]>0,[[.96,.72,1]],[[.96,.92,1]]))[:,:2])&(p[:,2]>lc[2]-.03)
neck=hy-.022-.35*np.clip(lm[8,2]-p[:,2],0,.07)*-1.0*.6                                            # 鬍子下緣：越往後越高
L0=ss(.86,.34,D)*(1-ear)*ss(neck-.008,neck+.006,p[:,1])*~lip; L0[face]=0
back=p[:,2]<lm[0,2]-.012; hb=lm[0,1]-.030; L0=np.where(back&(p[:,1]<hb+.03),L0*ss(hb-.01,hb+.03,p[:,1]),L0)
crown=ss(lm[24,1]+.050,lm[24,1]+.066,p[:,1]); L0=np.maximum(L0,crown*.98*(p[:,1]>0))
z=p[:,2]; y=p[:,1]; jz=lm[1,2]; bd=np.minimum(seg(p,lm[17:22]),seg(p,lm[22:27])); L0*=ss(.014,.022,bd)
beardz=y<lm[30,1]+.01; L0=np.where(beardz,L0*ss(jz-.014,jz+.034,z+.10*(lm[4,1]-y).clip(-.03,.03)),L0)
pc=cfg.canon(p,b); yc,zc=pc[:,1],pc[:,2]; lo=np.interp(zc,[-.05,.0,.05],[.262,.300,.322]); hi=lo+np.interp(zc,[-.05,.05],[.055,.050]); A=ss(lo,hi,yc); wz=ss(jz+.030,jz+.006,z); L0=np.where(beardz,L0,L0*(1-wz)+A*wz); sb=.30*ss(jz-.002,jz+.006,z)*ss(jz+.030,jz+.020,z)*ss(.235,.25,yc)*ss(.345,.325,yc); L0=np.maximum(L0,sb); L0=np.where((z<jz)&(yc<.262),0,L0)*(1-np.clip(ear*1.0,0,1)*(np.abs(p[:,0])>.078))
a=np.zeros((S,S)); a[ys,xs]=L0; L0=(GF(a,3)/np.maximum(GF(k,3),1e-6))[ys,xs]*~lip; brow=brow*ss(.0075,.005,bd)
fr=(z>.05)&(y>lm[24,1]+.018)&(X>.018)&(X<.024)&(L0>.5); h0=y[fr].min() if fr.any() else lm[24,1]+.050; print('hairline',h0); w=ss(.020,.014,X)*(z>.05); L0=L0*(1-w)+w*np.where((y>lm[24,1]+.01),ss(h0-.002,h0+.002,y),L0)

np.savez('mask.npz',hair=L0,brow=brow,lip=lip,ear=ear,p=p,D=D)
z=np.zeros((S,S,3)); z[ys,xs]=np.c_[L0,brow,lip*.6+.15]; Image.fromarray((z*255).astype(np.uint8)).resize((1000,1000)).save('mask.jpg')
