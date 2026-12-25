"""把照片做好的頭（bold.glb）裝到共用骨架上：python newhead.py 代號 → /tmp/w/site/代號.glb、代號_rest.json
頭的頂點排列每位選手都一樣，所以只換位置；脖子下緣慢慢接回底稿的脖子。設定在 body.json 的 base、sc、head。"""
import sys,os,json,struct,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H)
from glb import load
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
K=sys.argv[1]; C=json.load(open(H+'body.json'))[K]; B=C['base']; S='/tmp/w/site/'; BF=C.get('base_file',S+f'{B}.glb')
OLD={'t':'/tmp/tpk/tp/v3/bold.glb','m':'/mnt/project-files/fighters/makhachev_work/v2_hair/bold.glb'}[B]; OSC={'t':[.912,.929,.925],'m':[.94,.97,.95]}[B]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
D,acc=load(BF); O,oa=load(OLD); N,na=load(C['bold']); REST=json.load(open(S+f'{B}_rest.json'))
raw=bytearray(open(BF,'rb').read()); n0=struct.unpack('<I',raw[12:16])[0]; off=28+n0
sk=D['skins'][0]; names=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]; ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
R=np.array([Ro.from_quat(REST[n]['g']).as_matrix() for n in names]); os.environ['FT']=K; sys.path.insert(0,'/tmp/bodies'); import fighter as FTR; J=np.array([FTR.REST[n]['h'] for n in names]);   # 標準身體的關節位置
t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@J[b] for b in range(len(names))])
mesh=lambda D,a,n:(lambda A:({k:a(i) for k,i in A['attributes'].items()},A))(D['meshes'][[x for x in D['nodes'] if x.get('name')==n and 'mesh' in x][0]['mesh']]['primitives'][0])
def put(i,a):
    a=np.ascontiguousarray(a,'<f4'); A=D['accessors'][i]; v=D['bufferViews'][A['bufferView']]; o=off+v.get('byteOffset',0)+A.get('byteOffset',0); assert A['count']*3==a.size and not v.get('byteStride'); raw[o:o+a.nbytes]=a.tobytes()
