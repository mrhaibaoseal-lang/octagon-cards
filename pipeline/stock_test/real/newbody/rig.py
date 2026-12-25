"""共用：讀一位選手的所有零件（中性姿勢、權重），擺姿勢，投影，算深度圖"""
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,H)
from glb import load
from scipy.spatial.transform import Rotation as Ro
S='/tmp/w/site/'
PAR={'Hips':None,'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for s in('Left','Right'): PAR.update({s+'Shoulder':'Spine2',s+'Arm':s+'Shoulder',s+'ForeArm':s+'Arm',s+'Hand':s+'ForeArm',s+'UpLeg':'Hips',s+'Leg':s+'UpLeg',s+'Foot':s+'Leg',s+'ToeBase':s+'Foot'})
class Rig:
    def __init__(s,K,body=True):
        s.K=K; s.C=json.load(open(H+'body.json'))[K]; s.sc=np.array(s.C.get('sc',{'t':[.912,.929,.925],'m':[.94,.97,.95]}.get(K))); D,acc=load(S+K+'.glb'); RE=json.load(open(S+K+'_rest.json')); sk=D['skins'][0]; s.names=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]; os.environ['FT']=K; import fighter; s.J=np.array([fighter.REST[n]['h'] for n in s.names]); s.DY=fighter.DY; s.ix={n:i for i,n in enumerate(s.names)}
        nodes={i:x for i,x in enumerate(D['nodes'])}; pa={c:i for i,x in nodes.items() for c in x.get('children',[])}; s.par=[]
        for j in sk['joints']: q=pa.get(j); s.par.append(sk['joints'].index(q) if q in sk['joints'] else -1)
        ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); R=np.array([Ro.from_quat(RE[n]['g']).as_matrix() for n in s.names]); t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@s.J[b] for b in range(len(s.names))]); s.parts={}; s.fist={n:Ro.from_matrix(R[s.par[i]].T@R[i]).as_rotvec() for i,n in enumerate(s.names) if 'Hand' in n and len(n)>9}   # 手指照架式握拳
        for x in D['nodes']:
            if 'mesh' not in x or x['name'] in('Tufts',): continue
            pr=D['meshes'][x['mesh']]['primitives'][0]; A={k:acc(i) for k,i in pr['attributes'].items()}; w=A['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); j=A['JOINTS_0'].astype(int); M=np.einsum('vk,vkij->vij',w,R[j]); T=np.einsum('vk,vki->vi',w,t[j]); p=np.linalg.solve(M,(A['POSITION']-T)[...,None])[...,0]; s.parts[x['name']]=dict(p=p,w=w,j=j,T=acc(pr['indices']).reshape(-1,3).astype(int),u=A['TEXCOORD_0'])
        if body and os.path.exists(H+f'lo_{K}.npz'): l=np.load(H+f'lo_{K}.npz'); s.parts['Body']=dict(p=l['p'].astype(float),w=l['w'].astype(float),j=l['j'].astype(int),T=l['T'].astype(int),u=l['u'])
        for q in s.parts.values(): q['p']=q['p']*s.sc
        s.J=s.J*s.sc
    def fk(s,rot,root):
        """rot: {骨頭: 旋轉向量（全身座標）}，root: 平移。回傳每根骨頭 R,t"""
        n=len(s.names); R=[None]*n; t=[None]*n
        def go(b):
            if R[b] is not None: return
            q=s.par[b]; v=rot.get(s.names[b]); L=Ro.from_rotvec(v).as_matrix() if v is not None else np.eye(3)
            if q<0: R[b]=L; t[b]=s.J[b]+root-L@s.J[b]
            else: go(q); R[b]=R[q]@L; h=R[q]@s.J[b]+t[q]; t[b]=h-R[b]@s.J[b]
        [go(b) for b in range(n)]; return np.array(R),np.array(t)
    def pose(s,q,R,t,ii=None):
        p,w,j=(q[k] if ii is None else q[k][ii] for k in('p','w','j')); M=np.einsum('vk,vkij->vij',w,R[j]); return np.einsum('vij,vj->vi',M,p)+np.einsum('vk,vki->vi',w,t[j]),M
def zbuf(P,T,W,H_,cull=False):
    """P: 每點 (x,y,深度)，像素座標。回傳深度、三角形編號、重心座標"""
    Z=np.full((H_,W),np.inf,'f4'); I=np.full((H_,W),-1,'i4'); A=P[T]; x0=np.floor(A[...,0].min(1)).clip(0).astype(int); x1=np.ceil(A[...,0].max(1)).clip(None,W-1).astype(int); y0=np.floor(A[...,1].min(1)).clip(0).astype(int); y1=np.ceil(A[...,1].max(1)).clip(None,H_-1).astype(int); d=(A[:,1,1]-A[:,2,1])*(A[:,0,0]-A[:,2,0])+(A[:,2,0]-A[:,1,0])*(A[:,0,1]-A[:,2,1])
    for k in np.where((np.abs(d)>1e-9)&(x1>=x0)&(y1>=y0))[0]:
        X=np.arange(x0[k],x1[k]+1)[None]; Y=np.arange(y0[k],y1[k]+1)[:,None]; a=A[k]; l0=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d[k]; l1=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d[k]; l2=1-l0-l1; ok=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6)
        if not ok.any(): continue
        z=l0*a[0,2]+l1*a[1,2]+l2*a[2,2]; s_=np.s_[y0[k]:y1[k]+1,x0[k]:x1[k]+1]; m=ok&(z<Z[s_]); Z[s_][m]=z[m]; I[s_][m]=k
    return Z,I
