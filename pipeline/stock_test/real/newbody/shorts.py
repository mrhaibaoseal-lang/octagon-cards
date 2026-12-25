"""短褲照新身體的光身體改版（以前是反過來把皮膚擠進舊短褲，腰臀才會變方）。python3 shorts.py（FT=代號；讀 /tmp/w/代號_oldshorts.glb、bare_代號.npz → site/代號.glb）"""
import sys,struct,json,numpy as np; sys.path.insert(0,'/tmp/bodies')
import fighter as fi; from glb import load; from scipy import ndimage as nd; from scipy.spatial import cKDTree
ss=fi.ss; src=f'/tmp/w/{fi.K}_oldshorts.glb'; D,acc=load(src); raw=bytearray(open(src,'rb').read()); n0=struct.unpack('<I',raw[12:16])[0]; off=28+n0
G=np.load(fi.f('guard')); pr=D['meshes'][[x for x in D['nodes'] if x.get('name')=='Shorts'][0]['mesh']]['primitives'][0]; A=pr['attributes']; p=acc(A['POSITION']).astype(float); w=acc(A['WEIGHTS_0']).astype(float); w/=w.sum(1,keepdims=True); j=acc(A['JOINTS_0']).astype(int); I=acc(pr['indices']).reshape(-1,3)
M=np.einsum('vk,vkij->vij',w,G['R'][j]); T=np.einsum('vk,vki->vi',w,G['t'][j]); r=np.linalg.solve(M,(p-T)[...,None])[...,0]
SG=fi.CFG.get('short_gap')   # 褲管離皮膚多遠（公尺，褲腳、大腿中段、胯）；有設定時太鬆也會收進來
hm=fi.CFG.get('short_hem')
if hm: b0=r[:,1].min(); r[:,1]=np.where(r[:,1]<.85,.85-(.85-r[:,1])*(.85-hm)/(.85-b0),r[:,1])   # 褲長：褲腳拉到指定高度
uv=acc(A['TEXCOORD_0']).astype(float); e1,e2=uv[I[:,1]]-uv[I[:,0]],uv[I[:,2]]-uv[I[:,0]]; ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; LN=np.zeros(len(r),bool); LN[I[ar>0].ravel()]=True; LN[I[ar<0].ravel()]=False; print('內裡點（跟外層共用貼圖、方向相反的那層）',LN.sum(),'/',len(r))
if fi.CFG.get('short_smooth'):   # 素色布料看得到舊皺褶的凸塊：大腿、胯下先抹平再照皮膚推鬆緊；褲腳和褲頭不動
    qo=r[~LN]; sg_=fi.CFG['short_smooth']; dd,ii=cKDTree(qo).query(r,k=300); kk=np.exp(-(dd/sg_)**2)*(np.sign(qo[ii][...,0])==np.sign(r[:,0])[:,None])+1e-12; r1=(qo[ii]*kk[...,None]).sum(1)/kk.sum(1)[:,None]; m0=(ss(r[:,1].min()+.012,r[:,1].min()+.05,r[:,1])*ss(1.0,.95,r[:,1])*ss(.0,.02,np.abs(r[:,0])))[:,None]; r=r+(r1-r)*[1,0,1]*m0
B=np.load(fi.f('bare'))['v'].astype(float); B=B[(np.abs(B[:,0])<.32)&(B[:,1]>.45)&(B[:,1]<1.2)]
H0,H1=.50,1.14; NA,NH=72,65; gh=np.linspace(H0,H1,NH); ga=np.linspace(-np.pi,np.pi,NA,False); hp,kn=fi.J('LeftUpLeg'),fi.J('LeftLeg')
def lathe(v,cx,cz,out):   # （高度,角度）→ 半徑；out＝外輪廓（取大的），不然取中位
    a=np.arctan2(v[:,0]-cx(v[:,1]),v[:,2]-cz(v[:,1])); R=np.hypot(v[:,0]-cx(v[:,1]),v[:,2]-cz(v[:,1])); tr=cKDTree(np.c_[np.r_[a-2*np.pi,a,a+2*np.pi]*.13,np.tile(v[:,1],3)]); HH,AA=np.meshgrid(gh,ga,indexing='ij'); d,q=tr.query(np.c_[AA.ravel()*.13,HH.ravel()],k=16); g=np.percentile(np.tile(R,3)[q],out,1).reshape(NH,NA); return nd.gaussian_filter(g,(1,1.2),mode=('nearest','wrap'))
