# 身體、短褲、手套：python p1_paint.py <部位> <bold|y2k> <L|R>
import numpy as np,sys,json,colorsys
from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT,map_coordinates as MC
from skimage.color import rgb2lab,lab2rgb; from scipy.spatial import cKDTree as KD; from scipy.cluster.vq import kmeans2
import os; from paint_extra import white_mountain_shorts,body_hair
CFG=json.load(open(os.environ['FIGHTER'])) if os.environ.get('FIGHTER') else {}; SH=CFG.get('shorts',{}); PAT=SH.get('pattern'); LINE=None; HAIR=None   # 每位選手的設定；沒有就是 Topuria
n,KIND,SIDE,LV=sys.argv[1:5]; S=2048 if (n=='Body' or (n=='Shorts' and PAT)) and KIND=='bold' else 1024; Y_='y_' if KIND=='y2k' else ''; D=np.load(f'bw/out/hi_{Y_}{n}.npz'); X=np.load(f'v3/tex_{Y_}{n}.npz'); tri,W,ys,xs=X['tri'],X['W'].astype(float),X['ys'],X['xs']; J=json.load(open('bw/out/marks.json'))['joints']; rm=np.load('v2/alb.npz')['rm']
rg=np.random.default_rng(5); LAT=rg.random((64,64,64)).astype(np.float32); vn=lambda p,f,o=0.:MC(LAT,((p+o)*f).T%64,order=1,mode='grid-wrap')*2-1; fbm=lambda p,f,k=3:sum(.5**i*vn(p,f*2**i,i*3.7) for i in range(k))/sum(.5**i for i in range(k))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1); L_=lambda *c:rgb2lab(np.array([[c]])/255.)[0,0]
r,nT,rn,cav=at(D['r']),at(D['n']),at(D['rn']),at(D['cav']); nT/=np.linalg.norm(nT,axis=1,keepdims=True); m=np.zeros((S,S),bool); m[ys,xs]=1; idx=EDT(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((S,S)+a.shape[1:],np.float32); g[ys,xs]=a; return g[idx[0],idx[1]]
def canvas(fn,u,v):
    c=np.array(Image.open(fn)).astype(float); H,Wd=c.shape[:2]; o=np.stack([MC(c[...,k],[v*(H-1),u*(Wd-1)],order=1,mode='constant') for k in range(4)],1); return rgb2lab(o[None,:,:3]/255.)[0],o[:,3]/255.
A=np.abs(r[:,0]); isarm=(A>.26)
if n=='Body':
    C=np.stack([rm[0]-3+2.5*fbm(r,22,3)-7*0,(rm[1]-2+1.4*fbm(r,30,2))*.87,(rm[2]-3+1.4*fbm(r,27,2))*.87],1)
    red=np.zeros(len(r))
    for q,s in ((J['l-knee'],.05),(J['l-elbow'],.04),(J['l-ankle'],.05)): red+=np.exp(-((np.c_[A,r[:,1:]]-q)**2).sum(1)/s**2)
    C[:,1]+=5*np.clip(red,0,1); C[:,0]-=4*np.clip(red,0,1); ni=np.exp(-(((A-.128)/.014)**2+((r[:,2]-1.338)/.012)**2)**2)*(rn[:,1]<-.2); C+=(np.array([42,24,20])-C)*(.8*ni)[:,None]
    nv=np.exp(-((A/.010)**2+((r[:,2]-1.085)/.012)**2))*(rn[:,1]<-.2)*~isarm; C[:,0]-=26*nv
    if CFG.get('ink',True): w=ss(.05,.35,-rn[:,1])*~isarm*(r[:,2]>1.27); lb,a=canvas('v3/ink_chest.png',(r[:,0]+.245)/.49,(1.508-r[:,2])/.232); C+=(lb-C)*(.90*a*w)[:,None]
    P0,P1,P2=(np.array(J[k]) for k in('l-shoulder','l-elbow','l-hand')); la,lb_=np.linalg.norm(P1-P0),np.linalg.norm(P2-P1); d1,d2=(P1-P0)/la,(P2-P1)/lb_; t1,t2=(r-P0)@d1,(r-P1)@d2; fo=(r-P1)@(d1+d2)>0
    t=np.where(fo,la+t2,t1)/(la+lb_); dd=np.where(fo[:,None],d2,d1); ax=np.where(fo[:,None],P1,P0); q=r-ax; q=q-(q*dd).sum(1)[:,None]*dd; e2=np.array([0,0,1.])-dd*dd[:,2:]; e2/=np.linalg.norm(e2,axis=1,keepdims=True); e1=np.cross(dd,e2); ph=np.arctan2((q*e2).sum(1),(q*e1).sum(1))/(2*np.pi)
    if CFG.get('ink',True): la_,a=canvas('v3/ink_arm.png',np.clip(t*1.02,0,1),(ph+.5)%1); w=(r[:,0]>.17)*ss(-.12,.02,t+.10*fbm(r,18,2)-.02)*ss(.17,.23,r[:,0])*(r[:,2]>.95); C+=(la_-C)*(.88*a*w)[:,None]
    if CFG.get('hair'): HAIR=body_hair(r,rn,t,isarm,fbm,CFG['hair'])
    skin=np.ones(len(r))
elif n=='Shorts' and PAT=='white_mountain': C,LINE,CRISP=white_mountain_shorts(r,ss(.3,.7,at(D['zone'])[:,0]),fbm,SH); skin=np.zeros(len(r))
elif n=='Shorts':
    RED=SIDE=='L'; c0,c1,c2=(L_(188,22,28),L_(104,10,20),L_(236,172,54)) if RED else (L_(24,74,176),L_(12,30,92),L_(232,196,110)); z=r[:,2]; C=np.tile(c0,(len(r),1)).astype(float); Ck=L_(20,18,22)
    pan=ss(.012,-.002,A-.085+.35*np.maximum(0,z-.86))*(rn[:,1]<.1)+ss(.55,.75,-np.sign(r[:,0])*rn[:,0]); pan=np.clip(pan,0,1); C+=(c1-C)*pan[:,None]; wv=ss(.75,.95,np.sin(z*520+5*np.sin(r[:,0]*60)+4*np.sin(r[:,1]*50))); C[:,0]-=9*wv*(1-.4*pan)
    ang=np.arctan2(r[:,1]+.0,A-.09); s=ss(.18,.42,ang/np.pi*1+.5)
    for k in range(5): u=(z-.99+k*.030)+.55*(A-.10); C+=(c2-C)*(ss(.0060,.0040,np.abs(u))*ss(.085,.10,A)*(z>.86)*(rn[:,1]<.5))[:,None]                     # 金色斜槓
    for k,(z0,am) in enumerate(((.80,.03),(.73,-.035),(.665,.025))): u=z-z0-am*np.sin(ang*3+k)-.05*np.cos(ang*2); C+=(c2-C)*(ss(.0036,.0020,np.abs(u))*(rn[:,0]*np.sign(r[:,0])>-.3))[:,None]; lf=np.abs(u)-.012*np.abs(np.sin(ang*15+k)); C+=(c2-C)*(.9*ss(.0026,.0012,np.abs(lf))*(rn[:,0]*np.sign(r[:,0])>-.1))[:,None]
    C+=(Ck-C)*ss(.995,.999,z)[:,None]; gp=ss(.082,.078,A)*ss(.968-.2*0,.972,z-.0+.25*np.maximum(0,A-.045)*-1)*(rn[:,1]<-.1); C+=(c0*[1.05,1,1]-C)*gp[:,None]; ed_=ss(.90,1,np.sin(z*900))*ss(1.0,1.003,z)*(1-gp); C[:,0]+=8*ed_
    C+=(c0-C)*ss(.622,.618,z)[:,None]; skin=np.zeros(len(r))
else:
    zone=at(D['zone']); C=np.tile(L_(30,29,34),(len(r),1)).astype(float); C[:,0]+=4*fbm(r,90,2); st=zone[:,1]; tc=L_(186,24,30) if SIDE=='L' else L_(30,82,186); Wr=np.array(J['l-hand']); El=np.array(J['l-elbow']); ax=(Wr-El)/np.linalg.norm(Wr-El); u=(np.c_[A,r[:,1:]]-Wr)@ax; C+=(tc-C)*(ss(-.034,-.031,u)*ss(-.022,-.025,u)*st)[:,None]; C[:,0]+=5*zone[:,0]; skin=np.zeros(len(r))
C[:,0]+=np.clip(cav*2600,-9,5)*(1 if n=='Body' else .8)
# 光：籠子中央上方；左右兩位各算一次
from bw_light import light
if KIND=='y2k':
    ao,_=light(n,D,'L',np.array([0,0,1.])); aoT=at(ao); aoT=np.maximum(aoT,.82*ss(1.47,1.52,r[:,2]-.35*(r[:,1]+.06))*(np.abs(r[:,0])<.2)) if n=='Body' else aoT; lit=(.50+.42*ss(-.5,.9,nT[:,2]*.75-nT[:,1]*.45))*(.45+.55*ss(.1,.9,aoT)); a=np.clip(lab2rgb(C[None])[0],0,1)*lit[:,None]*1.18; a=np.clip((a-.5)*1.12+.5,0,1); g_=a.mean(1,keepdims=True); k_=ss(.30,.12,g_)*(1 if n!='Shorts' else 0); a=a*(1-k_)+k_*(g_*np.array([1.12,.98,.86])*.8+np.array([.105,.088,.074])); o=256 if n=='Body' else 128
    im=Image.fromarray((np.clip(grid(a),0,1)*255).astype(np.uint8)).resize((o,o),Image.Resampling.BOX).quantize(128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB'); im.save(f'site3/y_{n}{"" if n=="Body" else SIDE}.webp',lossless=True); sys.exit()
yaw,KEY,COOL=__import__('bw_light').setup(SIDE); ao,sh=light(n,D,SIDE,KEY); aoT,shT=at(ao),at(sh)
K=420 if n=='Body' else 110; fe=np.c_[r*24,nT*1.2]; s=rg.choice(len(r),min(len(r),40000),False); cen,_=kmeans2(fe[s],K,iter=10,minit='++',seed=3); wob=np.stack([fbm(r+7*k,60,3) for k in range(3)],1)*.004; _,cl=KD(cen).query(np.c_[(r+wob)*24,nT*1.2],workers=2); cn=cen[cl][:,3:]; cn/=np.linalg.norm(cn,axis=1,keepdims=True).clip(1e-9)
nn=.58*cn+.42*nT; nn/=np.linalg.norm(nn,axis=1,keepdims=True); val=np.clip(nn@KEY,-.3,1)*(.25+.75*ss(.25,.75,shT+.16*fbm(r,80,2))); val=.12+.80*np.clip(val,0,1)+.07*nn[:,2]+.10; val*=.42+.58*ss(.15,.85,aoT); val=.07+.93*val; form=.5*nn[:,2]-.35*nn[:,1]; val=(.86+.13*form if LV=='H' else .25+.11*form)*(.62+.38*ss(.15,.85,aoT))+.035*fbm(r,50,2); cool=np.zeros(len(r)); shT=np.ones(len(r))*(LV=='H'); KEY=np.array([0,-.5,.85])
def ramp(t,st): x=np.linspace(0,1,len(st)); L=rgb2lab(np.array(st)[None]/255.)[0]; return np.stack([np.interp(t,x,L[:,c]) for c in range(3)],1)
SK=[(44,26,58),(92,40,68),(158,70,68),(214,122,80),(246,180,116),(255,226,172)]; b0=np.array([rm[0]-3,(rm[1]-2)*.87,(rm[2]-3)*.87]); dC=C-b0
f=np.interp(val,[0,.3,.6,1],[.25,.55,1.0,1.35]); gen=np.c_[C[:,0]*f+6*val,C[:,1]*np.interp(val,[0,.5,1],[.75,1.1,1.0])+6*(1-val),C[:,2]*np.interp(val,[0,.5,1],[.45,1,1.1])-9*(1-val)]
sk=ramp(val,SK); sk[:,0]+=dC[:,0]*np.interp(val,[0,.4,1],[.45,.85,1.0]); sk[:,0]+=np.minimum(dC[:,0]+8,0)*.35*val; sk[:,1]+=dC[:,1]*.45; sk[:,2]+=dC[:,2]*.80; out=np.where(skin[:,None]>.5,sk,gen)
if n.startswith('Glove'): out[:,0]+=26*ss(.55,.9,nn@KEY)*shT
cc=L_(34,146,176); out+=(cc*np.array([.92,1,1])*np.array([1 if n=='Body' else .8,1,1])+np.c_[(val-.35)*20+dC[:,0]*.4*(skin>.5),0*val,0*val]-out)*(cool*(.60 if n=='Body' else .26))[:,None]
src=grid(np.c_[np.clip(out[:,0],3,97),out[:,1:]]); src=np.dstack([GF(src[...,c],.8) for c in range(3)]); l=src[...,0]; sm=GF(l,3); gy,gx=np.gradient(sm); Jx,Jy,Jq=GF(gx*gx,8),GF(gy*gy,8),GF(gx*gy,8); ang=.5*np.arctan2(2*Jq,Jx-Jy)+np.pi/2; det=GF(np.abs(l-GF(l,6)),3); im=Image.fromarray((np.clip(lab2rgb(np.dstack([GF(src[...,c],6) for c in range(3)])),0,1)*255).astype(np.uint8)); dr=ImageDraw.Draw(im)
q=open('d3.py').read(); exec(q[q.index('def layer('):q.index('layer(16000')]); k=len(ys)/2.4e6
layer(int(26000*k),46,15,0,2.); layer(int(80000*k),28,8.5,.8,1.8); layer(int(130000*k),16,4.6,2.0,1.3); layer(int(170000*k),9,2.6,3.6,.8)
if LINE is not None:   # 線稿疊在筆觸上面
    a_=np.asarray(im).astype(np.float32); a_+=(np.clip(lab2rgb(src),0,1)*255-a_)*(grid(CRISP)*.85)[...,None]; a_+=(np.array([46,38,62] if LV=='H' else [22,16,40])-a_)*(grid(LINE)*.72)[...,None]; im=Image.fromarray(np.clip(a_,0,255).astype(np.uint8))
if HAIR is not None:   # 體毛一根根畫，順著生長方向
    dn,G=grid(HAIR[0])*m,GF(grid(HAIR[1]),2); g1,g0=np.gradient(G); dr=ImageDraw.Draw(im,'RGBA'); yy,xx=np.nonzero(dn>.04); pr=dn[yy,xx]; q_=rg.choice(len(yy),int(pr.sum()*CFG['hair'].get('per_px',.03)),p=pr/pr.sum())
    for y,x in zip(yy[q_],xx[q_]):
        a_=np.arctan2(-g1[y,x],-g0[y,x])+rg.normal(0,.38); L__=rg.uniform(7,16); c_,s_=np.cos(a_),np.sin(a_); b_=rg.normal(0,.16)*L__
        dr.line([(x,y),(x+c_*L__*.5-s_*b_,y+s_*L__*.5+c_*b_),(x+c_*L__,y+s_*L__)],fill=((58,34,30) if LV=='H' else (26,14,30))+(int(rg.uniform(60,135)),),width=1)
im.save(f'site4/b_{n}{SIDE if n!="Body" else ""}{LV}.webp',quality=90)
