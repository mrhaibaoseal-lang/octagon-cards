"""從官方全身照把皮膚細節、刺青、短褲圖案投到貼圖上：python photoskin.py 代號 body|shorts
body → /tmp/w/ink_n代號.npz（C＝跟底色的差、w＝可信度）；shorts → /tmp/w/out_real/代號_Shorts.webp"""
import sys; sys.path[:0]=['/tmp/bodies','/tmp/w']
K,WHAT=sys.argv[1],sys.argv[2]; sys.argv=['x',K]
import os; os.chdir('/tmp/bodies'); import fitpose as fp; from fitpose import *
from PIL import ImageDraw
os.chdir('/tmp/w'); from bbake import ras; from texlib import toLab,toRGB,ss
GF=nd.gaussian_filter; x=np.load(H+f'pose_{K}{VW}.npz')['x']; R_,t_=G.fk({**G.fist,**un(x)[0]},un(x)[1]); SH=WHAT=='shorts'
def poly(ps):
    m=Image.new('L',(Ww,Hh),0); d=ImageDraw.Draw(m)
    for p in ps: d.polygon([(a,b) if MK.get('px') else ((a-MK['off'])*1.6364,1180+b*1.6364) for a,b in p],fill=255)
    return np.asarray(m)>0
def poly_(ps):   # 全圖像素的多邊形
    m=Image.new('L',(Ww,Hh),0); d=ImageDraw.Draw(m); [d.polygon([tuple(q) for q in p],fill=255) for p in ps]; return np.asarray(m)>0
box=lambda b:[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
GL=nd.binary_dilation(poly(MK['gloves']),iterations=14); SP=poly([MK['shorts']])&~GL&A; valid=(SP if SH else A&~SP&~GL); valid=nd.binary_erosion(valid,iterations=5 if SH else 13)
if not SH and MK.get('ink'): valid|=poly_(MK['ink'])&~SP&~GL&nd.binary_erosion(A,iterations=5)
if not SH: valid&=~nd.binary_dilation(SP,iterations=22)   # 褲腳邊緣的布色不要沾到大腿
if not SH and MK.get('skip'): valid&=~poly_(MK['skip'])   # 照片上不要用的地方
valid&=~(poly([box(b) for b in MK['logos']]) if SH else np.zeros_like(A))
if not SH:   # 棚拍的白色邊光、手臂旁的白邊不是膚色
    q_=toLab(np.asarray(im)[...,:3]/255.); wh=(np.hypot(q_[...,1],q_[...,2])<15)&(q_[...,0]>58); wh=(wh&(nd.distance_transform_edt(A&~GL)<38))|nd.binary_opening(wh,iterations=5); wh=nd.binary_dilation(nd.binary_opening(wh,iterations=2),iterations=10); wh_all=wh.copy(); wh&=~(poly_(MK['ink'])&nd.binary_erosion(A,iterations=5)) if MK.get('ink') else True   # 框起來的刺青就算在邊光裡也要留
    WH=wh_all; valid&=~wh; del q_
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
AF=None
if not SH and MK.get('warp'):   # 乳頭、肚臍只用來對準軀幹的貼圖，不拿去解姿勢（會把胸擰歪）。三點定一個整塊的仿射對應，局部拉扯會把字和圖案拉歪
    m_=[];v_=[]
    for k_,q_ in MK['warp'].items(): i_=cKDTree(G.parts['Body']['p']).query((np.array([float(a) for a in k_[1:].split(',')])+[0,G.DY,0])*G.sc)[1]; m_.append(cam(G.pose(G.parts['Body'],R_,t_,[i_])[0])[0,:2]); v_.append(q_)
    AF=np.linalg.solve(np.c_[np.array(m_),np.ones(3)],np.array(v_,float)); print('對位 差 px',(np.array(v_)-m_).round().tolist(),'縮放',np.linalg.svd(AF[:2])[1].round(3))
src=np.concatenate(src); dv=np.concatenate(dst)-src; wt=np.concatenate(wt); gx,gy=np.meshgrid(np.arange(0,Ww+40,20),np.arange(0,Hh+40,20)); q=np.c_[gx.ravel(),gy.ravel()]; sg=70 if SH else 75; D2=((q[:,None]-src[None])**2).sum(-1); W_=np.exp(-D2/2/sg**2)*wt; dF=(W_@dv)/(W_.sum(1)[:,None]+(.6 if not SH else .2)); dF=dF.reshape(gx.shape+(2,)); print('位移 px 中位/最大',np.median(np.linalg.norm(dv,axis=1)).round(1),np.linalg.norm(dF,axis=-1).max().round(1))
def warp(xy): c=[xy[:,1]/20,xy[:,0]/20]; return xy+np.stack([nd.map_coordinates(dF[...,k],c,order=1,mode='nearest') for k in(0,1)],1)
# 照片：Lab，背景先補最近的有效像素
im_=np.asarray(im)[...,:3]/255.; F=toLab(im_).astype('f4'); ix=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True); F=F[tuple(ix)]
q=G.parts['Shorts' if SH else 'Body']; R=2048
pp,_=G.pose(q,R_,t_); fn=np.cross(pp[q['T'][:,1]]-pp[q['T'][:,0]],pp[q['T'][:,2]]-pp[q['T'][:,0]]); _,wl=np.unique(q['p'].round(5),axis=0,return_inverse=True); wl=wl.ravel(); vn=np.zeros((wl.max()+1,3)); [np.add.at(vn,wl[q['T'][:,k]],fn) for k in range(3)]; vn=(vn/(np.linalg.norm(vn,axis=1,keepdims=True)+1e-12))[wl]
if SH:   # 內裡跟外層共用同一塊貼圖、方向相反：只畫外層，不然內裡的位置蓋過來，花紋和名牌的字會糊、會抖
    ut=q['u'].astype(float)[q['T']]; sg_=np.sign((ut[:,1,0]-ut[:,0,0])*(ut[:,2,1]-ut[:,0,1])-(ut[:,2,0]-ut[:,0,0])*(ut[:,1,1]-ut[:,0,1])); ct=q['p'][q['T']].mean(1); tr_=cKDTree(ct); up_=ct[:,1]>np.percentile(ct[:,1],80); c0=ct[up_].mean(0); rd=np.hypot(ct[:,0]-c0[0],ct[:,2]-c0[2]); o_=1 if np.median(rd[up_&(sg_>0)])>np.median(rd[up_&(sg_<0)]) else -1 if (sg_<0).any() else 1; print('外層三角形',(sg_==o_).sum(),'/',len(sg_),'半徑',[np.median(rd[up_&(sg_==v)]).round(4) for v in(1,-1)]); q=dict(q,T=q['T'][sg_==o_])
