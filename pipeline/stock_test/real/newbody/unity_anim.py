"""九招動作 → <名字>_anim.glb（只有骨架和動作，骨頭名稱跟 <名字>.glb 一樣），並把身高體型的縮放寫進兩個檔的最上層。
python3 unity_anim.py 動作取樣.json 輸出資料夾 名字。最後用模型檔的骨架重算手、腳、頭的位置，跟試看頁比。"""
import numpy as np,json,sys,struct
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d
LIM,SMO=np.radians(10),1.5   # 手臂快打直時，差幾公釐就要彎十幾度，一格內會抖：限制補彎的角度並抹順，寧可手差幾公釐
SRC,D,NM=sys.argv[1:4]; A=json.load(open(SRC)); path=f'{D}/{NM}.glb'; b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); rest=b[20+n:]
def save(p,j,tail): x=json.dumps(j,separators=(',',':')).encode(); x+=b' '*(-len(x)%4); open(p,'wb').write(struct.pack('<III',0x46546C67,2,20+len(x)+len(tail))+struct.pack('<II',len(x),0x4E4F534A)+x+tail)
R={tuple(np.round(t['root'],6)) for t in A['takes'].values()}; assert len(R)==1; root=np.array(R.pop()).reshape(4,4).T; sc=np.diag(root)[:3]; assert np.allclose(root,np.diag([*sc,1]))
ND=J['nodes']; ND[0]['scale']=sc.tolist(); save(path,J,rest)
ID={x['name']:i for i,x in enumerate(ND)}; keep=[]; 
def walk(i): keep.append(i); [walk(c) for c in ND[i].get('children',[]) if 'mesh' not in ND[c]]
walk(0); new={o:i for i,o in enumerate(keep)}; nodes=[{k:v for k,v in ND[o].items() if k!='children'}|({'children':[new[c] for c in ND[o]['children'] if c in new]} if any(c in new for c in ND[o].get('children',[])) else {}) for o in keep]
buf=bytearray(); O=dict(asset=dict(version='2.0',generator='unity_anim.py'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,accessors=[],bufferViews=[],animations=[],buffers=[{}])
def acc(x,ty,mm=False):
    x=np.ascontiguousarray(x,'<f4'); O['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=x.nbytes)); buf.extend(x.tobytes()); a=dict(bufferView=len(O['bufferViews'])-1,componentType=5126,count=len(x),type=ty)
    if mm: a.update(min=[float(x.min())],max=[float(x.max())])
    O['accessors'].append(a); return len(O['accessors'])-1
par={c:i for i,x in enumerate(ND) for c in x.get('children',[])}; B=A['bones']; order=[o for o in keep if ND[o]['name'] in B]; worst=np.zeros(5); turn=(0,); index=[]
def mats(q):   # three.js 的算法：四元數長度不是 1 時會順便放大縮小
    x,y,z,w=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],-1),np.stack([2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],-1),np.stack([2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1)],-2)
def fk(q,p):
    W={0:np.tile(np.eye(4),(len(q),1,1))}
    for o in order: L=np.tile(np.eye(4),(len(q),1,1)); nm=ND[o]['name']; L[:,:3,:3]=mats(q[:,B.index(nm)]); L[:,:3,3]=p if nm=='Hips' else ND[o]['translation']; W[o]=W[par[o]]@L
    return W
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True); rot=lambda m:Ro.from_matrix(m[:,:3,:3])
def between(a,b): a,b=unit(a),unit(b); return Ro.from_quat(np.c_[np.cross(a,b),1+(a*b).sum(1)])
def pin(q,p,goal,up,mid,end):
    """試看頁的四元數長度差 1～2%，手會被拉長一點；Unity 會校正成 1，所以用兩段 IK 把手腳拉回試看頁的位置，手掌方向不變"""
    I=[B.index(x) for x in(up,mid,end)]; w=fk(q,p); at=lambda x:w[ID[x]][:,:3,3]; S,E,H,G_=at(up),at(mid),at(end),goal[ID[end]][:,:3,3]; l1,l2=np.linalg.norm(E-S,axis=1),np.linalg.norm(H-E,axis=1); d=np.clip(np.linalg.norm(G_-S,axis=1),np.abs(l1-l2)+1e-3,(l1+l2)*.9999)
    ang=lambda d:np.arccos(np.clip((l1**2+l2**2-d**2)/(2*l1*l2),-1,1)); ax=unit(np.cross(S-E,H-E)); bend=gaussian_filter1d(np.clip(ang(d)-ang(np.linalg.norm(H-S,axis=1)),-LIM,LIM),SMO,mode='nearest'); r2=Ro.from_rotvec(ax*bend[:,None]); r1=between(E+r2.apply(H-E)-S,G_-S)
    U,Mi=r1*rot(w[ID[up]]),r1*r2*rot(w[ID[mid]]); q[:,I[0]]=(rot(w[par[ID[up]]]).inv()*U).as_quat(); q[:,I[1]]=(U.inv()*Mi).as_quat(); q[:,I[2]]=(Mi.inv()*rot(goal[ID[end]])).as_quat()
