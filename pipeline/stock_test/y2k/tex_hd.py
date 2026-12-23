"""現代版貼圖：python3 tex_hd.py → out_hd/。皮膚、臉、短褲、手套（2048／1024）、凹凸圖、毛髮長度圖、共用細節圖、觀眾背景"""
from texlib import *
from concurrent.futures import ProcessPoolExecutor
O='out_hd/'; os.makedirs(O,exist_ok=True); SK={'t':np.array([64.,15.,25.]),'m':np.array([68.,14.,20.])}
G=nd.gaussian_filter
def sv(a,n,q=88,size=None):
    im=Image.fromarray((np.clip(a,0,1)*255).astype('u1')); im=im.resize((size,size),Image.Resampling.LANCZOS) if size else im; im.save(O+n+'.webp',quality=q,method=4); print(n,im.size,os.path.getsize(O+n+'.webp')//1024,'KB',flush=True)
def noise(R,sig,seed,wrap=True):
    x=G(np.random.default_rng(seed).normal(size=(R,R)).astype('f4'),sig,mode='wrap'); return x/x.std()
def nrm(h,k):   # 高度 → 凹凸圖
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n*.5+.5
def big(sig,seed,R=2048):
    q=noise(256,sig,seed); return np.asarray(Image.fromarray(q).resize((R,R),Image.Resampling.BICUBIC))
def body(k):
    R=2048; im=Image.open(S+k+'_BodyH.webp').convert('RGB'); raw=toLab(lab(im)); H=toLab(lab(im.filter(ImageFilter.MedianFilter(9)))); Hs=np.stack([G(H[...,c],7) for c in range(3)],-1); s=SK[k]
    C=np.hypot(H[...,1],H[...,2]); b=np.asarray(Image.fromarray(bake(k+'_Body',1024).astype('f4')).resize((R,R),Image.Resampling.BICUBIC))
    ink=(ss(58,36,G(H[...,0],1.2))*ss(48,34,G(C,1.2)) if k=='t' else np.zeros((R,R)))
    L=s[0]+np.clip(Hs[...,0]-80,-16,8)*.16+big(6,1)*.9+big(1.6,2)*.35+noise(R,2.2,3)*.35+noise(R,.8,4)*.6; L+=np.where(b>0,b*2.5,b*7)
    if k=='m': L+=np.clip(raw[...,0]-Hs[...,0],-22,0)*.28*ss(-6,-14,raw[...,0]-Hs[...,0])   # 體毛
    red=big(9,5)*.8+big(2.5,6)*.3+np.clip(-b,0,1)*2.2; a=np.stack([L,s[1]+red,s[2]+red*.35-big(5,7)*.7],-1)
    spot=noise(R,1.6,8)>3.6; spot=G(spot.astype('f4'),1.1); a[...,0]-=spot*14
    ik=np.stack([np.clip(H[...,0]*.55+4,12,52),H[...,1]*.18+1,H[...,2]*.22+2],-1); a=a*(1-.88*ink[...,None])+ik*.88*ink[...,None]
    sv(toRGB(a),f'{k}h_Body',90); h=G(b,2)*5+noise(R,1.5,9)*.10+noise(R,4,10)*.22; sv(nrm(h,.55),f'{k}h_BodyN',86,1024)
def head(k):
    R=2048; Y,X=np.mgrid[0:R,0:R].astype('f4')/R; st=G(np.random.default_rng(5).normal(size=(R,R)).astype('f4'),(2.6,.7)); st/=st.std()
    if k=='t':
        a=toLab(lab(Image.open('src/t_head_photo.webp').resize((R,R)))); nk=ss(.60,.70,Y); sk=nk*ss(34,56,a[...,0]); base=np.stack([SK['t'][0]+big(2,2)+noise(R,1,3)*.8,SK['t'][1]+big(3,3)*.8,SK['t'][2]+0*Y],-1); a=a*(1-sk[...,None])+base*sk[...,None]
        # 後腦與脖子兩側：照片拉出來的橫條換成乾淨皮膚＋髮際漸層
        side=ss(.29,.35,np.abs(X-.5))*ss(.22,.27,Y); ear=np.maximum(ss(1.15,.85,np.hypot((X-.195)/.065,(Y-.41)/.125)),ss(1.15,.85,np.hypot((X-.80)/.065,(Y-.41)/.125))); side*=1-ear
        hl=ss(.40,.27,Y+st*.012); fade=np.stack([SK['t'][0]*(1-hl)+17*hl,SK['t'][1]*(1-hl)+2*hl,SK['t'][2]*(1-hl)+4*hl],-1)+np.stack([big(2,2),0*X,0*X],-1); a=a*(1-side[...,None])+fade*side[...,None]
        # 眼皮上印到的眼珠
        dark=G(a[...,0],3); C=np.hypot(a[...,1],a[...,2]); top=ss(.27,.20,Y); A=np.abs(X-.5)
        hm=ss(40,20,G(a[...,0],5))*ss(26,14,G(C,5)); reg=np.maximum(ss(.30,.22,Y),ss(.47,.50,Y)*ss(.70,.66,Y)*ss(.30,.24,A)); hm=np.maximum(hm*reg,hl*side); lips=ss(1.2,.9,np.hypot((X-.5)/.055,(Y-.527)/.016)); hm*=1-lips
        ln=np.where(Y<.40,.30+.70*ss(.24,.15,Y),.55*ss(.49,.56,Y)+.20)
    else:
        ph=lab(Image.open('src/m_head_photo.png')); a=toLab(ph); P=toLab((lab(Image.open(S+'m_HeadL.webp'))+lab(Image.open(S+'m_HeadR.webp')))/2); Pb=G(P,(9,9,0)); A=np.abs(X-.5)
        hair=np.maximum(ss(30,20,Pb[...,0]),ss(24,14,np.hypot(Pb[...,1],Pb[...,2]))*ss(66,54,Pb[...,0])*ss(.44,.36,Y)); hair[(Y<.13)|((Y<.22)&(A<.12))]=1; back=ss(.36,.44,Y)*ss(.30,.36,A); hair*=1-back; hair[(Y>.40)&(A>.27)]=0; hair[(Y>.50)&(A>.215)]=0; hair*=1-ss(.60,.67,Y)
        # 髮線：先拉出漸層，再用一根根的雜訊咬出邊緣
        soft=np.where(A>.27,G(hair,46),G(hair,12)); edge=np.where(A>.27,.26,.16); hm=ss(.5-edge,.5+edge,soft+st*.10*ss(0,.3,soft)*ss(1,.7,soft)); n2=st*2.4
        Hc=np.stack([14+n2,2.4+0*Y,4+0*Y],-1); base=np.stack([SK['m'][0]+big(2,2)+noise(R,1,3)*.8,SK['m'][1]+big(3,3)*.8,SK['m'][2]+0*Y],-1); base=base*(1-hm[...,None])+Hc*hm[...,None]
        e=lambda cx,cy,rx,ry,f:ss(1,1-f,np.hypot((X-cx)/rx,(Y-cy)/ry)); w=np.maximum(e(.5,.42,.235,.27,.34),np.maximum(e(.195,.42,.055,.11,.35),e(.795,.42,.055,.11,.35))); w=w*G((ph.sum(2)>.02).astype('f4'),4); a=base*(1-w[...,None])+a*w[...,None]
        C=np.hypot(a[...,1],a[...,2]); d2=ss(38,20,G(a[...,0],5))*ss(26,14,G(C,5))*np.maximum(ss(.28,.20,Y),ss(.46,.50,Y)*ss(.27,.23,A)); hm=np.maximum(hm*(1-w),d2*w); hm*=1-ss(1.2,.9,np.hypot((X-.5)/.055,(Y-.527)/.016)); ln=np.where(Y<.40,.45+.2*ss(.24,.15,Y),.9*ss(.47,.55,Y)+.15)
    hm*=1-ss(.655,.63,Y)*0-ss(.63,.67,Y); hm*=1-(X>.83)*(Y<.13)
    sv(toRGB(a),f'{k}h_Head',92); L=a[...,0]; hb=G(L,1.0)-G(L,5); hb=np.clip(hb,-14,14)*ss(.70,.62,Y); sv(nrm(hb*.10+noise(R,1.2,4)*.07,.55),f'{k}h_HeadN',86); ln=np.clip(hm*ln,0,1); Image.fromarray((np.stack([ln,hm,hm],-1)*255).astype('u1')).resize((512,512),Image.Resampling.BOX).save(O+f'{k}h_Hair.webp',lossless=True)
def cloth(j):
    k,p,sd=j; f=f'{S}{k}_{p}{sd}'; R=2048 if p=='Shorts' else 1024; o=lambda x,m:lab(Image.open(f+x+'.webp').convert('RGB').resize((R,R),Image.Resampling.LANCZOS).filter(ImageFilter.MedianFilter(m))); m=toLab(o('H',7 if p=='Shorts' else 9)*.9+o('S',7)*.1); m[...,0]=G(m[...,0],1.0); m[...,1]=G(m[...,1],1.2); m[...,2]=G(m[...,2],1.2)
    b=np.asarray(Image.fromarray(bake(f'{k}_{p}',512).astype('f4')).resize((R,R),Image.Resampling.BICUBIC)); m[...,0]+=np.where(b>0,b*2,b*6)
    if p!='Shorts': c=np.hypot(m[...,1],m[...,2]); m[...,0]=np.where(c<22,m[...,0]*.62+3,m[...,0])
    sv(toRGB(m),f'{k}h_{p}{sd}',88)
def misc(_):
    R=512; Yy,Xx=np.mgrid[0:R,0:R]; r=np.random.default_rng(2)
    # 皮膚毛孔與細紋（可重複鋪）
    pts=r.random((2600,2))*R; m=np.ones((R,R),bool); m[pts[:,0].astype(int),pts[:,1].astype(int)]=0; t=np.tile(m,(3,3)); d=nd.distance_transform_edt(t)[R:2*R,R:2*R]; cell=G(np.minimum(d/5,1),.7); h=cell*1.0+noise(R,3,3)*.10; n=nrm(h,1.1); sw=np.clip(.5+noise(R,14,8)*.22+noise(R,3,9)*.05,0,1); im=np.dstack([n[...,:2],sw]); sv(im,'d_skin',92)
    # 布紋
    w=np.sin(Xx/R*2*np.pi*64)*np.where((Yy//4)%2,1,-1)*.5+np.sin(Yy/R*2*np.pi*64)*.5; sv(np.dstack([nrm(w,.35)[...,:2],np.clip(.5+noise(R,10,4)*.15,0,1)]),'d_cloth',92)
    # 毛根：每格一根，亮度＝這根毛多長
    c=r.random((128,128)); hs=np.kron(c,np.ones((4,4))); f=(np.indices((R,R))%4-1.5); rr=1-np.clip(np.hypot(f[0],f[1])/2.6,0,1); Image.fromarray((np.dstack([hs,rr,np.kron(r.random((128,128)),np.ones((4,4)))])*255).astype('u1')).save(O+'d_hair.webp',lossless=True)
    # 觀眾：畫清楚再失焦
    from PIL import ImageDraw
    W,Hh=2048,384
    for nm,bl,dim in(('crowd7',1.3,1.),('crowdN',5.0,1.)):
        r=np.random.default_rng(7); im=Image.new('RGBA',(W,Hh),(0,0,0,0)); D=ImageDraw.Draw(im)
        for row in range(3):
            for i in range(27):
                s=1+row*.12; x=(i+.5*(row%2)+r.random()*.45)*W/27; y=70+row*62+r.random()*26; k=(.40+.25*row)*(.5+r.random()*.75); sk=np.array([[206,150,118],[150,100,74],[226,176,142],[96,64,48]][r.integers(4)])*k; cl=np.array([[60,62,70],[34,36,44],[120,122,128],[92,34,36],[34,48,86],[72,64,54],[20,20,24],[24,26,34]][r.integers(8)])*k; T=lambda c:tuple(int(v) for v in np.clip(c,0,255))+(255,)
                D.ellipse([x-44*s,y+34*s,x+44*s,y+190*s],fill=T(cl)); D.rectangle([x-44*s,y+110*s,x+44*s,Hh],fill=T(cl*.8)); D.rectangle([x-9*s,y+18*s,x+9*s,y+44*s],fill=T(sk*.6)); D.ellipse([x-17*s,y-22*s,x+17*s,y+26*s],fill=T(sk)); D.ellipse([x-14*s,y-6*s,x+3*s,y+24*s],fill=T(sk*.72)); D.pieslice([x-18*s,y-26*s,x+18*s,y+14*s],180,360,fill=T(np.array([34,26,22])*(.5+k)))
                if r.random()<.10: D.rounded_rectangle([x+20*s,y-34*s,x+30*s,y-16*s],2,fill=(190,215,255,255))
                if r.random()<.12: D.line([x+30*s,y+60*s,x+34*s,y-30*s],fill=T(sk*.8),width=int(12*s))
        q=np.asarray(im).astype('f4')/255; q[...,:3]*=q[...,3:]; big_=np.concatenate([q[:,-64:],q,q[:,:64]],1); big_=G(big_,(bl,bl,0))[:,64:-64]; al=np.clip(big_[...,3:],1e-3,1); o=np.concatenate([big_[...,:3]/al,big_[...,3:]],-1); Image.fromarray((np.clip(o,0,1)*255).astype('u1')).save(O+nm+'.webp',quality=82)
    Image.open('src/eye_photo.webp').convert('RGB').resize((256,256),Image.Resampling.LANCZOS).save(O+'h_Eye.webp',quality=92)
if __name__=='__main__':
    J=[(body,'t'),(body,'m'),(head,'t'),(head,'m'),(misc,0)]+[(cloth,(k,p,s)) for k,s in(('t','L'),('t','R'),('m','R')) for p in('Shorts','GloveL','GloveR')]
    with ProcessPoolExecutor(4) as x: [f.result() for f in [x.submit(*j) for j in J]]
    L=['th_Body','mh_Body','th_Head','mh_Head','th_ShortsR','mh_ShortsR','th_GloveLL','mh_BodyN','th_Hair','mh_Hair','th_HeadN','d_skin']; c=Image.new('RGB',(2400,1800))
    for i,n in enumerate(L): c.paste(Image.open(O+n+'.webp').convert('RGB').resize((600,600)),(i%4*600,i//4*600))
    c.save('/tmp/hd.jpg',quality=90); Image.open(O+'crowdN.webp').convert('RGBA').save('/tmp/crowd.png')