def at(g,a,h): g=np.c_[g[:,-3:],g,g[:,:3]]; return nd.map_coordinates(g,[np.interp(h,gh,np.arange(NH)),(a+np.pi)/(2*np.pi)*NA+3],order=1,mode='nearest')
zc=float(np.median(B[(B[:,1]>.95)&(B[:,1]<1.08),2])); lx=lambda h:np.interp(h,[kn[1],hp[1]],[kn[0],hp[0]]); lz=lambda h:np.interp(h,[kn[1],hp[1]],[kn[2],hp[2]]); o=lambda h:0*h; oz=lambda h:0*h+zc
def push(q,sgn,cx,cz,body,old,gap):   # 每點往外推多少：不夠鬆的地方撐開到 gap，太鬆的腰頭收緊
    a=np.arctan2(q[:,0]*sgn-cx(q[:,1]),q[:,2]-cz(q[:,1])); g=at(body,a,q[:,1])+gap(q[:,1])-at(old,a,q[:,1]); return a,g
bT=lathe(B,o,oz,60); oT=lathe(r,o,oz,85); top=r[:,1].max(); print('短褲高度',r[:,1].min().round(3),top.round(3))
leg=B[B[:,0]>.004]; leg=leg[leg[:,1]<.95]; bL=lathe(leg,lx,lz,60); rl=r[r[:,1]<.95].copy(); rl[:,0]=np.abs(rl[:,0]); oL=lathe(rl[rl[:,0]>.004],lx,lz,85)
a,g=push(r,1,o,oz,bT,oT,lambda h:np.interp(h,[.90,1.0,top-.03,top],[.012,.010,.004,.003])); tight=ss(.97,1.02,r[:,1]); g=np.where(g>0,g,g*tight).clip(-.05,.05); m=ss(.87,.93,r[:,1]); q=r.copy(); q[:,0]+=np.sin(a)*g*m; q[:,2]+=np.cos(a)*g*m
s=np.where(r[:,0]>=0,1.,-1.); a,g=push(r,s,lx,lz,bL,oL,lambda h:np.interp(h,[.6,.75,.93],SG or [.022,.018,.012])); g=np.clip(g,-.05 if SG else 0,.05)*(1-m)*ss(.0,.05,np.abs(r[:,0])); q[:,0]+=s*np.sin(a)*g; q[:,2]+=np.cos(a)*g
_,wl=np.unique(r.round(5),axis=0,return_inverse=True); wl=wl.ravel(); n_=wl.max()+1; from scipy import sparse as sp
e=np.r_[wl[I[:,[0,1]]],wl[I[:,[1,2]]],wl[I[:,[2,0]]]]; e=e[e[:,0]!=e[:,1]]; L=sp.csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n_,n_)); L.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L; d=np.zeros((n_,3)); d[wl]=q-r
for _ in range(14): d=.4*d+.6*(L@d)   # 位移抹平，布料原本的皺褶留著
c_=np.zeros((n_,3)); c_[wl]=r; dd,ii=cKDTree(c_).query(c_,k=40); k_=np.exp(-(dd/.02)**2)
for _ in range(2): d=(d[ii]*k_[...,None]).sum(1)/k_.sum(1)[:,None]   # 有的短褲是內外兩層：照空間距離再抹一次，兩層一起動，裡層才不會穿出來變黑塊
if fi.CFG.get('rim'):   # 褲頭上緣拉平（單位公尺的高度），裡層往內收，不會戳破外層
    qa=r+d[wl]; aa=np.arctan2(qa[:,0],qa[:,2]-zc); y0,yt=.965,fi.CFG['rim']; bn=np.linspace(-np.pi,np.pi,49)[:-1]; dl=lambda x,c:np.abs((x-c+np.pi)%(2*np.pi)-np.pi); up=qa[:,1]>y0+.02
    ht=np.array([qa[up&(dl(aa,c)<.11),1].max() for c in bn]); hq=np.interp(aa,np.r_[bn,np.pi],np.r_[ht,ht[0]]); y=qa[:,1]; yn=np.where(y>y0,y0+(y-y0)*(yt-y0)/(hq-y0),y); yn=np.where(y>hq-.007,yt,np.minimum(yn,yt))
    nn=acc(A['NORMAL']).astype(float); nn=np.linalg.solve(M,nn[...,None])[...,0]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); sd=np.where(qa[:,0]>=0,1.,-1.); tw=qa[:,1]>.87; cx=np.where(tw,0,sd*lx(qa[:,1])); cz=np.where(tw,zc,lz(qa[:,1])); rd=np.c_[qa[:,0]-cx,0*cx,qa[:,2]-cz]; rd/=np.linalg.norm(rd,axis=1,keepdims=True)+1e-9
    inn=((nn*rd).sum(1)<-.25)&(qa[:,1]<yt-.008)&(qa[:,1]>.62); print('裡層點',inn.sum(),'褲頭原本高低差 cm',((ht.max()-ht.min())*100).round(1)); dd_=np.c_[0*y,yn-y,0*y]-rd*inn[:,None]*.007
    e_=np.zeros((n_,3)); e_[wl]=dd_; d=d+e_
    for _ in range(3):   # 外層離皮膚至少 6 公釐，褲頭上緣 4 公釐（同一個方向最外側的皮膚），皮膚才不會蓋過褲頭
        qa=r+d[wl]; Bs=B[B[:,1]>.84]; ab=np.arctan2(Bs[:,0],Bs[:,2]-zc); Rb=np.hypot(Bs[:,0],Bs[:,2]-zc); aq=np.arctan2(qa[:,0],qa[:,2]-zc); Rq=np.hypot(qa[:,0],qa[:,2]-zc); kd=cKDTree(np.c_[np.r_[ab-2*np.pi,ab,ab+2*np.pi]*.16,np.tile(Bs[:,1],3)]); mx=np.array([np.tile(Rb,3)[i].max() if len(i) else 0 for i in kd.query_ball_point(np.c_[aq*.16,qa[:,1]],.007 if 'hem' in fi.CFG else .012)])
        nd_=np.clip(mx+(.003 if 'hem' in fi.CFG else .005)-Rq,0,.03)*ss(*((.95,.99) if 'hem' in fi.CFG else (.87,.92)),qa[:,1])*~inn; hb=qa[:,1]>.97; bx=np.array([nd_[hb&(dl(aq,c)<.10)].max() for c in bn]); bx=nd.gaussian_filter1d(np.maximum(bx,nd.maximum_filter1d(bx,3,mode='wrap')),1.,mode='wrap'); k9=ss(.955,.985,qa[:,1])*(.0 if 'hem' in fi.CFG else 1); nd_=nd_*(1-k9)+k9*np.interp(aq,np.r_[bn,np.pi],np.r_[bx,bx[0]]); e_=np.zeros(n_); np.maximum.at(e_,wl,nd_); d=d+e_[:,None]*np.c_[np.bincount(wl,np.sin(aq),n_)/np.bincount(wl,minlength=n_),0*e_,np.bincount(wl,np.cos(aq),n_)/np.bincount(wl,minlength=n_)]
    print('最後一輪還要推 mm',(nd_.max()*1000).round(1),(nd_>.0005).sum())
