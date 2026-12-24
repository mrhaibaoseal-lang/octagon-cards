"""把照片做好的頭（bold.glb）裝到共用骨架上：python newhead.py 代號 → /tmp/w/site/代號.glb、代號_rest.json
頭的頂點排列每位選手都一樣，所以只換位置；脖子下緣慢慢接回底稿的脖子。設定在 body.json 的 base、sc、head。"""
import sys,os,json,struct,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H)
from glb import load
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
K=sys.argv[1]; C=json.load(open(H+'body.json'))[K]; B=C['base']; S='/tmp/w/site/'; BF=C.get('base_file',S+f'{B}.glb')
OLD={'t':'/tmp/tpx/tp/v3/bold.glb','m':'/mnt/project-files/fighters/makhachev_work/v2_hair/bold.glb'}[B]; OSC={'t':[.912,.929,.925],'m':[.94,.97,.95]}[B]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
D,acc=load(BF); O,oa=load(OLD); N,na=load(C['bold']); REST=json.load(open(S+f'{B}_rest.json'))
raw=bytearray(open(BF,'rb').read()); n0=struct.unpack('<I',raw[12:16])[0]; off=28+n0
sk=D['skins'][0]; names=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]; ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
R=np.array([Ro.from_quat(REST[n]['g']).as_matrix() for n in names]); J=np.array([REST[n]['h'] for n in names]); t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@J[b] for b in range(len(names))])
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
nv=f(nS['POSITION'][i].astype(float)); q=X[:,1]+0*r[:,1]   # GNM 高度：.06 脖子底、.18 下巴
y=X[:,1]; z=X[:,2]; lo=y[W].min(); s=y+.35*z   # 頭的切口是斜的：前面低、後面高
print('s 分布',np.percentile(s,[0,1,5,20]).round(4),'下巴',(.1838+.35*.1268))
# 離切口多遠：切口附近完全照底稿的脖子（喉嚨那塊皮和新身體都是照底稿接的），往上 6 公分慢慢換成本人的
Ih=acc(hp['indices']).reshape(-1,3); _,wx=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wx=wx.ravel(); ee=np.sort(np.r_[wx[Ih[:,[0,1]]],wx[Ih[:,[1,2]]],wx[Ih[:,[2,0]]]],1); eu,ec=np.unique(ee,axis=0,return_counts=True); ob=np.unique(eu[ec==1]); ob=np.where(np.isin(wx,ob)&(y<.16))[0]; de=cKDTree(X[ob,:3]).query(X[:,:3])[0]; print('切口點',len(ob),y[ob].min().round(3),y[ob].max().round(3))
a=np.where(y<.25,ss(.012,C.get('neck_blend',.07),de),1.)[:,None]; base=r-X@A_
# 後頸和兩側：新身體的皮膚往上鑽進頭的淡出區，照底稿的脖子做的，所以蓋得到的地方頭也要照底稿，兩層才不會互相戳出來
lp=np.load(f'/tmp/bodies/lo_{K}.npz')['p']; lp=lp[(lp[:,1]>1.5)&(np.abs(lp[:,0])<.09)]; dn=cKDTree(lp).query(r)[0]; bk=ss(.055,.02,X[:,2])*ss(.225,.205,y); a=np.minimum(a[:,0],1-bk*(1-ss(.006,.045,dn)))[:,None]; print('後頸照底稿',(a[:,0]<.1).sum(),'新皮膚最高',lp[:,1].max().round(3))
d0=nv-r; p=r+d0*a; print('脖子高度',r[:,1].min().round(3),r[a[:,0]<.02][:,1].max().round(3) if (a<.02).any() else None,'位移最大 cm',(np.linalg.norm(p-r,axis=1).max()*100).round(2))
I=acc(hp['indices']).reshape(-1,3); P=np.einsum('vij,vj->vi',M,p)+T
_,wl=np.unique(np.round(X[:,:3],6),axis=0,return_inverse=True); wl=wl.ravel(); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); o=np.zeros((wl.max()+1,3)); [np.add.at(o,wl[I[:,c]],fn) for c in range(3)]; nn=o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12); nn=nn[wl]; ref=HD['NORMAL']; w=(1-a)*1.; nn=nn*(1-w)+ref*w; nn/=np.linalg.norm(nn,axis=1,keepdims=True)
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
