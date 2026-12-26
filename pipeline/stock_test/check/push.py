"""把一隻手或一隻腳在一段時間內整個挪開幾公分（自動修不掉的穿模用）。手掌、腳掌的方向不變，手肘或膝蓋跟著調整。
python3 push.py 進.json 出.json m.glb t.glb 段 誰(0紅1藍) Left|Right 手|腳 t0 t1 x,y,z [轉手肘或膝蓋幾度] [帶進帶出秒數]
x,y,z＝世界座標的公尺；t0～t1 是全量，前後再帶進帶出。改完一定要再跑 gate.cjs 並近拍。"""
import json, os, sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armfix import dot, fk, frame, glb, un


def shift(d, G, k, i, N, D, sw=0):
    """N：三根骨頭（上臂、前臂、手，或大腿、小腿、腳）；D：每格末端要挪多少（世界座標，公尺）；sw：手肘或膝蓋繞著轉幾度"""
    T = d['takes'][k]; f, n = T['f'][i], T['n']; R, P, q, ix, _ = fk(G[T['who'][i][0]], d['bones'], f, n); A, B, C = [P[x] for x in N]; D = np.asarray(D(R) if callable(D) else D, float); on = np.linalg.norm(D, axis=1) + np.abs(sw) > 1e-5
    C1 = C + D; l1, l2 = np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1); v = C1 - A; r = np.linalg.norm(v, axis=1); m = np.where(on, np.minimum(r, (l1 + l2) * .995), r); v = un(v)
    x = (l1 ** 2 - l2 ** 2 + m * m) / (2 * m); h = np.sqrt(np.maximum(l1 ** 2 - x * x, 0)); p = B - A; p = un(p - v * dot(p, v)[:, None]); p = Rot.from_rotvec(v * np.radians(np.broadcast_to(sw, n))[:, None]).apply(p); B1 = A + v * x[:, None] + p * h[:, None]; C1 = A + v * m[:, None]
    p0, p1 = np.cross(B - A, C - B), np.cross(B1 - A, C1 - B1); W = {N[0]: frame(B1 - A, p1) * frame(B - A, p0).inv() * R[N[0]], N[1]: frame(C1 - B1, p1) * frame(C - B, p0).inv() * R[N[1]], N[2]: R[N[2]]}
    pa = R['Hips' if 'UpLeg' in N[0] else N[0].replace('Arm', 'Shoulder')]; o = np.array(f['q'], float).reshape(n, -1, 4)
    for b in N: y = (pa.inv() * W[b]).as_quat(); y *= np.sign(dot(y, q[:, ix[b]]) + 1e-12)[:, None]; pa = W[b]; o[on, ix[b]] = np.round(y[on] * 1e4, 1)
    f['q'] = [int(z) if z == int(z) else z for z in o.ravel().tolist()]; return np.linalg.norm(C1 - C, axis=1).max() * 100


def main(a):
    d = json.load(open(a[0])); k, i, S, leg = a[4], int(a[5]), a[6], a[7] == '腳'; t0, t1 = float(a[8]), float(a[9]); D = np.array(list(map(float, a[10].split(','))))
    sw = float(a[11]) if len(a) > 11 else 0; fade = float(a[12]) if len(a) > 12 else .2; t = np.arange(d['takes'][k]['n']) / 60; w = np.clip(np.minimum((t - t0 + fade) / fade, (t1 + fade - t) / fade), 0, 1); w = w * w * (3 - 2 * w)
    cm = shift(d, {'m': glb(a[2]), 't': glb(a[3])}, k, i, [S + x for x in (('UpLeg', 'Leg', 'Foot') if leg else ('Arm', 'ForeArm', 'Hand'))], w[:, None] * D, sw * w)
    print(k, '紅藍'[i], S, a[7], f'實際最多挪 {cm:.1f} 公分'); json.dump(d, open(a[1], 'w'), separators=(',', ':'), ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1:])
