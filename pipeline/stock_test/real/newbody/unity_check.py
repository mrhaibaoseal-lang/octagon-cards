"""驗收 Unity 模型檔：只用輸出的 GLB 和真正的 C# 程式算出變形，跟試看頁逐點比。
先建好 rig_check：dotnet build -c Release -o /tmp/rigbin unity/tools/rig_check；再 python3 unity_check.py 輸出資料夾 名字 [姿勢.json，給 unity_look.cjs 畫圖用]"""
import numpy as np,json,sys,struct,subprocess,tempfile
from scipy.spatial.transform import Rotation as Ro
D,NM=sys.argv[1:3]; b=open(f'{D}/{NM}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; TY=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16); bv=lambda i,o=0:J['bufferViews'][i]['byteOffset']+o
def acc(i):
    a=J['accessors'][i]; k=TY[a['type']]; x=np.zeros((a['count'],k)) if 'sparse' in a else np.frombuffer(B,CT[a['componentType']],a['count']*k,bv(a['bufferView'])).reshape(-1,k)
    if 'sparse' in a: s=a['sparse']; x[np.frombuffer(B,CT[s['indices']['componentType']],s['count'],bv(s['indices']['bufferView']))]=np.frombuffer(B,'<f4',s['count']*k,bv(s['values']['bufferView'])).reshape(-1,k)
    return x
ND=J['nodes']; ID={x['name']:i for i,x in enumerate(ND)}; PA={c:i for i,x in enumerate(ND) for c in x.get('children',[])}
z=np.load(f'{D}/check/{NM}.npz'); rig=json.load(open(f'{D}/{NM}_rig.json')); BD={x['name']:x for x in rig['bones']}; M=z['M']; P=len(M)
def tm(r,t): m=np.zeros((len(r),4,4)); m[:,:3,:3]=r; m[:,:3,3]=t; m[:,3,3]=1; return m
# 試看頁的骨頭方向 → 每根骨頭的 localRotation／localPosition（動作檔在 Unity 裡會給的東西）
sk=J['skins'][0]; inv=acc(sk['inverseBindMatrices']).reshape(-1,4,4).swapaxes(1,2); W={}; H4=np.concatenate([M,np.tile([[[0,0,0,1.]]],(P,58,1,1))],2)
for k,j in enumerate(sk['joints'][:52]): W[j]=H4[:,k]@np.linalg.inv(inv[k])
loc={j:(np.linalg.inv(W[PA[j]])@W[j] if PA.get(j) in W else W[j]) for j in W}
dev=max(np.abs(loc[j][:,:3,3]-np.array(ND[j]['translation'])).max() for j in W if ND[j]['name']!='Hips'); print(NM,'關節位置跟模型檔差最多 %.2f mm'%(dev*1e3))
q=np.concatenate([Ro.from_matrix(loc[ID[x['name']]][:,:3,:3]).as_quat() for x in rig['bones']],1).astype('<f4'); t=tempfile.mkdtemp(); q.tofile(t+'/i'); print(subprocess.run(['dotnet','/tmp/rigbin/rig_check.dll',f'{D}/{NM}_rig.json',t+'/i',t+'/o'],capture_output=True,text=True,check=True).stdout.strip())
o=np.fromfile(t+'/o','<f4').reshape(P,-1); k=0
for h in rig['helpers']:
    for i in range(3): j=ID[f"{h['side']}ShoulderHelper{i}"]; W[j]=W[ID[h['side']+'Shoulder']]@tm(Ro.from_quat(o[:,k+3:k+7]).as_matrix(),o[:,k:k+3]); k+=7
w={}
for x in rig['bends']: w[x['shapes'][0]],w[x['shapes'][1]]=o[:,k],o[:,k+1]; k+=2
for s in rig['sets']:
    for x in s['shapes']: w[x]=o[:,k]; k+=1
assert k==o.shape[1]
def skin(name,vs=None):
    x=ND[ID[name]]; m=J['meshes'][x['mesh']]; pr=m['primitives'][0]; s=J['skins'][x['skin']]; iv=acc(s['inverseBindMatrices']).reshape(-1,4,4).swapaxes(1,2); A=pr['attributes']; p=acc(A['POSITION']); vs=np.arange(len(p)) if vs is None else vs; p=np.repeat(p[vs][None],P,0).astype('f8')
    for nm,tg in zip(m['extras']['targetNames'],pr['targets']): p+=w[nm][:,None,None]*acc(tg['POSITION'])[vs][None]
    X=np.stack([W[j]@iv[k] for k,j in enumerate(s['joints'])],1); jn,wt=acc(A['JOINTS_0'])[vs],acc(A['WEIGHTS_0'])[vs]; r=np.zeros_like(p)
    for c in range(4): Y=X[:,jn[:,c]]; r+=wt[None,:,c,None]*(np.einsum('pvij,pvj->pvi',Y[...,:3,:3],p)+Y[...,:3,3])
    return r
bad=0
for nm,ref,vs,lim in(('Body',z['ref'],z['reg'],1.0),('Shorts',z['sref'],None,1.0)):
    g=skin(nm,vs); e=np.linalg.norm(g-ref,axis=2)*1e3; i=np.unravel_index(e.argmax(),e.shape); r=np.array([x[2]=='0' for x in z['P']]); ok=e[r].mean()<lim; bad|=not ok
    print('%s %-6s 平均 %.2f 99%% %.2f 最大 %.1f mm（%s）'%('✓' if ok else '✗',nm,e[r].mean(),np.percentile(e[r],99),e.max(),z['P'][i[0]]))
if len(sys.argv)>3:
    H=[ID[f"{h['side']}ShoulderHelper{i}"] for h in rig['helpers'] for i in range(3)]; loc.update({j:np.linalg.inv(W[PA[j]])@W[j] for j in H}); r4=lambda x:np.round(x,5).tolist(); Q={j:Ro.from_matrix(loc[j][:,:3,:3]).as_quat() for j in loc}
    json.dump([dict(pose=z['P'][i].tolist(),bones={ND[j]['name']:r4(loc[j][i,:3,3])+r4(Q[j][i]) for j in loc},shapes={k:round(float(v[i]),4) for k,v in w.items()}) for i in range(P) if z['P'][i][2]=='0'],open(sys.argv[3],'w'))
sys.exit(bad)
