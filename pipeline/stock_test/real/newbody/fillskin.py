"""補照片沒拍到的地方：python fillskin.py 代號
四肢：手臂轉到背面時用正面的圖案鏡射接上；短褲：左右互補、背面鏡射。輸出 /tmp/w/photo_代號.npz（身體的細節）、/tmp/w/out_real/代號_Shorts.webp"""
import sys; sys.path[:0]=['/tmp/bodies','/tmp/w']
K=sys.argv[1]; import os; os.chdir('/tmp/bodies'); from rig import *; import fitpose as fp; from fitpose import un,DST,cy,MK,G; os.chdir('/tmp/w'); from texlib import toLab,toRGB,ss; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from PIL import Image,ImageDraw,ImageFont
x=np.load(H+f'pose_{K}.npz')['x']; Rb,tb=G.fk({**G.fist,**un(x)[0]},un(x)[1]); GF=nd.gaussian_filter
def take(pts,C,w,q,k=4):   # 從可信的像素內插
    d,i=cKDTree(pts).query(q,k=k,workers=-1); a=1/(d+4e-4)**2; a/=a.sum(1,keepdims=True); return (C[i]*a[...,None]).sum(1),(w[i]*a).sum(1),d[:,0]
TWO=os.path.exists(H+f'pose_{K}R.npz') and os.path.exists(f'photo_{K}R_raw.npz')   # 有第二張（另一側）全身照：左半身用第二張、右半身用第一張，不必鏡射
if TWO: xR=np.load(H+f'pose_{K}R.npz')['x']; RbR,tbR=G.fk({**G.fist,**un(xR)[0]},un(xR)[1])
def merge(a,kind,sg=7):
    b=np.load(f'photo_{K}R_{kind}.npz'); a=dict(a); h_=a['hit'].astype('f4'); g_=GF(h_,sg)+1e-3; sm=lambda q:GF(q*h_,sg)/g_
    bias=0
    d=sm(b['fac'].clip(0,1)*b['w'])-sm(a['fac'].clip(0,1)*a['w'])+bias*sm(b['w']); k=ss(-.03,.03,d); wa,wb=a['w'],b['w']; k=np.where(wb<.05,0,np.where(wa<.05,1,k)); k=np.where((wb<.5)&(wa>wb),k*wb/.5,k); k=np.where((wa<.5)&(wb>wa),1-(1-k)*wa/.5,k); a0=a['C']; a['C']=a0*(1-k[...,None])+b['C']*k[...,None]; a['w']=np.maximum(wa*(1-k),wb*k)+np.minimum(wa*(1-k),wb*k)
    if kind=='raw' and MK.get('seam2'):   # 軀幹正面：一塊刺青只用一張照片，兩張的交界照高度指定（[高度,左右位置]，舊座標公尺），不然字會疊影
        X_=a['r'][...,0]; Y_=a['r'][...,1]-G.DY; t=ss(.175,.155,np.abs(X_))*ss(.0,.03,a['r'][...,2])*ss(1.05,1.08,Y_); q=np.array(MK['seam2'],float); e_=ss(-.004,.004,X_-np.interp(Y_,q[:,0],q[:,1])); e_=np.where(wb<.3,0,np.where(wa<.3,1,e_)); k=k*(1-t)+e_*t; a['C']=a0*(1-k[...,None])+b['C']*k[...,None]; a['w']=np.maximum(np.maximum(wa*(1-k),wb*k),np.minimum(wa,wb)*t)
    if 'ink' in a: a['ink']=a['ink']*(1-k)+b['ink']*k
    print(kind,'用第二張的比例',(k[a['hit']]>.5).mean().round(2),'照到',(a['w'][a['hit']]>.5).mean().round(2)); return a
z=np.load(f'photo_{K}_raw.npz'); z0_=z; z=merge(z,'raw') if TWO else z
if MK.get('keep_top'):   # 肩膀上緣拍得斜，可信度低會被手臂的補圖蓋掉：框內的彩色刺青直接用第一張照片
    r_=z0_['r']; k_=(np.sign(r_[...,0])==MK['keep_top'])*ss(.08,.10,np.abs(r_[...,0]))*ss(1.435,1.455,r_[...,1]-G.DY)*GF(z0_['ink'],2)*z0_['hit']; k_=k_*ss(.15,.4,GF(((np.hypot(z0_['C'][...,1],z0_['C'][...,2])>7)|(z0_['C'][...,0]<-12)).astype('f4'),3)); z=dict(z); z['C']=z['C']*(1-k_[...,None])+z0_['C']*k_[...,None]; z['w']=np.maximum(z['w'],k_.astype('f4'))
C=z['C'].copy(); w=z['w'].copy(); r=z['r'].astype(float)-[0,G.DY,0]; hit=z['hit']; src=(w>.6)&hit; D=C*w[...,None]; Wt=w.copy()
def refl(x,ok):   # 超出照片拍到的高度就往回鏡射，用同一排會拉成直條紋
    a,b=ok[0]+.02,ok[-1]-.02; x=np.where(x<a,2*a-x,x); x=np.where(x>b,2*b-x,x); return np.clip(x,ok[0],ok[-1])
