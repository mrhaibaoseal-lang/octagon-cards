"""從官方全身照把皮膚細節、刺青、短褲圖案投到貼圖上：python photoskin.py 代號 body|shorts
body → /tmp/w/ink_n代號.npz（C＝跟底色的差、w＝可信度）；shorts → /tmp/w/out_real/代號_Shorts.webp"""
import sys; sys.path[:0]=['/tmp/bodies','/tmp/w']
K,WHAT=sys.argv[1],sys.argv[2]; sys.argv=['x',K]
import os; os.chdir('/tmp/bodies'); import fitpose as fp; from fitpose import *
from PIL import ImageDraw
os.chdir('/tmp/w'); from bbake import ras; from texlib import toLab,toRGB,ss
GF=nd.gaussian_filter; x=np.load(H+f'pose_{K}.npz')['x']; R_,t_=G.fk({**G.fist,**un(x)[0]},un(x)[1]); SH=WHAT=='shorts'
def poly(ps):
    m=Image.new('L',(Ww,Hh),0); d=ImageDraw.Draw(m)
    for p in ps: d.polygon([((a-MK['off'])*1.6364,1180+b*1.6364) for a,b in p],fill=255)
    return np.asarray(m)>0
box=lambda b:[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
GL=nd.binary_dilation(poly(MK['gloves']),iterations=14); SP=poly([MK['shorts']])&~GL&A; valid=(SP if SH else A&~SP&~GL); valid=nd.binary_erosion(valid,iterations=5 if SH else 13); valid&=~(poly([box(b) for b in MK['logos']]) if SH else np.zeros_like(A))
if not SH:   # 棚拍的白色邊光、手臂旁的白邊不是膚色
    q_=toLab(np.asarray(im)[...,:3]/255.); wh=(np.hypot(q_[...,1],q_[...,2])<15)&(q_[...,0]>58); wh=(wh&(nd.distance_transform_edt(A&~GL)<38))|nd.binary_opening(wh,iterations=5); valid&=~nd.binary_dilation(nd.binary_opening(wh,iterations=2),iterations=10); del q_
# 模型在照片裡的樣子
P,T,Z,I,own=rend(x,2); ref={a:(o,k) for a,o,k in own}; which=np.zeros(len(P),int)
for n_,(a,o,k) in enumerate(own): which[o:o+k]=n_
lab_=np.where(I>=0,which[T[I,0]],-1); names=[a for a,_,_ in own]
# 輪廓、標記點殘差 → 平滑的 2D 位移（模型像素 → 照片像素）
src=[];dst=[];wt=[]
def contour(m,p,md,w,lim=60):
    def edge(q): e=np.argwhere(q&~nd.binary_erosion(q)); g=GF(q.astype(float),3); gy,gx=np.gradient(g); nn=np.c_[gx[e[:,0],e[:,1]],gy[e[:,0],e[:,1]]]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; k=(e[:,0]>4)&(e[:,0]<q.shape[0]-5)&(e[:,1]>4)&(e[:,1]<q.shape[1]-5); return e[k][:,::-1]*2.,nn[k]
    a,an=edge(m); b,bn=edge(p[::2,::2][:m.shape[0],:m.shape[1]]); d,i=cKDTree(np.c_[b,bn*50]).query(np.c_[a,an*50]); ok=d<lim; off=((b[i]-a)*an).sum(1)[:,None]*an; src.append(a[ok][::4]); dst.append((a+off)[ok][::4]); wt.append(np.full(len(a[ok][::4]),w))
if SH: contour(lab_==names.index('Shorts'),SP,0,1.,90)
else: contour(I>=0,A,0,1.)
J2=cam(np.einsum('bij,bj->bi',R_,G.J)+t_)
if not SH:
    pv=cam(np.array([G.pose(G.parts[a],R_,t_,[i])[0][0] for a,i in vt]))[:,:2]
    for (a,i),q,v in zip(vt,pv,vv):
        if a=='Body': src.append(q[None]); dst.append(v[None]); wt.append(np.array([MK.get('mark_w',40.)]))
src=np.concatenate(src); dv=np.concatenate(dst)-src; wt=np.concatenate(wt); gx,gy=np.meshgrid(np.arange(0,Ww+40,20),np.arange(0,Hh+40,20)); q=np.c_[gx.ravel(),gy.ravel()]; sg=70 if SH else 75; D2=((q[:,None]-src[None])**2).sum(-1); W_=np.exp(-D2/2/sg**2)*wt; dF=(W_@dv)/(W_.sum(1)[:,None]+(.6 if not SH else .2)); dF=dF.reshape(gx.shape+(2,)); print('位移 px 中位/最大',np.median(np.linalg.norm(dv,axis=1)).round(1),np.linalg.norm(dF,axis=-1).max().round(1))
def warp(xy): c=[xy[:,1]/20,xy[:,0]/20]; return xy+np.stack([nd.map_coordinates(dF[...,k],c,order=1,mode='nearest') for k in(0,1)],1)
# 照片：Lab，背景先補最近的有效像素
im_=np.asarray(im)[...,:3]/255.; F=toLab(im_).astype('f4'); ix=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True); F=F[tuple(ix)]
q=G.parts['Shorts' if SH else 'Body']; R=2048
pp,_=G.pose(q,R_,t_); fn=np.cross(pp[q['T'][:,1]]-pp[q['T'][:,0]],pp[q['T'][:,2]]-pp[q['T'][:,0]]); _,wl=np.unique(q['p'].round(5),axis=0,return_inverse=True); wl=wl.ravel(); vn=np.zeros((wl.max()+1,3)); [np.add.at(vn,wl[q['T'][:,k]],fn) for k in range(3)]; vn=(vn/(np.linalg.norm(vn,axis=1,keepdims=True)+1e-12))[wl]
l,hit=ras(q['T'],q['u'].astype(float)[q['T']],np.c_[pp,vn,q['p']/G.sc].astype('f4'),R); p=l[...,:3].reshape(-1,3).astype(float); n=l[...,3:6].reshape(-1,3); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; r=l[...,6:9].reshape(-1,3)
if SH: xx=r[:,0]; ax_=np.where(r[:,1]>.9,0,np.sign(xx)*.12); Rh=R_[G.ix['Hips']]; o_=np.c_[xx-ax_,0*xx,r[:,2]-np.median(r[hit.ravel()][:,2])]@Rh.T; n=n*np.sign((n*o_).sum(1))[:,None]   # 這條褲子的三角形正反面混雜，一律朝外
c=cam(p); eye=np.array([0,cy,DST]); v=eye-p; v/=np.linalg.norm(v,axis=1,keepdims=True); fac=(n*v).sum(1); hx=(c[:,0]/2).round().astype(int).clip(0,Z.shape[1]-1); hy=(c[:,1]/2).round().astype(int).clip(0,Z.shape[0]-1); Zn=nd.maximum_filter(np.where(np.isfinite(Z),Z,0),3); vis=c[:,2]<Zn[hy,hx]+(.03 if SH else .012)
xy=warp(c[:,:2]); s=lambda a:nd.map_coordinates(a.astype('f4'),[xy[:,1],xy[:,0]],order=1,mode='nearest')
# 手臂跟軀幹交界、前後兩層重疊的邊緣：照片裡是陰影或另一塊皮膚，不採用
Zf=np.where(np.isfinite(Z),Z,0).astype('f4'); jump=((nd.maximum_filter(Zf,3)-nd.minimum_filter(Zf,3))>.03)&(nd.minimum_filter(Zf,3)>0); ej=nd.distance_transform_edt(~jump); edge_=ss(4,14,ej[hy,hx])
soft=GF(valid.astype('f4'),4); conf=(ss(.22,.5,fac) if SH else np.maximum(ss(.30,.58,fac),ss(.12,.30,fac)*ss(.155,.115,np.abs(r[:,0]))*ss(0,.03,r[:,2])*ss(1.50,1.46,r[:,1]))*edge_*(1-ss(-.02,-.05,r[:,2])*(np.abs(r[:,0])<.17+.05*ss(1.44,1.36,r[:,1]))))*vis*ss(.5,.95,s(soft))
if not SH:
    # 皮膚的大範圍明暗（只算沒刺青的皮膚）拿掉，留刺青、肌肉線條、痣、體毛
    L=F[...,0]; env=nd.percentile_filter(L[::8,::8],80,15); env=GF(env,3); env=np.asarray(Image.fromarray(env).resize((Ww,Hh),Image.Resampling.BICUBIC)); C_=np.hypot(F[...,1],F[...,2]); sk=(L>env-9)&(L<env+8)&valid&(C_>12); sg_=38
    small=lambda a:GF(a[::2,::2].astype('f4'),sg_/2); w0=small(sk.astype('f4'))+.004; up=lambda a:np.asarray(Image.fromarray(a.astype('f4')).resize((Ww,Hh),Image.Resampling.BICUBIC)); big=[np.median(F[...,k][sk]) for k in range(3)]; print('膚色 Lab',np.round(big,1))
    d=np.stack([F[...,k]-up((small(F[...,k]*sk)+.004*env[::2,::2]*(k==0)+.004*big[k]*(k>0))/w0) for k in range(3)],-1); S0=G.C['skin']; lw=F-d; d[...,1:]=np.stack([S0[k]*(F[...,k]/np.maximum(lw[...,k],8)-1) for k in(1,2)],-1).clip(-25,45);   # 顏色照比例換到遊戲膚色，黑墨才不會變綠
    d[...,0]=np.minimum(d[...,0],5+.2*np.maximum(d[...,0]-5,0)); C=np.stack([s(d[...,k]) for k in range(3)],1)
    np.savez('/tmp/w/photo_%s_raw.npz'%K,C=C.reshape(R,R,3).astype('f4'),w=conf.reshape(R,R).astype('f4'),r=r.reshape(R,R,3).astype('f4'),hit=hit,big=big)
else:
    C=np.stack([s(F[...,k]) for k in range(3)],1); np.savez('/tmp/w/photo_%s_shorts.npz'%K,C=C.reshape(R,R,3).astype('f4'),w=conf.reshape(R,R).astype('f4'),r=r.reshape(R,R,3).astype('f4'),hit=hit)
b=C.reshape(R,R,3).copy(); b=b+(np.array([66,14,22.]) if not SH else 0); w=conf.reshape(R,R,1); o=toRGB(b)*w+.35*(1-w); Image.fromarray((np.clip(o,0,1)*255*hit[...,None]).astype('u1')).resize((1000,1000)).save(f'/tmp/ps_{K}_{WHAT}.jpg'); print(K,WHAT,'照到的比例',(conf.reshape(R,R)[hit]>.5).mean().round(2))
