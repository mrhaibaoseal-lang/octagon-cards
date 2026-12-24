# 讀 100STYLE 的骨架 glb：回傳 fps、骨名、世界旋轉(四元數 xyzw)、世界位置、靜止姿勢
import json,struct,numpy as np
from scipy.spatial.transform import Rotation as Ro
T={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; NC={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p,fps=60):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c=NC[a['type']]; x=np.frombuffer(B,T[a['componentType']],a['count']*c,o).reshape(-1,c)
        return x/np.iinfo(x.dtype).max if a.get('normalized') else x.astype(float)
    N=J['nodes']; par={c:i for i,x in enumerate(N) for c in x.get('children',[])}; ch={}
    for c in J['animations'][0]['channels']: s=J['animations'][0]['samplers'][c['sampler']]; ch[c['target']['node'],c['target']['path']]=(acc(s['input'])[:,0],acc(s['output']))
    end=max(t[-1] for t,_ in ch.values()); tt=np.arange(0,end,1/fps); m=len(tt); order=[]; 
    def rec(i): order.append(i); [rec(c) for c in N[i].get('children',[])]
    [rec(r) for r in J['scenes'][0]['nodes']]
    def go(anim):
        k=m if anim else 1; G={}; X={}
        for i in order:
            x=N[i]; t=np.tile(x.get('translation',[0,0,0]),(k,1)).astype(float); q=np.tile(x.get('rotation',[0,0,0,1]),(k,1)).astype(float)
            if anim and (i,'translation') in ch: a,v=ch[i,'translation']; t=np.stack([np.interp(tt,a,v[:,c]) for c in range(3)],1)
            if anim and (i,'rotation') in ch:
                a,v=ch[i,'rotation']; v=v.copy()
                if len(v)>1:
                    s=np.where((v[1:]*v[:-1]).sum(1)<0,-1,1); v[1:]*=np.cumprod(s)[:,None]; q=np.stack([np.interp(tt,a,v[:,c]) for c in range(4)],1)
                else: q=np.tile(v,(k,1))
            R=Ro.from_quat(q)
            if i in par: G[i]=G[par[i]]*R; X[i]=X[par[i]]+G[par[i]].apply(t)
            else: G[i]=R; X[i]=t
        return G,X
    G,X=go(1); G0,X0=go(0); nm={N[i].get('name',str(i)):i for i in order}
    return nm,{a:G[i] for a,i in nm.items()},{a:X[i] for a,i in nm.items()},{a:G0[i] for a,i in nm.items()},{a:X0[i][0] for a,i in nm.items()},{N[i].get('name'):N[par[i]].get('name') for i in par}
