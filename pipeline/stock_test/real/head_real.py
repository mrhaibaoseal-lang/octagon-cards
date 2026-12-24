"""寫實版頭部貼圖：照片臉去掉打光、頭髮鬍子照已認可的形狀在 3D 座標上重算密度，再一根根畫。python3 head_real.py"""
import numpy as np,os
from PIL import ImageDraw
from texlib import *
from body_real import n3,frame,bump,sv,O
R=2048; G=nd.gaussian_filter; e=lambda q,a,b:np.exp(-((q-a)/b)**2)
z=np.load('m_Head_pos.npz'); o=z['o']; hit=z['h']; M=np.load('head2gnm.npy'); P=(np.concatenate([o[...,:3],np.ones((R,R,1),'f4')],-1)@M).astype('f4'); N0=o[...,3:]/np.maximum(np.linalg.norm(o[...,3:],axis=-1,keepdims=True),1e-6)
Ax=M[:3]/np.linalg.norm(M[:3],axis=1).mean(); Ng=N0@Ax
x=np.abs(P[...,0]); y=P[...,1]; zz=P[...,2]; th=np.degrees(np.arctan2(x,zz-.030))
# 已認可的髮際線、鬍子形狀（pipeline hair.py 同一組數字）
TH=[0,18,30,37,46,55,62,68,88,93,103,115,128,142,160,180]; YL=[.3525,.3535,.3560,.3550,.3460,.3300,.2940,.2660,.2680,.3010,.3040,.2960,.2790,.2600,.2500,.2470]
BT=[0,8,12,18,28,45,60,72,82,90]; BY=[.2175,.2190,.2225,.2320,.2320,.2420,.2620,.2840,.2900,.2900]; BB=[.1540,.1550,.1590,.1650,.1720,.1860,.2015,.2240,.2450,.2600]
j1=n3(P,.010,60,3); j2=n3(P,.004,61,2)
line=np.interp(th,TH,YL)+.0024*j1+.0012*j2; back=ss(95,125,th); sf=.0050+.020*back+.006*ss(80,95,th)
hair=ss(line-sf*.6,line+sf*1.4,y)*(1-(y<.262)*ss(100,80,th)); fade=ss(.292,.372,y+.004*j1); side=ss(35,62,th); dens=1-(1-(.50+.50*fade))*side
nk=ss(.205,.175,y)
top_=np.interp(th,BT,BY)+.0018*j1; bot_=np.interp(th,BT,BB)+.0022*j1
beard=ss(top_+.012,top_-.007,y+.0014*j2)*ss(bot_-.007,bot_+.006,y)*ss(95,87,th)*(zz>.0); soul=ss(np.interp(y,[.208,.216,.226],[.024,.015,.004])+.004,np.interp(y,[.208,.216,.226],[.024,.015,.004])-.002,x)*ss(.2265,.2230,y)*ss(.200,.205,y)*(zz>.09); burn=ss(61,75,th+3.2*j1)*ss(94,89,th)*ss(.262,.272,y)*ss(.312,.300,y)
Y,X=np.mgrid[0:R,0:R].astype('f4')/R; main=~((X>.86)&(Y<.10))
ear=np.maximum(ss(1.12,.96,np.hypot((X-.200)/.060,(Y-.413)/.100)),ss(1.12,.96,np.hypot((X-.800)/.060,(Y-.413)/.100)))
hairD=np.where(main,np.maximum(hair*dens,burn*.92),0)*(1-ear); beardD=np.where(main,np.maximum(beard,soul*.8),0)*(1-ear)
# 皮膚底
mel=n3(P,.05,1,3); hem=n3(P,.018,5,3); fine=n3(P,.0045,9,2)
Ls=67.5+mel*.8+fine*.5; As=13.6+hem*.9; Bs=19.5+mel*.6-hem*.3; sk=np.stack([Ls,As,Bs],-1)
nose=np.exp(-((P[...,0]/.016)**2+((y-.262)/.016)**2))*(zz>.10); cheek=np.exp(-(((x-.047)/.018)**2+((y-.262)/.017)**2))*(zz>.06); red=nose*4.5+cheek*2.6+ear*4.5
# 照片：拿掉打光（皮膚的大範圍明暗拉平），五官、皺紋、毛孔、鬍子留著
ph=toLab(lab(Image.open('src/m_head_photo.png'))).astype('f4'); C=np.hypot(ph[...,1],ph[...,2])
isk=ss(38,52,G(ph[...,0],2))*(1-beard)*(1-hair)*(hit&main); lips=ss(1.25,.9,np.hypot((X-.5)/.050,(Y-.527)/.014)); isk*=1-lips; ck=ss(38,46,th)*ss(78,70,th)*ss(.222,.236,y)*ss(.318,.308,y)*(1-beard)*(1-burn)*(1-ss(.0,.5,hair)); isk=np.maximum(isk,ck)
fold=np.maximum(e(X,.435,.045)*e(Y,.352,.026),e(X,.565,.045)*e(Y,.352,.026)); isk*=1-.92*np.clip(fold*1.3,0,1); isk*=1-.9*np.clip(1.4*e(X,.5,.042)*e(Y,.474,.018),0,1)
def low(a,s): w=G(isk,s)+1e-3; return G(a*isk,s)/w
hk=G(np.clip(beard+hair+soul,0,1)*ss(56,40,ph[...,0]),1.5); tgt=[67.5,14.5,20.]; d=ph.copy()
for c,k in((0,.88),(1,.62),(2,.70)): d[...,c]=ph[...,c]-k*(.6*low(ph[...,c],70)+.4*low(ph[...,c],26)-tgt[c])*np.clip(1-lips*.5,0,1)*(1-hk)
d[...,0]=np.where(isk>.5,np.maximum(d[...,0],50+.3*(d[...,0]-50)),d[...,0])
# 眼皮上印到的眼珠 → 皮膚
eye=np.maximum(e(X,.4315,.024)*e(Y,.3745,.0135),e(X,.5685,.024)*e(Y,.3745,.0135)); ew=ss(.22,.55,eye); lid=np.stack([57+fine*.6,17.+hem*.5,18.+0*X],-1); d=d*(1-ew[...,None])+lid*ew[...,None]
fl_=np.stack([66+mel*.8+fine*.7,14.5+hem*.8,19.5+mel*.5],-1); k_=(ck*ss(62,50,G(d[...,0],3)))[...,None]; d=d*(1-k_*.85)+fl_*k_*.85   # 顴骨下殘留的黑影
hz=np.clip(np.maximum(beard,hair)+soul,0,1)*ss(58,42,ph[...,0]); d[...,1]=d[...,1]*(1-hz)+(ph[...,1]*.30+2)*hz; d[...,2]=d[...,2]*(1-hz)+(ph[...,2]*.32+2.5)*hz   # 毛被照片的燈染橘
d[...,1]+=red*.6
# 照片能信的範圍：正面臉、正面鬍子、額頭上方的頭髮
wp=ss(66,56,th)*ss(.186,.200,y)*ss(.392,.380,y-.0*th)*main*ss(.10,.5,G(hit.astype('f4'),2)); wp=np.maximum(wp,0)*(1-.80*ss(line+.004,line+.024,y+.003*j1))
ew_=ear*main; out=sk.copy(); out[...,1]+=red
ec=np.stack([ph[...,0]*.40+38,np.clip(ph[...,1],8,24)*.55+9,np.clip(ph[...,2],8,30)*.35+11],-1); out=out*(1-ew_[...,None])+ec*ew_[...,None]
out=out*(1-wp[...,None])+d*wp[...,None]
# 頭髮、鬍子：先染一層淡淡的髮根色，再順著毛流一根根畫；照片裡已有的毛保留
bd=np.maximum(hairD,beardD); need=1-wp*.80; under=np.clip(bd**1.25*.80,0,1)*np.maximum(need,.0); hc=np.stack([19+2.5*n3(P,.012,70,2),4.0+0*X,6.2+0*X],-1); out=out*(1-under[...,None])+hc*under[...,None]
np.savez('head_maps.npz',hairD=hairD,beardD=beardD,wp=wp,fade=fade)
g=np.random.default_rng(6); S=2; ok=nd.binary_erosion(hit,iterations=3)&main
# 毛流方向（3D）→ 展開圖方向：頭頂往前、兩側往下後、鬍子往下
Pu=np.gradient(P,axis=1); Pv=np.gradient(P,axis=0); fl=np.stack([np.sign(P[...,0])*.15*ss(60,20,th),np.where(beardD>hairD,-1.,-.75+.35*ss(.37,.40,y)),np.where(beardD>hairD,.25,.8*ss(75,25,th)-.55*ss(75,110,th))],-1); fl-=(fl*Ng).sum(-1,keepdims=True)*Ng; a_=(Pu*Pu).sum(-1); b_=(Pu*Pv).sum(-1); c_=(Pv*Pv).sum(-1); f1=(fl*Pu).sum(-1); f2=(fl*Pv).sum(-1); D=np.maximum(a_*c_-b_*b_,1e-16); du=(c_*f1-b_*f2)/D; dv=(a_*f2-b_*f1)/D; mm=np.sqrt(du*du+dv*dv)+1e-9   # 每公尺幾像素
im=Image.fromarray((np.clip(toRGB(out),0,1)*255).astype('u1')).resize((R*S,R*S),Image.Resampling.BICUBIC); dr=ImageDraw.Draw(im,'RGBA'); hm=Image.new('L',(R*S,R*S),0); dh=ImageDraw.Draw(hm)
pr=(bd*need*ok); I=np.argwhere(pr>.03); q=pr[I[:,0],I[:,1]]; n=int(q.sum()*.34); I=I[g.choice(len(I),n,p=q/q.sum())]; I=I[np.argsort(g.random(n))]
for (yy,xx) in I:
    be=beardD[yy,xx]>hairD[yy,xx]; ln=(.0085 if be else .0035+.0045*fade[yy,xx])*g.uniform(.6,1.3); t=np.arctan2(dv[yy,xx],du[yy,xx])+g.normal(0,.30 if be else .22); L_=min(ln*mm[yy,xx],46)*S; k=g.random(); v=(int(17+66*k**2.4),int(13+50*k**2.4),int(11+40*k**2.4)); x0,y0=xx*S,yy*S; x1,y1=x0+np.cos(t)*L_*.55,y0+np.sin(t)*L_*.55; t2=t+g.normal(0,.35); x2,y2=x1+np.cos(t2)*L_*.45,y1+np.sin(t2)*L_*.45; al=int(g.uniform(110,215)); dr.line([x0,y0,x1,y1],fill=v+(al,),width=2); dr.line([x1,y1,x2,y2],fill=v+(int(al*.75),),width=1); dh.line([x0,y0,x1,y1,x2,y2],fill=int(90+165*k),width=1)