for t,T in A['takes'].items():
    n=T['n']; q=np.array(T['q']).reshape(n,len(B),4); p=np.array(T['p']).reshape(n,3); goal=fk(q,p); q/=np.linalg.norm(q,axis=2,keepdims=True)
    q0=q.copy()
    for S_ in('Left','Right'): pin(q,p,goal,S_+'Arm',S_+'ForeArm',S_+'Hand'); pin(q,p,goal,S_+'UpLeg',S_+'Leg',S_+'Foot')
    # 只看「補上去的」轉動逐格變多少：變太快就會抖
    e=Ro.from_quat(q0.reshape(-1,4)).inv()*Ro.from_quat(q.reshape(-1,4)); e=e.as_rotvec(degrees=True).reshape(n,-1,3); dj=np.linalg.norm(np.diff(e,axis=0),axis=2); k=np.unravel_index(dj.argmax(),dj.shape); turn=max(turn,(float(dj[k]),t,int(k[0]),B[k[1]]))
    for j in range(1,n): q[j]*=np.where((q[j]*q[j-1]).sum(1,keepdims=True)<0,-1,1)   # 四元數不要忽正忽負，補間才不會繞遠路
    ti=acc(np.arange(n)/60,'SCALAR',True); s=[]; c=[]
    for k,x in enumerate(B):
        y=q[:,k]; y=y[:1] if np.abs(y-y[0]).max()<1e-5 else y; s.append(dict(input=ti if len(y)>1 else acc([0.],'SCALAR',True),output=acc(y,'VEC4'),interpolation='LINEAR')); c.append(dict(sampler=len(s)-1,target=dict(node=new[ID[x]],path='rotation')))
    s.append(dict(input=ti,output=acc(p,'VEC3'),interpolation='LINEAR')); c.append(dict(sampler=len(s)-1,target=dict(node=new[ID['Hips']],path='translation'))); nm=t[:-2]+('_attack' if T['role']==0 else '_defend')
    if any(a['name']==nm for a in O['animations']): raise SystemExit('動作名稱重複 '+nm)
    O['animations'].append(dict(name=nm,samplers=s,channels=c)); index.append(dict(name=nm,frames=n,fps=60,hits=T['hits'],floor=T['floor']))
    W={o:root@m for o,m in fk(q,p).items()}
    for f,*v in T['check']: worst=np.maximum(worst,[np.linalg.norm(W[ID[x]][f,:3,3]-a) for x,a in zip(('LeftHand','RightHand','LeftFoot','RightFoot','Head'),v)])
O['buffers'][0]['byteLength']=len(buf); buf+=b'\0'*(-len(buf)%4); save(f'{D}/{NM}_anim.glb',O,struct.pack('<II',len(buf),0x004E4942)+bytes(buf)); json.dump(index,open(f'{D}/{NM}_anim.json','w'),ensure_ascii=False)
w=worst*1e3; ok=w[:2].max()<8 and w[2:4].max()<1 and w[4]<8;   # 手容許 8 mm，理由見 LIM
print('✓' if ok else '✗',NM,len(O['animations']),'段，跟試看頁差最多：手 %.2f、腳 %.2f、頭 %.2f mm，補正逐格最多變 %.1f 度（%s %d %s），%.1f MB'%(w[:2].max(),w[2:4].max(),w[4],*turn,len(buf)/1e6)); sys.exit(not ok)