def neutral(A):
    w=A['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); j=A['JOINTS_0']; M=np.einsum('vk,vkij->vij',w,R[j]); T=np.einsum('vk,vki->vi',w,t[j]); return np.linalg.solve(M,(A['POSITION']-T)[...,None])[...,0],M,T
HD,hp=mesh(D,acc,'Head'); r,M,T=neutral(HD); u=lambda A:A['TEXCOORD_0']
oS,_=mesh(O,oa,'Skin'); nS,np_=mesh(N,na,'Skin'); assert np.allclose(u(oS),u(nS),atol=1e-5)
# 同一個貼圖座標可能有兩點（接縫），再用位置分辨
hw=(HD['WEIGHTS_0']*np.isin(HD['JOINTS_0'],[names.index('Head')])).sum(1); d,i=cKDTree(u(oS)).query(u(HD),k=2); i=i[:,0]; assert d[:,0].max()<1e-3
X=np.c_[oS['POSITION'][i],np.ones(len(i))].astype(float); g=hw>.999; W=g.copy()
for _ in range(5): A_,*_r=np.linalg.lstsq(X[W],r[W],rcond=None); e=np.linalg.norm(X@A_-r,axis=1); W=g&(e<=np.percentile(e[g],90))
print('頭換算誤差 mm',(e[g]*1000).max().round(2),'倍率',np.linalg.norm(A_[:3],axis=1).round(4))
# 倍率：真人大小 × head ÷ 這位選手整體的縮放
k=C.get('head',1.)*np.array(OSC)/np.array(C['sc']); eye=np.array([0,.305,.0966,1.])@A_; f=lambda v:(np.c_[v,np.ones(len(v))]@A_-eye)*k+eye
JD=C['jaw']*np.load(H+f'jaw_{K}.npy') if C.get('jaw') and os.path.exists(H+f'jaw_{K}.npy') else 0.   # 下顎照照片輪廓修（jawfit.py）
LQ=np.load(json.load(open('/tmp/bodies/body.json')).get('_w','/home/user/w/')+{'h':'holloway','p':'poirier','a':'pereira'}[K]+'_n/base.npz')['lm'] if C.get('chin') else None
if C.get('chin'): Q_=nS['POSITION'][i].astype(float); yl,yc=LQ[57,1]-.003,LQ[8,1]; cw=ss(yl,yc+.004,Q_[:,1])*ss(yc-.055,yc-.02,Q_[:,1])*ss(-.005,.045,Q_[:,2])*ss(.085,.035,np.abs(Q_[:,0])); JD=JD+np.c_[0*cw,-C['chin']*cw,0*cw]; print('下巴加長 cm',C['chin']*100,'點數',(cw>.5).sum())   # 五官點對完照片後，下巴還差多少就補多少
if C.get('ear_from') or C.get('chin_w'):   # 耳朵借另一位選手的乾淨耳形（同一套頂點）；下巴前端加寬（比例）
    b_=lambda k_:np.load('/home/user/w/'+{'h':'holloway','p':'poirier','a':'pereira'}[k_]+'_n/base.npz'); bp=b_(K); Q_=nS['POSITION'][i].astype(float); vi=cKDTree(bp['v']).query(Q_)[1]
    if C.get('ear_from'):   # [借誰, 大小, 外張, 腫塊公尺]：bold.glb 的頂點排列每位都一樣，直接一對一換，不能用最近點去配
        F_=C['ear_from']; hS=mesh(*load(json.load(open(H+'body.json'))[F_[0]]['bold']),'Skin')[0]; assert np.allclose(u(hS),u(nS),atol=1e-4); ph=hS['POSITION'][i].astype(float); bh=b_(F_[0]); ew=(bh['ears'][cKDTree(bh['v']).query(ph)[1]]>.5)&(np.abs(ph[:,0])>.06); dE=np.zeros_like(Q_)
        for sg in(-1,1):
            I_=np.where(ew&(ph[:,0]*sg>0))[0]; O_=np.where(~ew&(ph[:,0]*sg>0))[0]; dr=cKDTree(ph[O_]).query(ph[I_])[0]; rg_=I_[dr<.004]; a_=ph[rg_]; c_=Q_[rg_]; ca,cc=a_.mean(0),c_.mean(0); s_=F_[1]*np.sqrt(((c_-cc)**2).sum()/((a_-ca)**2).sum()); T_=(ph[I_]-ca)*s_*np.array([F_[2],1,1])+cc
            c0=(T_[:,1:].min(0)+T_[:,1:].max(0))/2; h_=np.ptp(T_[:,1:],axis=0)/2; e2=(T_[:,1:]-c0)/h_; lump=np.zeros(len(T_))   # 餃子耳的腫塊：[高, 前後, 大小, 高度]，座標以耳朵一半為 1
            for y_,z_,r_,a__ in C.get('ear_lumps',[]): lump=np.maximum(lump,a__*np.exp(-(((e2[:,0]-y_)/r_)**2+((e2[:,1]-z_)/r_)**2)))
            T_[:,0]+=sg*lump*F_[3]*ss(1.0,.75,np.linalg.norm(e2,axis=1)); dE[I_]=(T_-Q_[I_])*ss(.0,.008,dr)[:,None]
        JD=JD+dE; print('換耳朵 點數',ew.sum(),'最多移動 cm',(np.linalg.norm(dE,axis=1).max()*100).round(2))
    if C.get('chin_w'):
        L_=bp['lm']; yl,yc=L_[57,1],L_[8,1]; x_=Q_[:,0]; w_=ss(yl+.004,yl-.012,Q_[:,1])*ss(yc-.03,yc-.008,Q_[:,1])*ss(.03,.07,Q_[:,2])*ss(.004,.022,np.abs(x_))*ss(.075,.040,np.abs(x_)); JD=JD+np.c_[np.sign(x_)*C['chin_w']*w_,0*w_,0*w_]
if C.get('lid'):   # 上眼皮往下蓋（公尺），只動上眼皮那一條
    from scipy.spatial import cKDTree as KT_
    LQ=np.load('/home/user/w/'+{'h':'holloway','p':'poirier','a':'pereira'}[K]+'_n/base.npz')['lm']; Q_=nS['POSITION'][i].astype(float); wl=np.zeros(len(Q_))
    for up,cn in(((37,38),(36,39)),((43,44),(42,45))): u_=LQ[list(up)]; c_=LQ[list(cn)].mean(0); wl=np.maximum(wl,ss(.0165,.004,np.abs(Q_[:,0]-u_[:,0].mean()))*ss(c_[1]+.0008,c_[1]+.0028,Q_[:,1])*ss(u_[:,1].mean()+.0085,u_[:,1].mean()+.0015,Q_[:,1])*(Q_[:,2]>u_[:,2].mean()-.018))
    JD=JD+np.c_[0*wl,-C['lid']*wl,.0002*wl]; print('上眼皮',(wl>.5).sum())
nv=f(nS['POSITION'][i].astype(float)+JD); np.save(f'/tmp/bodies/xg_{K}.npy',nS['POSITION'][i].astype(float)+JD); q=X[:,1]+0*r[:,1]   # GNM 高度：.06 脖子底、.18 下巴
y=X[:,1]; z=X[:,2]; lo=y[W].min(); s=y+.35*z   # 頭的切口是斜的：前面低、後面高
print('s 分布',np.percentile(s,[0,1,5,20]).round(4),'下巴',(.1838+.35*.1268))
# 離切口多遠：切口附近完全照底稿的脖子（喉嚨那塊皮和新身體都是照底稿接的），往上 6 公分慢慢換成本人的
Ih=acc(hp['indices']).reshape(-1,3); _,wx=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wx=wx.ravel(); ee=np.sort(np.r_[wx[Ih[:,[0,1]]],wx[Ih[:,[1,2]]],wx[Ih[:,[2,0]]]],1); eu,ec=np.unique(ee,axis=0,return_counts=True); ob=np.unique(eu[ec==1]); ob=np.where(np.isin(wx,ob)&((y<.16)|((y<.23)&(X[:,2]<.03))))[0]; de=cKDTree(X[ob,:3]).query(X[:,:3])[0]; print('切口點',len(ob),y[ob].min().round(3),y[ob].max().round(3))
a=np.where(y<.25,ss(.012,C.get('neck_blend',.07),de),1.)[:,None]; base=r-X@A_
# 後頸和兩側：新身體的皮膚往上鑽進頭的淡出區，照底稿的脖子做的，所以蓋得到的地方頭也要照底稿，兩層才不會互相戳出來
lp=np.load(f'/tmp/bodies/lo_{K}.npz')['p']; lp=lp[(lp[:,1]>1.5)&(np.abs(lp[:,0])<.09)]; dn=cKDTree(lp).query(r)[0]; bk=ss(.055,.02,X[:,2])*ss(.225,.205,y); a=a; print('後頸照底稿',(a[:,0]<.1).sum(),'新皮膚最高',lp[:,1].max().round(3))
d0=nv-r
if 'hem' in C: kn=ss(.01,-.02,z)*ss(.30,.265,y); _d,_i=cKDTree(X[:,:3]).query(X[:,:3],k=80); _w=np.exp(-_d**2/(2*.012**2))[...,None]; ds=(d0[_i]*_w).sum(1)/_w.sum(1); d0=d0*(1-kn[:,None])+ds*kn[:,None]   # 後頸的直條稜抹平
p=r+d0*a; print('脖子高度',r[:,1].min().round(3),r[a[:,0]<.02][:,1].max().round(3) if (a<.02).any() else None,'位移最大 cm',(np.linalg.norm(p-r,axis=1).max()*100).round(2))
# 脖子下緣貼到新身體的表面上（全圈），往上慢慢放開：以前下緣比身體外擴 3～6 公釐，側面看像翻起來的領子
from scipy import sparse as sp; import scipy.sparse.csgraph,scipy.sparse.linalg
lo_=np.load(f'/tmp/bodies/lo_{K}.npz'); bT=lo_['T']; bp=lo_['p'].astype(float); c_=bp[bT].mean(1); bT=bT[(c_[:,1]>1.42)&(np.abs(c_[:,0])<.17)]; bn=np.cross(bp[bT[:,1]]-bp[bT[:,0]],bp[bT[:,2]]-bp[bT[:,0]]); bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-12
bc_=np.array([(i_,j_,6-i_-j_) for i_ in range(7) for j_ in range(7-i_)])/6; S_=np.einsum('sk,tkc->tsc',bc_,bp[bT]).reshape(-1,3); Sn=np.repeat(lo_['n'][bT].mean(1),len(bc_),0); Sn/=np.linalg.norm(Sn,axis=1,keepdims=True)+1e-12
_,wn=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wn=wn.ravel(); nw=wn.max()+1; e_=np.r_[wn[Ih[:,[0,1]]],wn[Ih[:,[1,2]]],wn[Ih[:,[2,0]]]]; e_=e_[e_[:,0]!=e_[:,1]]; AL=sp.csr_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nw,nw)); AL.data[:]=1; AL=sp.diags(1/np.maximum(np.asarray(AL.sum(1)).ravel(),1))@AL
fi_=np.zeros(nw,int); fi_[wn]=np.arange(len(wn)); q0=p[fi_].copy(); q=q0.copy(); ed_=np.zeros(nw,bool); ed_[wn[ob]]=1; hop=np.full(nw,99); hop[ed_]=0; fr_=ed_.copy()
ln=np.linalg.norm(q0[e_[:,0]]-q0[e_[:,1]],axis=1); gd=sp.csgraph.dijkstra(sp.csr_matrix((np.r_[ln,ln]/2,(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nw,nw)).minimum(1),indices=np.where(ed_)[0],min_only=True) if 0 else de[fi_]
kd=cKDTree(S_); up_=FTR.top(q0); zf_=ss(.02,.06,q0[:,2]); full=np.where(zf_>0,(1-zf_)*ss(.001,-.004,up_)+zf_*ss(-.004,-.016,up_),ss(.001,-.004,up_))*(gd<.075); tgt=np.zeros((nw,3)); 
s_=np.where(full>0)[0]; dd,ii=kd.query(q0[s_]); v_=S_[ii]+Sn[ii]*.0006-q0[s_]; far=np.linalg.norm(v_,axis=1)>.035; full[s_[far]]=0; tgt[s_]=v_
w0=full[:,None]; D_=tgt*w0; W_=w0.copy()
for _ in range(25): D_=np.where(w0>.98,tgt,AL@D_); W_=np.where(w0>.98,1,AL@W_)
rel=ss(.030+.02*ss(.02,.07,q0[:,2]),0,up_)[:,None]*ss(.11,.085,gd)[:,None]; dq=D_/np.maximum(W_,1e-3)*rel*(W_>1e-3)
for _ in range(6): dq=np.where(w0>.98,dq,.5*dq+.5*(AL@dq))
print('下緣貼身體 點',len(s_),'太遠',far.sum(),'移動 mm 中位/最大',np.round(np.percentile(np.linalg.norm(v_[~far],axis=1),[50,100])*1000,1)); p=p+dq[wn]
# 下緣的權重、法線也照新身體，往上均勻換回頭自己的：兩層用同一組權重，轉頭時不會分開（以前靠每格把身體貼到舊脖子上，所以會翹邊）
nx=json.load(open(S+f'nb_{K}.json')); nr=open(S+f'nb_{K}.bin','rb').read(); ga=lambda k_,ty,c: np.frombuffer(nr,ty,nx[k_][1],nx[k_][0]).reshape(-1,c); bw_=np.zeros((len(bp),58)); [np.add.at(bw_,(np.arange(len(bp)),ga('j','u1',4)[:,c]),ga('w','<f4',4)[:,c]) for c in range(4)]; bw_=bw_[:,:52]; bw_/=bw_.sum(1,keepdims=True)
Sw=np.einsum('sk,tkb->tsb',bc_,bw_[bT]).reshape(-1,52); q=p[fi_]; dd,ii=kd.query(q); HW=np.zeros((len(p),52)); [np.add.at(HW,(np.arange(len(p)),HD['JOINTS_0'][:,c].astype(int)),HD['WEIGHTS_0'][:,c].astype(float)) for c in range(4)]; HW=HW[fi_]; HW/=HW.sum(1,keepdims=True)
low=full>.5; near=low&(dd<.004); fix=near|(gd>.085)|(X[fi_,1]>.21); Wh=np.where(near[:,None],Sw[ii],HW); frv=np.where(~fix)[0]; Ls=(sp.identity(nw)-AL).tocsr(); Wh[frv]=scipy.sparse.linalg.splu(Ls[frv][:,frv].tocsc()).solve(-(Ls[frv][:,fix]@Wh[fix])); Wh=np.maximum(Wh,0); Wh/=Wh.sum(1,keepdims=True); print('頭的權重 照身體',near.sum(),'內插',len(frv))
j4=np.argsort(-Wh,1)[:,:4]; w4=np.take_along_axis(Wh,j4,1); w4=np.maximum(w4-np.sort(Wh,1)[:,-5:-4],0); w4/=w4.sum(1,keepdims=True); j4,w4=j4[wn],w4[wn]
def putr(i_,a): A2=D['accessors'][i_]; o_=off+D['bufferViews'][A2['bufferView']].get('byteOffset',0)+A2.get('byteOffset',0); assert A2['count']*4*a.itemsize==a.nbytes,(A2,a.dtype); raw[o_:o_+a.nbytes]=a.tobytes()
jt={5121:'u1',5123:'<u2'}[D['accessors'][hp['attributes']['JOINTS_0']]['componentType']]; putr(hp['attributes']['JOINTS_0'],np.ascontiguousarray(j4.astype(jt))); putr(hp['attributes']['WEIGHTS_0'],np.ascontiguousarray(w4.astype('<f4'))); M=np.einsum('vk,vkij->vij',w4,R[j4]); T=np.einsum('vk,vki->vi',w4,t[j4])
Nb=np.einsum('vij,vj->vi',M,Sn[ii][wn]); kn=(ss(.02,-.01,up_)*(gd<.085)*(dd<.02))[wn][:,None]; hf=ss(.0,.014,gd)[wn]; np.save(H+f'{K}_hf.npy',hf.astype('<f4'))
I=acc(hp['indices']).reshape(-1,3); P=np.einsum('vij,vj->vi',M,p)+T
_,wl=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wl=wl.ravel(); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); o=np.zeros((wl.max()+1,3)); [np.add.at(o,wl[I[:,c]],fn) for c in range(3)]; nn=o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12); nn=nn[wl]; ref=HD['NORMAL']; w=(1-a)*(1-np.clip(np.linalg.norm(dq[wn],axis=1)/.001,0,1))[:,None]; nn=nn*(1-w)+ref*w; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; nn=nn*(1-kn)+Nb*kn; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
put(hp['attributes']['POSITION'],P); put(hp['attributes']['NORMAL'],nn)
for E in('Eye_L','Eye_R'):
    a0,ap=mesh(D,acc,E); e1,_=mesh(N,na,E); assert np.allclose(u(a0),u(e1),atol=1e-4) or cKDTree(u(e1)).query(u(a0))[0].max()<1e-3; _,M1,T1=neutral(a0); ii=np.arange(len(u(a0))) if np.allclose(u(a0),u(e1),atol=1e-4) else cKDTree(u(e1)).query(u(a0))[1]; put(ap['attributes']['POSITION'],np.einsum('vij,vj->vi',M1,f(e1['POSITION'][ii].astype(float)))+T1)