l,hit=ras(q['T'],q['u'].astype(float)[q['T']],np.c_[pp,vn,q['p']/G.sc].astype('f4'),R); p=l[...,:3].reshape(-1,3).astype(float); n=l[...,3:6].reshape(-1,3); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; r=l[...,6:9].reshape(-1,3); r_new=r; r=r-[0,G.DY,0]
if SH: xx=r[:,0]; ax_=np.where(r[:,1]>.9,0,np.sign(xx)*.12); Rh=R_[G.ix['Hips']]; o_=np.c_[xx-ax_,0*xx,r[:,2]-np.median(r[hit.ravel()][:,2])]@Rh.T; n=n*np.sign((n*o_).sum(1))[:,None]   # 這條褲子的三角形正反面混雜，一律朝外
c=cam(p); eye=np.array([0,cy,DST]); v=eye-p; v/=np.linalg.norm(v,axis=1,keepdims=True); fac=(n*v).sum(1); hx=(c[:,0]/2).round().astype(int).clip(0,Z.shape[1]-1); hy=(c[:,1]/2).round().astype(int).clip(0,Z.shape[0]-1); Zn=nd.maximum_filter(np.where(np.isfinite(Z),Z,0),3); vis=c[:,2]<Zn[hy,hx]+(.03 if SH else .012)
xy=warp(c[:,:2])
if AF is not None: k_=(ss(.200,.150,np.abs(r[:,0]))*ss(.97,1.02,r[:,1])*ss(1.53,1.47,r[:,1]))[:,None]; xy=xy*(1-k_)+(np.c_[c[:,:2],np.ones(len(c))]@AF)*k_
if not SH and MK.get('belly_shift'): xy=xy-np.c_[MK['belly_shift']*ss(.0,-.12,r[:,0])*ss(1.24,1.15,r[:,1])*(r[:,1]>.95),0*r[:,0]]   # 腰側的字往前挪，正面才讀得到
s=lambda a:nd.map_coordinates(a.astype('f4'),[xy[:,1],xy[:,0]],order=1,mode='nearest')
# 手臂跟軀幹交界、前後兩層重疊的邊緣：照片裡是陰影或另一塊皮膚，不採用
Zf=np.where(np.isfinite(Z),Z,0).astype('f4'); jump=((nd.maximum_filter(Zf,3)-nd.minimum_filter(Zf,3))>.03)&(nd.minimum_filter(Zf,3)>0); ej=nd.distance_transform_edt(~jump); edge_=ss(4,14,ej[hy,hx])
soft=GF(valid.astype('f4'),4); nf=(r[:,0]<0)&(r[:,1]<1.24)&(r[:,1]>1.0)&(np.abs(r[:,0])<.22); conf=(ss(.22,.5,fac) if SH else np.maximum(np.where(nf,ss(.15,.36,fac),ss(.30,.58,fac)),ss(.12,.30,fac)*ss(*MK.get('graze',[.155,.115]),np.abs(r[:,0]))*ss(0,.03,r[:,2])*ss(1.50,1.46,r[:,1]))*np.where(nf&(r[:,1]<1.18),1,edge_)*(1-ss(-.02,-.05,r[:,2])*(np.abs(r[:,0])<.17+.05*ss(1.44,1.36,r[:,1]))*~((r[:,0]<0)&(r[:,1]<1.24)&(fac>.3))))*np.where(nf&(r[:,2]<.09)&(r[:,1]<1.18),1,vis)*ss(.5,.95,s(soft))
if not SH:
    # 皮膚的大範圍明暗（只算沒刺青的皮膚）拿掉，留刺青、肌肉線條、痣、體毛
    L=F[...,0]; env=nd.percentile_filter(L[::8,::8],80,15); env=GF(env,3); env=np.asarray(Image.fromarray(env).resize((Ww,Hh),Image.Resampling.BICUBIC)); C_=np.hypot(F[...,1],F[...,2]); sk=(L>env-9)&(L<env+8)&valid&(C_>12); sg_=38
    small=lambda a:GF(a[::2,::2].astype('f4'),sg_/2); w0=small(sk.astype('f4'))+.004; up=lambda a:np.asarray(Image.fromarray(a.astype('f4')).resize((Ww,Hh),Image.Resampling.BICUBIC)); big=[np.median(F[...,k][sk]) for k in range(3)]; print('膚色 Lab',np.round(big,1))
    d=np.stack([F[...,k]-up((small(F[...,k]*sk)+.004*env[::2,::2]*(k==0)+.004*big[k]*(k>0))/w0) for k in range(3)],-1); S0=G.C['skin']; lw=F-d; d[...,1:]=np.stack([S0[k]*(F[...,k]/np.maximum(lw[...,k],8)-1) for k in(1,2)],-1).clip(-25,45);   # 顏色照比例換到遊戲膚色，黑墨才不會變綠
    d*=(1-ss(-16,-9,d[...,0])*GF(nd.binary_dilation(WH,iterations=22).astype('f4'),5))[...,None]   # 邊光裡只留比皮膚黑的墨水，反白的不要
    d[...,0]=np.minimum(d[...,0],5+.2*np.maximum(d[...,0]-5,0)); C=np.stack([s(d[...,k]) for k in range(3)],1)
    ok=np.ones(len(r),'f4')   # 標記檔有 ink（照片像素的多邊形＝軀幹上真的有刺青的範圍）時，其他地方的黑塊一律當成照片陰影
    if MK.get('ink') is not None:
        mk_=Image.new('L',(Ww,Hh),0); [ImageDraw.Draw(mk_).polygon([tuple(q_) for q_ in pg],fill=255) for pg in MK['ink']]; ok=s(GF((np.asarray(mk_)>0).astype('f4'),12))
    np.savez('/tmp/w/photo_%s_raw.npz'%(K+VW),fac=fac.reshape(R,R).astype('f4'),ink=ok.reshape(R,R).astype('f4'),C=C.reshape(R,R,3).astype('f4'),w=conf.reshape(R,R).astype('f4'),r=r_new.reshape(R,R,3).astype('f4'),hit=hit,big=big)
else:
    C=np.stack([s(F[...,k]) for k in range(3)],1); np.savez('/tmp/w/photo_%s_shorts.npz'%(K+VW),fac=fac.reshape(R,R).astype('f4'),C=C.reshape(R,R,3).astype('f4'),w=conf.reshape(R,R).astype('f4'),r=r_new.reshape(R,R,3).astype('f4'),hit=hit)
b=C.reshape(R,R,3).copy(); b=b+(np.array([66,14,22.]) if not SH else 0); w=conf.reshape(R,R,1); o=toRGB(b)*w+.35*(1-w); Image.fromarray((np.clip(o,0,1)*255*hit[...,None]).astype('u1')).resize((1000,1000)).save(f'/tmp/ps_{K}{VW}_{WHAT}.jpg'); print(K,WHAT,'照到的比例',(conf.reshape(R,R)[hit]>.5).mean().round(2))
