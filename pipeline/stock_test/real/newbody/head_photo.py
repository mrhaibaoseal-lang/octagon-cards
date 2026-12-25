"""照片做好的頭部貼圖（photo_v3）→ 試看頁和 Unity 用的 顏色／法線／毛髮，膚色對到身體：python head_photo.py 代號"""
import sys,json,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
from texlib import *; from scipy.spatial import cKDTree; from bbake import ras; from body_real import frame,bump,n3; from glb import load
K=sys.argv[1]; C=json.load(open('/tmp/bodies/body.json'))[K]; nm={'h':'holloway','p':'poirier','a':'pereira'}.get(K,C['name'].lower()); FP='hem' in C; W=C.get('work',f'/home/user/w/{nm}_n/'); D=C.get('tex',f'/mnt/project-files/fighters/{nm}_work/photo_v3/'); R=2048; G=nd.gaussian_filter; S0=np.array(C['skin'][:3],float)   # FP＝全身照片流程（身體也取自照片）；work／tex＝臉型和貼圖的資料夾
u=np.load(W+'uv.npz'); ys,xs=u['ys'],u['xs']; m=np.zeros((R,R),bool); m[ys,xs]=1; ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True)
def grid(a): g=np.zeros((R,R),'f4'); g[ys,xs]=a; return g[tuple(ix)]
b=np.load(W+'beard.npz'); k=np.load(W+'mask.npz'); sc=grid(b['scalp'].astype(float)); sc=np.clip(sc if sc.max()>0 else grid(k['hair'].astype(float)),0,1); bm=np.clip(grid(b['bm']),0,1); brow=grid(k['brow'].astype(float)); P=np.stack([grid(k['p'][:,c]) for c in range(3)],-1)
# 髮際線收低、收窄（設定 hairline＝[往下, 太陽穴往內]，單位＝貼圖寬度）：眉毛以下不動，額頭皮膚稍微壓縮，頭髮一起往臉的方向移
HL=C.get('hairline'); Y_,X_=np.mgrid[0:R,0:R]/R; dx,dy=X_-.5,Y_-.345; rr=np.hypot(dx,dy)+1e-6; ang=np.degrees(np.arctan2(np.abs(dx),-dy))
if HL: rb=np.interp(ang,[0,35,60,75,90],[.130,.140,.155,.160,.17]); w_=ss(.03,1,rr/rb)*ss(rb+.14,rb+.02,rr)*ss(.325,.285,Y_); de=np.interp(ang,[0,30,60],[HL[0],(HL[0]+HL[1])/2,HL[1]]); SX,SY=(X_+dx/rr*de*w_)*R,(Y_+dy/rr*de*w_)*R
wp=lambda a:np.dstack([wp(a[...,c]) for c in range(a.shape[2])]) if a.ndim==3 else nd.map_coordinates(a.astype('f4'),[SY,SX],order=1,mode='nearest') if HL else a
sc=wp(sc); l=wp(toLab(lab(Image.open(D+'Real_face.webp'))).astype('f4')) if HL else toLab(lab(Image.open(D+'Real_face.webp'))).astype('f4'); fl=(bm<.05)&(sc<.02)&(brow<.1)&m&(P[...,1]>.25)&(P[...,2]>.05); s=np.median(l[fl],0); print('臉的膚色',s.round(1),'→',S0)
if HL:   # 前緣頭髮：髮絲之間透出的膚色壓深、去紅，鬢角缺角借另一邊補；發際最外緣留一點毛邊
    hk=ss(48,27,G(l[...,0],5))*ss(.4,.9,G(sc,3))*ss(.34,.30,Y_)*(P[...,2]>.02); l[...,0]-=np.maximum(l[...,0]-17,0)*.55*hk; l[...,1:]*=(1-.45*hk)[...,None]
    nt=(ss(.278,.290,X_)*ss(.330,.312,X_)*ss(.345,.36,Y_)*ss(.43,.405,Y_))[...,None]; l=l*(1-nt)+l[:,::-1]*nt; sc=sc*(1-nt[...,0])+sc[:,::-1]*nt[...,0]; bm=bm*(1-nt[...,0])+bm[:,::-1]*nt[...,0]