def trng(t,p,tb,a=3,b=97,mn=60):
    # 每個高度各自量照片拍到的角度範圍
    ed=np.linspace(tb[0],tb[1],41); c=(ed[1:]+ed[:-1])/2; L=[];H=[];ok=[]
    for i in range(40):
        q=p[(t>=ed[i]-.01)&(t<ed[i+1]+.01)]
        if len(q)>mn: L.append(np.percentile(q,a)); H.append(np.percentile(q,b)); ok.append(c[i])
    L=nd.gaussian_filter1d(nd.median_filter(L,5,mode='nearest'),1.5,mode='nearest'); H=nd.gaussian_filter1d(nd.median_filter(H,5,mode='nearest'),1.5,mode='nearest'); return lambda x:(np.interp(x,ok,L),np.interp(x,ok,H),refl(x,ok))
def wrap(f,lo,hi):   # 範圍內不動；範圍外來回鏡射，剛好繞一圈接回來
    f=(f-lo)%(2*np.pi); w=hi-lo; rem=2*np.pi-w; n=np.maximum(1,2*np.round((rem/w-1)/2)+1); u=(f-w)/(rem/n); u=np.where(f<=w,0,u); k=np.floor(u); v=u-k; back=np.where(k%2==0,1-v,v); return lo+np.where(f<=w,f,back*w)
def quilt(S,n,p=150,o=50,seed=3):   # 小塊布料拼成大塊：每次挑邊緣最接近的一片，沿差最小的線接起來，背面才不會是左右鏡射的圖騰
    rg=np.random.default_rng(seed); st=p-o; m=(n-o)//st+1; O=np.zeros((o+m*st,o+m*st,3),'f4')
    for i in range(m):
        for j in range(m):
            y,x=i*st,j*st; T=O[y:y+p,x:x+p]; best=None
            for _ in range(90):
                a,b=rg.integers(0,S.shape[0]-p),rg.integers(0,S.shape[1]-p); c=S[a:a+p,b:b+p]; c=c[:,::-1] if rg.random()<.5 else c; e=0 if i==0 else ((c[:o]-T[:o])**2).sum(); e+=0 if j==0 else ((c[:,:o]-T[:,:o])**2).sum(); e*=rg.uniform(1,1.3)
                if best is None or e<best[0]: best=(e,c)
            c=best[1]; M=np.ones((p,p),'f4')
            for k,on in((0,i>0),(1,j>0)):
                if not on: continue
                d=((c-T)**2).sum(-1); d=(d[:o] if k==0 else d[:,:o].T).T.copy(); q=d.copy()   # d：沿縫的方向 × 重疊寬
                for r_ in range(1,p): q[r_]+=np.minimum(np.minimum(np.r_[1e9,q[r_-1,:-1]],q[r_-1]),np.r_[q[r_-1,1:],1e9])
                z_=int(q[-1].argmin()); mk=np.ones((p,o),'f4')
                for r_ in range(p-1,-1,-1):
                    if r_<p-1: lo_=max(z_-1,0); z_=lo_+int(q[r_,lo_:z_+2].argmin())
                    mk[r_,:z_]=0
                if k==0: M[:o]=np.minimum(M[:o],mk.T)
                else: M[:,:o]=np.minimum(M[:,:o],mk)
            M=GF(M,1.)[...,None]; O[y:y+p,x:x+p]=T*(1-M)+c*M if (i or j) else c
    return O
