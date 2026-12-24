"""新身體：高面數 → 法線圖、每像素座標；再畫皮膚。python3 n4.py bake ; 之後 body_real.py paint n（讀 body_maps_n.npz）"""
import sys,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']; import fighter as fi 
from scipy.spatial import cKDTree; from scipy import ndimage as nd
from bbake import ras
import os; os.chdir('/tmp/w'); import body_real as br
R=2048; lo=np.load(fi.f('lo')); hi=np.load(fi.f('hi')); l,hit=ras(lo['T'],lo['u'].astype(float)[lo['T']],np.c_[lo['p'],lo['n'],lo['hand']].astype('f4'),R)
M=nd.binary_dilation(hit,iterations=4); N=l[...,3:6]/(np.linalg.norm(l[...,3:6],axis=-1,keepdims=True)+1e-9); hand=l[...,6]>.5
s=.03; tr=cKDTree(np.c_[hi['v'],hi['n']*s]); d,i=tr.query(np.c_[l[...,:3][M],N[M]*s],k=3,workers=-1,eps=.3); a=1/(d+3e-4)**2; a/=a.sum(1,keepdims=True); nh=N.copy(); nh[M]=(hi['n'][i]*a[...,None]).sum(1); dt=np.zeros((R,R),'f4'); dt[M]=(hi['d'][i]*a).sum(1)+(hi['cav'][i]*a).sum(1)*.5; nh[hand]=N[hand]; dt[hand]=0; t_=np.clip((l[...,1]-1.515)/.03,0,1)*(np.abs(l[...,0])<.13); nh=nh*(1-t_[...,None])+N*t_[...,None]; dt*=1-t_; dt*=1-.85*np.clip((l[...,1]-1.36)/.05,0,1)*(l[...,2]>-.02)*(np.abs(l[...,0])<.2);   # 脖子上段用遊戲版自己的平滑法線，高面數那裡被下巴擠皺
nh/=np.linalg.norm(nh,axis=-1,keepdims=True)+1e-9
P=l[...,:3]; Pu=np.gradient(P,axis=1)*R; Pv=np.gradient(P,axis=0)*R; Gu=np.cross(Pv,N); Gv=np.cross(N,Pu); D=(Pu*Gu).sum(-1,keepdims=True); D=np.where(np.abs(D)<1e-9,1e-9,D); Gu/=D; Gv/=D; m=np.maximum(np.linalg.norm(Gu,axis=-1),np.linalg.norm(Gv,axis=-1))[...,None]; K=np.stack([Gu/m,Gv/m,N],-1); ok=nd.binary_erosion(hit,iterations=2)&(np.abs(np.linalg.det(K))>.05); c=np.zeros((R,R,3)); c[...,2]=1; c[ok]=np.linalg.solve(K[ok],nh[ok][...,None])[...,0]; c/=np.linalg.norm(c,axis=-1,keepdims=True)+1e-9; bad=c[...,2]<.3; c[bad]=(0,0,1); ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); c=c[tuple(ix)]
zup=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1); h=np.concatenate([zup(P),zup(nh),zup(P),dt[...,None]],-1).astype('f4'); np.savez(f'body_maps_n{fi.K}.npz',h=h,l=np.concatenate([P,N],-1).astype('f4'),hit=hit,nm=c.astype('f4')); print('斜度',np.percentile(np.degrees(np.arccos(np.clip(c[ok][:,2],-1,1))),[50,90,99]).round(1),'壞',bad[ok].mean())
v=hi['v']; f=(v[:,1]>1.18)&(v[:,1]<1.36)&(v[:,0]>.06)&(v[:,0]<.17)&(v[:,2]>.05); k=np.argsort(-hi['d'][f])[:60]; print('乳頭',v[f][k].mean(0).round(3),v[f][k].std(0).round(3))