SH,sp_=mesh(D,acc,'Shorts'); rs,Ms,Ts=neutral(SH); print('短褲高度',np.percentile(rs[:,1],[0,5,95,100]).round(3))
bf=H+f'bare_{K}.npz'
if 'hem' in C or 'waist' in C: BV=np.load(bf if os.path.exists(bf) else H+f'bare_{B}.npz')['v'].astype(float); BV=BV[np.abs(BV[:,0])<.30]
def lathe(ax,h0,h1,leg):   # 光身體在（高度，角度）的半徑表，抹平後內插：褲子才不會皺
    from scipy import ndimage as nd
    v=BV[(BV[:,1]>h0-.02)&(BV[:,1]<h1+.02)].copy(); v[:,0]=np.abs(v[:,0]) if leg else v[:,0]; cx,cz=ax(v[:,1]); a=np.arctan2(v[:,0]-cx,v[:,2]-cz); r=np.hypot(v[:,0]-cx,v[:,2]-cz); na,nh=48,int((h1-h0)/.01)+1; ga=np.linspace(-np.pi,np.pi,na,False); gh=np.linspace(h0,h1,nh); tr_=cKDTree(np.c_[np.r_[a-2*np.pi,a,a+2*np.pi]*.12,np.tile(v[:,1],3)]); HH,AA=np.meshgrid(gh,ga,indexing='ij'); q=tr_.query(np.c_[AA.ravel()*.12,HH.ravel()],k=24)[1]; g=np.median(np.tile(r,3)[q],1).reshape(nh,na); g=nd.gaussian_filter(g,(1.5,1.5),mode=('nearest','wrap')); g=np.c_[g[:,-2:],g,g[:,:2]]
    return lambda a,h:nd.map_coordinates(g,[np.interp(h,gh,np.arange(nh)),(a+np.pi)/(2*np.pi)*na+2],order=1,mode='nearest')
