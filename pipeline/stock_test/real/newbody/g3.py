"""讀原本選手的 GLB → old_K.npz（頂點、權重）、guard_K.npz（中性姿勢到綁定姿勢的骨頭位移）"""
import sys,numpy as np; sys.path.insert(0,'/tmp/bodies')
from fighter import *; from glb import load; from scipy.spatial.transform import Rotation as Ro
D,acc=load(W+f'site/{K}.glb'); P=D['meshes'][[n for n in D['nodes'] if n.get('name')=='Body'][0]['mesh']]['primitives'][0]; A={k:acc(i) for k,i in P['attributes'].items()}; I=acc(P['indices']).ravel(); sk=D['skins'][0]; names=[D['nodes'][j]['name'].replace('mixamorig:','') for j in sk['joints']]; ibm=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
w=A['WEIGHTS_0'].astype(float); w/=w.sum(1,keepdims=True); R=np.array([Ro.from_quat(REST[n]['g']).as_matrix() for n in names]); t=np.array([np.linalg.inv(ibm[b])[:3,3]-R[b]@J(n) for b,n in enumerate(names)])
np.savez(f('old'),p=A['POSITION'],W=w,JN=A['JOINTS_0'],I=I,u=A['TEXCOORD_0'],ibm=ibm,names=names); np.savez(f('guard'),R=R,t=t); print(K,len(w),'頂點')
