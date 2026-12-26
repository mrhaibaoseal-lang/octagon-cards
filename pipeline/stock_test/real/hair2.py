"""頭髮、鬢角、鬍子側面重畫成一根根的毛（4K）。照片拍得清楚的正面鬍子和前額髮際不動。python3 hair2.py 代號（讀 hold/ 裡 head_photo.py 的成品，寫到 site/）"""
import sys,json,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
from texlib import *; from bbake import ras; from body_real import frame,n3; from glb import load; from skin2 import basis
from PIL import ImageDraw; from scipy import ndimage as nd
K=sys.argv[1]; R=2048; G=nd.gaussian_filter; g=np.random.default_rng(5); C=json.load(open('/tmp/bodies/body.json'))[K]; S0=np.array(C['skin'][:3],float)
im0=Image.open(f'hold/{K}r_Head.webp').convert('RGB'); l=toLab(lab(im0)).astype('f4') if 0 else None
from skimage.color import rgb2lab,lab2rgb
rgb=np.asarray(im0,'f4')/255; l=rgb2lab(rgb).astype('f4'); h=np.asarray(Image.open(f'hold/{K}r_Hair.webp').convert('RGB').resize((R,R),3),'f4')/255
J,acc=load(f'site/{K}.glb'); pr=J['meshes'][[x for x in J['nodes'] if x.get('name')=='Head'][0]['mesh']]['primitives'][0]; A=pr['attributes']; T=acc(pr['indices']).reshape(-1,3); L,hit=ras(T,acc(A['TEXCOORD_0']).astype(float)[T],np.c_[acc(A['POSITION']),acc(A['NORMAL'])].astype('f4'),R); P=L[...,:3]; N=L[...,3:]/np.maximum(np.linalg.norm(L[...,3:],axis=-1,keepdims=True),1e-6)
W0=C['work']; u_=np.load(W0+'uv.npz'); mk=np.load(W0+'mask.npz')['p']; Pc=np.zeros((R,R,3),'f4'); hc=np.zeros((R,R),bool); Pc[u_['ys'],u_['xs']]=mk; hc[u_['ys'],u_['xs']]=1
q=np.argwhere(hc&hit)[::97]; a_,b_=P[q[:,0],q[:,1]],Pc[q[:,0],q[:,1]]; ca,cb=a_.mean(0),b_.mean(0); U,s_,Vt=np.linalg.svd((a_-ca).T@(b_-cb)); D_=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); Rm=Vt.T@D_@U.T; sc_=(s_*np.diag(D_)).sum()/((a_-ca)**2).sum(); P=((P-ca)@Rm.T*sc_+cb).astype('f4'); N=(N@Rm.T).astype('f4'); print('轉正誤差 mm',np.percentile(np.linalg.norm(P[q[:,0],q[:,1]]-b_,axis=1)*1000,[50,95]).round(1))
ok=nd.binary_erosion(hit,iterations=2); X,Y,Z=P[...,0],P[...,1],P[...,2]; f=ok&(h[...,1]>.5); print('範圍 xyz',[(np.percentile(c[f],[1,50,99])).round(3) for c in(X,Y,Z)])
yy,xx=np.mgrid[0:R,0:R]/R; mask=h[...,1]; beard=(h[...,0]>h[...,2]+.1)|((h[...,0]>.9)&(h[...,1]>.9)&(yy>.36))
# 下巴正面的鬍子範圍（照片只在嘴唇下方兩側露出皮膚，下巴是濃密連續的）
BL=C.get('beard_line'); ex=np.zeros((R,R),'f4')
if BL: q_=yy+.0045*n3(P,.005,88,2)-np.interp(np.abs(xx-.5),BL[0],BL[1]); ex=(ss(-.008,.016,q_)*(np.abs(xx-.5)<BL[0][-1])*(yy<.66)).astype('f4'); mask=np.maximum(mask,ex); beard=beard|(ex>.3)
hair=np.clip(ss(.25,.6,mask),0,1); B=G(beard.astype('f4'),3)*hair; S=hair-B
if '--info' in sys.argv: raise SystemExit
# 臉頰上照片留下的灰藍色陰影：色調拉回膚色，明暗補回一些，毛孔細節留著
ck=(1-hair)*ss(.030,.044,np.abs(X))*ss(.095,.085,np.abs(X))*(Z>-.01)*ss(.40,.43,yy); gy=(G(ss(3,8,G(S0[2]-l[...,2],6))*ck,5))[...,None]*.9; lw=G(l[...,0],14); l=l*(1-gy)+np.stack([l[...,0]+np.clip(S0[0]-5-lw,0,14),0*Z+S0[1]+.5,0*Z+S0[2]-.5],-1)*gy; im0=Image.fromarray((np.clip(lab2rgb(l),0,1)*255).astype('u1')); print('灰斑像素',int((gy>.3).sum()))
# 臉和脖子的膚色接到身體：只動大面積的色調，五官、毛孔、皺紋留著（脖子全部對齊，臉對齊一部分）
Tn=np.array(C.get('neck_lab',[68.2,13.1,20.1])); sk=(ok&(hair<.1)&(l[...,0]>48)&(np.abs(l[...,0]-G(l[...,0],10))<9)).astype('f4'); gw=G(sk,22); low=np.stack([G(l[...,i]*sk,22) for i in range(3)],-1)/np.maximum(gw,1e-3)[...,None]; fc=ss(.235,.19,np.abs(xx-.5))*ss(.62,.55,yy); wt_=(ss(.02,.2,gw)*(1-hair)*ss(35,55,l[...,0]))[...,None]; amt_=np.stack([.92-.62*fc,.92-.42*fc,.92-.52*fc],-1); l=l+(Tn-low)*amt_*wt_; im0=Image.fromarray((np.clip(lab2rgb(l),0,1)*255).astype('u1')); S0=Tn; print('臉原本',low[(fc>.9)&(sk>0)].mean(0).round(1),'脖子原本',low[(fc<.1)&(sk>0)].mean(0).round(1))
# 照片好的區域（臉正面）不動
front=ss(.052,.040,np.abs(X))*(Z>.03)*ss(.36,.44,yy)*ss(.600,.578,yy+.006*n3(P,.004,77,1));   # 下巴底下照片是死黑一片，改成畫的
front=front*(1-ex)
keep=np.clip(front,0,1); fz=(yy<.33)&(np.abs(xx-.5)<.20); keep=np.maximum(keep,ss(.200,.215,yy)*ss(.36,.33,yy)*ss(.150,.120,np.abs(xx-.5)+.006*n3(P,.004,91,1)))   # 前額瀏海是照片
W_=hair*(1-keep); ixf=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); hf=hair[tuple(ixf)]; core=nd.distance_transform_edt(hf>.5)/R; sd=core-nd.distance_transform_edt(hf<=.5)/R; ear=(np.abs(xx-.5)>.262)&(np.abs(xx-.5)<.345)&(yy>.30)&(yy<.50); mc=ss(.055,.040,np.abs(X))*(yy>.54); fh=(yy<.33)&(np.abs(xx-.5)<.20); edge=np.clip(ss(-.007-.004*fh,.011+.006*fh,sd+.0018*n3(P,.0035,55,2)),0,1)*np.where(ear,ss(-.002,.004,sd),1); core2=ss(0,.016,core)
nz=n3(P,.006,31,2); skin=S0+np.stack([nz*.8,nz*0,nz*0],-1); und=np.array([11.5,2.,2.8])
cb=ss(0,.050,core)*G(beard.astype('f4'),6)*ss(.62,.50,yy); core2=core2*(1-B)+B*cb if 0 else np.where(B>.02,core2*(1-B)+B*ss(0,.026,core),core2); cov=np.clip(core2*(.78+.10*nz)*(1-.20*B),0,.9); base=skin*(1-cov[...,None])+und*cov[...,None]          # 毛底下的頭皮：不是死黑
ixo=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); W2=np.maximum(W_,(edge>.01)*(1-keep)*(1-hair)*(yy>.24)*(np.abs(xx-.5)<.49)); cv2=np.clip(edge**1.4*np.where(B>.02,.74,.80)*(.92+.10*nz)+.16*(hair>.5)*(yy<.42)*ss(.055,.03,np.minimum(xx,1-xx)),0,.93)*(1-hair*(core2>.9)*0); base=skin*(1-cv2[...,None])+und*cv2[...,None]; wb=G(W2[tuple(ixo)],2)[...,None]; l2=l*(1-wb)+base*wb
# 照片殘留在喉嚨上的方形陰影
tp=np.clip(ss(.17,.13,np.abs(xx-.5))*ss(.665,.70,yy)*ss(.80,.77,yy)*(1-edge),0,1)[...,None]; jw=G((ok&(yy>.44)&(yy<.80)&(np.abs(X)>.03)&(edge<.25)&(Z<.075)&(l[...,0]<S0[0]-7)&((np.abs(xx-.5)>.13)|(yy>.62))&(np.abs(xx-.5)<.26)).astype('f4'),4).clip(0,.5)[...,None]*2*(1-edge[...,None]); tp=np.maximum(tp,jw*(yy>.60)[...,None]); l2=l2*(1-tp)+skin*tp; wb=np.maximum(wb,tp)
# 邊緣外側殘留的黑色硬邊去掉
rim=(G(hair,13)>.02)*(np.abs(X)>.045)*~((yy<.375)&(np.abs(xx-.5)<.165))*(hair<.5)*(1-keep)*(l[...,0]<S0[0]-14); rw=G(rim.astype('f4'),2).clip(0,1)[...,None]; l2=l2*(1-rw)+skin*rw
out=np.stack([nd.zoom(l2[...,i],2,order=1) for i in range(3)],-1); kp=nd.zoom(1-wb[...,0],2,order=1)[...,None]
im4=rgb2lab(np.asarray(im0.resize((2*R,2*R),3),'f4')/255).astype('f4'); rw4=nd.zoom(rw[...,0],2,order=1)[...,None]; out=np.where(kp>.999,im4*(1-rw4)+out*rw4,out)
Gu,Gv=basis(P,N); cr=np.array([0,np.percentile(Y[f],99.5),np.percentile(Z[f],35)]); dS=P-cr; dS=dS-N*(dS*N).sum(-1,keepdims=True); dS/=np.linalg.norm(dS,axis=-1,keepdims=True)+1e-9
dB=np.stack([-np.sign(X)*.10,-1+0*X,.22+0*X],-1)
W=4*R; im=Image.new('L',(W,W),0); li=Image.new('L',(W,W),0); dr=ImageDraw.Draw(im); dl=ImageDraw.Draw(li); S=np.maximum(S,edge*(yy<.42)*(W2>0)); B=np.maximum(B,edge*(yy>=.42)*(W2>0)*(np.abs(xx-.5)<.30)); core2=edge; W2=np.maximum(W2,(edge>.01)*fz*(yy>.19)); S=np.maximum(S,edge*fz*(yy>.19)); I=np.argwhere(ok&(W2>.03)); print('毛的像素',len(I)); cnt=0
for D,dv,(l0,l1),n_,curl in((S,dS,(.0035,.0065),230000,.4),(B,dB,(.0045,.0105),210000,1.0)):
    pk=I[g.integers(len(I),size=n_)]; pr_=D[pk[:,0],pk[:,1]]*(.12+.88*core2[pk[:,0],pk[:,1]])*(1-.7*(keep*~fz)[pk[:,0],pk[:,1]]); pk=pk[g.random(len(pk))<pr_]
    for y0,x0 in pk:
        d=dv[y0,x0]+g.normal(0,.22,3); n=N[y0,x0]; d=d-n*(d@n); d/=np.linalg.norm(d)+1e-9; e=np.cross(n,d); ln=g.uniform(l0,l1); cc=g.normal(0,curl)*70; px,py=x0+g.random(),y0+g.random(); pts=[(px*4,py*4)]; a_=0
        for k in range(3):
            iy,ix=int(py),int(px)
            if not(2<=iy<R-2 and 2<=ix<R-2) or not ok[iy,ix]: break
            a_+=cc*ln/3; dd=d*np.cos(a_)+e*np.sin(a_); du=(dd@Gu[iy,ix])*R*ln/3; dw=(dd@Gv[iy,ix])*R*ln/3
            if abs(du)+abs(dw)>30: break
            px+=du; py+=dw; pts.append((px*4,py*4))
        if len(pts)<3: continue
        cnt+=1; (dl if g.random()<(.34 if D is B else .16) else dr).line(pts,fill=int(g.uniform(120,255)),width=2 if g.random()<.6 else 1)