r0=rs.copy(); HI=(1.049 if B=='t' else 1.036)+(FTR.DY if 'hem' in FTR.CFG else 0)   # 照片流程的三位：褲頭高度用標準身體的新座標
if 'hem' in C:   # 褲管收短：褲腳往上 13 公分以內等比例收到 hem（照片量的，中性身高、未縮放）
    y0=C['hem']+.13; k_=(y0-C['hem'])/(y0-np.percentile(rs[:,1],1)); rs[:,1]=np.where(rs[:,1]<y0,y0-(y0-rs[:,1])*k_,rs[:,1])
    # 褲管橫向跟著新高度的大腿粗細走（每條腿自己的軸），不然收短後比大腿還細
    hp_,kn_=REST['LeftUpLeg']['h'],REST['LeftLeg']['h']; ax2=lambda h_:(np.interp(h_,[kn_[1],hp_[1]],[kn_[0],hp_[0]]),np.interp(h_,[kn_[1],hp_[1]],[kn_[2],hp_[2]])); L_=lathe(ax2,.45,1.0,1)
    dn_=np.where(rs[:,1]<(.99 if C.get('tight') else y0))[0]; sd_=np.where(r0[dn_,0]>=0,1.,-1.); h1=rs[dn_,1]; x0,z0=ax2(r0[dn_,1]); x1,z1=ax2(h1); a0_=np.arctan2(r0[dn_,0]*sd_-x0,r0[dn_,2]-z0); r0_=np.hypot(r0[dn_,0]*sd_-x0,r0[dn_,2]-z0)
    dr=L_(a0_,h1)-L_(a0_,r0[dn_,1]); cl=r0_+dr-L_(a0_,h1); mi_=np.maximum(ss(.80,.76,h1),ss(.0,.05,np.abs(r0[dn_,0]))); dr=np.minimum(dr,.045)*mi_; tg_=C.get('tight',0); dr=(dr-np.maximum(cl-(.007 if tg_ else .014),0)*(.88 if tg_ else .75))*(ss(.99,.91,h1) if tg_ else ss(y0,y0-.05,h1)); dr=dr+np.minimum(np.maximum(.008-(r0_+dr-L_(a0_,h1)),0),.02)*ss(y0,y0-.03,h1)*mi_; rs[dn_,0]=(x1-x0+r0[dn_,0]*sd_+np.sin(a0_)*dr).clip(.001,None)*sd_; rs[dn_,2]=r0[dn_,2]+z1-z0+np.cos(a0_)*dr; print('褲管橫向 cm',(dr*100).min().round(1),(dr*100).max().round(1))
