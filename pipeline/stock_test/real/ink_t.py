"""Topuria 刺青：把 UFC 官方全身照（998×3324，不進 repo）照身體座標攤到胸口和左臂。python3 ink_t.py 照片 → ink_t.npz（每像素的刺青顏色和深淺）"""
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
from texlib import *
M_=sys.argv[2] if len(sys.argv)>2 else 't'
im=Image.open(sys.argv[1]).convert('RGBA'); A=np.asarray(im,'f4')[...,3]/255; F=toLab(lab(im)); H_,W_=A.shape
z=np.load(f'body_maps_{M_}.npz'); hit=z['hit']; r=z['h'][...,6:9]; rn=z['l'][...,3:]; R=2048
# 胸口：照片座標（全圖）對身體 (x,z)。Y 是裁切圖的座標，加 500
# 去掉照片的打光：邊緣白光換回膚色、大範圍明暗拉平、背景補成最近的皮膚
e=nd.binary_erosion(A>.98,iterations=7); I=nd.distance_transform_edt(~e,return_distances=False,return_indices=True); F=F[tuple(I)]
cr=np.hypot(F[...,1],F[...,2]); k_=nd.gaussian_filter(ss(40,56,F[...,0])*ss(24,15,cr),3)[...,None]; F=F*(1-k_)+np.array([50,11,19.])*k_
bl=nd.gaussian_filter(F[...,0],45); F[...,0]-=.45*(bl-np.median(bl[600:1000,300:780])); F[...,0]=np.minimum(F[...,0],70)
CP=np.array([[540,130, 0,1.507],[538,185, 0,1.485],[362,490,-.112,1.332],[768,478,.112,1.332],[575,625,0,1.285],[553,535,0,1.312],[545,330,0,1.415],[578,845,0,1.105],
 [250,120,-.19,1.475],[285,400,-.165,1.37],[300,535,-.13,1.305],[420,548,-.07,1.302],[700,535,.085,1.302],[350,100,-.115,1.498],[620,85,.05,1.51],[775,190,.165,1.468],[790,400,.165,1.37],[455,340,-.052,1.412],[650,325,.045,1.415]],float)
