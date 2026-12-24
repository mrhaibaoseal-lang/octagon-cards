import sys,json,numpy as np; sys.path.insert(0,'/tmp/bodies'); sys.path.insert(0,'/tmp/w')
from glb import load
from scipy.spatial import cKDTree
J,acc=load('/tmp/w/site/m.glb'); node=[n for n in J['nodes'] if n.get('name')=='Body'][0]; P=J['meshes'][node['mesh']]['primitives'][0]; A={k:acc(i) for k,i in P['attributes'].items()}; I=acc(P['indices']).ravel()
print(node,{k:(v.shape,v.dtype) for k,v in A.items()}); sk=J['skins'][0]; names=[J['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]; ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
h=np.load('/tmp/body/mk/bw/out/hi_Body.npz'); F=h['uv'].reshape(-1,2); vi=h['T'].reshape(-1); u=A['TEXCOORD_0']; 
for fl in (0,1):
    G=F.copy(); G[:,1]=1-G[:,1] if fl else G[:,1]; d,i=cKDTree(G).query(u); print(fl,np.median(d))
    if np.median(d)<1e-3: r=h['r'][vi[i]]; v=h['v'][vi[i]]; ok=d<2e-3
p=A['POSITION'].astype(float); X=np.c_[v,np.ones(len(v))]; M=np.linalg.lstsq(X[ok],p[ok],rcond=None)[0]; print('v→p',M.round(3).tolist(),'誤差',np.abs(X@M-p)[ok].max(0))
# 每根骨頭：中性姿勢 r → 綁定姿勢 p 的剛體
W=A['WEIGHTS_0'].astype(float); W=W/W.sum(1,keepdims=True); JN=A['JOINTS_0']; rest=json.load(open('/tmp/w/site/m_rest.json')); out={}
r2=np.c_[r[:,0],r[:,2],-r[:,1]]   # z 朝上 → y 朝上
for b,n in enumerate(names):
    w=(W*(JN==b)).sum(1); s=ok&(w>.97)
    if s.sum()<12: print(n,'少',s.sum()); continue
    a,c=r2[s],p[s]; ca,cc=a.mean(0),c.mean(0); U,S,Vt=np.linalg.svd((a-ca).T@(c-cc)); D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); R=Vt.T@D@U.T; k=(S*np.diag(D)).sum()/((a-ca)**2).sum(); t=cc-k*R@ca; e=np.linalg.norm((k*(R@a.T)).T+t-c,axis=1); hd=np.linalg.inv(ibm[b])[:3,3]; print(n,s.sum(),'k',round(k,3),'殘差',e.mean().round(4),e.max().round(4),'關節差',np.round(k*R@np.array(rest[n]['h'])+t-hd,3) if n in rest else '')
    out[n]=(R,t,k)
np.savez('old.npz',p=p,r=r2,ok=ok,W=W,JN=JN,I=I,u=u,n=A['NORMAL'],ibm=ibm,names=names)