if 'waist' in C:   # 腰頭拉高到 waist：上半等比例往上，橫向跟著那個高度的身體粗細走，權重換成那裡的皮膚（彎腰才不會戳出來）
    y1=.95; rs[:,1]=np.where(rs[:,1]>y1,y1+(rs[:,1]-y1)*(C['waist']-y1)/(HI-y1),rs[:,1]); up=np.where(rs[:,1]>y1+.005)[0]
    ax3=lambda h_:(0*h_,0*h_+cz_); cz_=np.median(BV[(BV[:,1]>.98)&(BV[:,1]<1.15)&(np.abs(BV[:,0])<.25)][:,2]); L_=lathe(ax3,.92,1.25,0); a_=np.arctan2(r0[up,0],r0[up,2]-cz_); dr=(L_(a_,rs[up,1])-L_(a_,r0[up,1]))*ss(y1,y1+.05,rs[up,1]); dr=dr-.002*ss(y1+.03,y1+.07,rs[up,1]); rs[up,0]+=np.sin(a_)*dr; rs[up,2]+=np.cos(a_)*dr; print('腰頭橫向移動 cm',(dr*100).min().round(1),(dr*100).max().round(1))
    lo=np.load(H+f'lo_{B}.npz'); b_=(np.abs(lo['p'][:,0])<.26)&(lo['p'][:,1]>1.0)&(lo['p'][:,1]<1.25); lj,lw=lo['j'][b_],lo['w'][b_]; d_,q_=cKDTree(lo['p'][b_]).query(rs[up],k=6); w_=1/(d_+.004)**2; w_/=w_.sum(1,keepdims=True); WB=np.zeros((len(up),len(names))); [np.add.at(WB,(np.arange(len(up)),lj[q_[:,a],b]),w_[:,a]*lw[q_[:,a],b]) for a in range(6) for b in range(4)]
    hb_=np.arange(1.0,1.25,.01); WH=np.zeros((len(hb_),len(names)))   # 同一個高度整圈用同一組權重，腰頭才是一個完整的環，不會皺
    for i_,h_ in enumerate(hb_): g_=np.exp(-((lo['p'][b_][:,1]-h_)/.012)**2); [np.add.at(WH[i_],lj[:,b],g_*lw[:,b]) for b in range(4)]
    WH/=WH.sum(1,keepdims=True); f0=np.clip((rs[up,1]-1.0)/.01,0,len(hb_)-1.001); i0=f0.astype(int); WB=WH[i0]*(1-(f0-i0))[:,None]+WH[i0+1]*(f0-i0)[:,None]
    WS=np.zeros((len(rs),len(names))); [np.add.at(WS,(np.arange(len(rs)),SH['JOINTS_0'][:,b].astype(int)),SH['WEIGHTS_0'][:,b].astype(float)) for b in range(4)]; WS/=WS.sum(1,keepdims=True); f_=ss(1.0,1.05,rs[up,1])[:,None]; WS[up]=WS[up]*(1-f_)+WB*f_
    j4=np.argsort(-WS,1)[:,:4]; w4=np.take_along_axis(WS,j4,1); w4=np.maximum(w4-np.sort(WS,1)[:,-5:-4],0); w4/=w4.sum(1,keepdims=True)
    def putr(i,a): A=D['accessors'][i]; o=off+D['bufferViews'][A['bufferView']].get('byteOffset',0)+A.get('byteOffset',0); assert A['count']*4*a.itemsize==a.nbytes; raw[o:o+a.nbytes]=a.tobytes()
    putr(sp_['attributes']['JOINTS_0'],np.ascontiguousarray(j4.astype('u1'))); putr(sp_['attributes']['WEIGHTS_0'],np.ascontiguousarray(w4.astype('<f4'))); Ms=np.einsum('vk,vkij->vij',w4,R[j4]); Ts=np.einsum('vk,vki->vi',w4,t[j4])