print('毛',n); a_im=np.asarray(im.resize((R,R),Image.Resampling.LANCZOS)); ix=nd.distance_transform_edt(~nd.binary_erosion(hit,iterations=5),return_distances=False,return_indices=True); Image.fromarray(a_im[tuple(ix)]).save(O+'mr_Head.webp',quality=93,method=4); hh=np.asarray(hm.resize((R,R),Image.Resampling.BOX),'f4')/255
# 凹凸：照片細紋＋毛孔＋毛流
m,okf=frame(o[...,:3].astype('f4'),N0,hit); L=ph[...,0]; hb=np.clip(G(L,.9)-G(L,5),-12,12)*wp*(1-ew)*(1-bd); H=hb*.000016+hh*.00030*np.clip(bd*1.3,0,1)+n3(P,.0022,80,2)*.000030*(1-bd); nm=bump(H,m,okf&(y>.200),.7); kk=ss(.198,.212,y)[...,None]; nm=nm*kk+np.array([.5,.5,1.])*(1-kk); np.save('head_nm.npy',nm.astype('f4')); sv(nm,'mr_HeadN',90)
ln=np.clip(np.where(beardD>hairD,.75*beardD,hairD*(.30+.45*fade*ss(.30,.35,y))*(.25+.75*ss(line,line+.030,y))),0,1); ln=G(ln,2); hm_=np.clip(np.maximum(bd,ss(40,28,G(ph[...,0],1.5))*wp*(1-ew)*(1-lips)*(y>.21)*(zz<.125)),0,1); Image.fromarray((np.stack([ln,G(hm_,1),G(hm_,1)],-1)[tuple(ix)]*255).astype('u1')).resize((1024,1024),Image.Resampling.BOX).save(O+'mr_Hair.webp',lossless=True)
# 頭頂有一小塊展開圖沒畫到（露出膚色三角形）：從旁邊的頭髮整塊搬過來補
def crown():
    from PIL import ImageDraw
    p,_,u,T=geo('m_Head'); k=np.linalg.norm(p[T].mean(1)-[.099,1.656,.104],axis=1)<.012; k&=u[T].mean(1)[:,0]>.5; q0=Image.open(O+'mr_Head.webp').convert('RGB'); W_=q0.width; m=Image.new('L',(W_,W_),0); d=ImageDraw.Draw(m)
    for t in u[T[k]]*W_: d.polygon([tuple(x) for x in t],fill=255,outline=255,width=9)
    Lm=np.asarray(q0.convert('L'),float); m=(np.asarray(m)>0)&(nd.gaussian_filter(Lm,3)>42); m=nd.binary_dilation(m,iterations=2); a=nd.gaussian_filter(m.astype(float),1.2)
    for n,ql in(('mr_Head',92),('mr_HeadN',90),('mr_Hair',95)):
        im=Image.open(O+n+'.webp'); s=im.width/W_; A=np.asarray(im).astype(float); w=np.asarray(Image.fromarray((a*255).astype('u1')).resize(im.size),float)/255; dx,dy=int(round(-40*s)),int(round(75*s)); B=np.roll(A,(-dy,-dx),(0,1)); w=w[...,None] if A.ndim==3 else w; Image.fromarray((A*(1-w)+B*w).round().astype('u1'),im.mode).save(O+n+'.webp',quality=ql,method=4)
    print('補頭頂',m.sum(),'像素')
crown()