q=r+d[wl]
if 'hem' in fi.CFG:   # 褲腳剪平：每個角度的最低點拉到同一個高度
    yt=np.percentile(q[:,1],.3)+.003; y1=yt+.06; bn=np.linspace(-np.pi,np.pi,37)[:-1]
    for sd_ in(1,-1):
        m_=(q[:,0]*sd_>0)&(q[:,1]<y1); aa=np.arctan2(q[:,0]*sd_-lx(q[:,1]),q[:,2]-lz(q[:,1])); dl=lambda x,c:np.abs((x-c+np.pi)%(2*np.pi)-np.pi); ht=np.array([q[m_&(dl(aa,c)<.14),1].min() if (m_&(dl(aa,c)<.14)).any() else yt for c in bn]); hq=np.interp(aa,np.r_[bn,np.pi],np.r_[ht,ht[0]]); y=q[:,1]; yn=y1-(y1-y)*(y1-yt)/np.maximum(y1-hq,.01); yn=np.where(y<hq+.004,yt,np.maximum(yn,yt)); print('褲腳高低差 cm',((ht.max()-ht.min())*100).round(1)); q[m_,1]=yn[m_]
if 'hem' in fi.CFG:   # 褲管下段貼著大腿走一圈平滑的弧度，褲腳才不會翻捲、起鋸齒；素色褲整條褲管都抹
    s_=np.where(q[:,0]>=0,1.,-1.); aa=np.arctan2(q[:,0]*s_-lx(q[:,1]),q[:,2]-lz(q[:,1])); Rq=np.hypot(q[:,0]*s_-lx(q[:,1]),q[:,2]-lz(q[:,1])); hb=q[:,1].min(); o_=~LN&(q[:,1]<.93); tq=lathe(np.c_[q[o_,0]*s_[o_],q[o_,1:]],lx,lz,60); tq=nd.gaussian_filter(tq,(2.,3.),mode=('nearest','wrap'))
    tg=np.maximum(at(tq,aa,q[:,1]),at(bL,aa,q[:,1])+.006); k_=ss(hb+.10,hb+.03,q[:,1]); k_=np.maximum(k_,.85*ss(.86,.80,q[:,1])) if fi.CFG.get('short_smooth') else k_; k_=k_*ss(.0,.02,np.abs(q[:,0])); f_=1+k_*((tg-LN*.005)/np.maximum(Rq,.02)-1); cx_,cz_=s_*lx(q[:,1]),lz(q[:,1]); q[:,0]=cx_+(q[:,0]-cx_)*f_; q[:,2]=cz_+(q[:,2]-cz_)*f_
