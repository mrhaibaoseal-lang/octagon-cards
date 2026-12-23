import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg; CF=cfg.load()
# 大膽手繪：誇張臉型＋切面光影＋筆觸。沿用 d3.py 前半（取膚色、眼皮），只換頂點
import re,sys
src_=open(os.path.join(cfg.HERE,'tex_base.py')).read(); pre=src_[:src_.index('# 手繪：')]
pre=pre.replace("B=np.load('base.npz')","B=dict(np.load('base.npz')); K_=np.load('cari.npz'); LM0=B['lm'].copy(); V1=B['v'].copy(); B['v']=K_['vb'].copy(); B['lm']=K_['lmb'].copy()")
pre=pre.replace("c=np.array([q[0],.3051,.0975])","c=B['v'][B['left_eye' if sg>0 else 'right_eye']>.5].mean(0)").replace("(.15*ss(.0",f"({.21*CF['head']['lid']}*ss(.0").replace("site/","v3/")
# 貼圖上的分區照原本的臉算，光影才用誇張後的臉
pre=pre.replace("p=(v[tri]*W[...,None]).sum(1);","pn=(v[tri]*W[...,None]).sum(1); p=(V1[tri]*W[...,None]).sum(1); lmC=lm; lm=LM0; ").replace("P=grid(p);","P=grid(pn);",1)
pre=pre.replace("D['d'][:,None]","(D['d']-.6*D['db'])[:,None]+D['off']"); exec(pre)
p1=p; p=pn
np.savez('v3/lids.npz',v=v0[:,:3].astype(np.float32))          # 壓低眼皮之後的皮膚，check.py 量眼睛開多少
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree as KD
from PIL import ImageDraw
import scipy.sparse as sp
nb=sp.coo_matrix((np.ones(6*len(T)),(np.r_[T[:,0],T[:,1],T[:,2],T[:,1],T[:,2],T[:,0]],np.r_[T[:,1],T[:,2],T[:,0],T[:,0],T[:,1],T[:,2]])),shape=(len(v),)*2).tocsr(); nb=sp.diags(1/np.maximum(np.asarray(nb.sum(1)).ravel(),1))@nb
def smooth(a,k):
    for _ in range(k): a=.4*a+.6*(nb@a)
    return a
