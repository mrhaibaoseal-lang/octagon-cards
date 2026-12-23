import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg; CF=cfg.load()
# 誇張化：GNM 的 identity=0 是平均臉，把「他和平均臉的差」放大，得到更像漫畫的本人
import numpy as np
from gnm.shape import gnm_numpy as G, gnm_landmarks as L
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); d=np.load('fit.png.npz'); I=d['identity'].reshape(-1); E=d['expression'].reshape(6,383); ex=(.5*(E[0]+E[1])).astype(np.float32)
c=L.load_landmarks(L.GNMLandmarksType.HEAD_SPARSE_68) if hasattr(L.GNMLandmarksType,'HEAD_SPARSE_68') else L.load_landmarks(list(L.GNMLandmarksType)[0])
b=dict(np.load('base.npz')); out={}
for k in (0,1,1.3,1.6):
    v=np.asarray(g(identity=(I*k).astype(np.float32),expression=ex),float); lm=(v[c.indices]*c.weights[...,None]).sum(1); out[f'v{k}']=v; out[f'lm{k}']=lm
    print(k,'臉寬',round(np.ptp(lm[[0,16],0])*1e3,1),'下顎寬',round(np.ptp(lm[[4,12],0])*1e3,1),'臉長',round((lm[27,1]-lm[8,1])*1e3,1),'鼻突',round((lm[30,2]-lm[27,2])*1e3,1),'眉眼距',round((lm[19,1]-lm[37,1])*1e3,1))
# 只誇張五官：眉毛以上、耳後、脖子都用本人原本的比例，不然頭頂會變蛋形
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); l1=out['lm1']; K=CF['head']['exaggerate']; vk=out['v1']+(out['v1.6']-out['v1'])*(K-1)/.6; lk=l1+(out['lm1.6']-l1)*(K-1)/.6
wt=lambda p:(ss(l1[24,1]+.030,l1[24,1]-.004,p[:,1])*ss(l1[8,1]-.045,l1[8,1]-.005,p[:,1])*ss(-.01,.05,p[:,2]))[:,None]
out['vb']=out['v1']+(vk-out['v1'])*wt(out['v1']); out['lmb']=l1+(lk-l1)*wt(l1); np.savez('cari.npz',**out)
