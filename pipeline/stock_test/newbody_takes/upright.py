"""每根骨頭「站直時」的座標方向（從模型綁定姿勢算），refit.cjs 用。python3 -I upright.py → upright.json"""
import json, os, struct, sys
import numpy as np
from scipy.spatial.transform import Rotation as R
H = os.path.dirname(os.path.abspath(__file__)); UP = os.environ.get('UP', '/tmp/n/site')
def bind(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    s = j['skins'][0]; a = j['accessors'][s['inverseBindMatrices']]; v = j['bufferViews'][a['bufferView']]
    M = np.frombuffer(B, np.float32, a['count'] * 16, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 4, 4).transpose(0, 2, 1)
    return {j['nodes'][k]['name'].replace('mixamorig:', '').replace('mixamorig', ''): np.linalg.inv(m) for k, m in zip(s['joints'], M)}
U = {}
for k in 'mt':
    A = bind(f'{UP}/{k}.glb'); rs = json.load(open(f'{UP}/{k}_rest.json'))
    U[k] = {b: (R.from_quat(rs[b]['g']).inv() * R.from_matrix(A[b][:3, :3] / np.linalg.norm(A[b][:3, :3], axis=0))).as_quat().tolist() for b in rs if b in A}
    U[k + 'K'] = 1
y = rs['LeftFoot']['h'][1]; U['old'] = dict(ankh=y, ank=y * .929)   # .929＝舊身體的直向比例
json.dump(U, open(os.environ.get('OUT', H + '/upright.json'), 'w'))