CP[:,1]+=500; CP[:,3]-=.012   # 標準身體的軀幹低約 1 公分
f=RBFInterpolator(CP[:,2:],CP[:,:2],smoothing=2e-5,kernel='thin_plate_spline')
C=np.zeros((R,R,3),'f4'); w=np.zeros((R,R),'f4')
ch=hit&(np.abs(r[...,0])<.215)&(r[...,2]>1.27)&(r[...,2]<1.55)&(r[...,1]<.02)
g=f(np.c_[r[...,0][ch],r[...,2][ch]]); ed=np.interp(g[:,1]-500,[80,200,400,540],[770,772,768,745]); g[:,0]=np.where(g[:,0]>ed,2*ed-g[:,0],g[:,0]);   # 左胸外側照片拍不到，往回鏡射補滿
s=lambda a,q:nd.map_coordinates(a,[q[:,1],q[:,0]],order=1,mode='nearest')
pc=np.stack([s(F[...,k],g) for k in range(3)],1); C[ch]=pc
# 胸口範圍：照片裡畫一圈刺青的邊界
from PIL import ImageDraw
P=Image.new('L',(W_,H_),0); ImageDraw.Draw(P).polygon([(x,y+500) for x,y in [(245,105),(300,140),(345,85),(420,95),(490,140),(505,95),(550,95),(580,130),(620,70),(660,90),(700,110),(760,110),(792,190),(792,480),(750,535),(620,540),(520,552),(420,560),(330,545),(270,490),(290,300),(262,180)]],fill=255)
P=nd.gaussian_filter(np.asarray(P,'f4')/255,6); w[ch]=s(P,g)*ss(.02,-.03,r[...,1][ch])
# 左胸乳頭：照片裡剛好在身體側緣，攤平後會不見。把右胸乳暈（照片座標 360,990）左右鏡射到左胸同樣位置
NX=r[ch][np.argmin(np.hypot(*(f(np.c_[r[...,0][ch],r[...,2][ch]])-[360,990]).T))]; nl=hit&(r[...,1]<.02)&(np.hypot(r[...,0]+NX[0],r[...,2]-NX[2])<.03); ql=r[nl]; dn=np.hypot(ql[:,0]+NX[0],ql[:,2]-NX[2])
pn=np.stack([s(F[...,k],f(np.c_[-ql[:,0],ql[:,2]])) for k in range(3)],1); kn=ss(.0180,.0145,dn)[:,None]; C[nl]=C[nl]*(1-kn)+pn*kn; w[nl]=np.maximum(w[nl],kn[:,0]); print('乳頭',NX.round(3),'貼上點數',(kn>.5).sum())
# 左臂：肩→肘→手腕；照片裡手臂的左右邊界
S,E,Hn=np.array([.209,-.022,1.458]),np.array([.384,-.019,1.259]),np.array([.524,-.217,1.126]); la,lb_=np.linalg.norm(E-S),np.linalg.norm(Hn-E); d1,d2=(E-S)/la,(Hn-E)/lb_
tt=np.where((r-E)@(d1+d2)>0,la+(r-E)@d2,(r-S)@d1)/(la+lb_); arm=hit&(r[...,0]>np.where(r[...,2]<1.22,.25,.14))&(r[...,2]>1.0)&(tt<1.04); ax_=np.linalg.norm(np.cross(r-S,d1),axis=-1); th_=np.where(r[...,2]<1.36,.200+.45*(1.36-r[...,2]),np.maximum(.200-.55*(r[...,2]-1.36),.158)); arm&=(tt>.5)|(r[...,0]>th_-.01);   # 側背不是手臂
q=r[arm]; t1,t2=(q-S)@d1,(q-E)@d2; fo=(q-E)@(d1+d2)>0; t=np.where(fo,la+t2,t1)/(la+lb_); dd=np.where(fo[:,None],d2,d1); o=q-np.where(fo[:,None],E,S); o=o-(o*dd).sum(1)[:,None]*dd
e2=np.array([0,-1.,0])-dd*-dd[:,1:2]; e2/=np.linalg.norm(e2,axis=1,keepdims=True); e1=np.cross(dd,e2); ph=np.arctan2((o*e1).sum(1),(o*e2).sum(1)); print('手臂 t',t.min(),t.max(),'外側是 ph 正?',np.corrcoef(ph[np.abs(ph)<1.5],o[np.abs(ph)<1.5][:,0])[0,1])
# 照片手臂邊界（裁切圖 y：左,右）
B=np.array([[95,772,845],[150,782,868],[250,785,880],[330,792,880],[400,795,868],[470,788,858],[560,750,868],[620,750,882],[690,750,898],[760,748,912],[850,750,922],[930,762,924],[1000,790,924],[1060,815,926]],float)
Y=np.interp(t,[-.12,.0,.52,1.0],[100,150,640,1050]); L_=np.interp(Y,B[:,0],B[:,1]); R_=np.interp(Y,B[:,0],B[:,2]); sg=np.sign(np.corrcoef(ph[np.abs(ph)<1.5],o[np.abs(ph)<1.5][:,0])[0,1])
u=ph*sg; lim=np.pi/2; m=np.where(np.abs(u)>lim,np.sign(u)*(np.pi-np.abs(u)),u); X=(L_+R_)/2+m/lim*(R_-L_)/2*.90   # 照片只拍到前半圈，背面用鏡射接上，兩條接縫都連續
g=np.c_[X,Y+500]; pa=np.stack([s(F[...,k_],g) for k_ in range(3)],1); wa=ss(-.13,-.04,t)*ss(.19,.215,q[:,0])*np.where(t>.5,1,ss(-.006,.008,q[:,0]-th_[arm])); rd=ss(1.45,1.75,np.abs(u))*ss(24,33,pa[:,1]); pa=pa*(1-rd[:,None])+np.array([36,6,9.])*rd[:,None]   # 紅字只留正面，背面鏡射的改成一般墨色
C0=C[arm]; w0=w[arm]; sp_=lambda s,k:(lambda n:n/n.std())(nd.gaussian_filter(np.random.default_rng(k).normal(size=(R,R)),s))[arm]; bk_=ss(1.35,1.75,np.abs(u)); wa=wa*(1-bk_)+bk_*ss(.44,.56,ss(-.16,-.08,t)*np.where(t>.5,1,ss(-.010,.014,q[:,0]-th_[arm]))+.05*sp_(9,1)+.03*sp_(3,2)); b=wa*(1-.0*w0);   # 後肩：刺青邊界要清楚，不能暈成一片髒影
b=np.where(w0>.5,b*ss(.20,.235,q[:,0]),b); C[arm]=C0*(1-b[:,None])+pa*b[:,None]; w[arm]=np.maximum(w0*(1-b),b)
np.savez(f'ink_{M_}.npz',C=C,w=w); v=toRGB(C)*w[...,None]+.8*(1-w[...,None]); Image.fromarray((np.clip(v,0,1)*255).astype('u1')).resize((1024,1024)).save('/tmp/inkuv.jpg')