L0=l[...,0].copy(); dkh=ss(44,26,G(L0,2.5)); hz=np.clip(sc*1.3,0,1)[...,None]; q=l.copy(); q[...,1:]*=S0[1:]/s[1:]; q[...,0]+=(S0[0]-s[0])*ss(15,45,l[...,0]); l=q
er=0.
if C.get('hair_fill'):   # 髮際線：頭髮範圍裡照片還是亮皮膚的地方，補成頭髮的顏色，不然額頭上緣會有一圈斑點
    hm=np.median(l[(sc>.9)&m],0); hh=(ss(.10,.55,G(sc,2))*(P[...,1]>.25)*(P[...,2]>0))[...,None]; tg=hm+np.stack([n3(P,.0018,83,2)*5,0*sc,0*sc],-1); l=l*(1-hh)+np.where(l[...,:1]>tg[...,:1],tg,l)*hh
# 下巴以下換成身體的膚色，跟身體接得起來（鬍渣留著）
y=P[...,1]+.35*P[...,2]; nk=ss(.204,.186,y)*(1-.75*ss(.1,.5,bm)*ss(.192,.208,y)); dk=ss(.204,.194,y)[...,None]; l[...,0]+=dk[...,0]*np.maximum(S0[0]-4-G(l[...,0],6),0); base=S0+np.stack([n3(P,.05,1,3)*.8+n3(P,.0045,9,2)*.5,n3(P,.018,5,3)*.9,n3(P,.05,1,3)*.6],-1); l=l*(1-nk[...,None])+base*nk[...,None]
ub=G(np.clip(bm,0,1),12)*ss(.190,.200,y)*ss(.232,.224,y); l[...,0]-=9*ub; l[...,1]-=2*ub   # 下巴底部（照片拍不到）跟旁邊的鬍渣一樣深
J,acc=load(f'site/{K}.glb'); pr=J['meshes'][[x for x in J['nodes'] if x.get('name')=='Head'][0]['mesh']]['primitives'][0]; A=pr['attributes']; T=acc(pr['indices']).reshape(-1,3); L,hit=ras(T,acc(A['TEXCOORD_0']).astype(float)[T],np.c_[acc(A['POSITION']),acc(A['NORMAL'])].astype('f4'),R); N=L[...,3:]/np.maximum(np.linalg.norm(L[...,3:],axis=-1,keepdims=True),1e-6); mm,ok=frame(L[...,:3],N,hit)
ud=G(ss(-.45,-.9,N[...,1])*(P[...,1]<.215)*(P[...,2]>.03)*hit,5); l[...,0]*=1-.30*ud   # 下巴底部被身體擋住，照不到地墊的反光；遊戲的光不會算這個，先畫進底色
gr=1+.35*n3(P,.0018,82,2); l[...,0]-=(C.get('hair_dark',0)*ss(.2,.9,sc)+C.get('beard_dark',0)*np.clip(bm/.42,0,1)*ss(.186,.198,y))*gr.clip(.3,1.7); l[...,1:]*=1-.35*(C.get('beard_dark',0)>0)*np.clip(bm/.42,0,1)[...,None]   # 照片的頭髮、鬍渣比臉照深的選手
if C.get('mouth_photo'):   # 嘴巴周圍和鬍子直接用全身照（facephoto.py），不靠手動加深
    fz=np.load(f'/tmp/bodies/face_{K}.npz'); fl_=fz['lab'].astype('f4'); lb=np.load(f'/tmp/bodies/lmi_{K}.npy'); LP=np.load(W+'base.npz')['lm']; ln,lc,lm_=LP[33],LP[8],LP[[48,54]]
    w_=fz['w'].astype('f4')*ss(ln[1]+.004,ln[1]-.004,P[...,1])*ss(lc[1]-.004,lc[1]+.006,P[...,1])*ss(.078,.066,np.abs(P[...,0]))*(P[...,2]>.04); jo=np.argsort(np.abs(LP[:9,0])); jy=np.interp(np.abs(P[...,0]),np.abs(LP[:9,0])[jo],LP[:9,1][jo]); nj=ss(-.007,.002,P[...,1]-jy); w_=G(w_,3)*(w_>0)*nj
    lip=(np.abs(P[...,1]-LP[[48,54,51,57],1].mean())<.016)&(np.abs(P[...,0])<.034); rf=(w_>.9)&~lip; rf&=fl_[...,0]>np.percentile(fl_[rf][:,0],60); mr=np.median(fl_[rf],0); print('照片嘴邊膚色',mr.round(1))
    t_=fl_.copy(); t_[...,0]=S0[0]+(fl_[...,0]-mr[0])*C['mouth_photo']; t_[...,1:]=S0[1:]+(fl_[...,1:]-mr[1:])*.8;
    w_=w_*ss(.3,.95,fz['w'].astype('f4')); t_[...,0]=np.where(np.abs(P[...,0])>.036,np.minimum(t_[...,0],S0[0]+5),t_[...,0])   # 臉側的白色輪廓光不要
    fx=C.get('cheek_flat',0)*ss(.034,.052,np.abs(P[...,0])); lo_=G(t_[...,0]*fz['w'],22)/np.maximum(G(fz['w'].astype('f4'),22),1e-3); t_[...,0]+=fx*np.clip(S0[0]-3-lo_,-12,25)   # 臉側的照片陰影抹平（鬍渣淡的人）
    l=l*(1-w_[...,None])+t_*w_[...,None]
    # 額頭、臉頰：大範圍的明暗和色調照全身照（正面均勻打光），毛孔細節留原來的
    wf=np.clip(fz['w'].astype('f4'),0,1); wf=G(wf,6)*(wf>0)*nj; nm_=lambda a,k,s:G(a*k,s)/np.maximum(G(k,s),1e-3); sk=(wf>.3)*(sc<.05)*(brow<.1)*(bm<.3)*(t_[...,0]>S0[0]-14)*(l[...,0]>S0[0]-22)*(P[...,1]<LP[19:25,1].max()+.055); sk=sk.astype('f4'); g_=ss(.05,.5,G(sk,8))
    df=np.stack([nm_(t_[...,c]-l[...,c],sk,26) for c in range(3)],-1); df[...,0]=np.clip(df[...,0],-6,12); l=l+df*(wf*g_*(1-w_))[...,None]
    # 髮際線：用標記檔描好的線（hairline）。換到「繞頭角度、高度」的平面上，左右平均成對稱，兩側接原本的鬢角
    by=LP[19:25,1].max(); hl_=np.array(json.load(open(f'/tmp/bodies/marks_{K}.json'))['hairline'],float); fq,ff=fz['q'],fz['f']; vz=np.argwhere(ff>.12); tr=cKDTree(fq[ff>.12]); dd_,ii=tr.query(hl_); pp=P[tuple(vz[ii].T)]; fw=ff[tuple(vz[ii].T)]; AN=lambda p:np.arctan2(np.abs(p[...,0]),p[...,2]+.02)*.09
    c_=np.argmin(np.abs(pp[:,0])); rs=lambda p,w,n=60:(lambda s:[np.interp(np.linspace(0,1,n),s,v) for v in(p[:,0],p[:,1],w)])((lambda e:np.r_[0,np.cumsum(e)]/e.sum())(np.linalg.norm(np.diff(p,axis=0),axis=1))); uv_=np.c_[AN(pp),pp[:,1]]
    
    def rs2(p,w):   # 轉角兩段分開取樣，左右平均時轉角才不會被磨圓
        d=p[-1]-p[0]; e=p-p[0]; k=int(np.clip(np.argmax(np.abs(d[0]*e[:,1]-d[1]*e[:,0])),1,len(p)-2)); q=[rs(p[:k+1],w[:k+1],30),rs(p[k:],w[k:],30)]; return [np.r_[q[0][j],q[1][j]] for j in range(3)]
    L_,R_=rs2(uv_[:c_+1][::-1],fw[:c_+1][::-1]),rs2(uv_[c_:],fw[c_:]); ww=L_[2]/(L_[2]+R_[2]); cu=np.c_[L_[0]*ww+R_[0]*(1-ww),L_[1]*ww+R_[1]*(1-ww)]; cu[0,0]=0; uc_=cu[29,0]; cu[:30,1]-=C.get('hair_flat',0)*(1-(cu[:30,0]/uc_)**2); ue=cu[-1,0]; print('髮際線 中央高',cu[0,1].round(3),'鬢角 角度/高',cu[-1].round(3))
    fine=np.c_[np.interp(np.linspace(0,59,900),range(60),cu[:,0]),np.interp(np.linspace(0,59,900),range(60),cu[:,1])]; from PIL import ImageDraw; im_=Image.new('L',(1700,1600)); ImageDraw.Draw(im_).polygon([(float((a+.01)*4000),float((b-.2)*4000)) for a,b in np.r_[[[-.01,cu[0,1]]],cu,[[.4,cu[-1,1]],[.4,.59],[-.01,.59]]]],fill=1); im_=np.asarray(im_); inp=lambda X:im_[((X[:,1]-.2)*4000).clip(0,1599).astype(int),((X[:,0]+.01)*4000).clip(0,1699).astype(int)]>0; U=AN(P); zy=(P[...,1]>cu[-1,1]-.02)&(P[...,2]>-.05)&(P[...,1]<cu[:,1].max()+.05); sd=np.where(zy,.05,0.); X_=np.c_[U[zy],P[...,1][zy]]; sd[zy]=np.minimum(cKDTree(fine).query(X_)[0],.05)*np.where(inp(X_),1,-1)
    sw=C.get('hair_soft',.0028)+.004*ss(.05,.10,U); MS=ss(-1,1,(sd+n3(P,.003,84,2)*.0005)/sw); MS=MS*(ss(*C['fade'],P[...,1]+n3(P,.004,85,2)*.002) if C.get('fade') else 1); wz=zy*np.maximum.reduce([ss(by+.009,by+.017,P[...,1]),ss(.053,.060,U),ss(-.006,-.003,sd) if C.get('fade') else 0*U])*(ss(cu[-1,1]-.004,cu[-1,1]+.004,P[...,1]) if C.get('fade') else ss(cu[-1,1]-.002,cu[-1,1]+.034,P[...,1]))*ss(ue+.012,ue-.004,U)*ss(-.05,-.045,-np.maximum(0,P[...,1]-cu[:,1].max())); wh=ss(.1,.9,wf)*(P[...,1]>by+.012)*ss(by+.012,by+.022,P[...,1]); m_=MS>.5; zy=zy.astype('f4')
    h0=(sc>min(.8,.8*sc.max()))&(wh<.3)&m&(P[...,1]>by+.03); h1=m_&(wf>.5)&(zy>.5)&(t_[...,0]<S0[0]-12); dh=np.median(t_[h1],0)-np.median(l[h0],0) if h0.sum()>500 and h1.sum()>500 else np.zeros(3); print('頭頂髮色對齊',dh.round(1)); l=l+(.6*np.clip(dh,-20,20)*np.clip(sc,0,1)[...,None])   # 整頭的髮色跟照片一致，不然會有兩層
    l=l*(1-wh[...,None])+t_*wh[...,None]; ins=(m_&(l[...,0]<S0[0]-16)&(zy>.5)&(wf>.4)); hh_=np.median(l[ins],0); nz=n3(P,.0018,83,2); tg_=hh_+np.stack([nz*5,0*sc,0*sc],-1); hr=np.where((l[...,:1]>hh_[0]+14),tg_,l); sn_=np.where(l[...,:1]<S0[0]-9,S0+np.stack([n3(P,.0045,9,2)*.6,0*sc,0*sc],-1),l)
    l=l*(1-wz[...,None])+(hr*MS[...,None]+sn_*(1-MS[...,None]))*wz[...,None]; sc=sc*(1-wz)+MS*wz
    if C.get('fade'):   # 兩側的頭髮往下漸淡到耳朵前，[全沒有的高度, 全濃的高度]
        f0_,f1_=C['fade']; fd=ss(f0_,f1_,P[...,1]+n3(P,.004,85,2)*.002)*ss(cu[-1,0]-.004,cu[-1,0]+.005,U)*ss(-.10,-.06,P[...,2])*m; fl2=np.clip(1-sc,0,1)*fd; hc_=hh_+np.stack([nz*5,0*sc,0*sc],-1); base_=np.where(l[...,:1]<hh_[0]+10,l,S0+(hc_-S0)*fd[...,None]); fz2=(ss(cu[-1,0]-.004,cu[-1,0]+.005,U)*ss(-.10,-.06,P[...,2])*ss(f0_-.02,f0_,P[...,1])*ss(f1_+.02,f1_,P[...,1])*m)[...,None]
        l=l*(1-fz2)+(S0+(hc_-S0)*fd[...,None])*fz2; sc=sc*(1-fz2[...,0])+fd*fz2[...,0]
    my=np.interp(P[...,0],LP[[48,60,62,64,54],0],[LP[48,1],LP[60,1],(LP[62,1]+LP[66,1])/2,LP[64,1],LP[54,1]]); mk_=(np.exp(-((P[...,1]-my)/.0021)**2)*ss(.027,.022,np.abs(P[...,0]))*(P[...,2]>.03))[...,None]; l=l*(1-.85*mk_)+np.array([24,13,9.])*.85*mk_   # 嘴縫：蓋掉一顆顆白點
    if C.get('lip'):   # 嘴唇顏色照照片；唇下、人中的黑塊減淡：[唇 dL,da,db, 唇下減淡, 人中減淡]
        from PIL import ImageDraw; Q2=LP[48:60,:2]; im_=Image.new('L',(1200,800)); ImageDraw.Draw(im_).polygon([(float((a_+.06)*10000),float((b_-Q2[:,1].min()+.01)*10000)) for a_,b_ in Q2],fill=255); im_=nd.gaussian_filter(np.asarray(im_,'f4')/255,8); lp_=im_[((P[...,1]-Q2[:,1].min()+.01)*10000).clip(0,799).astype(int),((P[...,0]+.06)*10000).clip(0,1199).astype(int)]*(P[...,2]>.06); C5=C['lip']; l=l+np.array(C5[:3],float)*lp_[...,None]; l[...,0]+=5*lp_*(P[...,1]>LP[[62,66],1].mean())
        ul_=np.exp(-((P[...,0]/.017)**2+((P[...,1]-(LP[57,1]*.62+LP[8,1]*.38))/.0095)**2)**2)*(P[...,2]>.05)*(1-lp_); ph_=np.exp(-((P[...,0]/.013)**2+((P[...,1]-(LP[33,1]+LP[51,1])/2)/.0075)**2)**2)*(P[...,2]>.05)*(1-lp_)
        for w_a,am in((ul_,C5[3]),(ph_,C5[4])): l=l+(np.maximum(S0-l,0)*np.array([1,0,0])+(S0-l)*np.array([0,.6,.6]))*(am*w_a)[...,None]
    er=0*sc
    if C.get('beard_fade'): bf_=ss(LP[57,1]-.002,LP[57,1]-.010,P[...,1])*ss(LP[8,1]-.012,LP[8,1]-.004,P[...,1])*(P[...,2]>.03); l=l+(S0-np.array([8,0,0])-l)*(C['beard_fade']*bf_*(l[...,0]<S0[0]-8))[...,None]
    if C.get('ear_lump'): er=G((ss(.084,.090,np.abs(P[...,0]))*(P[...,2]<.034)*(P[...,2]>-.03)).astype('f4'),5)*ss(.245,.26,P[...,1])*ss(.335,.32,P[...,1])*(sc<.3); l[...,0]+=2.5*np.clip(G(n3(P,.0055,95,1),4),-1.5,1)*er*C['ear_lump']; l[...,1]+=2.5*er*C['ear_lump']
    l[...,0]=np.where((np.abs(P[...,0])<.022)&(np.abs(P[...,1]-LP[33,1])<.010)&(P[...,2]>LP[33,2]-.012),np.maximum(l[...,0],S0[0]-26),l[...,0]); no_=G((ss(-.1,-.5,N[...,1])*(np.abs(P[...,0])<.02)*(np.abs(P[...,1]-LP[33,1])<.009)*(P[...,2]>LP[33,2]-.012)).astype('f4'),2); l[...,0]=l[...,0]*(1-no_)+np.minimum(l[...,0],S0[0]-10)*no_   # 鼻孔邊的白點
    if C.get('hair_lab'):   # 頭髮的顏色照照片（Lab 位移），顆粒改成順著毛流的短直髮
        tw=ss(.35,.75,N[...,1]); f1=lambda c,sd:n3(np.stack([P[...,0],P[...,1]*0,P[...,2]*.16],-1),c,sd,2)*tw+n3(np.stack([P[...,0]*.5,P[...,1]*.16,P[...,2]],-1),c,sd,2)*(1-tw); st_=f1(.0011,91)*.75+f1(.0030,92)*.5; hs=np.clip(sc,0,1)[...,None]; lo_h=nm_(l[...,0],(sc>.3).astype('f4'),14)[...,None]; lo_h=.25*lo_h+.75*np.median(l[(sc>.6)&m][:,0]); tone=l.copy(); tone[...,1:]=.4*tone[...,1:]+.6*np.median(l[(sc>.6)&m],0)[1:]; tone[...,0]=lo_h[...,0]+C.get('hair_str',5)*st_; hf=.85*hs*ss(.3,.65,hs); l=l*(1-hf)+tone*hf; l=l+np.array(C['hair_lab'],float)*hs
    if C.get('fade'): bv_=np.load(W+'base.npz'); er_=np.zeros(sc.shape,bool); er_[m]=bv_['ears'][cKDTree(bv_['v']).query(P[m])[1]]>.5   # 耳朵不要染到頭髮
    if C.get('fade'):   # 後腦和後頸：沿用兩側的漸淡高度，由濃到無只淡一次（以前這裡留著一塊倒三角形的黑髮）
        y0_,y1_=C['fade']; b0_,b1_=C.get('fade_back',C['fade']); zb_=ss(.022,-.045,P[...,2]); y0_=y0_*(1-zb_)+b0_*zb_; y1_=y1_*(1-zb_)+b1_*zb_; bz=np.maximum(ss(.016,-.018,P[...,2])*ss(C['fade'][1]+.05,C['fade'][1]+.025,P[...,1]),ss(.005,-.02,P[...,2])*ss(y0_+.004,y0_-.008,P[...,1])*ss(.005,.06,G(np.clip(sc,0,1).astype('f4'),8))); nr_=(bz>0)&(np.abs(P[...,0])>.05)&(P[...,1]>.225)&(P[...,1]<.33); bz[nr_]*=ss(.001,.005,cKDTree(P[er_][::5]).query(P[nr_],distance_upper_bound=.01)[0].clip(0,.01)); hd_=ss(y0_-.004,y1_+.022,P[...,1]+n3(P,.004,85,2)*.002); hd_=hd_*(1+.25*n3(P,.0016,96,2)*(1-hd_)).clip(.5,1.5); hs_=(sc>.6)&m&(P[...,1]>C['fade'][1]+.005)&(P[...,1]<C['fade'][1]+.05)&(np.abs(P[...,2])<.035); hd_=hd_.clip(0,1)*max(.92,np.median(sc[hs_])); hq_=np.median(l[(sc>.6)&m&(P[...,1]>C['fade'][1]+.005)&(P[...,1]<C['fade'][1]+.05)&(np.abs(P[...,2])<.035)],0)+np.stack([n3(P,.0014,97,2)*3,0*sc,0*sc],-1)
        l=l*(1-bz[...,None])+(S0+np.stack([n3(P,.0045,9,2)*.6,0*sc,0*sc],-1)+(hq_-S0)*hd_[...,None])*bz[...,None]; sc=sc*(1-bz)+hd_*bz
        ed_,ij_=nd.distance_transform_edt(~m,return_indices=True); eb_=(ed_>0)&(ed_<14); l[eb_]=l[tuple(ij_[:,eb_])]; sc[eb_]=sc[tuple(ij_[:,eb_])]   # 貼圖邊界往外補，後腦正中間才不會有一條細線
    np_=G((ss(.0,-.03,P[...,2])*ss(.29,.26,P[...,1])*(sc<.08)).astype('f4'),4)[...,None]; l=l*(1-np_)+(S0+np.stack([n3(P,.0045,9,2)*.6,n3(P,.018,5,3)*.8,0*sc],-1))*np_   # 後頸的直條髒痕
    if C.get('brow_photo'):   # 眉毛整條換成全身照的：先把舊眉毛抹成皮膚，再放照片的，粗細、毛流、濃淡都是本人的
        zb=np.zeros_like(sc); xy=P[...,:2]
        for q in(slice(17,22),slice(22,27)): e_=LP[q][:,:2]; e_=np.c_[np.interp(np.linspace(0,4,60),range(5),e_[:,0]),np.interp(np.linspace(0,4,60),range(5),e_[:,1])]; ro=(np.abs(P[...,1]-.32)<.05)&(P[...,2]>.03); d_=np.full(sc.shape,1.,'f4'); d_[ro]=cKDTree(e_).query(xy[ro])[0]; zb=np.maximum(zb,ss(.0135*C.get('brow_w',1),.0095*C.get('brow_w',1),d_))
        lid_=np.interp(np.abs(P[...,0]),*(lambda a:(a[:,0][np.argsort(a[:,0])],a[:,1][np.argsort(a[:,0])]))(np.abs(LP[[39,38,37,36]][:,:2]))); zb=np.maximum(zb,ss(.1,.5,G(np.clip(brow,0,1),5))*(P[...,2]>.03)*(C.get('brow_w',1)>=1)); zb=zb*ss(lid_+.0035,lid_+.0075,P[...,1])*ss(.35,.7,fz['w'].astype('f4')); 
        ey_=np.zeros_like(sc)-1
        for q in(slice(17,22),slice(22,27)): o_=np.argsort(LP[q][:,0]); yl_=np.interp(P[...,0],LP[q][o_,0],LP[q][o_,1]); ey_=np.where((P[...,0]>LP[q][:,0].min()-.012)&(P[...,0]<LP[q][:,0].max()+.012),P[...,1]-yl_,ey_)
        bl_=C.get('brow_low',.006)*(1-.65*ss(.030,.050,np.abs(P[...,0]))); zl=ss(-bl_-.0025,-bl_+.0005,ey_); ub_=G((zb*(1-zl)).astype('f4'),3)[...,None]; l=l*(1-.85*ub_)+(S0-np.array([3,-1,0]))*.85*ub_; zb=zb*zl   # 眉毛下緣以下的黑影不要跟著貼進來
        zb=G(zb.astype('f4'),2)[...,None]
        dL=fl_[...,0]-mr[0]; hk=ss(-17,-29,dL); tb=np.stack([S0[0]+np.where(dL>0,np.minimum(dL,3),dL*(.26+.56*hk)),S0[1]*(1-.52*hk)+(fl_[...,1]-mr[1])*.4*(1-hk),S0[2]*(1-.48*hk)+(fl_[...,2]-mr[2])*.4*(1-hk)],-1); ob=(ss(.03,.25,G(np.clip(brow,0,1),5))*(P[...,2]>.03)*ss(lid_+.0035,lid_+.0075,P[...,1])*ss(C.get('brow_end',1)-.002,C.get('brow_end',1)+.002,np.abs(P[...,0])))[...,None]; tl_=(G(np.clip(brow,0,1),2)*(1-zb[...,0]))[...,None]; l[...,1:]=l[...,1:]*(1-tl_*.35); l=l*(1-ob)+(S0+np.stack([n3(P,.0045,9,2)*.6,0*sc,0*sc],-1))*ob; bh_=(1-C.get('brow_head',0)*ss(.016,.006,np.abs(P[...,0])))*C.get('brow_tex',1); tb=S0+(tb-S0)*bh_[...,None]; hk=hk*bh_; l=l*(1-zb)+tb*zb; brow=brow*(1-zb[...,0])+hk*zb[...,0]
    # 眉毛、眼窩的深淺照照片（只調整體深淺，不搬位置）
    vis=fz['w']>.6; b_=(brow>.5)&vis; db=np.clip(np.median(t_[b_][:,0])-np.median(l[b_][:,0]),0,16); bw=G(np.clip(brow,0,1),2); ey=np.zeros_like(bw)
    for q in(slice(36,42),slice(42,48)): c0=LP[q].mean(0); ey=np.maximum(ey,np.exp(-(((P[...,0]-c0[0])/.024)**2+((P[...,1]-c0[1]-.003)/.015)**2)**2)*(P[...,2]>.04))
    ke=((ey>.4)&(brow<.1)&vis); de=np.clip(np.median(t_[ke][:,0])-np.median(l[ke][:,0]),0,14); db+=9*(not C.get('brow_photo'))+4*bool(C.get('brow_photo')); de+=8; l[...,0]+=db*bw+de*ey*(1-bw); so_=C.get('socket',0)*ey*(1-G(np.clip(brow,0,1),3)); l[...,0]+=so_*np.maximum(S0[0]-6-l[...,0],0); l[...,1:]+=(so_*.6)[...,None]*(S0[1:]-l[...,1:])   # 遊戲的燈從上面來，眼窩會再暗一階，先補回來
    print('眉',db.round(1),'眼窩',de.round(1))
    # 臉頰、額頭的髒斑和直向色界：只壓大範圍的明暗和色差，毛孔細節留著；頭髮、眉、眼、嘴、鬍子不動
    bk_=bm if not C.get('cheek_flat') else bm*(np.abs(P[...,0])<.034); km=((sc<.08)&(brow<.05)&(ey<.25)&(bk_<.25)&(P[...,2]>.0)&(P[...,1]>jy)&~((np.abs(P[...,0])<.030)&(P[...,1]<LP[33,1]+.012))).astype('f4')
    lw_=ss(LP[33,1]+.022,LP[33,1]-.008,P[...,1]); qf_=1-lw_*(1-C.get('jaw_flat',.4)*ss(.032,.062,np.abs(P[...,0]))); qf_=qf_*(1-ss(.02,.3,G(bk_.astype('f4'),10)))   # 鬍子附近慢慢放掉，邊緣才不會像刀切
    for sg_,q_ in((22,.75),(9,.5),(4,.45*bool(C.get('brow_photo')))):
        g2=ss(.35,.85,G(km,sg_/2))*km; lo2=np.stack([nm_(l[...,c],km,sg_) for c in range(3)],-1); dd=S0+np.array([1.,0,0])-lo2; dd[...,0]=np.clip(dd[...,0],-8,16); dd[...,1:]=np.clip(dd[...,1:],-6,6)
        l=l+dd*np.array([q_,q_*.8,q_*.8])*(G(g2,3)*qf_)[...,None]
    nb=G((ss(.001,.012,jy+C.get('jaw_up',0)-P[...,1])*ss(-.01,.02,P[...,2])*(np.abs(P[...,0])<.095)).astype('f4'),3); l=l*(1-.9*nb[...,None])+(S0-np.array([3,0,0])+np.stack([n3(P,.0045,9,2)*.6,0*sc,0*sc],-1))*.9*nb[...,None]; bm=bm*(1-nb)   # 下顎線以下不留鬍渣
    uc=.8*G(ss(-.5,-.85,N[...,1])*(P[...,1]<lc[1]+.012)*(P[...,2]>.02)*hit,4)[...,None]; l=l*(1-uc)+(S0-np.array([7,0,0]))*uc   # 照片裡下巴底下沒有鬍子