ns=smooth(nv,5); ns/=np.linalg.norm(ns,axis=1,keepdims=True).clip(1e-9)
used=np.unique(T); bvh=BVHTree.FromPolygons(v.tolist(),T.tolist()); KEY=np.array([-.55,.66,.52]); KEY/=np.linalg.norm(KEY); COOL=np.array([.92,.10,-.15]); COOL/=np.linalg.norm(COOL)
dirs=rg.normal(size=(28,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); ao=np.ones(len(v)); sh=np.ones(len(v))
for i in used:
    o=v[i]+nv[i]*.0012; d=np.where((dirs@nv[i])[:,None]<0,-dirs,dirs); w=(d*nv[i]).sum(1); h=[bvh.ray_cast(Vector(o),Vector(x),.05)[0] is None for x in d]; ao[i]=(w*h).sum()/w.sum()
    s=sum(bvh.ray_cast(Vector(o),Vector(KEY+j),.25)[0] is None for j in ([.05,0,0],[-.05,0,0],[0,.05,0],[0,-.05,0])); sh[i]=s/4
sh=smooth(sh,1); at=lambda a:(a[tri]*(W if a.ndim==1 else W[...,None])).sum(1); aoT,shT,nT,nF=at(ao),at(sh),at(ns),at(nv)
# 切面：左右對稱分群，邊界用雜訊推歪
X=p.copy(); X[:,0]=np.abs(X[:,0]); nX=nT.copy(); nX[:,0]*=np.sign(p[:,0]); fe=np.c_[X*38,nX*1.25]; s=rg.choice(len(p),40000,False); cen_,lab_=kmeans2(fe[s],190,iter=12,minit='++',seed=3)
wob=np.stack([fbm(p+7*k,95,3) for k in range(3)],1)*.0026; _,cl=KD(cen_).query(np.c_[(X+wob)*38,nX*1.25],workers=4); cn=cen_[cl][:,3:]; cn/=np.linalg.norm(cn,axis=1,keepdims=True).clip(1e-9); pn_=cn.copy(); pn_[:,0]*=np.sign(p[:,0])
fs_=(.62*(1-CF['hair']['facet_soft']*ss(.12,.4,np.clip(hair,0,1))*ss(.33,.36,cfg.canon(p1,np.load('base_fit.npz'))[:,1])))[:,None]   # 頭髮少用切面：短髮、光頭的頭頂才不會有硬邊
nn=fs_*pn_+(1-fs_)*nF; nn/=np.linalg.norm(nn,axis=1,keepdims=True)
val=np.clip(nn@KEY,-.3,1); val=val*(.55+.45*ss(.25,.75,shT+.16*fbm(p,150,2))); val=.12+.80*np.clip(val,0,1)+.14*np.clip(nn[:,1],-1,1)*.5+.10; val*=.62+.38*ss(.15,.85,aoT); cool=ss(.42,.66,nn@COOL)*ss(.25,.6,aoT)
def ramp(t,st):
    x=np.linspace(0,1,len(st)); L_=rgb2lab(np.array(st)[None]/255.)[0]; return np.stack([np.interp(t,x,L_[:,c]) for c in range(3)],1)
EY=CF['eyes']; ec=[LM0[36:42].mean(0),LM0[42:48].mean(0)]
if EY['socket']:              # 眼窩別塗成一整塊紫：把暗部往中間調拉回來
    eg_=np.maximum(*[np.exp(-((p1[:,0]-c[0])/.024)**2-((p1[:,1]-c[1]-.002)/.013)**2) for c in ec])*(p1[:,2]>.05); val=val+EY['socket']*eg_*np.clip(.62-val,0,1); cool=cool*(1-.8*EY['socket']*eg_)
skn=ramp(val,[(44,26,58),(92,40,68),(158,70,68),(214,122,80),(246,180,116),(255,226,172)]); hrr=ramp(val,CF['hair']['ramp'])
skn=skn+np.array(CF['head']['skin'])*[1,1,1]*(.35+.65*np.clip(val,0,1))[:,None]   # 膚色：整體偏移 Lab，暗部少動
base=lab2rgb(C[None])[0]; Gd3=Gd[ys,xs]; fine=(Gd[...,0]-GF(Gd[...,0],26))[ys,xs]; hz=np.clip(np.maximum(hair,brow),0,1); dk=ss(56,30,Gd3[:,0]); hw=(ss(.25,.7,hz)*np.maximum(dk,.0))[:,None]
BW=CF['head']['brow']; hw=hw*(1-(1-BW[0])*ss(.1,.5,brow)*(1-ss(.1,.5,hair)))[:,None]   # 眉毛底色透一點皮膚，外側再用一根根筆觸補
sc_=np.load('beard.npz')['scalp']*(y_crown:=ss(.335,.385,cfg.canon(p1,np.load('base_fit.npz'))[:,1])*.6+.4); hw=hw*(1-CF['hair']['scalp_show']*sc_)[:,None]   # scalp shows through, most on the crown
face=skn.copy(); lipm=M['lip'].astype(float)[:,None]; LP=CF['head']['lips']
if LP:                        # 嘴唇：[上唇畫滿多少, 明度, 紅, 黃, 唇縫淡化, 下唇畫滿多少, 上唇提亮]；沒寫就用舊畫法
    from skimage.measure import points_in_poly
    q_=LM0[48:60,:2]; c_=q_.mean(0); q_=c_+(q_-c_)*np.where((q_-c_)[:,1:]>0,[[.98,LP[0]]],[[.98,LP[5] if len(LP)>5 else .96]]); g_=grid((points_in_poly(p1[:,:2],q_)&(p1[:,2]>LM0[48:60,2].mean()-.03)).astype(np.float32)); lipm=GF(g_,3)[ys,xs][:,None]; fine=fine*(1-LP[4]*lipm[:,0]); up_=ss(-.0008,.0012,p1[:,1]-LM0[[60,64],1].mean()-np.interp(np.abs(p1[:,0]),[0,abs(LM0[60,0])],[LM0[62,1]-LM0[[60,64],1].mean(),0])); face+=((LP[6] if len(LP)>6 else 0)*lipm[:,0]*up_)[:,None]*np.array([1,.1,.9])
    face+=lipm*np.array(LP[1:4])*np.array([1,1,1])
else: face+=lipm*np.array([-7,15,-3])
red=np.exp(-((X-lm[30])**2).sum(1)/.013**2)+.8*np.exp(-((X-[.045,lm[30,1]-.002,.075])**2).sum(1)/.02**2)+1.0*M['ear']; face[:,1]+=9*np.clip(red,0,1); face[:,0]-=2*np.clip(red,0,1)
face[:,0]+=np.clip(fine,-26,9)*1.05*(1-nk); face[:,1]+=np.clip(-fine,0,16)*.35*(1-nk); out_=face*(1-hw)+hrr*hw; out_[:,0]+=hw[:,0]*np.clip(fine,-10,34)*1.15
stub=(ss(.15,.6,hz)*(1-hw[:,0]))[:,None]; out_+=(np.array([0,-6,-14.])-np.array([9,0,0]))*stub*.8
if EY['lash']:                # 睫毛線、雙眼皮摺線、下眼瞼：照五官標記點畫，兩眼同一套
    def curve(P,q):               # 到折線的水平位置與上下距離
        o=np.argsort(P[:,0]); f=np.interp(q[:,0],P[o,0],P[o,1]); return q[:,1]-f,(q[:,0]-P[o[0],0])/(P[o[-1],0]-P[o[0],0])
    from scipy.interpolate import PchipInterpolator as PI; CORN=np.zeros(len(p1)); PINK=np.zeros(len(p1)); LASH=np.zeros(len(p1)); CREASE=np.zeros(len(p1))
    out_[:,1:]+=(np.stack([15+.10*out_[:,0],17+.22*out_[:,0]],1)-out_[:,1:])*(.8*eg_*(1-hz))[:,None]                 # 眼窩用膚色的暗部，不用紫紅
    for a_ in (LM0[36:42],LM0[42:48]):
        a_=a_.copy(); tip=3 if a_[:,0].mean()<0 else 0; a_[tip,:2]+=np.array([-np.sign(a_[:,0].mean()),-.22])*EY['corner']   # 內眼角往鼻子延長（公尺）：網格的眼縫比照片短
        o=np.argsort(a_[:4,0]); U_=a_[:4][o]; xs_=np.linspace(U_[0,0],U_[-1,0],40); up=np.c_[xs_,PI(U_[:,0],U_[:,1])(xs_)]; Lw=np.array([a_[0],a_[5],a_[4],a_[3]]); o=np.argsort(Lw[:,0]); lw=np.c_[xs_,PI(Lw[o,0],Lw[o,1])(xs_)]
        near=(p1[:,2]>.05)&(np.abs(p1[:,0]-a_[:,0].mean())<.03); s_=lambda t,b=.0:ss(-.08-b,.06,t)*ss(1.08+b,.94,t)
        dy,t=curve(up,p1); la=np.exp(-((dy-.0006)/.0014)**2)*s_(t,.04)*near*EY['lash']; cr=np.exp(-((dy-EY['crease'][0]*(.55+.45*np.sin(np.pi*np.clip(t,0,1))))/.0008)**2)*s_(t,.08)*near*EY['crease'][1]; dl,t=curve(lw,p1); ll=np.exp(-((dl+.0006)/.0009)**2)*s_(t)*near*EY['lash']*.35
        LASH=np.maximum(LASH,la); CREASE=np.maximum(CREASE,np.maximum(cr,ll))
        ti=np.clip((p1[:,0]-a_[:4,0].min())/np.ptp(a_[:4,0]),-.2,1.2); ti=1-ti if tip==0 else ti      # 1＝靠鼻子那端；延長的部分畫眼白和淚阜
        up2,_=curve(up,p1); lo2,_=curve(lw,p1); in_=ss(.0004,-.0004,up2)*ss(-.0004,.0004,lo2)*near*ss(.5,.62,ti)*(ti<1.01)*(EY['corner']>0)
        CORN=np.maximum(CORN,in_); PINK=np.maximum(PINK,in_*ss(.80,.93,ti))
CA=CF['head']['calm']; out_[:,1]-=np.clip(out_[:,1]-27,0,None)*CA*(1-lipm[:,0])*(1-M['ear'])   # 臉上的深紅塊收斂，免得像瘀青
cc=rgb2lab(np.array([[[34,146,176]]])/255.)[0,0]; out_+=(cc*np.array([.92,1,1])+np.c_[(val-.35)*20,0*val,0*val]-out_)*(cool*(.38-.18*hw[:,0]))[:,None]
PH=CF['head']['photo']; phw=np.zeros(len(p1))
if PH:                        # 五官用本人照片的細節
    import photoface; pd_,pw_=photoface.project(tri,W,T,PH['use']); q1=cfg.canon(p1,np.load('base_fit.npz')); th1=np.degrees(np.arctan2(np.abs(q1[:,0]),q1[:,2]-.030))
    phw=pw_*ss(70,50,th1)*ss(.168,.180,q1[:,1])*ss(.372,.350,q1[:,1])*(1-np.clip(hair*2,0,1))*(1-M['ear'])*(q1[:,2]>.03); phw=np.clip(GF(grid(phw.astype(np.float32)),5)[ys,xs],0,1)
    clean=ramp(.18+.82*np.clip(GF(grid(val),7)[ys,xs],0,1),[(44,26,58),(92,40,68),(158,70,68),(214,122,80),(246,180,116),(255,226,172)])+np.array(CF['head']['skin'])*.8; cl1=GF(grid(cool),7)[ys,xs][:,None]*.38
    clean=clean+(cc*np.array([.92,1,1])+np.c_[(val-.35)*20,0*val,0*val]-clean)*cl1*.7; clean[:,1]-=np.clip(clean[:,1]-27,0,None)*.6                                                                   # 陰影別染成紫紅
    dL=pd_[:,0]; dkh=ss(-9,-26,dL)[:,None]; phc=clean+pd_*np.array([1,PH.get('red',.8),.8])*np.where(dL<0,PH['amount']*(1+(PH['stubble']-1)*ss(.262,.252,q1[:,1])*ss(-34,-22,dL)),1.)[:,None]*(.62+.38*np.clip(val,0,1))[:,None]; phc[:,1:]+=(np.array([6.,7.])-phc[:,1:])*dkh*.8; phc[:,0]=np.clip(phc[:,0],7,95)   # 毛髮的暗處是近黑的棕，不是紅
    out_=out_+(phc-out_)*phw[:,None]
rg.random(CF['head']['reroll']); src=grid(out_); src=np.dstack([GF(src[...,c],1.2) for c in range(3)]); l=src[...,0]
sm=GF(l,4); gy,gx=np.gradient(sm); Jx,Jy,Jq=GF(gx*gx,11),GF(gy*gy,11),GF(gx*gy,11); ang=.5*np.arctan2(2*Jq,Jx-Jy)+np.pi/2; det=GF(np.abs(l-GF(l,8)),5)
im=Image.fromarray((np.clip(lab2rgb(np.dstack([GF(src[...,c],10) for c in range(3)])),0,1)*255).astype(np.uint8)); dr=ImageDraw.Draw(im)
i=src_.index('def layer('); j=src_.index('layer(16000'); exec(src_[i:j])
layer(9000,95,30,0,2.6); layer(26000,58,17,.8,2.2); layer(52000,32,8.5,2.2,1.6); layer(80000,18,4.4,3.6,1.); layer(80000,10,2.6,5.,.7)
if CF['head']['despeckle']:   # 落單的深色筆觸（像刮痕、多一個鼻孔）：底圖那裡不暗、周圍也不暗，就用周圍的顏色蓋掉
    from scipy.ndimage import median_filter, binary_dilation
    a_=np.asarray(im).astype(np.float32); q_=a_[::4,::4]; md=np.stack([median_filter(q_[...,c],15) for c in range(3)],2); md=np.stack([np.asarray(Image.fromarray(md[...,c]).resize((S,S),Image.BILINEAR)) for c in range(3)],2)
    la,lm_=[rgb2lab(np.clip(z,0,255)/255.)[...,0] for z in (a_,md)]; bad=(lm_-la>11)&(sm-la>9)&(GF(grid(np.clip(np.maximum.reduce([lipm[:,0]*1.,hz,M['ear'].astype(float),(aoT<.7)*1.]),0,1).astype(np.float32)),6)<.1); w_=np.clip(GF(binary_dilation(bad,iterations=3).astype(np.float32),1.5),0,1)[...,None]; im=Image.fromarray(np.clip(a_+(md-a_)*w_,0,255).astype(np.uint8)); dr=ImageDraw.Draw(im); print('despeckle',int(bad.sum()))
if PH:                        # 五官疊回清楚的細節，臉頰和額頭保留筆觸
    a_=np.asarray(im).astype(np.float32); t_=np.clip(lab2rgb(grid(phc)),0,1)*255; a_=a_+(t_-a_)*np.clip(grid(phw)*(PH['crisp']*(.35+.65*GF(ss(4,12,np.abs(grid(dL))),4))),0,1)[...,None]; im=Image.fromarray(np.clip(a_,0,255).astype(np.uint8)); dr=ImageDraw.Draw(im)
if CF['head']['lip_shape']:   # 嘴唇照照片比例重畫：[上唇高, 唇峰凹多少, 下唇高, 上唇 RGB, 下唇 RGB, 濃度]；高度以半個嘴寬為單位
    LS=CF['head']['lip_shape']; u_,_,s_1=cfg.mouth(p1,LM0,CF); fr=p1[:,2]>LM0[48,2]-.012
    bow=np.interp(u_,[0,.17,.45,.75,1.],[1-LS[1],1,.80,.50,.05]); low=np.interp(u_,[0,.35,.7,1.],[1,.95,.60,.02])
    uw=ss(1.05,.93,s_1/(LS[0]*bow).clip(.02))*ss(-.02,.02,s_1)*ss(1.04,.98,u_)*fr; dw=ss(1.06,.88,-s_1/(LS[2]*low).clip(.02))*ss(.02,-.02,s_1)*ss(1.04,.98,u_)*fr; sw=np.exp(-(s_1/.028)**2)*ss(1.10,.95,u_)*fr
    a_=np.asarray(im).astype(np.float32); lt_=GF(grid(np.clip(val,0,1)),9)[...,None]; sh_=(.50+.62*lt_); cl_=GF(grid(cool),6)[...,None]*.35
    for w_,c_ in ((uw*LS[5],LS[3]),(dw*LS[5],LS[4])):
        t_=np.array(c_,np.float32)*sh_*(1-cl_)+np.array([70,60,96])*cl_; t_=t_+(a_-GF(a_,(5,5,0)))*.25; a_=a_+(t_-a_)*np.clip(GF(grid(w_.astype(np.float32)),1.2),0,1)[...,None]
    a_=a_+(np.array([64,24,28])-a_)*np.clip(GF(grid(sw.astype(np.float32)),.8),0,1)[...,None]*.85
    im=Image.fromarray(np.clip(a_,0,255).astype(np.uint8)); dr=ImageDraw.Draw(im)
# beard: a soft shadow under thousands of thin strokes that follow the growth direction
Bd=np.load('beard.npz'); bm,ms=Bd['bm']*(1-phw),Bd['must']*(1-phw); MU=max(1,CF['beard']['mustache'])   # 1＝淡鬍渣，5＝濃鬍子
light=grid(np.clip(val,0,1)); coolg=grid(cool)
base_=np.asarray(im).astype(np.float32)
under=grid(np.clip(.80*bm**1.5+.025*MU**2*ms,0,1))
shade=np.stack([a+b*light for a,b in zip(*CF['beard']['shadow'])],2)*(1-.6*coolg[...,None])+np.array([18,42,56])*.6*coolg[...,None]
base_+=(shade-base_)*under[...,None]
im=Image.fromarray(np.clip(base_,0,255).astype(np.uint8)); dr=ImageDraw.Draw(im,'RGBA')
Y_=grid(pn[:,1]); gr,gc=np.gradient(GF(Y_,4))
def strokes(dens,n,ln,wd,alpha,jit):
    k=np.where(dens>.02)[0]
    if n<1 or not len(k): return
    pr=dens[k].astype(float) if PH else dens[k]; k=rg.choice(k,n,p=pr/pr.sum()); y,x=ys[k],xs[k]
    a=np.arctan2(-gr[y,x],-gc[y,x])+rg.normal(0,jit,n)
    L=ln*rg.uniform(.55,1.35,n)*(.45+.55*dens[k]); t=rg.random(n)
    lt=light[y,x]; cg=coolg[y,x]
    col=np.stack([a+b*lt*t+c*t for a,b,c in zip(*CF['beard']['stroke'])],1)*(1-.5*cg[:,None])+np.array([20,60,80])*(.5*cg*t)[:,None]
    al=(alpha*(.45+.55*dens[k])*rg.uniform(.7,1.,n)).astype(int)
    for x_,y_,a_,L_,c_,q in zip(x,y,a,L,col.astype(int),al):
        dx,dy=np.cos(a_)*L_/2,np.sin(a_)*L_/2; bx,by=-dy*.18,dx*.18
        dr.line([(x_-dx,y_-dy),(x_+bx,y_+by),(x_+dx,y_+dy)],fill=(int(c_[0]),int(c_[1]),int(c_[2]),int(q)),width=wd)
if BW[1] and not PH:                     # 眉毛一根根順著毛流畫：[底色濃度, 筆數倍率, 筆觸顏色 RGB]
    bg_=GF(grid(brow),3)[ys,xs]*(1-phw)*(1-ss(.1,.5,hair))*(1-.45*ss(.030,.048,np.abs(p1[:,0]))); gXr,gXc=np.gradient(GF(grid(np.abs(p1[:,0])),4)); k=np.where(bg_>.12)[0]; n=int(len(k)*.05*BW[1]); k=rg.choice(k,n,p=bg_[k]/bg_[k].sum()); y,x=ys[k],xs[k]
    o_=np.clip((np.abs(p1[k,0])-.012)/.04,0,1); u1=np.stack([gXc[y,x],gXr[y,x]],1); u2=np.stack([gc[y,x],gr[y,x]],1); u1/=np.linalg.norm(u1,axis=1,keepdims=True).clip(1e-9); u2/=np.linalg.norm(u2,axis=1,keepdims=True).clip(1e-9)
    d_=u1*(.6+o_)[:,None]+u2*(.7*(1-o_)-.35*o_)[:,None]+rg.normal(0,.16,(n,2)); d_/=np.linalg.norm(d_,axis=1,keepdims=True); L=20*rg.uniform(.6,1.2,n)*(.5+.5*bg_[k]); t=rg.random(n)*(.4+.6*light[y,x]); cg=coolg[y,x]
    for x_,y_,(dx,dy),L_,t_,g_,a_ in zip(x,y,d_,L,t,cg,bg_[k]): c_=np.array(BW[2])*(.45+.9*t_)*(1-.4*g_)+np.array([8,22,34])*g_*t_; dr.line([(x_-dx*L_/2,y_-dy*L_/2),(x_+dx*L_/2,y_+dy*L_/2)],fill=(*c_.astype(int).tolist(),int(95+110*a_)),width=2)
if EY['lash']:
    a_=np.asarray(im).astype(np.float32); [a_.__iadd__((np.array(c_)-a_)*np.clip(GF(grid(w_.astype(np.float32)),.8),0,1)[...,None]) for w_,c_ in ((CORN,tuple(np.array(EY['white'])*.92)),(PINK*.75,(150,84,78)),(CREASE,(70,34,30)),(LASH,(20,11,14)))]; im=Image.fromarray(np.clip(a_,0,255).astype(np.uint8)); dr=ImageDraw.Draw(im,'RGBA')
scd=Bd['scalp']
HS=CF['hair']['strokes']; strokes(scd,int((scd>.1).sum()*HS[0]),HS[1],1,HS[2],HS[3])
area=(bm>.02).sum()
BK=CF['beard']['strokes']; strokes(bm,int(area*.075*BK[0]),17*BK[1],2 if BK[1]>.7 else 1,235,.45)
strokes(bm,int(area*.02*BK[0]),24*BK[1],1,210,.6)
strokes(ms,int((ms>.02).sum()*.016*MU),7*(1+.2*(MU-1)),1,min(235,130+25*(MU-1)),.5)
Image.fromarray(np.asarray(im)).save('site2/Bold_col.webp',quality=93)
rest=src_[src_.index("key=np.round(uv*1e5)"):src_.index("ok=out&(cen[:,1]>.12)")]; exec(rest.replace("lm[","LMZ["),(globals().update(LMZ=lmC,lc=lmC[48:60].mean(0)) or globals()))
Hm,Bm=grid(hair),grid(brow); dark=ss(52,30,grid(C[:,0])); LMZ=lmC; cen=v[T].mean(1); ok=out&(cen[:,1]>.12)
P_,N1,d,U=scatter(ss(.6,.9,Hm)*dark,9000,ok); b=(P_[:,1]<LMZ[57,1]-.002)&((N1[:,1]<-.05)|(rg.random(len(P_))<.22)); P_,N1,U=P_[b],N1[b],U[b]; ch=ss(lc[1],LMZ[8,1]+.01,P_[:,1]); hs_=lambda nm,P,N,U,F,L,R,**k:(lambda q:add(nm,q[0],q[1],q[2],np.repeat(U,len(q[0])//len(P),0)))(strands(P,N,F,L,R,**k))

if CF['beard']['tufts']:      # 下巴鬍子邊緣的短毛束，讓輪廓不是一條乾淨的線
    P_,N1,d,U=scatter(grid(bm),CF['beard']['tufts'],out&(cen[:,1]<LMZ[8,1]+.022)&(cen[:,2]>.03)&(cen[:,1]>.12)); F0=np.c_[P_[:,0]*3,-np.ones(len(P_)),np.full(len(P_),.25)]
    hs_('Tufts',P_,N1,U,F0,rg.uniform(.004,.009,len(P_)),rg.uniform(.0005,.0009,len(P_)),flat=.4,lift=.25,ns=3,bend=.7)
if CF['hair']['tufts'][0]:    # 頭頂的短毛束（捲髮、碎髮）：[數量, 長度, 粗細]，往前梳、亂向
    n_,l_,r_=CF['hair']['tufts']; P_,N1,d,U=scatter(grid(scd*ss(.7,.95,scd)),n_,ok&(cen[:,1]>LMZ[24,1]+.02)); F0=np.c_[-.3*P_[:,0]*10,-.35*np.ones(len(P_)),np.ones(len(P_))]
    hs_('HairTufts',P_,N1,U,F0,l_*rg.uniform(.6,1.3,len(P_)),r_*rg.uniform(.7,1.3,len(P_)),flat=.5,lift=rg.uniform(.15,.6,len(P_)),ns=3,bend=.8,jt=.55)
ey=src_[src_.index('# 眼球'):src_.index("eye('EyeReal'")].replace("site/","site2/"); exec(ey); eye('EyeBold',lin(CF['eyes']['white']),lin(CF['eyes']['iris']),lin(CF['eyes']['iris_light']),lin((12,6,14)),.012)
if EY['glint']:               # 眼神光：大一點、靠瞳孔，兩眼同一個位置
    e_=np.asarray(Image.open('site2/EyeBold.webp').convert('RGB')).astype(np.float32)
    for gx_,gy_,gr_,gs_ in ((-.02,.030,.026,1.),(.012,-.028,.012,.55)): e_+=(255-e_)*(ss(gr_+.004,gr_-.004,np.hypot(x_-gx_,y_-gy_))*gs_*EY['glint'])[...,None]
    Image.fromarray(np.clip(e_,0,255).astype(np.uint8)).save('site2/EyeBold.webp',quality=92)
[setattr(g.visual.material,'name','Tufts_') for k,g in sc.geometry.items() if k=='HairTufts']; sc.export('v3/bold.glb'); import json; json.dump(CF['view'],open('v3/view.json','w')); print({k:len(g.faces) for k,g in sc.geometry.items()})
Image.open('site2/Bold_col.webp').resize((1000,1000)).save('v3/bold.jpg')