put(sp_['attributes']['POSITION'],np.einsum('vij,vj->vi',Ms,rs)+Ts)
if C.get('tight'):   # 緊身褲：底稿寬褲的皺摺和褲襠凸起抹平，褲腳和腰頭的邊不動
    from scipy import sparse as sp
    Is=acc(sp_['indices']).reshape(-1,3); _,ws=np.unique(np.round(rs,5),axis=0,return_inverse=True); ws=ws.ravel(); n_=ws.max()+1; e_=np.r_[ws[Is[:,[0,1]]],ws[Is[:,[1,2]]],ws[Is[:,[2,0]]]]; e_=e_[e_[:,0]!=e_[:,1]]; A2=sp.csr_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(n_,n_)); A2.data[:]=1; A2=sp.diags(1/np.maximum(np.asarray(A2.sum(1)).ravel(),1))@A2
    q_=np.zeros((n_,3)); q_[ws]=rs; yb=q_[:,1]; f_=(ss(yb.min()+.004,yb.min()+.02,yb)*ss(yb.max()-.004,yb.max()-.02,yb))[:,None]
    for _ in range(C.get('tight')*20): q_=q_+.6*f_*(A2@q_-q_); q_=q_-.61*f_*(A2@q_-q_)*.93
    q0_=np.zeros((n_,3)); q0_[ws]=rs; fq=np.cross(q_[ws[Is[:,1]]]-q_[ws[Is[:,0]]],q_[ws[Is[:,2]]]-q_[ws[Is[:,0]]]); nq=np.zeros((n_,3)); [np.add.at(nq,ws[Is[:,k]],fq) for k in range(3)]; nq/=np.linalg.norm(nq,axis=1,keepdims=True)+1e-12; q_=q0_+nq*((q_-q0_)*nq).sum(1,keepdims=True)   # 只沿厚度方向動，貼圖（腰牌的字）才不會歪
    rs=q_[ws]; put(sp_['attributes']['POSITION'],np.einsum('vij,vj->vi',Ms,rs)+Ts)
