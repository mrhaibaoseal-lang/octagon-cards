"""皮膚 v2：分區膚色、一根根的體毛、毛孔、血管 → 4K 底色＋法線＋遮罩（R 粗糙度、G 凹陷、B 透光）。python3 skin2.py 代號
每人可調寫在 body.json 的 skin2：tone 分區深淺倍率、hair 體毛、leg_hair 腿毛多少（倍率）、leg_alpha 腿毛深淺（0～1）、leg_lab 腿的膚色加減 Lab、vein 血管、cut 肌肉線條、mole 痣"""
import numpy as np,sys,os,json; sys.path.insert(0,'/tmp/w')
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from texlib import *
import body_real as br
n3,frame,sv,ss_=br.n3,br.frame,br.sv,ss
R=2048; O=br.O
def geo(K):   # 座標和法線直接從成品 nb_<K>.bin 攤到貼圖上
    from bbake import ras
    ix=json.load(open(f'site/nb_{K}.json')); b=open(f'site/nb_{K}.bin','rb').read(); rd=lambda k,t,c:np.frombuffer(b,t,ix[k][1],ix[k][0]).reshape(-1,c)
    T=rd('i','<u2',3).astype(int); l,hit=ras(T,rd('u','<f4',2).astype(float)[T],np.c_[rd('p','<f4',3),rd('n','<f4',3)].astype('f4'),R); l[...,3:]/=np.linalg.norm(l[...,3:],axis=-1,keepdims=True)+1e-9; return l,hit
def load(K,src=None):
    if src:   # 照片流程的選手：法線用原本的成品；每人展開圖不同，借不到凹陷圖，陰影照片裡已經有
        l,hit=geo(K); nm=np.asarray(Image.open(src+'_BodyN.webp').convert('RGB'),'f4')/255*2-1; nm/=np.linalg.norm(nm,axis=-1,keepdims=True); return l[...,:3],l[...,3:],hit,nm,np.zeros((R,R),'f4')
    z=np.load(f'body_maps_n{K}.npz'); return z['l'][...,:3],z['l'][...,3:],z['hit'],z['nm'],z['h'][...,9]
def basis(P,N):
    Pu=np.gradient(P,axis=1)*R; Pv=np.gradient(P,axis=0)*R; Gu=np.cross(Pv,N); Gv=np.cross(N,Pu); D=(Pu*Gu).sum(-1,keepdims=True); D=np.where(np.abs(D)<1e-9,1e-9,D); return Gu/D,Gv/D
def bend(nm,k):   # 法線圖斜度放大，太陡的地方收住
    q=nm.copy(); s=np.hypot(q[...,0],q[...,1])/np.maximum(q[...,2],.2); t=.75*np.tanh(s*k/.75); f=t/np.maximum(s*1.,1e-6); q=np.stack([q[...,0]/np.maximum(q[...,2],.2)*f,q[...,1]/np.maximum(q[...,2],.2)*f,np.ones_like(s)],-1); return q
