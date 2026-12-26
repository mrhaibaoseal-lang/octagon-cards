"""動作檔（duo_takes.json）原始姿勢的讀寫與骨架計算，骨頭長度取自選手的 glb。"""
import json,struct,numpy as np
from scipy.spatial.transform import Rotation as R
from pose import PAR
SH=lambda n:n.replace('mixamorig:','').replace('mixamorig','')
def skel(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); N=j['nodes']; ix={SH(x.get('name','')):i for i,x in enumerate(N)}; up={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    off={b:np.array(N[ix[b]].get('translation',[0,0,0]),float) for b in [*PAR,'Hips']}; G=np.eye(4); i=up.get(ix['Hips'])
    while i is not None:
        x=N[i]; M=np.eye(4); M[:3,:3]=R.from_quat(x.get('rotation',[0,0,0,1])).as_matrix()@np.diag(x.get('scale',[1,1,1])); M[:3,3]=x.get('translation',[0,0,0]); G=M@G; i=up.get(i)
    return off,G
class Raw:
    def __init__(s,f,B,sk):
        s.B=[SH(b) for b in B]; s.n=len(f['q'])//4//len(B); s.off,s.G=sk; q=np.array(f['q'],float).reshape(s.n,-1,4); s.L0=q; s.hip=np.array(f['p'],float).reshape(s.n,3)
        s.W={}; [s.W.__setitem__(b,(s.W[PAR[b]] if b in PAR else R.identity(s.n))*R.from_quat(q[:,i])) for i,b in enumerate(s.B)]; s.sc=np.cbrt(np.linalg.det(s.G[:3,:3]))
    def pos(s,b): return s.hip if b=='Hips' else s.pos(PAR[b])+s.W[PAR[b]].apply(s.off[b])
    def q(s):
        o=np.zeros_like(s.L0)
        for i,b in enumerate(s.B):
            l=(s.W[PAR[b]].inv()*s.W[b] if b in PAR else s.W[b]).as_quat(); l*=np.sign((l*s.L0[:,i]).sum(1))[:,None]; o[:,i]=l*1e4
        return np.round(o,1).reshape(-1).tolist()
