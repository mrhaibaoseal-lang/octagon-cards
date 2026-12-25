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
nv=f(nS['POSITION'][i].astype(float)); np.save(f'/tmp/bodies/xg_{K}.npy',nS['POSITION'][i].astype(float)); q=X[:,1]+0*r[:,1]   # GNM 高度：.06 脖子底、.18 下巴
y=X[:,1]; z=X[:,2]; lo=y[W].min(); s=y+.35*z   # 頭的切口是斜的：前面低、後面高
print('s 分布',np.percentile(s,[0,1,5,20]).round(4),'下巴',(.1838+.35*.1268))
# 離切口多遠：切口附近完全照底稿的脖子（喉嚨那塊皮和新身體都是照底稿接的），往上 6 公分慢慢換成本人的
Ih=acc(hp['indices']).reshape(-1,3); _,wx=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wx=wx.ravel(); ee=np.sort(np.r_[wx[Ih[:,[0,1]]],wx[Ih[:,[1,2]]],wx[Ih[:,[2,0]]]],1); eu,ec=np.unique(ee,axis=0,return_counts=True); ob=np.unique(eu[ec==1]); ob=np.where(np.isin(wx,ob)&((y<.16)|((y<.23)&(X[:,2]<.03))))[0]; de=cKDTree(X[ob,:3]).query(X[:,:3])[0]; print('切口點',len(ob),y[ob].min().round(3),y[ob].max().round(3))
a=np.where(y<.25,ss(.012,C.get('neck_blend',.07),de),1.)[:,None]; base=r-X@A_
# 後頸和兩側：新身體的皮膚往上鑽進頭的淡出區，照底稿的脖子做的，所以蓋得到的地方頭也要照底稿，兩層才不會互相戳出來
lp=np.load(f'/tmp/bodies/lo_{K}.npz')['p']; lp=lp[(lp[:,1]>1.5)&(np.abs(lp[:,0])<.09)]; dn=cKDTree(lp).query(r)[0]; bk=ss(.055,.02,X[:,2])*ss(.225,.205,y); a=a; print('後頸照底稿',(a[:,0]<.1).sum(),'新皮膚最高',lp[:,1].max().round(3))
d0=nv-r; p=r+d0*a; print('脖子高度',r[:,1].min().round(3),r[a[:,0]<.02][:,1].max().round(3) if (a<.02).any() else None,'位移最大 cm',(np.linalg.norm(p-r,axis=1).max()*100).round(2))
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
Nb=np.einsum('vij,vj->vi',M,Sn[ii][wn]); kn=(ss(.02,-.01,up_)*(gd<.085)*(dd<.02))[wn][:,None]; hf=ss(.0,.014,gd)[wn]; np.save(f'/tmp/nh/{K}_hf.npy',hf.astype('<f4'))
I=acc(hp['indices']).reshape(-1,3); P=np.einsum('vij,vj->vi',M,p)+T
_,wl=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wl=wl.ravel(); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); o=np.zeros((wl.max()+1,3)); [np.add.at(o,wl[I[:,c]],fn) for c in range(3)]; nn=o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12); nn=nn[wl]; ref=HD['NORMAL']; w=(1-a)*(1-np.clip(np.linalg.norm(dq[wn],axis=1)/.001,0,1))[:,None]; nn=nn*(1-w)+ref*w; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; nn=nn*(1-kn)+Nb*kn; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
put(hp['attributes']['POSITION'],P); put(hp['attributes']['NORMAL'],nn)
for E in('Eye_L','Eye_R'):
    a0,ap=mesh(D,acc,E); e1,_=mesh(N,na,E); assert np.allclose(u(a0),u(e1),atol=1e-4) or cKDTree(u(e1)).query(u(a0))[0].max()<1e-3; _,M1,T1=neutral(a0); ii=np.arange(len(u(a0))) if np.allclose(u(a0),u(e1),atol=1e-4) else cKDTree(u(e1)).query(u(a0))[1]; put(ap['attributes']['POSITION'],np.einsum('vij,vj->vi',M1,f(e1['POSITION'][ii].astype(float)))+T1)
# 毛束（底稿那位的瀏海）縮成一點，不畫
a0,ap=mesh(D,acc,'Tufts'); put(ap['attributes']['POSITION'],np.tile(P[np.argmax(P[:,1])]-[0,.05,0],(len(a0['POSITION']),1)))
js=json.loads(bytes(raw[20:20+n0]))
for m in js['meshes']:
    for pr in m['primitives']:
        i_=pr['attributes']['POSITION']; Q=load.__globals__['np'] ; v=js['bufferViews'][js['accessors'][i_]['bufferView']]; o_=off+v.get('byteOffset',0)+js['accessors'][i_].get('byteOffset',0); q_=np.frombuffer(bytes(raw[o_:o_+js['accessors'][i_]['count']*12]),'<f4').reshape(-1,3); js['accessors'][i_].update(min=q_.min(0).tolist(),max=q_.max(0).tolist())
j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); bd=bytes(raw[off:]); open(S+K+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bd))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bd),0x004E4942)+bd); json.dump(REST,open(S+f'{K}_rest.json','w')); print('頭頂 y',p[:,1].max().round(4),'原本',r[:,1].max().round(4))