if fi.CFG.get('short_smooth') and LN.any():   # 內裡一律收在外層裡面 6 公釐，不會戳出來變成深色碎塊
    nl=~LN&(np.abs(q[:,0])>.004); s_=np.where(q[:,0]>=0,1.,-1.); aa=np.arctan2(q[:,0]*s_-lx(q[:,1]),q[:,2]-lz(q[:,1])); Rq=np.hypot(q[:,0]*s_-lx(q[:,1]),q[:,2]-lz(q[:,1])); K3=lambda a,y:np.c_[a*.10,y]; tr=cKDTree(np.r_[K3(aa[nl]-2*np.pi,q[nl,1]),K3(aa[nl],q[nl,1]),K3(aa[nl]+2*np.pi,q[nl,1])]); _,ii=tr.query(K3(aa[LN],q[LN,1]),k=10); mn=np.tile(Rq[nl],3)[ii].min(1); k_=np.minimum(1,np.maximum(mn-.006,.01)/Rq[LN]); k_=np.where(q[LN,1]<.95,k_,1); c0=np.c_[s_[LN]*lx(q[LN,1]),lz(q[LN,1])]; t0=q[LN][:,[0,2]]; q[LN,0],q[LN,2]=(c0+(t0-c0)*k_[:,None]).T
