"""腳掌陷進墊子：腳踝抬高、膝蓋跟著彎，骨盆和腳掌的方向不變。gate.cjs --fix 會自動叫它。
python3 footfix.py 動作.json m.glb t.glb 輸出.json 需求.json      需求＝[[段,人,'Left'|'Right',[每格要抬幾公尺]],…]"""
import json, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armfix import dot, fk, frame, glb, un


def main(a):
    d = json.load(open(a[0])); G = {'m': glb(a[1]), 't': glb(a[2])}; ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}; done = []
    for k, i, S, need in json.load(open(a[4])):
        T = d['takes'][k]; n = T['n']; need = np.minimum(gaussian_filter1d(np.array(need, float), 4, mode='nearest') * 1.15, .16); R, P, q, *_ = fk(G[T['who'][i][0]], d['bones'], T['f'][i], n); H, K, A = [P[S + b] for b in ('UpLeg', 'Leg', 'Foot')]
        A1 = A + need[:, None] * [0, 1, 0]; l1, l2 = np.linalg.norm(K - H, axis=1), np.linalg.norm(A - K, axis=1); v = A1 - H; D = np.minimum(np.linalg.norm(v, axis=1), (l1 + l2) * .9995); v = un(v); x = (l1 ** 2 - l2 ** 2 + D * D) / (2 * D); h = np.sqrt(np.maximum(l1 ** 2 - x * x, 0)); e = K - H; e = un(e - v * dot(e, v)[:, None])
        K1 = H + v * x[:, None] + e * h[:, None]; A1 = H + v * D[:, None]; p0, p1 = np.cross(K - H, A - K), np.cross(K1 - H, A1 - K1); turn = lambda a, b: frame(b, p1) * frame(a, p0).inv()
        N = {'UpLeg': turn(K - H, K1 - H) * R[S + 'UpLeg'], 'Leg': turn(A - K, A1 - K1) * R[S + 'Leg'], 'Foot': R[S + 'Foot']}; par = dict(UpLeg=R['Hips'], Leg=N['UpLeg'], Foot=N['Leg']); Q = np.array(T['f'][i]['q'], float).reshape(n, -1, 4); g = need > .0005
        for b, r in N.items(): m = (par[b].inv() * r).as_quat(); m *= np.sign(dot(m, Q[:, ix[S + b]]))[:, None]; Q[g, ix[S + b]] = np.round(m[g] * 1e4, 1)
        T['f'][i]['q'] = [int(x) if x == int(x) else x for x in Q.ravel().tolist()]; done.append(k)
    json.dump(d, open(a[3], 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *dict.fromkeys(done))


if __name__ == '__main__':
    main(sys.argv[1:])