if C.get('tight'):   # 緊身褲：褲腳那一圈抹順，權重換成底下皮膚的（抬腿時才不會跟大腿分開、外翻）
    rg=yb<yb.min()+.006; e2=e_[rg[e_[:,0]]&rg[e_[:,1]]]; A3=sp.csr_matrix((np.ones(len(e2)*2),(np.r_[e2[:,0],e2[:,1]],np.r_[e2[:,1],e2[:,0]])),(n_,n_)); A3.data[:]=1; g3=np.asarray(A3.sum(1)).ravel(); A3=sp.diags(1/np.maximum(g3,1))@A3; o3=(g3>0)[:,None]
    for _ in range(12): q_=q_+.5*o3*(A3@q_-q_); q_=q_-.5*o3*(A3@q_-q_)*.9
    rs=q_[ws]; z1=np.load(H+'n1.npz'); N1=[str(x) for x in z1['names']]; W1_=np.load(H+f'n2_{K}.npz')['W3']; bv=np.load(H+f'bare_{K}.npz')['v']; sl=np.where((bv[:,1]>.6)&(bv[:,1]<1.12)&(np.abs(bv[:,0])<.30))[0]; d_,k_=cKDTree(bv[sl]).query(rs,k=40); w_=np.exp(-(d_-d_[:,:1])/.012); w_/=w_.sum(1,keepdims=True); WT=(W1_[sl][k_]*w_[...,None]).sum(1); WN=np.zeros((len(rs),len(names))); WN[:,[names.index(x) for x in N1]]=WT
    WC=np.zeros((len(rs),len(names))); ja,wa=(j4,w4) if 'waist' in C else (SH['JOINTS_0'].astype(int),SH['WEIGHTS_0'].astype(float)); [np.add.at(WC,(np.arange(len(rs)),ja[:,b]),wa[:,b]) for b in range(4)]; f_=(.8*ss(C['hem']+.10,C['hem']+.02,rs[:,1]))[:,None]; WC=WC*(1-f_)+WN/WN.sum(1,keepdims=True)*f_
    j4=np.argsort(-WC,1)[:,:4]; w4=np.take_along_axis(WC,j4,1); w4=np.maximum(w4-np.sort(WC,1)[:,-5:-4],0); w4/=w4.sum(1,keepdims=True); putr(sp_['attributes']['JOINTS_0'],np.ascontiguousarray(j4.astype('u1'))); putr(sp_['attributes']['WEIGHTS_0'],np.ascontiguousarray(w4.astype('<f4'))); Ms=np.einsum('vk,vkij->vij',w4,R[j4]); Ts=np.einsum('vk,vki->vi',w4,t[j4]); put(sp_['attributes']['POSITION'],np.einsum('vij,vj->vi',Ms,rs)+Ts)