print('位移 cm 最大',(np.linalg.norm(d,axis=1).max()*100).round(1),'平均',(np.linalg.norm(d,axis=1).mean()*100).round(1))
# 褲頭跟著腰走：上緣的綁定改抄身體表面最近處的權重，不然深彎或高踢時褲頭會離開後腰、看得到裡面
lo_=np.load(fi.f('lo')); ok_=(np.abs(lo_['p'][:,0])<.28)&(lo_['p'][:,1]>.9)&(lo_['p'][:,1]<1.12); LW=np.zeros((ok_.sum(),len(G['R']))); [np.add.at(LW,(np.arange(len(LW)),lo_['j'][ok_,i]),lo_['w'][ok_,i]) for i in range(4)]
dk,ik=cKDTree(lo_['p'][ok_]).query(q,k=24); kk=1/(dk+.004)**2; kk/=kk.sum(1)[:,None]; WN=np.zeros((len(q),len(G['R']))); [np.add.at(WN,(np.arange(len(q)),j[:,i]),w[:,i]) for i in range(4)]; mb=ss(.925,.985,r[:,1])[:,None]; WN=WN*(1-mb)+mb*np.einsum('vk,vkb->vb',kk,LW[ik])
if 'hem' in fi.CFG:   # 褲腳也跟著大腿皮膚走，抬腿時褲口才不會像硬殼一樣張開
    ok_=(lo_['p'][:,1]>.45)&(lo_['p'][:,1]<.9)&(np.abs(lo_['p'][:,0])<.26); LW=np.zeros((ok_.sum(),len(G['R']))); [np.add.at(LW,(np.arange(len(LW)),lo_['j'][ok_,i]),lo_['w'][ok_,i]) for i in range(4)]
    dk,ik=cKDTree(lo_['p'][ok_]*[1,1,1]).query(q,k=24); kk=1/(dk+.01)**2*(np.sign(lo_['p'][ok_][ik][...,0])==np.sign(q[:,0])[:,None])+1e-9; kk/=kk.sum(1)[:,None]; mb=ss(q[:,1].min()+.14,q[:,1].min()+.05,q[:,1])[:,None]; WN=WN*(1-mb)+mb*np.einsum('vk,vkb->vb',kk,LW[ik])
j=np.argsort(-WN,1)[:,:4]; w=np.take_along_axis(WN,j,1); w/=w.sum(1,keepdims=True); M=np.einsum('vk,vkij->vij',w,G['R'][j]); T=np.einsum('vk,vki->vi',w,G['t'][j])
P=np.einsum('vij,vj->vi',M,q)+T; N0=acc(A['NORMAL']).astype(float); nr=lambda X:(lambda f:np.stack([np.bincount(wl[I].ravel(),np.repeat(f[:,c],3),n_) for c in range(3)],1))(np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]])); u=lambda x:x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-12); n1,n2=u(nr(p))[wl],u(nr(P))[wl]; sg=np.sign((N0*n1).sum(1))[:,None]; N=u(N0+sg*(n2-n1))   # 只加上改版造成的角度差
if fi.CFG.get('short_smooth'): N=n2*np.where(sg==0,1,sg)   # 抹平過的褲子不能留舊皺褶的明暗
def put(i,a): a=np.ascontiguousarray(a,'<f4'); c=D['accessors'][i]; v=D['bufferViews'][c['bufferView']]; k=off+v.get('byteOffset',0)+c.get('byteOffset',0); assert c['count']*3==a.size and not v.get('byteStride'); raw[k:k+a.nbytes]=a.tobytes()
for i_,a_,t_ in ((A['JOINTS_0'],j,'u1'),(A['WEIGHTS_0'],w,'<f4')):
    c=D['accessors'][i_]; v=D['bufferViews'][c['bufferView']]; assert not v.get('byteStride') and c['componentType']==(5121 if t_=='u1' else 5126); x_=np.ascontiguousarray(a_,t_).tobytes(); k=off+v.get('byteOffset',0)+c.get('byteOffset',0); raw[k:k+len(x_)]=x_
put(A['POSITION'],P); put(A['NORMAL'],N); open(f'/tmp/w/site/{fi.K}.glb','wb').write(raw); np.savez(fi.f('shorts'),r=q,I=I)