QS={}; fg=G.names; J0=G.J/G.sc-[0,G.DY,0]   # 標記檔和這裡的高度都用舊座標（標準身體整個往下 2.2 公分），讀進來先加回去
def limb(a,b,t0,t1,rng):
    if a in MK.get('nofill',[]): print(a,'背面不補'); return
    A=J0[G.ix[a]]; B=J0[G.ix[b]]; d=(B-A); L=np.linalg.norm(d); d/=L; e=np.array([0,cy,DST])-(Rb[G.ix[a]]@G.J[G.ix[a]]+tb[G.ix[a]]); v=Rb[G.ix[a]].T@(e/np.linalg.norm(e))
    if TWO: e2=np.array([0,cy,DST])-(RbR[G.ix[a]]@G.J[G.ix[a]]+tbR[G.ix[a]]); v=v+RbR[G.ix[a]].T@(e2/np.linalg.norm(e2))   # 兩張照片拍到的角度的正中間
    v=v-(v@d)*d; v/=np.linalg.norm(v); u=np.cross(d,v)
    q=r-A; t=(q@d)/L; o=q-(q@d)[...,None]*d; rad=np.linalg.norm(o,axis=-1); m=hit&(t>t0)&(t<t1)&(rad<rng)&(np.sign(r[...,0])==np.sign(A[0]))
    ph=np.arctan2(o@u,o@v); s=src&m
    if s.sum()<500: print(a,'照片沒拍到'); return
    if a=='LeftArm' and not TWO:   # 左上臂照片只拍到一條，剩下的借右臂的圖案（有滿手刺青的才借）
        tm=MK.get('arm2',0)
        if tm:
            sr=hit&(r[...,0]<-.15)&(Wt>.6); wn=np.maximum(Wt,1e-3)[...,None]; q_=r[m]*[-1,1,1]; cc,ww,dd=take(r[sr],(D/wn)[sr],Wt[sr],q_); cf=ss(.03,.012,dd)*ss(tm+.02,tm-.06,t[m]); zb_=ss(.01,-.03,r[m][:,2]); md_=abs(A[0])-np.abs(r[m][:,0]); cf=cf*(ss(.138,.112,rad[m])*(1-zb_)+ss(.105,.080,rad[m])*zb_)*(ss(.045,-.005,md_)*(1-zb_)+ss(.012,-.022,md_)*zb_); a_=(1-Wt[m])*cf; D[m]=D[m]+cc*a_[:,None]; Wt[m]=Wt[m]+a_
        return
    f_=trng(t[s],ph[s],(t0,min(t1,1.05))); lo,hi,tq=f_(t[m]); mg=.10; g=wrap(ph[m],lo+mg,hi-mg)
    if a in MK.get('no_text',[]):   # 前臂內側有字：背面只拿外側（第一張照片那半邊）的圖案來補，不然會出現反字
        e1=np.array([0,cy,DST])-(Rb[G.ix[a]]@G.J[G.ix[a]]+tb[G.ix[a]]); v1=Rb[G.ix[a]].T@(e1/np.linalg.norm(e1)); c1_=np.arctan2(v1@u,v1@v); l2,h2=(np.maximum(lo+mg,0*lo+c1_-.45),hi-mg) if c1_>0 else (lo+mg,np.minimum(hi-mg,0*hi+c1_+.45)); g=wrap(ph[m],l2,h2)
    D_=D.copy(); T=lambda t,p:np.c_[t*L,p*.055]; cc,ww,dd=take(T(t[s],ph[s]),C[s],w[s],T(tq,g)); cf=ss(.05,.02,dd)*ss(t0,t0+.10,t[m])*(1 if t1>1 else ss(t1,t1-.05,t[m])); W0=w[m]; med=abs(A[0])-np.abs(r[m][:,0]); zb_=ss(.01,-.03,r[m][:,2]); cf=cf*(((ss(.138,.112,rad[m])*(1-zb_)+ss(.105,.080,rad[m])*zb_)*(ss(.045,-.005,med)*(1-zb_)+ss(.012,-.022,med)*zb_)) if t0<0 and t1>1 else 1); a_=(1-W0)*cf; D[m]=np.where((a_>Wt[m]-W0)[:,None],C[m]*W0[:,None]+cc*a_[:,None],D[m]); Wt[m]=np.maximum(Wt[m],W0+a_); 
    if a in MK.get('quilt',[]):   # 滿手刺青的人：背面用同一段手臂的圖案拼貼，不用左右鏡射（會變成對稱的圖騰臉）
        px=1100; lo_,hi_=(np.median(l2),np.median(h2)) if a in MK.get('no_text',[]) else (np.median(lo)+mg,np.median(hi)-mg); ta,tb_=np.percentile(t[s],[4,96]); ny,nx=int((tb_-ta)*L*px),int((hi_-lo_)*.055*px); gy,gx=np.mgrid[0:ny,0:nx]; S_,_,_=take(T(t[s],ph[s]),C[s],w[s],T(ta+gy.ravel()/px/L,lo_+gx.ravel()/px/.055)); S_=S_.reshape(ny,nx,3).astype('f4'); QS[a]=S_; S_=QS.get(a.replace('Fore',''),S_) if a in MK.get('fore_src',[]) else S_; ny,nx=S_.shape[:2]; p_=min(90,min(ny,nx)-8); qs=quilt(S_,620,p_,p_//3,seed=5+len(a)); yy=(t[m]-t0)*L*px; xx=(ph[m]%(2*np.pi))*.055*px; cq=np.stack([nd.map_coordinates(qs[...,c],[yy.clip(0,619),xx.clip(0,619)],order=1) for c in range(3)],1)
        be=(ss(-.12,.06,t[m]) if 'Fore' in a else 1)*a_; D0_=D_[m]; D[m]=C[m]*W0[:,None]*1.+(D0_-C[m]*W0[:,None])*(1-np.minimum(1,be/np.maximum(1-W0,1e-3)))[:,None]+cq*be[:,None]   # 手肘兩段圖案慢慢換過去，不會有一圈斷層
    print(a,'角度',np.degrees([np.median(lo),np.median(hi)]).round(),'補後',(Wt[m]>.5).mean().round(2))
for s in('Right','Left'): limb(s+'Arm',s+'ForeArm',-.10,1.12 if MK.get('elbow') else 1.03,.14); limb(s+'ForeArm',s+'Hand',-.12 if MK.get('elbow') else -.02,.98,.09); limb(s+'Leg',s+'Foot',-(((G.C.get('hem',.66)-G.DY)+.06-J0[G.ix['LeftLeg']][1])/(J0[G.ix['LeftLeg']][1]-J0[G.ix['LeftFoot']][1])+.10),.95,.15)   # 一路補到褲管裡面，褲腳上方才不會露出一圈淺色
if MK.get('chest_mirror'):   # 遠側胸口照片拍不到：用近側同一塊鏡射補上
    m=hit&(r[...,0]>.05)&(r[...,0]<.20)&(r[...,1]>1.33)&(r[...,1]<1.49)&(r[...,2]>.0)&(Wt<.97); sr=hit&(r[...,0]<-.04)&(r[...,0]>-.21)&(r[...,1]>1.31)&(Wt>.6); cc,ww,dd=take(r[sr],(D/np.maximum(Wt,1e-3)[...,None])[sr],Wt[sr],r[m]*[-1,1,1]); cf=ss(.02,.008,dd)*ss(1.335,1.36,r[m][:,1]); a_=(1-Wt[m])*cf; D[m]=D[m]+cc*a_[:,None]; Wt[m]=Wt[m]+a_; IK=z['ink'].copy(); IK[m]=np.maximum(IK[m],a_)
else: IK=z['ink']
# 沒刺青的地方只留淡淡的肌肉線條；脖子、斜方肌、鎖骨上緣的照片陰影不留（遊戲裡有自己的光影，重複畫會變成髒塊）
L_=D[...,0]; ink=((L_<-13)&(np.abs(L_-GF(L_,7))>4.5)|(IK>.5)&(np.abs(r[...,0])<.2)&(np.hypot(D[...,1],D[...,2])>11))&hit; dn_=ss(.05,.16,GF(ink.astype('f4'),9)); Y_=r[...,1]; at=.55-.45*ss(1.40,1.46,Y_)-.25*ss(-.02,-.07,r[...,2])*ss(1.1,1.2,Y_); tr_=ss(.200,.182,np.abs(r[...,0]))*ss(.93,.97,Y_)
for s_ in('Right','Left'):   # 上臂靠腋下那側不算軀幹，不然刺青會被垂直切斷
    A_,B_=J0[G.ix[s_+'Arm']],J0[G.ix[s_+'ForeArm']]; t_=((r-A_)@(B_-A_))/((B_-A_)@(B_-A_)); tr_=tr_*(1-ss(.02,.10,t_)*ss(.074,.064,np.linalg.norm(r-A_-t_[...,None]*(B_-A_),axis=-1))*(np.sign(r[...,0])==np.sign(A_[0])))
if MK.get('ink') is not None: dn_=dn_*(1-tr_*(1-ss(.35,.65,IK))); at=at*(1-tr_)+(MK.get('flat',.16)+MK.get('abs',.25)*ss(1.31,1.27,Y_)*ss(1.02,1.06,Y_)*ss(.13,.10,np.abs(r[...,0])))*tr_   # 軀幹：只有框起來的是刺青，其他只留一點點明暗（身體自己有法線和光影）
for q_ in list(MK.get('warp',{}))[:2]: c_=np.array([float(v_) for v_ in q_[1:].split(',')]); nk=ss(.026,.017,np.linalg.norm(r-c_,axis=-1)); at=np.maximum(at,nk); IK=np.maximum(IK,0)   # 乳頭一定要留
kn_=np.where((r[...,0]>0)&bool(MK.get('left_leg_plain')),ss(.80,.76,Y_),ss(.60,.55,Y_))*ss(.20,.26,Y_); dn_=dn_*(1-kn_); at=at*(1-.5*kn_)   # 膝蓋、小腿沒有刺青：膝窩的照片陰影不能當成墨水
if MK.get('elbow_plain'):   # 右手肘一圈沒有刺青的人：[上臂從幾成開始, 前臂到幾成]，照片的陰影不要變成黑斑
    for a_,b_,t0_,t1_ in(('RightArm','RightForeArm',MK['elbow_plain'][0],1.2),('RightForeArm','RightHand',-.2,MK['elbow_plain'][1])):
        A_,B_=J0[G.ix[a_]],J0[G.ix[b_]]; t_=((r-A_)@(B_-A_))/((B_-A_)@(B_-A_)); kf=ss(t0_-.02,t0_+.03,t_)*ss(t1_+.02,t1_-.03,t_)*(r[...,0]<-.2)*(np.linalg.norm(r-A_-t_[...,None]*(B_-A_),axis=-1)<.09); dn_=dn_*(1-kf); at=at*(1-.8*kf)
if MK.get('left_fore_plain'):   # 左前臂沒有刺青的人：手肘附近的背光、上臂圖案不要帶下來
    A_,B_=J0[G.ix['LeftForeArm']],J0[G.ix['LeftHand']]; t_=((r-A_)@(B_-A_))/((B_-A_)@(B_-A_)); kf=ss(-.02,.06,t_)*(r[...,0]>.2)*(np.linalg.norm(r-A_-t_[...,None]*(B_-A_),axis=-1)<.09); dn_=dn_*(1-kf); at=at*(1-.6*kf)
if MK.get('keep_top'): dn_=np.maximum(dn_,IK*(np.sign(r[...,0])==MK['keep_top'])*ss(.08,.10,np.abs(r[...,0]))*ss(1.44,1.46,Y_)*ss(2,6,np.maximum(np.hypot(D[...,1],D[...,2]),-D[...,0]*.5)))   # 肩膀上緣淺紅色的刺青太淡，會被當成陰影淡掉：框內照原樣留 [1 左邊、-1 右邊]
D*=(dn_+(1-dn_)*np.clip(at,.08,1))[...,None]*(1-ss(1.525,1.555,Y_+.35*np.clip(r[...,2],-.05,.1))*(1-IK*ss(.08,.10,np.abs(r[...,0]))))[...,None]
if MK.get('neck_clean'):   # 鎖骨窩、喉嚨沒有刺青的人：那裡的黑塊是照片的陰影
    X_=r[...,0]; q_=ss(.085,.055,np.abs(X_))*ss(1.415,1.445,Y_)*ss(.0,.03,r[...,2]); D*=(1-.92*q_)[...,None]
for x0_,x1_,y0_,y1_ in MK.get('clean',[]):   # 沒有刺青、照片陰影對不準變成髒塊的地方：[x0,x1,y0,y1]（中性姿勢公尺）
    q_=ss(x0_-.008,x0_+.008,r[...,0])*ss(x1_+.008,x1_-.008,r[...,0])*ss(y0_-.008,y0_+.008,Y_)*ss(y1_+.008,y1_-.008,Y_)*ss(-.075,-.055,r[...,2]); D*=(1-.85*q_)[...,None]
for x0_,x1_,y0_,y1_ in MK.get('clean_back',[]):   # 肩膀後面照片只帶到一小角的刺青：沒有背面照就留乾淨的皮膚
    D*=(1-ss(x0_-.008,x0_+.008,r[...,0])*ss(x1_+.008,x1_-.008,r[...,0])*ss(y0_-.008,y0_+.008,Y_)*ss(y1_+.008,y1_-.008,Y_)*ss(.03,.0,r[...,2]))[...,None]
tt=MK.get('belly_text')   # 照片只拍到一半的字：用同款花體字補完整 {text,font,w,h,y,arch}（中性姿勢公尺，舊座標）
if tt:
    fo=ImageFont.truetype(tt['font'],300); t=Image.new('L',(3000,700),0); ImageDraw.Draw(t).text((1500,350),tt['text'],font=fo,fill=255,anchor='mm',stroke_width=9); t=GF(np.asarray(t.crop(t.getbbox()),'f4')/255,1.2); X_=r[...,0]; s_=np.arcsin(np.clip(X_/.20,-1,1))*.20; yb=Y_-(tt['y']-tt['arch']*(s_/(tt['w']/2))**2); m=hit&(np.abs(s_)<tt['w']/2)&(np.abs(yb)<tt['h']/2)&(r[...,2]>0)
    q_=ss(tt['w']/2+.03,tt['w']/2+.01,np.abs(s_))*ss(tt['h']/2+.03,tt['h']/2+.015,np.abs(yb))*(r[...,2]>0)*hit; D*=(1-.9*q_)[...,None]
    a_=nd.map_coordinates(t,[(tt['h']/2-yb[m])/tt['h']*(t.shape[0]-1),(s_[m]+tt['w']/2)/tt['w']*(t.shape[1]-1)],order=1)*.85; D[m]=D[m]*(1-a_)[:,None]+np.array([-42,-9,-14.])*a_[:,None]; Wt[m]=np.maximum(Wt[m],a_)
for q in MK.get('decals',[]):   # 別張照片抽出來的刺青（decal.py）：{img,x:[圖左,圖右],y:[圖上,圖下],back,mirror,erase}，中性姿勢公尺、舊座標，x 是沿身體表面的弧長
    t=np.asarray(Image.open(q['img']),'f4')/255
    for sg in((1,-1) if q.get('mirror') else (1,)):
        s_=np.arcsin(np.clip(r[...,0]*sg/.21,-1,1))*.21; u=(s_-q['x'][0])/(q['x'][1]-q['x'][0])
        if q.get('cyl'): R_,ph_,n_,W_=q['cyl']; th=np.arcsin(np.clip(r[...,0]/.17,-1,1)); u=(n_+R_*(np.sin(np.clip(th-np.radians(ph_),-1.5,1.5))+np.sin(np.radians(ph_))))/W_   # 斜著拍的字：照圓柱展開，遠端才不會擠在一起 [半徑px,照片轉角,肚臍在圖上的px,圖寬px]
        v=(Y_-q['y'][0])/(q['y'][1]-q['y'][0]); m=hit&(u>0)&(u<1)&(v>0)&(v<1)&((r[...,0]>=q['x'][0])&(r[...,0]<q['x'][1])|('cyl' not in q))&((r[...,2]<.0) if q.get('back') else (r[...,2]>.02))&(np.abs(r[...,0])<.205); fd=ss(0,.03,u[m])*ss(1,.97,u[m])
        if q.get('erase'): x0_,x1_,y0_,y1_=q['erase']; e_=ss(x0_-.006,x0_+.006,r[...,0])*ss(x1_+.006,x1_-.006,r[...,0])*ss(y0_-.006,y0_+.006,Y_)*ss(y1_+.006,y1_-.006,Y_)*(r[...,2]>.0); D*=(1-.95*e_)[...,None]
        a_=nd.map_coordinates(t,[v[m]*(t.shape[0]-1),u[m]*(t.shape[1]-1)],order=1)*q.get('op',.8)*fd; D[m]=D[m]*(1-a_)[:,None]+np.array(q.get('col',[-34,-8,-13.]))*a_[:,None]; Wt[m]=np.maximum(Wt[m],a_)
np.savez(f'photo_{K}.npz',D=D.astype('f4'),w=np.minimum(Wt,1).astype('f4'),big=z['big']); o=toRGB(D+[66,14,22.]); Image.fromarray((np.clip(o,0,1)*255*hit[...,None]).astype('u1')).resize((1000,1000)).save(f'/tmp/fs_{K}.jpg')
# 短褲：展開成（角度，高度）查圖
z=np.load(f'photo_{K}_shorts.npz'); z=merge(z,'shorts') if os.path.exists(f'photo_{K}R_shorts.npz') else z; C=z['C'].astype(float); w=z['w']; r=z['r'].astype(float)-[0,G.DY,0]; hit=z['hit']; src=(w>(.85 if MK.get('swatch') and not MK.get('cloth') else .7))&hit; R=len(w); X,Y,Zz=r[...,0],r[...,1],r[...,2]; yc=.86; zc=np.median(Zz[hit]); out=np.zeros_like(C); got=np.zeros((R,R))
BD=MK.get('band',.99); PX=fp.F/DST; SW=None
if MK.get('swatch'):
    x0,y0,x1,y1=MK['swatch']; SW=toLab(np.asarray(Image.open(MK.get('swatch_photo',MK['photo'])).convert('RGB'))[y0:y1,x0:x1]/255.).astype('f4'); L_=SW[...,0]; SW[...,0]=L_-(GF(L_,70,mode='reflect')-L_.mean())*.7
if SW is not None: SW=quilt(SW,1500,min(150,min(SW.shape[:2])//2+20),44 if min(SW.shape[:2])>200 else 36)
if MK.get('stamps'):   # 大花布：底布只留淡灰紋，再把照片上完整的花一朵朵蓋上去，拼貼才不會把花切碎 {photo,boxes}
    SW[...,0]=SW[...,0].clip(74,96); g_=GF((np.hypot(SW[...,1],SW[...,2])>20).astype('f4'),2)[...,None].clip(0,1); g_=ss(.05,.25,g_); SW=SW*(1-g_)+np.array([88,0,-3.],'f4')*g_; SW[...,1:]*=.5; rg=np.random.default_rng(11); im_=Image.open(MK['stamps']['photo']).convert('RGB'); ST=[]
    for b in MK['stamps']['boxes']: q=toLab(np.asarray(im_.crop(b))/255.).astype('f4'); al=ss(18,32,np.hypot(q[...,1],q[...,2])); lb,n_=nd.label(GF(al,2)>.25); big=np.bincount(lb.ravel())[1:].argmax()+1; al=al*GF((lb==big).astype('f4'),1); ST.append((q,al))
    pos=[]; N_=len(SW)
    for i in range(2500):
        bg_=[k for k in range(len(ST)) if max(ST[k][1].shape)>120]; sm_=[k for k in range(len(ST)) if k not in bg_]
        if len(pos)>=MK['stamps'].get('n',95): break
        k=rg.choice(bg_ if i<700 else sm_); q,al=ST[k]; R_=.46*max(al.shape); y,x=rg.uniform(R_,N_-R_,2)
        if any((y-y2)**2+(x-x2)**2<(.93*(R_+r2))**2 for y2,x2,r2 in pos): continue
        pos.append((y,x,R_)); an=rg.uniform(0,360); q=nd.rotate(q,an,axes=(0,1),reshape=True,order=1,mode='nearest'); al=nd.rotate(al,an,reshape=True,order=1); y0,x0=int(y-al.shape[0]/2),int(x-al.shape[1]/2); a0,b0=max(0,-y0),max(0,-x0); y1,x1=min(N_,y0+al.shape[0]),min(N_,x0+al.shape[1]); y0,x0=max(y0,0),max(x0,0); al=al[a0:a0+y1-y0,b0:b0+x1-x0,None].clip(0,1); SW[y0:y1,x0:x1]=SW[y0:y1,x0:x1]*(1-al)+q[a0:a0+y1-y0,b0:b0+x1-x0]*al
    print('花',len(pos)); Image.fromarray((toRGB(SW).clip(0,1)*255).astype('u1')).save('/tmp/sw.jpg')
leg=J0[G.ix['LeftUpLeg']]; kn=J0[G.ix['LeftLeg']]
def ang(sd):   # 每條腿自己的軸；腰以上用身體中心
    f=np.clip((leg[1]-Y)/(leg[1]-kn[1]),0,1); up=ss(yc,yc+.10,Y); cx=sd*(leg[0]+(kn[0]-leg[0])*f)*(1-up); cz=zc*up+(leg[2]+(kn[2]-leg[2])*f)*(1-up); return np.arctan2(X-cx,Zz-cz)
for sd in(-1,1):
    m=hit&(X*sd>=0); ph=ang(sd); mir=ang(-sd)   # 同側、對側都換成「從正前方往外」的角度
    me=ph*sd; ot=mir*-sd; S=lambda a,y:np.c_[a*.13,y]; s1=src&(X*sd>=0); s2=src&(X*sd<0); best=np.zeros(m.sum())
    a0=me[m]; y0=Y[m]; pu=np.r_[me[s1],ot[s2]]; yu=np.r_[Y[s1],Y[s2]]; cu=np.r_[C[s1],C[s2]]; wu=np.r_[w[s1],w[s2]*.999]; lo,hi,yq=trng(yu,pu,(yu.min(),yu.max()))(y0); lo=lo+.06; hi=np.minimum(hi-.06,MK.get('side_max',1.75) if SW is not None else 9.); lo=np.maximum(lo,-1.75 if SW is not None else -9.); wd=hi-lo   # 真的拍到的角度大約到 100 度，再過去是另一腿硬湊的
    def pp(d,wd): u=d/wd; k=np.floor(u); v=u-k; return np.where(k%2==0,v,1-v)*wd
    bnd=ss(MK.get('band',.99),MK.get('band',.99)+.005,y0); lb=lo*(1-bnd)+np.maximum(lo,np.minimum(.80,hi-.12))*bnd   # 腰帶：背面不重複正面的牌子
    a1=np.where(a0<-2.6,a0+2*np.pi,a0); g=np.where(a1>hi,hi-pp(a1-hi,hi-lb),np.where(a1<lo,lo+pp(lo-a1,wd),a1))
    def fold(p,v):   # 褲腳、腰頭：超出照片範圍的高度也往回鏡射
        lo_,hi_,_z=trng(pu,yu,(pu.min(),pu.max()),2,98)(p); lo_=lo_+.006; hi_=hi_-.003; v=np.where(v<lo_,2*lo_-v,v); return np.where(v>hi_,2*hi_-v,v)
    yq=fold(g,y0)
    c1,_,d1=take(S(me[s1],Y[s1]),C[s1],w[s1],S(a0,y0)); c2,_,d2=take(S(pu,yu),cu,wu,S(g,yq))
    if SW is not None:   # 照片直接拍到、或另一腿同角度拍到的才用；其他地方鋪從照片剪下來的乾淨布料
        ok2=ss(.006,.002,d2)*(a0>=lo)*(a0<=hi)*(np.abs(yq-y0)<.004); u_=(a1*.105*PX+515+(sd>0)*230).clip(0,SW.shape[1]-1); v_=((y0.max()-y0)*G.sc[1]*PX+10+(sd>0)*(SW.shape[0]-(y0.max()-y0.min())*G.sc[1]*PX-20)).clip(0,SW.shape[0]-1); cs=np.stack([nd.map_coordinates(SW[...,q],[v_,u_],order=1) for q in range(3)],1); mx=(1-ok2)*(1-ss(BD-.012,BD-.002,y0)); c2=c2*(1-mx)[:,None]+cs*mx[:,None]
    k1=ss(.012,.003,d1); W0=w[m]*ss(.4,.8,w[m]); lm_=MK.get('leg_max')
    if lm_ and SW is not None: ko=ss(lm_[0],lm_[0]+.05,a1)*ss(lm_[2],lm_[1],y0+.02*np.sin(a1*9)); W0=W0*(1-ko); k1=k1*(1-ko); c2=c2*(1-ko)[:,None]+cs*ko[:,None]   # 褲管外側照片被手套、商標擋住，補不乾淨：改鋪完整的花 [角度,全換的高度,開始換的高度]
    q_=c1*k1[:,None]+c2*(1-k1)[:,None]; out[m]=C[m]*W0[:,None]+q_*(1-W0)[:,None]
if MK.get('plain'):   # 素色短褲：照片裡腰線、摺縫的黑線和髒點拉回布的顏色，只留淡淡的明暗
    md=np.median(out[hit],0); dv=out-md; k=ss(6,16,np.maximum(-dv[...,0],np.hypot(dv[...,1],dv[...,2])*.7))[...,None]; out=np.where(hit[...,None],md+dv*(1-k)+np.stack([dv[...,0].clip(-7,5),0*dv[...,0],0*dv[...,0]],-1)*k,out)
if MK.get('even'):   # 素色短褲：照片的陰影、摺縫髒塊用大範圍平均抹勻，細紋留著
    g_=GF(hit.astype('f4'),14)+1e-6; md=np.median(out[hit],0); k_=(ss(.985,.96,Y)*hit)[...,None]; out=out-k_*MK['even']*(np.stack([GF(np.where(hit,out[...,q],0),14)/g_ for q in range(3)],-1)-md)
bt=MK.get('band_tex')   # 褲頭帶子：照片剪一段真的帶子，沿腰圍來回鋪，前後一樣寬 {photo,box,h,top}
if bt:
    x0,y0,x1,y1=bt['box']; T_=toLab(np.asarray(Image.open(bt['photo']).convert('RGB'))[y0:y1,x0:x1]/255.).astype('f4'); T_[...,0]=np.where(T_[...,0]<35,T_[...,0]*.6,T_[...,0]); tp=np.percentile(Y[hit],99.7); yb=tp-bt['h']; a_=np.arctan2(X,Zz-zc)*.155; hh,ww=T_.shape[:2]; pm=hh/bt['h']; uu=np.abs(((a_+1)*pm)%(2*ww)-ww).clip(0,ww-1); vv=((tp-Y)*pm).clip(0,hh-1); cb=np.stack([nd.map_coordinates(T_[...,q],[vv,uu],order=1) for q in range(3)],-1); e=(ss(yb-.0008,yb+.0008,Y)*hit)[...,None]; out=out*(1-e)+cb*e; e=(ss(yb-.0028,yb-.0016,Y)*ss(yb+.0012,yb,Y)*hit)[...,None]; out=out*(1-e)+np.array([10,0,0.])*e
# 腰頭前面的抹平座標：褲子表面有起伏，照立體位置畫直線會變鋸齒，先抹平 4 公釐再畫
fz2=hit&(Zz>zc-.02)&(Y>.93)&(np.abs(X)<.17); g_=GF(fz2.astype('f4'),18)+1e-6; sg_=MK.get('plate_smooth',2); g2=GF(fz2.astype('f4'),sg_)+1e-6; XS,YS=(np.where(fz2,GF(np.where(fz2,q,0).astype('f4'),sg_)/g2,q) for q in(X,Y)); fz2&=g_>.35
if MK.get('cloth'):   # 素色短褲照片只拍到一半、明暗對不起來會變髒塊：整條換成乾淨的底色，加照片上那種同色細點紋、等高線、側邊黑斜線
    c0=np.array(MK['cloth'],float); s_=np.where(X>0,ang(1),ang(-1)); sg=np.sign(X); u=s_*.115; v=Y*G.sc[1]
    wv=lambda a,b,c:np.sin(X*a+Y*b*1.3+c)+np.sin(Zz*a*1.1-Y*b+c*2)+np.sin((X+Zz)*b-Y*a*.7+c*3)
    f1=wv(23,31,.4); f2=wv(17,26,1.9); p1=.0085; r_=np.floor(v/(p1*.866)); du=(u/p1+.5*(r_%2))%1-.5; dv=(v/(p1*.866))%1-.5; dot=ss(.42,.26,np.hypot(du,dv*.866)); hi_=ss(.90,.98,Y)
    d_=15.*dot*ss(-1.2,.6,f1)*(.55+.45*hi_); ln=np.abs((f2*5.)%1-.5); d_*=.75; d_-=2.*ss(.3,1.4,f1)
    out=np.where(hit[...,None],c0-np.stack([d_,-.12*d_,.55*d_],-1),out)
    for q in range(4): cx_=.090+.013*q; y1_=1.026-.020*q; e=fz2*ss(.0034,.0024,np.abs((np.abs(XS)-cx_)+(YS-y1_)*.8))*ss(.0085,.0072,np.abs(YS-y1_)); out=out*(1-e[...,None])+np.array([13,0,0.])*e[...,None]   # 四條分開的黑斜線
u=np.where(X>0,ang(1),ang(-1))*.115; v=Y*G.sc[1]; wv=lambda a,b,c:np.sin(X*a+Y*b*1.3+c)+np.sin(Zz*a*1.1-Y*b+c*2)+np.sin((X+Zz)*b-Y*a*.7+c*3)
if MK.get('trim'):   # 腰頭的黑邊（照片裡被摺縫蓋掉，照位置補回）
    ed_=nd.distance_transform_edt(np.pad(hit,1))[1:-1,1:-1]; ed_=np.where(hit,GF((ed_*hit).astype('f4'),6)/(GF(hit.astype('f4'),6)+1e-6),0); pm=np.median(np.hypot(*np.gradient(nd.gaussian_filter(np.where(hit,Y,0),2)))[hit&(ed_>12)&(Y>.95)]); e=ss(MK['trim']/pm,MK['trim']/pm-4,ed_)*hit*ss(-1.5*MK['trim'],-1.25*MK['trim'],Y-np.percentile(Y[hit],99.7)); sp_=MK.get('speck',0)*ss(.10,.13,np.abs(X))*ss(.38,.30,np.hypot((u/.0052+.5*(np.floor(v/.0045)%2))%1-.5,(v/.0045)%1-.5))*ss(-.2,1.1,wv(37,29,2.2)); e=e*(1-sp_); out=out*(1-e[...,None])+np.array([13,0,0.])*e[...,None]   # 照離褲頭邊緣的距離畫，才會等寬
if MK.get('panel'):   # 腰牌：商標拿掉以後的殘影，換成腰牌的底色
    x0,y0=MK.get('name_at',[0,1.0]); pw,ph,up_=MK['panel']; y0=y0+up_; q=hit&(Zz>zc); e=ss(pw/2,pw/2-.008,np.abs(X-x0))*ss(ph/2,ph/2-.004,np.abs(Y-y0))*q; md=np.percentile(out[(e>.9)&(out[...,0]>70)],50,axis=0) if ((e>.9)&(out[...,0]>70)).any() else np.median(out[e>.9],0); out=out*(1-e[...,None])+md*e[...,None]
# 腰帶面板的字：只放姓氏
if MK.get('plate'):   # 腰牌照照片的形狀重畫：上寬、下緣兩角削掉、黑框；{w,h,y,col,edge}，y＝牌子下緣（中性姿勢公尺）
    q=MK['plate']; tp=np.percentile(Y[hit],99.8); fr_=fz2; ax_=np.abs(XS); yb=q['y']; w2=q['w']/2; sd=lambda g:np.maximum(np.maximum(ax_-w2-g,yb-g-YS),((ax_-w2)*.62+(yb+.020-YS)*.78)-g)
    bl=fr_*ss(w2+.034,w2+.022,ax_)*ss(yb-q.get('low',.012),yb-q.get('low',.012)+.005,YS)*(1 if q.get('band',1) else 0); out=out*(1-bl[...,None])+np.array([13,0,0.])*bl[...,None]
    e=fr_*ss(.0006,-.0006,sd(q.get('edge',.0035))); out=out*(1-e[...,None])+np.array([10,0,0.])*e[...,None]; e=fr_*ss(.0006,-.0006,sd(0)); out=out*(1-e[...,None])+np.array(q['col'],float)*e[...,None]
nm=G.C['name']; fo=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf',150); t=Image.new('L',(1400,260),0); d=ImageDraw.Draw(t); d.text((700,130),nm,font=fo,fill=255,anchor='mm'); bb=t.getbbox(); t=GF(np.asarray(t.crop(bb),'f4')/255,2.2); Pw=MK.get('name_w',.088); Ph=Pw*t.shape[0]/t.shape[1]; x0,y0=MK.get('name_at',[0,1.0]); fr=fz2&(np.abs(XS-x0)<Pw/2)&(np.abs(YS-y0)<Ph/2); q=nd.map_coordinates(t,[(y0+Ph/2-YS[fr])/Ph*(t.shape[0]-1),(XS[fr]-x0+Pw/2)/Pw*(t.shape[1]-1)],order=1); bg=np.median(out[fr],0); col=np.array([93,0,0.]) if bg[0]<50 else np.array([12,0,0.]); out[fr]=out[fr]*(1-q[:,None])+col*q[:,None]; print('面板底色',bg.round(0))
out[...,0]=out[...,0].clip(4,90); dh,ix=nd.distance_transform_edt(~hit,return_indices=True); md=np.median(out[hit],0); far=dh>8; far[:int(R*.03),int(R*.965):int(R*.992)]=G.C['base']=='m'; out=out[tuple(ix)]; lk=.97 if MK.get('cloth') or MK.get('speck') else .35; out[far]=np.array([max(md[0]*lk,9),md[1]*lk,md[2]*lk])   # 褲子內裡：同色系的暗布，褲頭撐開時才不會露出花色塊
Image.fromarray((np.clip(toRGB(out),0,1)*255).astype('u1')).save(f'out_real/{K}_Shorts.webp',quality=92,method=4)