Image.fromarray((np.clip(toRGB(l),0,1)*255).astype('u1')).save(f'out_real/{K}r_Head.webp',quality=93,method=4)
B=wp(np.asarray(Image.open(D+'Real_bump.webp').convert('L'),'f4')/255-.5); H=(B*40*.000020*(1-G(np.clip(brow*3,0,1),6)) if FP else np.clip(G(B,.8),-.08,.08)*40*.000012)*(1-sc)+n3(P,.0022,80,2)*.00002*(1-sc)+n3(P,.0016,81,2)*.00010*np.clip(sc,0,1); H=H+(C.get('ear_lump',0)*.0010*G(n3(P,.0055,95,1),4)*er); n=bump(H,mm,ok,.7); kk=(1-nk)[...,None]; n=n*kk+np.array([.5,.5,1.])*(1-kk); Image.fromarray((n*255).astype('u1')).save(f'out_real/{K}r_HeadN.webp',quality=90,method=4)
if not FP: sc=np.maximum(sc,ss(.1,.4,bm)*(P[...,1]>.25))*dkh; bm=ss(.1,.4,bm)*dkh   # 黑髮濃鬍：照片裡夠暗的才算毛
hl=np.clip(G(sc,2),0,1)*C.get('hairlen',.4)*ss(.35,.9,sc); Image.fromarray(((lambda q:np.stack([np.maximum(hl,q*C.get('beardlen',.10)),np.maximum(sc,q*.7),np.maximum(sc,q*.7)],-1))(bm*ss(.188,.198,y)).clip(0,1)*255).astype('u1')).resize((1024,1024),Image.Resampling.BOX).save(f'out_real/{K}r_Hair.webp',lossless=True)
if FP:
    Bd={'t':(62.5,14.6,24.),'m':(67.5,13.2,19.5)}[C['base']]; o=toLab(lab(Image.open(f"out_real/{C['base']}r_Body.webp"))); o=o+(S0-np.array(Bd)); Image.fromarray((np.clip(toRGB(o),0,1)*255).astype('u1')).save(f'out_real/{K}r_Body.webp',quality=90,method=4); Image.open(f"out_real/{C['base']}r_BodyN.webp").save(f'out_real/{K}r_BodyN.webp',quality=90,method=4)
print(K,'頭貼圖完成')
# 眼珠：眼白壓暗偏暖（真人的眼白不是純白，太亮會像瞪大眼）
a=np.asarray(Image.open(D+'EyeReal.webp').convert('RGB'),'f4'); w=np.clip((a.mean(-1)-95)/60,0,1)[...,None]; Image.fromarray((a*(1-w)+a*np.array([.74,.68,.64])*w).astype('u1')).save(f'out_real/{K}r_Eye.webp',quality=94)
