"""睫毛、眼瞼濕潤線、眼皮陰影、髮片：python cards.py 代號 臉的工作資料夾 → site/<代號>_cards.json（幾何）＋ <代號>r_Cards.webp（貼圖 512×512，左半頭髮、右半睫毛）
幾何放在頭的綁定姿勢座標，全部綁在頭骨上。跑在 newhead.py、head_photo.py 之後。設定在 body.json 的 cards。"""
import sys,json,base64,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
from PIL import Image,ImageDraw; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from glb import load
K,W=sys.argv[1:3]; C=json.load(open('/tmp/bodies/body.json'))[K]; O=C.get('cards',{}); rg=np.random.default_rng(7); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
J,acc=load(f'/tmp/w/site/{K}.glb')
def M(n): p=J['meshes'][[x for x in J['nodes'] if x.get('name')==n][0]['mesh']]['primitives'][0]; a=p['attributes']; return acc(a['POSITION']).astype(float),acc(a['NORMAL']).astype(float),acc(a['TEXCOORD_0']).astype(float),acc(p['indices']).reshape(-1,3).astype(int),acc(a['JOINTS_0']),acc(a['WEIGHTS_0'])
P,N,UV,I,JO,WE=M('Head'); names=[J['nodes'][j]['name'] for j in J['skins'][0]['joints']]; hb=[i for i,n in enumerate(names) if n.endswith('Head')][0]
xg=np.load(f'/tmp/bodies/xg_{K}.npy')[:,:3]; lm=np.load(W+'/base.npz')['lm']; s=((WE*(JO==hb)).sum(1)>.99)&(xg[:,1]>.27)
a,b=xg[s].mean(0),P[s].mean(0); U,_,Vt=np.linalg.svd((xg[s]-a).T@(P[s]-b)); R=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt   # 臉的座標（x 左右、y 上、z 前）→ 綁定姿勢
F=lambda p:(p-b)@R.T+a; G=lambda q:(q-a)@R+b; Q=F(P); NQ=N@R.T
V=[];Nn=[];T=[];Co=[];Ix=[];grp={}
def add(name,v,n,uv,col,tri): o=sum(map(len,V)); V.append(v); Nn.append(n); T.append(uv); Co.append(col); Ix.append((name,np.asarray(tri).reshape(-1)+o))
def zbuf(p,t,x0,y0,h,nx,ny):
    z=np.full((ny,nx),-9.)
    for q in p[t]:
        g=(q[:,:2]-[x0,y0])/h; lo=np.maximum(np.floor(g.min(0)),0).astype(int); hi=np.minimum(np.ceil(g.max(0)),[nx-1,ny-1]).astype(int)
        if (hi<lo).any(): continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); d=(g[1,1]-g[2,1])*(g[0,0]-g[2,0])+(g[2,0]-g[1,0])*(g[0,1]-g[2,1])
        if abs(d)<1e-9: continue
        l0=((g[1,1]-g[2,1])*(X-g[2,0])+(g[2,0]-g[1,0])*(Y-g[2,1]))/d; l1=((g[2,1]-g[0,1])*(X-g[2,0])+(g[0,0]-g[2,0])*(Y-g[2,1]))/d; l2=1-l0-l1; ok=(l0>=-.001)&(l1>=-.001)&(l2>=-.001); zz=l0*q[0,2]+l1*q[1,2]+l2*q[2,2]; s_=z[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; s_[ok]=np.maximum(s_[ok],zz[ok])
    return z
def strip(name,rows,uv,col):   # rows：[(n,3)…] 由內到外
    m,n=len(rows),len(rows[0]); v=np.concatenate(rows); tri=[]
    for i in range(m-1):
        for j in range(n-1): k=i*n+j; tri+=[[k,k+1,k+n],[k+1,k+n+1,k+n]]
    e1=np.gradient(np.array(rows),axis=1); e2=np.gradient(np.array(rows),axis=0); nn=np.cross(e1,e2).reshape(-1,3); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; nn[np.linalg.norm(nn,axis=1)<.5]=[0,0,1]; nn*=np.where(nn[:,2:]<0,-1,1); add(name,v,nn,np.concatenate(uv),np.concatenate(col),tri)
fnz=np.cross(Q[I[:,1]]-Q[I[:,0]],Q[I[:,2]]-Q[I[:,0]])[:,2]>0; NC=28
for E in('Eye_L','Eye_R'):
    ep,_,_,ei,_,_=M(E); ep=F(ep); c=ep.mean(0); r=np.ptp(ep[:,1])/2; h=6e-5; x0,y0=c[0]-.021,c[1]-.012; nx,ny=700,400
    near=np.linalg.norm(Q[:,:2]-c[:2],axis=1)<.034; t=I[fnz&near[I].all(1)&(Q[I][:,:,2].mean(1)>c[2]-.006)]; zh=zbuf(Q,t,x0,y0,h,nx,ny); ze=zbuf(ep,ei,x0,y0,h,nx,ny); op=(ze>zh)&(ze>-1); L,k=nd.label(op); op=L==1+np.argmax(nd.sum(op,L,range(1,k+1)))
    cols=np.where(op.sum(0)>3)[0]; yt=np.array([np.where(op[:,x])[0].max() for x in cols],float); yb=np.array([np.where(op[:,x])[0].min() for x in cols],float); sm=lambda y:nd.gaussian_filter1d(y,9,mode='nearest'); yt,yb=sm(yt),sm(yb)
    xs=cols[0]+(cols[-1]-cols[0])*(.5-.5*np.cos(np.linspace(0,np.pi,NC))); ut,ub=np.interp(xs,cols,yt),np.interp(xs,cols,yb); X=x0+xs*h; YT,YB=y0+ut*h,y0+ub*h; print(E,'眼睛開口 mm 寬',round((X[-1]-X[0])*1000,1),'高',round((YT-YB).max()*1000,1))
    def at(z,x,y,d): zz=nd.map_coordinates(np.where(z>-1,z,c[2]+r*.8),[((y-y0)/h).clip(0,ny-1),((x-x0)/h).clip(0,nx-1)],order=1,mode='nearest'); return np.c_[x,y,nd.gaussian_filter1d(zz,1.2,mode='nearest')+d]
    out=np.sign(c[0]); tt=(X-X[0])/(X[-1]-X[0]); tt=tt if out>0 else 1-tt   # 0＝內眼角、1＝外眼角
    en=np.sin(np.pi*np.linspace(0,1,NC)).clip(0,1)**.5; w=lambda v:np.full((NC,1),v); ux=np.c_[tt]
    C4=lambda rgb,a_:np.c_[np.tile(rgb,(NC,1)),np.broadcast_to(a_,NC)]
    gap=(YT-YB)
    # 上眼皮在眼球上的陰影
    dn=np.minimum(O.get('shade',.0034),gap*.75); strip('shade',[at(ze,X,YT+.0004,.00018),at(ze,X,YT-dn*.35,.00018),at(ze,X,YT-dn,.00018)],[np.c_[ux,w(0)]]*3,[C4([.10,.045,.03],.62),C4([.10,.045,.03],.34*en),C4([.10,.045,.03],0)])
    # 下眼瞼濕潤線：一半在皮膚、一半在眼球，邊緣淡出，順便蓋掉鋸齒
    g1=np.minimum(.0008,gap*.3); strip('wet',[at(zh,X,YB-.0009,.00012),at(zh,X,YB-.0002,.00022),at(ze,X,YB+g1*.5,.00022),at(ze,X,YB+g1,.00016)],[np.c_[ux,w(0)]]*4,[C4([.62,.33,.27],0),C4([.62,.33,.27],.85*en),C4([.74,.50,.45],.8*en),C4([.74,.5,.45],0)])
    # 上緣的睫毛根部（暗線）
    strip('shade',[at(zh,X,YT+.0009,.00015),at(zh,X,YT+.0001,.00025),at(ze,X,YT-.0005,.0003)],[np.c_[ux,w(0)]]*3,[C4([.05,.025,.02],0),C4([.05,.025,.02],.8*en),C4([.05,.025,.02],0)])
    # 睫毛
    for up,ln in((1,O.get('lash',.0075)),(0,O.get('lash_low',.0026))):
        y=YT if up else YB; l=ln*(.45+.55*ss(0,.55,tt))*en**.6; b0=at(zh,X,y+(.0001 if up else -.0004),.0002); sp=out*(tt-.35)*.55
        rows=[b0]+[b0+np.c_[l*sp*q,(l*(-.18*q+.62*q*q) if up else -l*(.45*q+.1*q*q)),l*(.92*q-.25*q*q)] for q in(.4,.75,1.)]
        strip('lash',rows,[np.c_[.5+.5*ux,w((0 if up else .5)+.5*v)] for v in(.995,.62,.28,.005)],[C4([.045,.03,.025],1 if up else .6)]*4)
# 眉毛的毛流：一小片一小片，眉頭往上、眉身往外，邊緣零星幾根
B_=O.get('brow')
if B_:
    allq=cKDTree(Q)
    for q in(lm[17:22][::-1],lm[22:27]):   # 內 → 外
        d=q[:,0]; o_=np.sign(q[-1,0]); j=np.load(f'/tmp/bodies/lmi_{K}.npy')[[*range(21,16,-1)] if o_<0 else [*range(22,27)]]; c5=Q[j]; n=B_['n']; u=(np.arange(n)+rg.random(n))/n; pc=np.stack([np.interp(u,np.linspace(0,1,5),c5[:,k]) for k in range(3)],1); hb_=B_['h']*(.62+.38*ss(0,.25,u))*(1-.55*ss(.6,1,u)); pc[:,1]+=B_.get('dy',-.001)+hb_*(rg.random(n)-.72); pc[:,0]-=o_*.002
        an=np.interp(u,[0,.12,.35,.7,1],[70,48,24,4,-16])+rg.normal(size=n)*9; an=np.radians(an+rg.normal(size=n)*7); fl=np.c_[o_*np.cos(an),np.sin(an),0*an]
        def surf(p,l_): dd,ii=allq.query(p,k=8); near=[ [x for x in row if NQ[x,2]>.2] or list(row) for row in ii]; z=[]; nn=[]; [ (lambda x,w_:(z.append((w_*(Q[x,2]-((pp[:2]-Q[x,:2])*NQ[x,:2]).sum(1)/np.maximum(NQ[x,2],.25))).sum()),nn.append((NQ[x]*w_[:,None]).sum(0))))(np.array(x),(lambda w:w/w.sum())(1/(np.linalg.norm(Q[x]-pp,axis=1)+1e-4))) for x,pp in zip(near,p)]; nn=np.array(nn); nn/=np.linalg.norm(nn,axis=1,keepdims=True); return np.c_[p[:,:2],z]+nn*l_,nn
        ln=B_['len']*(.7+.5*rg.random(n))*(1-.25*u); wd=.0042*(.8+.4*rg.random(n)); sd=np.c_[-fl[:,1],fl[:,0],0*an]; pc,_=surf(pc,0); vs=[];ns_=[];uv=[];cc=[]; a_=B_.get('a',.9)*(.35+.65*ss(0,.16,u))*(1-.35*ss(.8,1,u))
        for q_ in(0,.5,1.):
            mid,nn=surf(pc+fl*(ln*q_)[:,None],.0004+.0009*q_*(1.2-q_))
            for sg in(-1,1): vs.append(mid+sd*(sg*wd/2)[:,None]); ns_.append(nn); uv.append(np.c_[np.full(n,(3+.03+.94*(sg*.5+.5))/8),np.full(n,.004+.992*q_)]); cc.append(np.c_[np.tile(B_['col'],(n,1))*(.8+.4*rg.random((n,1))),a_*[.0,1,.75][int(q_*2)]])
        idx=np.arange(n); add('brow',np.concatenate(vs),np.concatenate(ns_),np.concatenate(uv),np.concatenate(cc),np.concatenate([np.c_[(2*k)*n+idx,(2*k+1)*n+idx,(2*k+2)*n+idx,(2*k+1)*n+idx,(2*k+3)*n+idx,(2*k+2)*n+idx] for k in range(2)]))
# 髮片
H_=O.get('hair')
if H_:
    im=np.asarray(Image.open(f'/tmp/w/out_real/{K}r_Hair.webp').convert('RGB'),'f4')/255; dens=nd.map_coordinates(im[...,1],[(UV[:,1]*im.shape[0]).clip(0,im.shape[0]-1),(UV[:,0]*im.shape[1]).clip(0,im.shape[1]-1)],order=1)
    hd=np.asarray(Image.open(f'/tmp/w/out_real/{K}r_Head.webp').convert('RGB'),'f4')/255; px=lambda uv:hd[(uv[:,1]*2048).clip(0,2047).astype(int),(uv[:,0]*2048).clip(0,2047).astype(int)]
    ok=(dens[I].min(1)>.45)&(xg[I][:,:,1].mean(1)>H_.get('low',.345)); t=I[ok]; ar=np.linalg.norm(np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]]),axis=1)/2; print('髮片範圍 cm2',round(ar.sum()*1e4,1)); n0=H_['n']
    pk=rg.choice(len(t),n0*12,p=ar/ar.sum()); r1,r2=np.sqrt(rg.random(n0*12)),rg.random(n0*12); bc=np.c_[1-r1,r1*(1-r2),r1*r2]; S=(Q[t[pk]]*bc[...,None]).sum(1); SN=(NQ[t[pk]]*bc[...,None]).sum(1); SN/=np.linalg.norm(SN,axis=1,keepdims=True); SU=(UV[t[pk]]*bc[...,None]).sum(1); SD=(dens[t[pk]]*bc).sum(1)
    keep=[]; tr=None; d0=np.sqrt(ar.sum()/n0)*.72   # 間距盡量平均
    from collections import defaultdict; cell=defaultdict(list)
    for i in range(len(S)):
        k=tuple((S[i]//d0).astype(int)); 
        if any(np.linalg.norm(S[i]-S[j])<d0 for dx in(-1,0,1) for dy in(-1,0,1) for dz in(-1,0,1) for j in cell[(k[0]+dx,k[1]+dy,k[2]+dz)]): continue
        cell[k].append(i); keep.append(i)
        if len(keep)>=n0: break
    S,SN,SU,SD=S[keep],SN[keep],SU[keep],SD[keep]; n=len(S); tr=cKDTree(Q[I[ok].ravel()]); allt=cKDTree(Q)
    top=ss(.35,.8,SN[:,1]); ns=lambda s_:nd.map_coordinates(np.random.default_rng(s_).normal(size=(40,40,40)),(S/.016+20).T,order=1,mode='grid-wrap')
    yaw=ns(3)*.42+rg.normal(size=n)*.16; fl=np.c_[np.sin(yaw)*(.35+.65*top)*.9,-.95*(1-top)-.05,.75*top+.42*(1-top)*np.sign(S[:,2]+.03)]; fl-=SN*(fl*SN).sum(1,keepdims=True); fl/=np.linalg.norm(fl,axis=1,keepdims=True)
    ln=(H_['len']*top+H_.get('side',.010)*(1-top))*np.where(S[:,2]>.045,.45+.9*rg.random(n),.8+.4*rg.random(n))*(.5+.5*ss(.45,.85,SD)); lift=(H_['lift']*top+H_.get('side_lift',.0014)*(1-top))*(.7+.6*rg.random(n)+.35*ns(5)).clip(.3,None)*(.4+.6*ss(-.045,.01,S[:,2])); wd=H_.get('w',.010)*(.75+.5*rg.random(n)); side=np.cross(SN,fl); col=np.clip(px(SU)*(.88+.24*rg.random((n,1))),0,1); col=col*.2+col.mean(1,keepdims=True)*np.array([1.04,1.,.97])*.8
    R_=4; vs=[]; ns_=[]; uv=[]; cc=[]; tri=[]; tile=rg.integers(0,3,n); fp=rg.random(n)<.5
    base=S.copy(); cur=S+SN*.0006; pts=[cur]
    for q in range(1,R_): # 沿著頭皮走，再抬高
        u=q/(R_-1); p=S+fl*(ln*u)[:,None]; dd,ii=allt.query(p,k=6); w_=1/(dd+1e-4); w_/=w_.sum(1,keepdims=True); hn=(NQ[ii]*w_[...,None]).sum(1); hn/=np.linalg.norm(hn,axis=1,keepdims=True); off=((p[:,None]-Q[ii])*hn[:,None]).sum(-1); p=p-hn*(off*w_).sum(1)[:,None]; pts.append(p+hn*(lift*(1-(1-u)**1.6)*(1-.25*u*u)+.0006)[:,None])
    for q,p in enumerate(pts):
        u=q/(R_-1); hw=wd/2*(1-.25*u)
        for sg in(-1,1): vs.append(p+side*(sg*hw)[:,None]); nn=SN*.9+fl*.2+side*(sg*.12); ns_.append(nn/np.linalg.norm(nn,axis=1,keepdims=True)); uu=np.where(fp,-sg,sg)*.5+.5; uv.append(np.c_[(tile+.03+.94*uu)/8,np.full(n,.004+.992*u)]); cc.append(np.c_[col*(.6+.4*u)*(.55+.45*ss(-.5,.35,SN[:,2:])),np.ones(n)])
    idx=np.arange(n); [tri.append(np.c_[(2*q)*n+idx,(2*q+1)*n+idx,(2*q+2)*n+idx,(2*q+1)*n+idx,(2*q+3)*n+idx,(2*q+2)*n+idx]) for q in range(R_-1)]
    add('hair',np.concatenate(vs),np.concatenate(ns_),np.concatenate(uv),np.concatenate(cc),np.concatenate(tri)); print('髮片',n,'片',n*6,'面')
st=0; J2=[]
for nm in('shade','wet','brow','lash','hair'):
    q=[x for n_,x in Ix if n_==nm]
    if q: q=np.concatenate(q); J2.append(q); grp[nm]=[st,len(q)]; st+=len(q)
Ix=J2; v=np.concatenate(V); v_=G(v).astype('<f4'); n_=(np.concatenate(Nn)@R).astype('<f4'); t_=np.concatenate(T).astype('<f4'); c_=(np.concatenate(Co).clip(0,1)*255).astype('u1'); i_=np.concatenate(Ix).astype('<u2'); assert len(v)<65536
json.dump(dict(bone=names[hb],grp=grp,**{k:base64.b64encode(x.tobytes()).decode() for k,x in(('p',v_),('n',n_),('t',t_),('c',c_),('i',i_))}),open(f'/tmp/w/site/{K}_cards.json','w'))
# 貼圖
SS=3; Z=512*SS; al=Image.new('L',(Z,Z),0); lu=Image.new('L',(Z,Z),190); da,dl=ImageDraw.Draw(al),ImageDraw.Draw(lu)
for k in range(4):
    x0=k*Z/8; w0=Z/8
    for _ in range([34,28,24,8][k]):
        xa=x0+w0*(.08+.84*rg.random()); sp=w0*.16*rg.normal(); e=(.62+.38*rg.random())*Z; g=int(165+75*rg.random()); u=np.linspace(0,1,14); xx=(xa+sp*u*u+w0*.03*np.sin(u*5+rg.random()*6)).clip(x0+w0*.02,x0+w0*.98); yy=u*e
        for i in range(13): w_=max(1,int(round(SS*((2.1 if k<3 else 2.8)*(1-u[i])**.6+.45)))); da.line([xx[i],yy[i],xx[i+1],yy[i+1]],fill=255,width=w_); dl.line([xx[i],yy[i],xx[i+1],yy[i+1]],fill=g,width=w_+2)
for lo,nl in((0,46),(1,30)):
    for k in range(nl):
        xa=Z/2+Z/2*(k+.5+.5*rg.normal())/nl; y1=(lo+1)*Z/2-1; l_=Z/2*(.55+.42*rg.random()); u=np.linspace(0,1,12); cx=Z/2+Z/2*(np.round((k)/3)*3+1)/nl; xx=(xa+(cx-xa)*.55*u).clip(Z/2,Z-1); yy=y1-l_*u
        for i in range(11): da.line([xx[i],yy[i],xx[i+1],yy[i+1]],fill=235,width=max(1,int(round(SS*(2.0*(1-u[i])+.3)))))
al,lu=[x.resize((512,512),Image.Resampling.BOX) for x in(al,lu)]; Image.merge('RGBA',(lu,lu,lu,al)).save(f'/tmp/w/site/{K}r_Cards.webp',quality=88,method=4,exact=True); import os
print('面數',{k:q[1]//3 for k,q in grp.items()},'頂點',len(v),'檔案 KB',os.path.getsize(f'/tmp/w/site/{K}_cards.json')//1024,os.path.getsize(f'/tmp/w/site/{K}r_Cards.webp')//1024)