print('毛',cnt)
for q,c in((im,[9.,2.5,3.5]),(li,[25.,4.2,6.4])): w=np.asarray(q.resize((2*R,2*R),Image.Resampling.BOX),'f4')[...,None]/255*(.9 if q is im else .55); out=out*(1-w)+np.array(c)*w
ok4=nd.binary_erosion(np.repeat(np.repeat(ok,2,0),2,1),iterations=3); i4=nd.distance_transform_edt(~ok4,return_distances=False,return_indices=True); wd4=nd.zoom(G(W2[tuple(ixo)],2),2,order=1)[...,None]>.2; out=np.where(wd4&~ok4[...,None],out[tuple(i4)],out)
# 後腦正中的貼圖接縫：露出膚色的細線補成頭髮
hf4=nd.zoom(hf,2,order=1); nb4=nd.zoom((nd.distance_transform_edt(ok)<9).astype('f4'),2,order=0)>.5; yb=np.linspace(0,1,2*R)[:,None]; sl=(hf4>.8)&nb4&(yb<.38)&(out[...,0]>33); sm_=np.where(sl)[0]; out[sl]=np.array([16.5,2.4,3.4])+g.normal(0,4.,(len(sm_),1))*[1,0,0]; print('接縫補色',len(sm_))
o=Image.fromarray((np.clip(lab2rgb(out),0,1)*255).astype('u1')); o.save(f'out_real/{K}r_Head.webp',quality=88,method=4); import os; print(os.path.getsize(f'out_real/{K}r_Head.webp')//1024,'KB'); o.crop((400,300,3700,2000)).resize((1650,850)).save('/tmp/h2.jpg')
h2=np.asarray(Image.open(f'hold/{K}r_Hair.webp').convert('RGB'),'f4'); e_=nd.zoom(nd.gaussian_filter(ex,3)*ss(.555,.60,yy),.5,order=1)[...,None]; h2=np.maximum(h2,e_*np.array([200.,165,150])); fd=nd.zoom(ss(0,.012,core),.5,order=1)[...,None]; Image.fromarray((h2*np.clip(fd*1.1,0,1)*(1-.38*nd.zoom(G(B*(1-front)*(1-mc),4),.5,order=1)[...,None])).astype('u1')).save(f'out_real/{K}r_Hair.webp',quality=92)
