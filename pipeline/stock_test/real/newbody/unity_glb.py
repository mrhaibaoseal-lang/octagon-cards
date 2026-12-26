"""把試看頁的身體變成 Unity 用的模型檔：骨架＋肩膀輔助骨＋修正形狀，肩膀、手肘、短褲的逐點計算濃縮成少量形狀。
先取樣：HASH=t-h node unity_dump.cjs t /tmp/un/h 5 400；再 python3 unity_glb.py 代號 頁面資料夾 取樣前綴 輸出資料夾
輸出 <名字>.glb、<名字>_rig.json（FighterRig.cs 讀）、check/<名字>.npz（unity_check.py 比對用）。說明在 README「Unity 模型檔」。"""
import numpy as np,json,sys,struct,io,base64,os
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
K,PG,PRE,OUT=sys.argv[1:5]; S='t' if K in 'tha' else 'm'; NAME=dict(m='Makhachev',t='Topuria',h='Holloway',p='Poirier',a='Pereira')[K]
D=PG+('/' if K in 'mt' else f'/{K}/'); fp=lambda n:next(p for p in(D+n,PG+'/'+n) if os.path.exists(p))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); Tr=lambda x:np.swapaxes(x,-1,-2)
# ── 讀身體、原本的模型 ──
B=open(fp(f'nb_{S}.bin'),'rb').read(); J=json.load(open(fp(f'nb_{S}.json'))); f=lambda s,t,c:np.frombuffer(B,t,J[s][1],J[s][0]).reshape(-1,c)
P,N,UV,WT,JN,FB,IX=f('p','<f4',3).astype('f8'),f('n','<f4',3).astype('f8'),f('u','<f4',2),f('w','<f4',4),f('j','u1',4),f('f','<f4',2),f('i','<u2',3)
BN=[b.replace('mixamorig','').strip(':') for b in J['bones']]; INV=np.array(J['inv']).reshape(-1,4,4).swapaxes(1,2); BW=np.linalg.inv(INV); ib=BN.index
g=open(fp(S+'.glb'),'rb').read(); n=struct.unpack('<I',g[12:16])[0]; G=json.loads(g[20:20+n]); GB=g[28+n:]
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; TY=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def acc(i):
    a=G['accessors'][i]; v=G['bufferViews'][a['bufferView']]; assert 'byteStride' not in v; return np.frombuffer(GB,CT[a['componentType']],a['count']*TY[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
nodes=G['nodes']; short=lambda i:nodes[i]['name'].split(':')[-1]; SJ=[short(j) for j in G['skins'][0]['joints']]; SINV=acc(G['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).swapaxes(1,2).astype('f8')
mesh={x['name']:G['meshes'][x['mesh']]['primitives'][0] for x in nodes if 'mesh' in x}; par={c:i for i,x in enumerate(nodes) for c in x.get('children',[])}
# ── 取樣 ──
m=json.load(open(PRE+'.json')); assert m['bones'][:52]==BN; npz=len(m['P']); raw=np.fromfile(PRE+'.M','<f4').reshape(npz,-1); M=raw[:,:58*12].reshape(npz,58,4,3).swapaxes(2,3).astype('f8'); MW=raw[:,58*12:].astype('f8')
T=np.fromfile(PRE+'.T','<i2').reshape(npz,-1,7); reg=np.array(m['reg']); real=np.array([not r for *_,r in m['P']]); HB=m['H']; SIDE=('Left','Right')
qb=open(fp(f'nc_{S}.bin'),'rb').read(); CM=json.load(open(fp(f'nc_{S}.json'))); shapes=[]
for c in CM:
    a,k=c['at']; v=np.frombuffer(qb,'<u2',k,a); z=np.frombuffer(qb,'<i2',6*k,a+2*k).reshape(2,k,3).astype('f8'); dp=np.zeros_like(P); dn=dp.copy(); dp[v]=z[0]*1e-5; dn[v]=z[1]*1e-4; shapes.append((c['name'],dp,dn))
# ── 姿勢特徵（FighterRig.cs 算同樣的東西）──
R=M[...,:3]; rel=lambda a,b:Tr(R[:,ib(a)])@R[:,ib(b)]; rv=lambda x:Ro.from_matrix(x).as_rotvec()
def feat_arm(s):
    S_=SIDE[s]; a=np.array(HB[s]['a']); X=rel(S_+'Shoulder',S_+'Arm'); q=Ro.from_matrix(Tr(R[:,52+3*s+1])@R[:,ib(S_+'Arm')]).as_quat(); th=2*np.arctan2(q[:,:3]@a,q[:,3]); th=(th+np.pi)%(2*np.pi)-np.pi
    return np.c_[X@a,th*.6,rv(rel(S_+'Arm',S_+'ForeArm'))*.5,rv(rel('Spine2',S_+'Shoulder'))]
def feat_leg(): return np.c_[rv(rel('Hips','LeftUpLeg')),rv(rel('Hips','RightUpLeg')),rv(rel('LeftUpLeg','LeftLeg'))*.5,rv(rel('RightUpLeg','RightLeg'))*.5,rv(rel('Hips','Spine'))]
class RBF:
    def __init__(s,X,nc,sg,lam):
        c=[X[0]]; d=((X-c[0])**2).sum(1)
        for _ in range(nc-1): i=d.argmax(); c.append(X[i]); d=np.minimum(d,((X-X[i])**2).sum(1))
        s.c=np.round(np.array(c),4); s.sg=sg; s.lam=lam
    def phi(s,X): return np.c_[np.exp(-((X[:,None]-s.c[None])**2).sum(2)/(2*s.sg**2)),X,np.ones(len(X))]
    def fit(s,X,Y): A=s.phi(X); s.w=np.linalg.solve(A.T@A+s.lam*len(X)*np.eye(A.shape[1]),A.T@Y); return s
    def __call__(s,X): return np.clip(s.phi(X)@s.w,-1.1,1.1)
def compress(Rp,Rn,X,nk,nc=120,sg=.7,lam=1e-6):
    """Rp,Rn：(姿勢,點,3) 綁定姿勢座標的差 → 形狀 (nk,點,3)、權重函數"""
    Y=Rp.reshape(npz,-1).astype('f4'); w,U=np.linalg.eigh(Y@Y.T); U=U[:,::-1][:,:nk]; Bs=np.linalg.qr(Y.T@U)[0].T; c=Y@Bs.T; s=np.abs(c).max(0); c=c/s; Bs=Bs*s[:,None]
    F=RBF(X,nc,sg,lam).fit(X,c); h=F(X); L=np.linalg.solve(h.T@h+1e-3*np.eye(nk),h.T); return Bs.reshape(nk,-1,3),(L@Rn.reshape(npz,-1).astype('f4')).reshape(nk,-1,3),F,h
rep=lambda t,e:print('%-22s 平均 %.2f 99%% %.2f 最大 %.1f mm'%(t,e.mean()*1e3,np.percentile(e,99)*1e3,e.max()*1e3))
rig=dict(name=NAME,clamp=1.1,bones=[],helpers=[],bends=[],sets=[])
for x in ('Hips','Spine','Spine2')+tuple(a+b for a in SIDE for b in('Shoulder','Arm','ForeArm','UpLeg','Leg')): rig['bones'].append(dict(name=x,rotation=[float('%.6g'%v) for v in Ro.from_matrix(BW[ib(x)][:3,:3]).as_quat()],position=[float('%.6g'%v) for v in BW[ib(x)][:3,3]]))
for s,S_ in enumerate(SIDE): rig['helpers'].append(dict(side=S_,c=HB[s]['c'],a=HB[s]['a'],p=HB[s]['p']))
for i in range(0,len(CM),2): c=CM[i]; assert CM[i+1]['mid']==c['mid']; rig['bends'].append(dict(up=c['up'],mid=c['mid'],axis=c['axis'],dir=c['dir'],ang=[c['ang'],CM[i+1]['ang']],shapes=[c['name'],CM[i+1]['name']]))
def addset(mesh,feat,F,names): rig['sets'].append(dict(mesh=mesh,feature=feat,sigma=F.sg,dim=F.c.shape[1],centers=[float('%.5g'%v) for v in F.c.ravel()],weights=[float('%.6g'%v) for v in F.w.ravel()],shapes=names))
# ── 身體：肩膀、手肘 ──
W=np.zeros((len(P),58)); [np.add.at(W,(np.arange(len(P)),JN[:,c]),WT[:,c].astype('f8')) for c in range(4)]
Sk=np.einsum('vb,pbij->pvij',W[reg],M); q0=P[reg][None]+np.einsum('pk,kvc->pvc',MW,np.array([s[1][reg] for s in shapes])); n0=N[reg][None]+np.einsum('pk,kvc->pvc',MW,np.array([s[2][reg] for s in shapes]))
lin=np.einsum('pvij,pvj->pvi',Sk[...,:3],q0)+Sk[...,3]; ref=lin+T[...,:3]*1e-5; ln=nz(np.einsum('pvij,pvj->pvi',Sk[...,:3],n0)); wn=T[...,3:6]*1e-4; ww=T[...,6:]*1e-4; rn=nz(ln*(1-ww)+wn*ww)
iS=np.linalg.inv(Sk[...,:3]); dP=np.einsum('pvij,pvj->pvi',iS,ref-lin); dN=nz(np.einsum('pvij,pvj->pvi',iS,rn))-nz(n0); got=q0.copy(); gn=nz(n0).copy()
for s,S_ in enumerate(SIDE):
    v=np.where((P[reg][:,0]>0)==(s==0))[0]; X=feat_arm(s); a,b,F,h=compress(dP[:,v],dN[:,v],X,16); got[:,v]+=np.einsum('pk,kvc->pvc',h,a); gn[:,v]+=np.einsum('pk,kvc->pvc',h,b); nm=[f'{S_}_arm_{k:02d}' for k in range(16)]; addset('Body','arm'+S_,F,nm)
    for k in range(16): dp=np.zeros_like(P); dn=dp.copy(); dp[reg[v]]=a[k]; dn[reg[v]]=b[k]; shapes.append((nm[k],dp,dn))
fin=np.einsum('pvij,pvj->pvi',Sk[...,:3],got)+Sk[...,3]; rep(NAME+' 身體 沒修正',np.linalg.norm(ref-lin,axis=2)[real]); rep(NAME+' 身體 新檔案',np.linalg.norm(ref-fin,axis=2)[real]); fnn=nz(np.einsum('pvij,pvj->pvi',Sk[...,:3],gn)); print('   法線差 平均 %.1f 度（沒修正 %.1f）'%tuple(np.degrees(np.arccos(np.clip((x*rn).sum(2),-1,1)))[real].mean() for x in(fnn,ln)))
# ── 短褲：試看頁用保體積蒙皮（雙四元數），Unity 只有一般蒙皮，差的部分也做成形狀 ──
sp=mesh['Shorts']['attributes']; sP,sN,sJ,sW=[acc(sp[k]).astype('f8') for k in('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]; sJ=sJ.astype(int); sW=sW/sW.sum(1,keepdims=True)
Ms=np.zeros((npz,52,3,4)); 
for j,b in enumerate(SJ): A=BW[ib(b)]@SINV[j]; Ms[:,j]=np.einsum('pij,jk->pik',M[:,ib(b)],A)
qm=Ro.from_matrix(Ms[...,:3].reshape(-1,3,3)).as_quat().reshape(npz,52,4); h0=qm[:,SJ.index('Hips')]; qm*=np.where((qm*h0[:,None]).sum(2,keepdims=True)<0,-1,1); t=Ms[...,3]
dq=.5*np.concatenate([t*qm[...,3:]+np.cross(t,qm[...,:3]),-(t*qm[...,:3]).sum(2,keepdims=True)],2); Wd=np.zeros((len(sP),52)); [np.add.at(Wd,(np.arange(len(sP)),sJ[:,c]),sW[:,c]) for c in range(4)]
used=np.where(Wd.any(0))[0]; a=np.einsum('vb,pbi->pvi',Wd[:,used],qm[:,used]); b=np.einsum('vb,pbi->pvi',Wd[:,used],dq[:,used]); l=np.linalg.norm(a,axis=2,keepdims=True); a/=l; b/=l
rot=lambda q,v:v+2*np.cross(q[...,:3],np.cross(q[...,:3],v)+q[...,3:]*v); sR=rot(a,sP[None])+2*(a[...,3:]*b[...,:3]-b[...,3:]*a[...,:3]+np.cross(a[...,:3],b[...,:3])); sRn=rot(a,sN[None])
Sk2=np.einsum('vb,pbij->pvij',Wd[:,used],Ms[:,used]); sl=np.einsum('pvij,vj->pvi',Sk2[...,:3],sP)+Sk2[...,3]; Sr=Sk2[...,:3]
# 蒙皮會把布擰扁時矩陣接近壓平，反解會爆掉 → 用阻尼
iS2=np.linalg.solve(Tr(Sr)@Sr+4e-3*np.eye(3),Tr(Sr)); d2=np.einsum('pvij,pvj->pvi',iS2,sR-sl); dn2=nz(np.einsum('pvij,pvj->pvi',iS2,sRn))-nz(sN)[None]
X=feat_leg(); a,bb,F,h=compress(d2,dn2,X,16,160,1.0,1e-6); ss_=[(f'Shorts_{k:02d}',a[k],bb[k]) for k in range(16)]; addset('Shorts','legs',F,[x[0] for x in ss_])
sg=np.einsum('pvij,pvj->pvi',Sr,sP[None]+np.einsum('pk,kvc->pvc',h,a))+Sk2[...,3]; rep(NAME+' 短褲 沒修正',np.linalg.norm(sR-sl,axis=2)[real]); rep(NAME+' 短褲 新檔案',np.linalg.norm(sR-sg,axis=2)[real])
# ── 寫 GLB ──
buf=bytearray(); O=dict(asset=dict(version='2.0',generator='unity_glb.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[],meshes=[],skins=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987)],buffers=[dict(byteLength=0)])
def bv(b,tgt=None):
    buf.extend(b'\0'*(-len(buf)%4)); v=dict(buffer=0,byteOffset=len(buf),byteLength=len(b)); buf.extend(b); O['bufferViews'].append(v|({'target':tgt} if tgt else {})); return len(O['bufferViews'])-1
CD={'u1':5121,'<u2':5123,'<u4':5125,'<f4':5126}
def A_(x,dt,ty,tgt=None,mm=False,norm=False):
    x=np.ascontiguousarray(x,dt); a=dict(bufferView=bv(x.tobytes(),tgt),componentType=CD[dt],count=len(x),type=ty)
    if mm: a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    if norm: a['normalized']=True
    O['accessors'].append(a); return len(O['accessors'])-1
def sparse(x,v,cnt):
    y=np.ascontiguousarray(x[v],'<f4'); a=dict(componentType=5126,count=cnt,type='VEC3',sparse=dict(count=len(v),indices=dict(bufferView=bv(v.astype('<u2').tobytes()),componentType=5123),values=dict(bufferView=bv(y.tobytes())))); a.update(min=np.minimum(y.min(0),0).tolist(),max=np.maximum(y.max(0),0).tolist()); O['accessors'].append(a); return len(O['accessors'])-1
def targets(L,cnt):
    o=[]
    for nm,dp,dn in L: v=np.where((np.abs(dp).max(1)>5e-5)|(np.abs(dn).max(1)>.01))[0]; v=v if len(v) else np.array([0]); o.append(dict(POSITION=sparse(dp,v,cnt),NORMAL=sparse(dn,v,cnt)))
    return o
TX={}
def image(n):
    im=Image.open(fp(n+'.webp'))
    if n.endswith('N'): r,g_,b_=im.convert('RGB').split(); im=Image.merge('RGB',(r,g_.point(lambda v:255-v),b_))   # 試看頁的法線圖綠色朝下，glTF 規定朝上
    return im
def tex(n,q=92):
    if n not in TX:
        im=image(n); b=io.BytesIO(); al=im.mode=='RGBA'; im.save(b,'PNG') if al else im.convert('RGB').save(b,'JPEG',quality=q,subsampling=0); O['images'].append(dict(name=n,mimeType='image/png' if al else 'image/jpeg',bufferView=bv(b.getvalue()))); O['textures'].append(dict(source=len(O['images'])-1,sampler=0)); TX[n]=len(O['textures'])-1
    return dict(index=TX[n])
def mat(nm,t=None,nt=None,rough=.5,col=None,alpha=None,cut=None):
    p=dict(metallicFactor=0,roughnessFactor=rough); 
    if t: p['baseColorTexture']=tex(t)
    if col: p['baseColorFactor']=col
    d=dict(name=nm,pbrMetallicRoughness=p,doubleSided=True); 
    if nt: d['normalTexture']=tex(nt,95)
    if alpha: d['alphaMode']=alpha
    if cut: d['alphaCutoff']=cut
    O['materials'].append(d); return len(O['materials'])-1
# 骨架：節點擺成身體的綁定姿勢，關節位置用標準身體的
O['nodes'].append(dict(name=NAME,children=[])); nid={}
def bone(i,pw):
    b=short(i); L=np.linalg.inv(pw)@BW[ib(b)]; k=len(O['nodes']); nid[b]=k; O['nodes'].append(dict(name=b,rotation=Ro.from_matrix(L[:3,:3]).as_quat().tolist(),translation=L[:3,3].tolist())); ch=[bone(c,BW[ib(b)]) for c in nodes[i].get('children',[])]
    if b.endswith('Shoulder'):
        s=SIDE.index(b[:-8]); h=HB[s]
        for q,o in enumerate((h['c'],h['c'],h['p'])):
            Lh=np.linalg.inv(BW[ib(b)])@np.r_[np.c_[np.eye(3),o],[[0,0,0,1]]]; ch.append(len(O['nodes'])); nid[f'H{3*s+q}']=ch[-1]; O['nodes'].append(dict(name=f'{SIDE[s]}ShoulderHelper{q}',rotation=Ro.from_matrix(Lh[:3,:3]).as_quat().tolist(),translation=Lh[:3,3].tolist()))
    if ch: O['nodes'][k]['children']=ch
    return k
O['nodes'][0]['children'].append(bone(next(i for i in range(len(nodes)) if short(i)=='Hips'),np.eye(4)))
hinv=[]; 
for s in range(2):
    for o in(HB[s]['c'],HB[s]['c'],HB[s]['p']): x=np.eye(4); x[:3,3]=-np.array(o); hinv.append(x)
sk=lambda jn,iv,nm:(O['skins'].append(dict(name=nm,joints=[nid[b] for b in jn],skeleton=nid['Hips'],inverseBindMatrices=A_(np.array(iv).swapaxes(1,2).reshape(-1,16),'<f4','MAT4'))),len(O['skins'])-1)[1]
skB=sk(BN+[f'H{i}' for i in range(6)],list(INV)+hinv,'body'); skO=sk(SJ,SINV,'gear')
def add(nm,prims,skin,names=None):
    d=dict(name=nm,primitives=prims)
    if names: d['extras']=dict(targetNames=names); d['weights']=[0]*len(names)
    O['meshes'].append(d); O['nodes'][0]['children'].append(len(O['nodes'])); O['nodes'].append(dict(name=nm,mesh=len(O['meshes'])-1,skin=skin))
wq=WT/WT.sum(1,keepdims=True)
add('Body',[dict(attributes=dict(POSITION=A_(P,'<f4','VEC3',34962,True),NORMAL=A_(nz(N),'<f4','VEC3',34962),TEXCOORD_0=A_(UV,'<f4','VEC2',34962),TEXCOORD_1=A_(FB,'<f4','VEC2',34962),JOINTS_0=A_(JN,'u1','VEC4',34962),WEIGHTS_0=A_(wq,'<f4','VEC4',34962)),indices=A_(IX.ravel(),'<u2','SCALAR',34963),material=mat('Body',f'n{S}r_Body',f'n{S}r_BodyN',.54),targets=targets(shapes,len(P)))],skB,[s[0] for s in shapes])
def gear(nm,ms,tg=None,names=None,src=None,split=None,color=None):
    p=mesh[src or nm]['attributes']; at={k:A_(acc(p[k]),'<f4' if k[0]!='J' else 'u1',dict(POSITION='VEC3',NORMAL='VEC3',TEXCOORD_0='VEC2',JOINTS_0='VEC4',WEIGHTS_0='VEC4')[k],34962,k=='POSITION') for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')}
    if color is not None: at['COLOR_0']=A_(color,'u1','VEC4',34962,norm=True)
    I=acc(mesh[src or nm]['indices']).reshape(-1,3); pr=[]
    for m_,I_ in zip(ms,split(I) if split else [I]):
        if len(I_): pr.append(dict(attributes=at,indices=A_(I_.ravel(),'<u4','SCALAR',34963),material=m_))
    if tg:
        z=targets(tg,len(acc(p['POSITION'])))
        for x in pr: x['targets']=z
    add(nm,pr,skO,[x[0] for x in tg] if tg else None)
fa=np.frombuffer(open(fp(f'hf_{S}.bin'),'rb').read(),'<f4'); fa=np.clip(fa,0,1); hc=np.full((len(fa),4),255,'u1'); hc[:,3]=np.round(fa*255); assert len(fa)==len(acc(mesh['Head']['attributes']['POSITION']))
lo=lambda I:(I[fa[I].min(1)>=.999],I[fa[I].min(1)<.999]); hd=mat('Head',S+'r_Head',S+'r_HeadN',.48); O['materials'].append(json.loads(json.dumps(O['materials'][hd]))|dict(name='HeadFade',alphaMode='BLEND'))
# 短髮鬍子：12 層外殼，往外長的距離直接寫進形狀，COLOR_0.r 是第幾層（FighterHair.shader）
hp=mesh['Head']['attributes']; hq={k:acc(hp[k]) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')}; hi=np.asarray(image(S+'r_Hair').convert('RGB'))[...,0]/255.
hx,hy=[np.clip(hq['TEXCOORD_0'][:,i]*hi.shape[1-i]-.5,0,hi.shape[1-i]-1.001) for i in(0,1)]; x0,y0=hx.astype(int),hy.astype(int); u_,v_=hx-x0,hy-y0; ln=(hi[y0,x0]*(1-u_)+hi[y0,x0+1]*u_)*(1-v_)+(hi[y0+1,x0]*(1-u_)+hi[y0+1,x0+1]*u_)*v_
hI=acc(mesh['Head']['indices']).reshape(-1,3); hI=hI[(ln[hI]>6/255).any(1)]; hu,hI=np.unique(hI,return_inverse=True); hI=hI.reshape(-1,3); SHN=12
hs=np.linalg.norm(SINV[SJ.index('Head')][:3,0])*np.linalg.norm(BW[ib('Head')][:3,0]); hh=(np.arange(SHN)+1)/SHN   # 模型 1 單位等於幾公尺
hv=np.concatenate([hq['POSITION'][hu]+nz(hq['NORMAL'][hu].astype('f8'))*(ln[hu]*h*(.0060 if S=='t' else .0050)/hs)[:,None] for h in hh]); rp=lambda k:np.tile(hq[k][hu],(SHN,1)); hcol=np.full((len(hv),4),255,'u1'); hcol[:,0]=np.round(np.repeat(hh,len(hu))*255)
hat=dict(POSITION=A_(hv,'<f4','VEC3',34962,True),NORMAL=A_(rp('NORMAL'),'<f4','VEC3',34962),TEXCOORD_0=A_(rp('TEXCOORD_0'),'<f4','VEC2',34962),COLOR_0=A_(hcol,'u1','VEC4',34962,norm=True),JOINTS_0=A_(rp('JOINTS_0'),'u1','VEC4',34962),WEIGHTS_0=A_(rp('WEIGHTS_0'),'<f4','VEC4',34962))
print('頭髮外殼 %d 個三角形，模型單位 %.4f 公尺'%(len(hI)*SHN,hs))
gear('HeadSkin',[hd,len(O['materials'])-1],src='Head',split=lo,color=hc); ey=mat('Eye',S+'r_Eye',None,.12); gear('Eye_L',[ey]); gear('Eye_R',[ey])
gear('Shorts',[mat('Shorts',S+'h_ShortsR',None,.72)],ss_); gear('GloveL',[mat('GloveL',S+'h_GloveLR',None,.46)]); gear('GloveR',[mat('GloveR',S+'h_GloveRR',None,.46)]); pp=mat('Piping',None,None,.55,[.02,.05,.25,1]); gear('PipingL',[pp]); gear('PipingR',[pp])
c=json.load(open(fp(S+'_cards.json'))); d=lambda k,t:np.frombuffer(base64.b64decode(c[k]),t); cp=d('p','<f4').reshape(-1,3); nn=len(cp); ji=np.zeros((nn,4),'u1'); ji[:,0]=SJ.index(c['bone'].split(':')[-1]); wi=np.zeros((nn,4)); wi[:,0]=1; ci=d('i','<u2')
at=dict(POSITION=A_(cp,'<f4','VEC3',34962,True),NORMAL=A_(nz(d('n','<f4').reshape(-1,3).astype('f8')),'<f4','VEC3',34962),TEXCOORD_0=A_(d('t','<f4').reshape(-1,2),'<f4','VEC2',34962),COLOR_0=A_(d('c','u1').reshape(-1,4),'u1','VEC4',34962,norm=True),JOINTS_0=A_(ji,'u1','VEC4',34962),WEIGHTS_0=A_(wi,'<f4','VEC4',34962)); pr=[]
for g_,(s0,n0_) in c['grp'].items(): tx=S+'r_Cards' if g_ in('brow','lash','hair') else None; pr.append(dict(attributes=at,indices=A_(ci[s0:s0+n0_],'<u2','SCALAR',34963),material=mat('Cards_'+g_,tx,None,.3 if g_=='wet' else .8,None,'MASK' if g_=='hair' else 'BLEND',.32 if g_=='hair' else None)))
add('Cards',pr,skO)
add('HairShell',[dict(attributes=hat,indices=A_(np.concatenate([hI+len(hu)*i for i in range(SHN)]).ravel(),'<u4','SCALAR',34963),material=mat('HairShell',None,None,.85,[.05,.04,.03,0],'MASK',.5))],skO)
# FighterImport.cs 用的貼圖另外放一份：匯入時才能各自壓縮，法線和遮罩才不會被當成顏色
os.makedirs(OUT+'/Textures',exist_ok=True)
for a,b_ in dict(Body=f'n{S}r_Body',BodyN=f'n{S}r_BodyN',BodyM=f'n{S}r_BodyM',Head=S+'r_Head',HeadN=S+'r_HeadN',Hair=S+'r_Hair',Eye=S+'r_Eye',Cards=S+'r_Cards',Shorts=S+'h_ShortsR',GloveL=S+'h_GloveLR',GloveR=S+'h_GloveRR').items(): image(b_).save(f'{OUT}/Textures/{NAME}_{a}.png')
for a in('d_skin','d_cloth','d_hair'): Image.open(f'{PG}/{a}.webp').convert('RGB').save(f'{OUT}/Textures/{a}.png')
O['buffers'][0]['byteLength']=len(buf); j=json.dumps(O,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); buf+=b'\0'*(-len(buf)%4); os.makedirs(OUT+'/check',exist_ok=True)
open(f'{OUT}/{NAME}.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+bytes(buf)); json.dump(rig,open(f'{OUT}/{NAME}_rig.json','w'),separators=(',',':'))
pk=np.r_[np.where(real)[0][::7],np.where(~real)[0][::20]]; np.savez_compressed(f'{OUT}/check/{NAME}.npz',P=np.array([[m['P'][i][0],m['P'][i][1],m['P'][i][2]] for i in pk],object).astype(str),M=M[pk],MW=MW[pk],reg=reg,ref=ref[pk].astype('f4'),sref=sR[pk].astype('f4'))
print('%s.glb %.1f MB，rig %.0f KB，形狀 %d＋%d'%(NAME,(len(j)+len(buf))/1e6,os.path.getsize(f'{OUT}/{NAME}_rig.json')/1e3,len(shapes),len(ss_)))