G_=nd.gaussian_filter
def main(K):
    C=json.load(open('/tmp/bodies/body.json')).get(K,{}); S0=tuple(C.get('skin') or br.SKIN[K]); o={'tone':1,'hair':1,'vein':.35,'cut':2.1,'mole':60,**C.get('skin2',{})}; src=o.get('photo'); src=src and os.path.expanduser(src)   # photo：照片流程選手原本貼圖的路徑開頭
    P,N,hit,nm,dt=load(K,src); ok=nd.binary_erosion(hit,iterations=2); x=np.abs(P[...,0]); y=P[...,1]; z=P[...,2]; Q=np.stack([P[...,0],-z,y],-1); g=np.random.default_rng(7)
    q=lambda a,b,c:ss(a,b,c); G=lambda a,c,w:np.exp(-((a-c)/w)**2)
    arm=q(.24,.30,x); fore=q(.42,.50,x); hand=q(.62,.67,x); up=arm*(1-fore); leg=q(.62,.52,y)*(x<.4); foot=q(.13,.06,y); neck=q(1.40,1.46,y)*(x<.2)
    elb=np.exp(-((x-.415)/.035)**2-((z+.035)/.04)**2)*(y>1); knee=np.exp(-((y-.50)/.055)**2)*q(-.01,.05,z)*(x<.35)
    mel=n3(Q,.12,1,3); hem=n3(Q,.05,5,3); mid=n3(Q,.018,21,2); fine=n3(Q,.006,9,2); T=o['tone']
    # 曬黑：前臂、肩頭、脖子深一點，肚子、上臂內側淺一點（照本人全身照量的）
    inner=arm*q(.0,-.035,y-1.36)*.6
    L=S0[0]+T*(-1.2*up-4.2*fore-3.4*leg-.6*foot-2.2*elb-2.4*knee+1.0*inner)+mel*1.0+mid*.7+fine*.55
    a=S0[1]+T*(.6*up+3.0*fore+1.2*leg+2.2*foot+2.0*elb+1.8*knee+1.6*hand*0)+hem*1.15+mid*.55+fine*.3
    b=S0[2]+T*(.6*up-.4*fore-2.0*leg-2.4*foot-1.*knee)+mel*.9-hem*.4
    # 鎖骨上下和腋下：手一抬皮膚會擠在一起，凹處的紅和暗要淡，不然變成一條紅線
    fold=np.clip(q(1.34,1.39,y)*q(.27,.22,x)*q(1.53,1.49,y)+q(.10,.14,x)*q(.30,.25,x)*q(1.18,1.25,y)*q(1.46,1.42,y),0,1); a-=fold*np.maximum(hem*1.15+mid*.55,0)*.7
    c=np.clip(dt/.006,-1,1); c=np.where(c<0,c*(1-.8*fold),c); L+=np.where(c>0,c*1.0,c*3.4); a-=np.where(c<0,c,0)*1.8
    blot=ss(.55,1.5,n3(Q,.022,33,2)); a+=blot*1.3*(.4+fore+leg)*(1-fold); L-=blot*.8*(.4+fore+leg)     # 淡淡的紅斑
    # 血管：前臂、上臂內側、腳背；青綠色、微微浮起
    u=np.stack([x,y,z],-1); w_=n3(np.stack([Q[...,0]*.35,Q[...,1]*1.3,Q[...,2]*1.3],-1),.055,51,2); w2=n3(np.stack([Q[...,0]*1.2,Q[...,1]*1.2,Q[...,2]*.4],-1),.05,57,2)
    vz=fore*(1-hand)*.9+.35*up*q(.33,.38,x)+0; v=np.exp(-(w_/.075)**2)*vz*(ss(-.3,.5,n3(Q,.07,61,2)))+np.exp(-(w2/.07)**2)*(.8*foot*q(.05,.09,y)+.3*leg*ss(.3,.15,y)); v*=o['vein']; L-=v*1.6; a-=v*2.2; b-=v*1.6
    lab=np.stack([L,a,b],-1); front=z>.02
    for s in(-1,1):
        f=(P[...,0]*s>0)&(y>1.18)&(y<1.36)&(z>.05); d=np.sqrt((P[...,0]-s*.148)**2+((y-1.333+.022*(1 if 1 else 0)*0)*1.12)**2) if 0 else None
    M2=np.load('/tmp/w/nip.npy',allow_pickle=True).item() if os.path.exists('/tmp/w/nip.npy') else {}
    nx,ny=M2.get(K,(.148,1.333)); hN=np.zeros((R,R))
    for s in(-1,1):
        d=np.hypot(P[...,0]-s*nx,(y-ny)*1.1); w=ss(.0185,.0085,d+.0014*fine)*front; lab[...,0]-=w*11; lab[...,1]+=w*5; lab[...,2]+=w*.5; w=ss(.0052,.003,d)*front; lab[...,0]-=w*4; lab[...,1]+=w*2; hN+=.0016*ss(.006,.002,d)*front+.0005*ss(.018,.013,d)*front*(1+.6*fine)
    if src:   # 膚色、刺青、痣都是本人照片，只補毛孔、血管，不重畫
        from skimage.color import rgb2lab
        lab=rgb2lab(np.asarray(Image.open(src+'_Body.webp').convert('RGB').resize((2*R,2*R),3),'f4')/255).astype('f4'); lab-=nd.zoom(v,2,order=1)[...,None]*np.array([1.,1.4,1.],'f4'); o['mole']=0; hN*=0
    else: lab=np.stack([nd.zoom(lab[...,i],2,order=1) for i in range(3)],-1)
    if 'leg_lab' in o:   # 腿比上身深多少：短褲底下開始漸變，腳背只留三成
        g_=q(.92,.78,y)*(x<.42)*(.3+.7*q(.06,.17,y)); lab+=nd.zoom(g_,2,order=1)[...,None]*np.array(o['leg_lab'],'f4')
    f4=n3(nd.zoom(Q,(2,2,1),order=1),.0022,71,1); lab[...,0]+=f4*.75; lab[...,1]+=f4*.25
    # 痣
    I=np.argwhere(ok); F=2
    for i in I[g.integers(len(I),size=int(o['mole']))]:
        s=g.uniform(1.1,2.8)*(1 if g.random()<.85 else 1.6); y0,x0=i*F; Y,X=np.ogrid[-12:13,-12:13]; w=np.exp(-((X*X+Y*Y)/(2*s*s))**1.5)*g.uniform(.3,.9); ys=slice(max(y0-12,0),y0+13); xs=slice(max(x0-12,0),x0+13); t=lab[ys,xs]; w=w[-t.shape[0]:,-t.shape[1]:] if (y0<12 or x0<12) else w[:t.shape[0],:t.shape[1]]; t[...,0]-=w*17; t[...,1]+=w*3
    # 體毛：每根照 3D 方向走，曲線，粗細深淺不一
    Gu,Gv=basis(P,N); sgn=np.sign(P[...,0]); zr=np.zeros_like(x)
    dF=np.stack([sgn*.85,-.55+zr,-.25+zr],-1); dL=np.stack([sgn*.18,-1+zr,-.12+zr],-1); dC=np.stack([-sgn*.75,-.55+zr,zr],-1); dB=np.stack([-sgn*.35,-1+zr,zr],-1)
    den=[(1.0*fore*q(.665,.64,x)*(.45+.55*q(.02,-.02,z)),dF,(.008,.017),.35),(.95*q(.11,.17,y)*q(.60,.50,y)*(x<.36),dL,(.009,.019),.35),(.30*q(.60,.68,y)*(y<.85)*(x<.36),dL,(.007,.014),.4),
         (.62*G(x,.0,.085)*G(y,1.33,.075)*(z>.05)+.18*G(x,.10,.05)*G(y,1.30,.05)*(z>.05),dC,(.009,.021),.9),(.40*G(x,0,.022)*q(.94,1.0,y)*q(1.24,1.14,y)*(z>.03),dB,(.006,.012),.5),(.10*up,dF,(.004,.009),.4)]
    AL=max(S0[3],o.get('leg_alpha',S0[3]))   # 腿毛可以比其他體毛明顯
    dE=nd.distance_transform_edt(ok); dO=nd.distance_transform_edt(~ok); W=4*R; im=Image.new('L',(W,W),0); dr=ImageDraw.Draw(im); cnt=0
    for q_,(D,dv,(l0,l1),curl) in enumerate(den):
        pk=I[g.integers(len(I),size=int(260000*o['hair']*(o.get('leg_hair',1) if q_ in(1,2) else 1)))]; pk=pk[g.random(len(pk))<D[pk[:,0],pk[:,1]]*(.55+.45*np.tanh(n3(Q,.02,81,1)[pk[:,0],pk[:,1]]))]*1
        if q_ in(1,2) and o.get('leg_alpha'):   # 展開圖邊緣：旁邊那塊的毛長不過來，邊上會露出一條沒毛的線，照距離補密
            Lp=.6*(l0+l1)/2*R*np.median(np.linalg.norm(Gu[ok],axis=-1)); pe=I[g.integers(len(I),size=int(260000*o['hair']*o.get('leg_hair',1)*2.6))]; pe=pe[g.random(len(pe))<D[pe[:,0],pe[:,1]]*np.exp(-dE[pe[:,0],pe[:,1]]/Lp)]; pk=np.r_[pk,pe]; jit=[0]*(len(pk)-len(pe))+[9]*len(pe)   # 補的毛根往外散幾個像素、順著毛往回退最多一根毛長，跨過邊緣
        else: jit=[0]*len(pk)
        leg=q_ in(1,2) and 'leg_alpha' in o
        for (yy,xx),jt in zip(pk,jit):
            d=dv[yy,xx]+g.normal(0,.16,3); n=N[yy,xx]; d=d-n*(d@n); d/=np.linalg.norm(d)+1e-9; e=np.cross(n,d); c_=g.normal(0,curl)*55; ln=g.uniform(l0,l1); px,py=float(xx)+g.random(),float(yy)+g.random(); la=yy,xx
            if jt: bk_=g.uniform(0,1)*ln*R; px+=g.uniform(-jt,jt)-(d@Gu[yy,xx])*bk_; py+=g.uniform(-jt,jt)-(d@Gv[yy,xx])*bk_
            a_=0; pts=[(px*4,py*4)]; good=True
            for k in range(5):
                a_+=c_*ln/5; dd=d*np.cos(a_)+e*np.sin(a_); iy,ix=int(py),int(px)
                if not(2<=iy<R-2 and 2<=ix<R-2): good=k>1; break
                if not ok[iy,ix]:
                    if not leg or dO[iy,ix]>60: good=k>1 or leg; break
                    iy,ix=la   # 腿毛畫出展開圖邊緣幾個像素，邊上才不會有一條沒毛的亮線
                elif jt and np.abs(P[iy,ix]-P[yy,xx]).max()>.05: good=False; break   # 退到別塊展開圖上了
                la=iy,ix
                du=(dd@Gu[iy,ix])*R*ln/5; dw=(dd@Gv[iy,ix])*R*ln/5
                if abs(du)+abs(dw)>14: good=False; break
                px+=du; py+=dw; pts.append((px*4,py*4))
            if good and len(pts)==2: pts.insert(1,((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2))
            if not good or len(pts)<3: continue
            cnt+=1; v0=g.uniform(70,190)*(o.get('leg_alpha',S0[3]) if q_ in(1,2) else S0[3])/AL; h=len(pts)//2; dr.line(pts[:h+1],fill=int(v0),width=1); dr.line(pts[h:],fill=int(v0*.7),width=1)
    w=np.asarray(im.resize((2*R,2*R),Image.Resampling.BOX),'f4')/255*AL
    print('體毛',cnt); t=np.array([24.,7.,9.]); lab=lab*(1-w[...,None])+(lab*.12+t*.88)*w[...,None]
    if os.path.exists(f'ink_n{K}.npz'):
        z_=np.load(f'ink_n{K}.npz'); wi=nd.zoom(z_['w'],2,order=1)[...,None]*.96; Ci=np.stack([nd.zoom(z_['C'][...,i],2,order=1) for i in range(3)],-1); lab=lab*(1-wi)+(Ci*np.array([1,.86,.86])+np.array([2.,0,0]))*wi
    rgb=toRGB(lab); sv(rgb,f'n{K}r_Body',86)
    # 法線：高面數的肌肉起伏放大＋毛孔、皮紋、血管、乳頭
    # 背中間不放大凹凸、少一點油光：強光一照，脊椎兩側會變成又直又長的亮線（使用者罵過背上的縫）
    m,_=frame(P,N,hit); keep=(1-.75*hand)*(1-.6*neck)*(1-.7*foot)*(1-.65*q(1.38,1.42,y)*q(.05,.09,x)*q(.30,.24,x)*(z>-.03))*(1-.6*fold); bk=ss(.115,.045,x)*(z<.0)*q(.98,1.03,y); k=(1+(o['cut']-1)*keep*(1-bk))*(1-.6*bk); Hh=(fine*.00005+mid*.00006+v*.00035+hN); a1=-np.gradient(Hh,axis=1)*R*m; b1=-np.gradient(Hh,axis=0)*R*m; s=np.hypot(a1,b1); f=np.tanh(s/.5)*.5/np.maximum(s,1e-9)*ok
    qn=bend(nm,k)+np.stack([a1*f,b1*f,0*f],-1); qn/=np.linalg.norm(qn,axis=-1,keepdims=True); sv(qn*.5+.5,f'n{K}r_BodyN',92)
    oil=.55*G(x,0,.09)*(z>.03)*q(1.1,1.2,y)+.5*G(y,1.42,.06)*(x<.26)+.35*up; rough=np.clip(.52+o.get('rough',0)+.10*G_(bk,8)-.10*oil+.05*leg+.05*fore+.05*mid*.5+.03*fine+.08*elb+.08*knee,0,1); cv=np.clip(.92+np.where(dt<0,dt/.006,0)*.55*(1-.7*fold),0,1); thin=np.clip(.35+.5*hand+.35*foot+.25*fore-.1*leg,0,1)
    sv(np.stack([rough,cv,thin],-1),f'n{K}r_BodyM',88)
if __name__=='__main__': main(sys.argv[1])
