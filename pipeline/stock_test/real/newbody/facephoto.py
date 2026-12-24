"""全身照裡的臉（嘴巴周圍、鬍子）投到頭的貼圖上：python facephoto.py 代號 → face_代號.npz（顏色 Lab、可信度）
先用 refit_head.py 對好頭的角度，剩下幾個像素的誤差用特徵點內插補掉，鬍子才會落在對的位置。"""
import sys,json,numpy as np; sys.path[:0]=['/tmp/w','/tmp/bodies']
import fitpose as fp; from fitpose import *
from texlib import toLab,lab; from bbake import ras; from glb import load; import scipy.ndimage as nd
from scipy.interpolate import RBFInterpolator
R0=2048; x=np.load(H+f'pose_{K}.npz')['x']; L=np.load(H+f'lmi_{K}.npy'); hd=G.parts['Head']; rot,rt=un(x); Rm,t=G.fk({**G.fist,**rot},rt)
W=G.pose(hd,Rm,t)[0]; q=cam(W)[:,:2]; ks=[int(k) for k in MK['lm68']]; V=np.array([MK['lm68'][str(k)] for k in ks],float); q=q+RBFInterpolator(q[L[ks]],V-q[L[ks]],kernel='thin_plate_spline',smoothing=1.)(q)
J,acc=load(f'/tmp/w/site/{K}.glb'); pr=J['meshes'][[n for n in J['nodes'] if n.get('name')=='Head'][0]['mesh']]['primitives'][0]; T=acc(pr['indices']).reshape(-1,3); uv=acc(pr['attributes']['TEXCOORD_0']).astype(float); assert len(uv)==len(W)
fn=np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]]); n=np.zeros_like(W); [np.add.at(n,T[:,c],fn) for c in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; vd=np.array([0,cy,DST])-W; vd/=np.linalg.norm(vd,axis=1,keepdims=True); f=(n*vd).sum(1)
if np.median(f[L[ks]])<0: f=-f
r,hit=ras(T,uv[T],np.c_[q,f].astype('f4'),R0); bg=Image.new('RGBA',im.size,(120,90,70,255)); bg.alpha_composite(im); ph=toLab(lab(bg.convert('RGB'))).astype('f4')
o=np.stack([nd.map_coordinates(ph[...,c],[r[...,1],r[...,0]],order=1,mode='nearest') for c in range(3)],-1); w=np.clip((r[...,2]-.45)/.3,0,1)*hit
np.savez_compressed(H+f'face_{K}.npz',lab=o.astype('f2'),w=w.astype('f2'),q=r[...,:2].astype('f4'),f=(r[...,2]*hit).astype('f2')); print(K,'臉部投影',o[w>.9].mean(0).round(1))
