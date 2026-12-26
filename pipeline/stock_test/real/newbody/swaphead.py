"""把 fithead.py 貼好的臉型裝進組好的試看頁（頭、眼球、睫毛髮片一起動），脖子以下不變。
  python3 swaphead.py 代號 選手工作資料夾 輸入資料夾 輸出資料夾
輸入資料夾要是「套脖子（neck_all.sh）以前」的頁面裡那位選手的資料夾（有 <底稿>.glb）；選手工作資料夾要有 fithead.py 產生的 fit_ext.npz。
之後跑 neckfix.py（每位設定不變）做頭身比例和脖子。貼圖綁在頂點上（眼皮的圖黏在眼皮的頂點），會跟著走，不用重貼。
外來的臉型是最後的形狀，以前照片修的下顎、下巴（jaw、chin、chin_w）會被蓋掉。"""
import sys,os,json,struct,base64,shutil,numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
K,WK,IN,OUT=sys.argv[1:5]; S='t' if K in 'tha' else 'm'; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,'/tmp/bodies'); os.environ['FT']=K
if os.path.realpath(IN)==os.path.realpath(OUT): raise SystemExit('輸出不能跟輸入同一個資料夾')
if any(os.path.exists(os.path.join(IN,q,'.neck')) for q in('.','..')): raise SystemExit('這份頁面已經套過脖子，要用套脖子以前的那份')
import fighter as F; from glb import load
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
g=bytearray(open(f'{IN}/{S}.glb','rb').read()); D,acc=load(f'{IN}/{S}.glb'); off=28+struct.unpack('<I',g[12:16])[0]; sk=D['skins'][0]; nm=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]
ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); R=np.array([Ro.from_quat(F.REST[n]['g']).as_matrix() for n in nm]); J=np.array([F.REST[n]['h'] for n in nm]); t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@J[b] for b in range(len(nm))])
prim=lambda n:D['meshes'][[x for x in D['nodes'] if x.get('name')==n and 'mesh' in x][0]['mesh']]['primitives'][0]
rd=lambda n:{k:acc(i) for k,i in prim(n)['attributes'].items()}
def neutral(A): w=A['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); j=A['JOINTS_0']; M=np.einsum('vk,vkij->vij',w,R[j]); T=np.einsum('vk,vki->vi',w,t[j]); return np.linalg.solve(M,(A['POSITION']-T)[...,None])[...,0],M,T
def put(i,a): a=np.ascontiguousarray(a,'<f4'); A=D['accessors'][i]; o=off+D['bufferViews'][A['bufferView']].get('byteOffset',0)+A.get('byteOffset',0); assert A['count']*3==a.size; g[o:o+a.nbytes]=a.tobytes()
def normals(P,I): _,w=np.unique(P.round(6),axis=0,return_inverse=True); w=w.ravel(); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); q=np.zeros((w.max()+1,3)); [np.add.at(q,w[I[:,k]],f) for k in range(3)]; return (q/np.linalg.norm(q,axis=1,keepdims=True).clip(1e-15))[w]
HA=rd('Head'); P,M,T=neutral(HA); I=acc(prim('Head')['indices']).reshape(-1,3); xg=np.load(f'/tmp/bodies/xg_{K}.npy'); assert len(xg)==len(P),'xg_ 和頁面的頭對不上，重跑 newhead.py'
# 頭部座標 → 選手座標：直接從現成的頭量（只用跟著頭骨走的點）
up=(HA['WEIGHTS_0']*np.isin(HA['JOINTS_0'],[nm.index('Head')])).sum(1)>.999; up&=xg[:,1]>.22; X=np.c_[xg,np.ones(len(xg))]
for _ in range(4): A,*_r=np.linalg.lstsq(X[up],P[up],rcond=None); e=np.linalg.norm(X@A-P,axis=1); up&=e<=max(np.percentile(e[up],95),2e-5)
print('座標換算誤差 mm',(e[up].max()*1e3).round(3)); assert e[up].max()<1.5e-3
# 貼圖座標對頂點：外來臉型的網格 → 頁面的頭
fx=np.load(WK+'/fit_ext.npz'); uz=np.load(WK+'/uv.npz'); vT,vu=uz['T'].reshape(-1),uz['uv'].reshape(-1,2).astype(float); hu=HA['TEXCOORD_0'].astype(float)
best=min(((np.median(cKDTree(np.c_[q,1-r_] if fl else np.c_[q,r_]).query(hu)[0]),fl) for fl in(0,1) for q,r_ in[vu.T])); vu=np.c_[vu[:,0],1-vu[:,1]] if best[1] else vu; du,ii=cKDTree(vu).query(hu,k=6); old=fx['new']-fx['d']; c=np.linalg.norm(old[vT[ii]]-xg[:,None],axis=2)+100*(du>1e-4); vi=vT[ii[np.arange(len(hu)),c.argmin(1)]]; print('貼圖對點 最遠',du[:,0].max().round(6))
assert du[:,0].max()<2e-3
tgt=fx['new'][vi]; y,z=xg[:,1],xg[:,2]; _,wx=np.unique(np.round(P,6),axis=0,return_inverse=True); wx=wx.ravel()
# 脖子下緣貼著身體，不動；往上慢慢換成新的臉型
hf=np.fromfile(f'{IN}/hf_{S}.bin','<f4'); rim=P[hf<.5]; de=cKDTree(rim).query(P)[0]; a=ss(.012,.075,de); a=np.maximum(a,ss(.20,.225,y)*(z>-.02)*ss(.0,.02,de)); d=(tgt-xg)*a[:,None]
# 脖子和耳朵後面只要大方向：位移抹平，不然交接帶會鼓一塊
import scipy.sparse as sp
e_=np.r_[wx[I[:,[0,1]]],wx[I[:,[1,2]]],wx[I[:,[2,0]]]]; e_=e_[e_[:,0]!=e_[:,1]]; nw=wx.max()+1; L=sp.csr_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nw,nw)); L.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
f1=np.zeros(nw,int); f1[wx]=np.arange(len(wx)); dw=d[f1]; sm=(ss(.262,.235,y+.35*np.clip(z,0,.1))*(np.linalg.norm(d,axis=1)>=0))[f1]*(hf[f1]>=.5)
for _ in range(120): dw=dw+(sm[:,None])*(L@dw-dw)
d=dw[wx]
n0=normals(P,I); Q=P+d@A[:3]; dn=normals(Q,I)-n0; N0=np.linalg.solve(M,HA['NORMAL'][...,None].astype(float))[...,0]; N1=N0+dn; N1/=np.linalg.norm(N1,axis=1,keepdims=True).clip(1e-9)
a_=prim('Head')['attributes']; put(a_['POSITION'],np.einsum('vij,vj->vi',M,Q)+T); N1=np.einsum('vij,vj->vi',M,N1); put(a_['NORMAL'],N1/np.linalg.norm(N1,axis=1,keepdims=True))
tP=cKDTree(P); mv=Q-P
def carry(q,k=12): dd,j=tP.query(q,k=k); w=1/(dd+.0015)**2; w/=w.sum(1,keepdims=True); return q+(mv[j]*w[...,None]).sum(1)
for n in('Eye_L','Eye_R'):                                             # 眼球整顆跟著眼眶走，不變形
    q,Me,Te=neutral(rd(n)); c=q.mean(0); r=np.linalg.norm(P-c,axis=1); w=(r<.030)&(P[:,2]>c[2]); s=mv[w].mean(0); put(prim(n)['attributes']['POSITION'],np.einsum('vij,vj->vi',Me,q+s)+Te); print(n,'移動 mm',(s*1e3).round(1))
os.makedirs(OUT,exist_ok=True); [shutil.copy(f'{IN}/{f}',OUT) for f in os.listdir(IN) if os.path.isfile(f'{IN}/{f}')]; open(f'{OUT}/{S}.glb','wb').write(g)
c=json.load(open(f'{IN}/{S}_cards.json')) if os.path.exists(f'{IN}/{S}_cards.json') else None
if c: b=nm.index(c['bone'].replace(':','').replace('mixamorig','')); q=np.frombuffer(base64.b64decode(c['p']),'<f4').reshape(-1,3).astype(float); q=carry((q-t[b])@R[b]); c['p']=base64.b64encode((q@R[b].T+t[b]).astype('<f4').tobytes()).decode(); json.dump(c,open(f'{OUT}/{S}_cards.json','w'))
print('頭最多動 mm',(np.linalg.norm(mv,axis=1).max()*1e3).round(1),'下緣動 mm',(np.linalg.norm(mv[hf<.5],axis=1).max()*1e3).round(4))
