"""握拳定住時手腕往手背（或手心）折的，把拳頭轉回跟前臂一直線。只轉手掌，其他骨頭不動；貼著對方、撐地的手不動。
python3 wristfix.py 動作.json 骨頭.json m.glb t.glb 輸出.json [段…]"""
import json, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import Take, fists, SIDE, FPS
from armfix import Arm, KEEP, deg, dot, fk, glb, page, un
AIM = 8


def main(a):
    d, D = json.load(open(a[0])), json.load(open(a[1])); G = {'m': glb(a[2]), 't': glb(a[3])}; ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}; done = []
    for k in a[5:] or d['takes']:
        w = d['takes'][k]
        if k in KEEP or k not in D: continue
        T = Take(k, D[k]); n = T.n; bad = {x['who'][:2] for x in fists(T, w)}; sk = [G[x[0]] for x in w['who']]
        for i in ([0] if w.get('solo') else [0, 1]):
            g = w['f'][i].get('g'); g = np.array(g, float).reshape(n, 2, -1).mean(-1) if g else np.zeros((n, 2))
            for j, (S, z, sg) in enumerate(SIDE):
                if '紅藍'[i] + z not in bad: continue
                ar = Arm(sk, page(D[k], sk, ix), i, S, sg); ar.contact(); ar.touch = ar.touch + (9 if w.get('solo') else 0); f = un(ar.W - ar.E); b = deg(np.arccos(np.clip(dot(f, ar.hm), -1, 1)))
                m = np.clip((10 - g[:, j]) / 4, 0, 1) * np.clip((ar.touch[:, 0] - .01) / .03, 0, 1); ex = np.maximum(0, b - AIM) * m; ex = np.minimum(gaussian_filter1d(ex, 3, mode='nearest'), np.maximum(0, b - AIM * .5))
                R = fk(sk[i], d['bones'], w['f'][i], n)[0]; ax = un(np.cross(ar.hm, f)); q = (R[S + 'ForeArm'].inv() * Rot.from_rotvec(ax * np.radians(ex)[:, None]) * R[S + 'Hand']).as_quat()
                A = np.array(w['f'][i]['q'], float).reshape(n, -1, 4); q *= np.sign(dot(q, A[:, ix[S + 'Hand']]))[:, None]; t = ex > .3; A[t, ix[S + 'Hand']] = np.round(q[t] * 1e4, 1); w['f'][i]['q'] = [int(x) if x == int(x) else x for x in A.ravel().tolist()]
                print(f"{k} {'紅藍'[i]}{z}拳：手腕最多轉回 {ex.max():.0f} 度"); done.append(k)
    json.dump(d, open(a[4], 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *dict.fromkeys(done))


if __name__ == '__main__':
    main(sys.argv[1:])