# 褲子是內外兩層，內層有些地方貼太近會戳到外面（深色褲看不出來，淺色褲是一顆顆黑點）：內層往裡推 6 公釐，褲腳和腰頭不動
if C.get('hem'):
    Is=acc(sp_['indices']).reshape(-1,3); _,ws=np.unique(np.round(rs,5),axis=0,return_inverse=True); ws=ws.ravel(); fs=np.cross(rs[Is[:,1]]-rs[Is[:,0]],rs[Is[:,2]]-rs[Is[:,0]]); ns=np.zeros((ws.max()+1,3)); [np.add.at(ns,ws[Is[:,k]],fs) for k in range(3)]; ns=(ns/(np.linalg.norm(ns,axis=1,keepdims=True)+1e-12))[ws]
    t_=cKDTree(rs); nbr=t_.query(rs,k=24)[1]; dl=((rs[nbr]-rs[:,None])*ns[:,None]).sum(-1); op=((ns[nbr]*ns[:,None]).sum(-1)<-.3); behind=np.where(op,dl,np.nan)   # 對面那一層
    ax_=np.where(rs[:,1]>.88,0,np.sign(rs[:,0])*np.interp(rs[:,1],[.55,.88],[.115,.10])); cz=np.interp(rs[:,1],np.linspace(max(.6,C['hem']),1.04,12),[np.median(rs[np.abs(rs[:,1]-q)<.03][:,2]) for q in np.linspace(max(.6,C['hem']),1.04,12)]); rad=np.c_[rs[:,0]-ax_,0*rs[:,0],rs[:,2]-cz]; rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9
    inn=((ns*rad).sum(1)<0)&op.any(1); lo_,hi_=np.percentile(rs[:,1],[.5,99.5]); k=inn*ss(lo_+.004,lo_+.02,rs[:,1])*ss(hi_-.004,hi_-.02,rs[:,1]); print('短褲內層',inn.mean().round(2)); rs=rs+ns*(.006*k)[:,None]; put(sp_['attributes']['POSITION'],np.einsum('vij,vj->vi',Ms,rs)+Ts)
# 褲子改過形狀，法線要重算（三角形正反混雜，先照原本的法線翻成同一面）
if C.get('hem'):
    Pn=np.einsum('vij,vj->vi',Ms,rs)+Ts; N0=SH['NORMAL'].astype(float); fs=np.cross(Pn[Is[:,1]]-Pn[Is[:,0]],Pn[Is[:,2]]-Pn[Is[:,0]]); fs*=np.where((fs*N0[Is].sum(1)).sum(1)<0,-1,1)[:,None]; lay=(N0*np.einsum('vij,vj->vi',Ms,ns)).sum(1)>0; _,wq=np.unique(np.c_[np.round(rs,5),lay],axis=0,return_inverse=True); wq=wq.ravel(); nn_=np.zeros((wq.max()+1,3)); [np.add.at(nn_,wq[Is[:,k]],fs) for k in range(3)]; nn_=nn_[wq]; l_=np.linalg.norm(nn_,axis=1,keepdims=True); put(sp_['attributes']['NORMAL'],np.where(l_>1e-10,nn_/np.maximum(l_,1e-12),N0))
# 毛束（底稿那位的瀏海）縮成一點，不畫
a0,ap=mesh(D,acc,'Tufts'); put(ap['attributes']['POSITION'],np.tile(P[np.argmax(P[:,1])]-[0,.05,0],(len(a0['POSITION']),1)))
js=json.loads(bytes(raw[20:20+n0]))
for m in js['meshes']:
    for pr in m['primitives']:
        i_=pr['attributes']['POSITION']; Q=load.__globals__['np'] ; v=js['bufferViews'][js['accessors'][i_]['bufferView']]; o_=off+v.get('byteOffset',0)+js['accessors'][i_].get('byteOffset',0); q_=np.frombuffer(bytes(raw[o_:o_+js['accessors'][i_]['count']*12]),'<f4').reshape(-1,3); js['accessors'][i_].update(min=q_.min(0).tolist(),max=q_.max(0).tolist())
j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); bd=bytes(raw[off:]); open(S+K+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bd))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bd),0x004E4942)+bd); json.dump(REST,open(S+f'{K}_rest.json','w')); print('頭頂 y',p[:,1].max().round(4),'原本',r[:,1].max().round(4))
