"""腳踝勾過頭（膝蓋跪壓到腳尖前面）自動修：腳掌前端釘在原地，腳跟抬起來，膝蓋跟著調整。髖和腳尖都不動。
python3 legfix.py 動作.json 骨頭.json 站直.json m.glb t.glb [輸出.json] [段…]
骨頭.json＝bones.js 倒出來的；站直.json＝upright.py 算的（rom.py 用同一份）；沒給輸出＝只列出不過的。"""
import json, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, os.path.join(HD, '../newbody_takes')]
from armfix import KEEP, dot, fk, frame, glb, un
from rom import LIM, angles
MAX, AIM = LIM['踝上勾'][1], LIM['踝上勾'][1] - 4


def ankle(S, bones, f, n, side, need, up):
    """need：每格要少勾幾度"""
    R, P, q, ix, _ = fk(S, bones, f, n); H, K, A, T = [P[side + b] for b in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
    D = R[side + 'Foot'] * Rot.from_quat(up[side + 'Foot']).inv(); X = Rot.from_rotvec(D.apply([1, 0, 0]) * np.radians(need)[:, None]) # 腳掌往下壓
    A1 = T + X.apply(A - T); l1, l2 = np.linalg.norm(K - H, axis=1), np.linalg.norm(A - K, axis=1); v = A1 - H; d = np.minimum(np.linalg.norm(v, axis=1), (l1 + l2) * .9995); v = un(v)
    x = (l1 ** 2 - l2 ** 2 + d * d) / (2 * d); h = np.sqrt(np.maximum(l1 ** 2 - x * x, 0)); k = K - H; k = un(k - v * dot(k, v)[:, None]); K1 = H + v * x[:, None] + k * h[:, None]
    pole = lambda a, b, c: np.cross(b - a, c - b); p0, p1 = pole(H, K, A), pole(H, K1, A1); turn = lambda a, b: frame(b, p1) * frame(a, p0).inv()
    N = {'UpLeg': turn(K - H, K1 - H) * R[side + 'UpLeg'], 'Leg': turn(A - K, A1 - K1) * R[side + 'Leg'], 'Foot': X * R[side + 'Foot']}; N['ToeBase'] = R[side + 'ToeBase'] # 腳趾照舊貼地
    par = dict(UpLeg=R['Hips'], Leg=N['UpLeg'], Foot=N['Leg'], ToeBase=N['Foot']); w = np.clip(need / 1.5, 0, 1)[:, None]; o = {}
    for b, r in N.items(): a = (par[b].inv() * r).as_quat(); a0 = q[:, ix[side + b]]; a *= np.sign(dot(a, a0) + 1e-12)[:, None]; o[side + b] = un(a0 + (a - a0) * w)
    return o


def main(a):
    out = a.pop(5) if len(a) > 5 and a[5].endswith('.json') else None; d, D, UP = [json.load(open(x)) for x in a[:3]]; G = {'m': glb(a[3]), 't': glb(a[4])}; done = []
    for k in a[5:] or d['takes']:
        T = d['takes'][k]; n = T['n']
        for i in ([0] if T.get('solo') else [0, 1]):
            w = T['who'][i][0]; o = angles(dict(D[k], who=T['who']), i, D[k]['bones'], UP[w])
            for s, z in (('Left', '左'), ('Right', '右')):
                v = o[z + '踝上勾']
                if v.max() <= MAX: continue
                print(k, '紅藍'[i] + z + '踝', f'上勾 {v.max():.0f} 度（{v.argmax() / 60:.2f} 秒，上限 {MAX}）')
                if not out or k in KEEP: continue
                need = np.maximum(0, v - AIM); need = np.maximum(need, gaussian_filter1d(need, 6, mode='nearest')) * 1.15; new = ankle(G[w], d['bones'], T['f'][i], n, s, gaussian_filter1d(need, 2, mode='nearest'), UP[w])
                q = np.array(T['f'][i]['q'], float).reshape(n, -1, 4); ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}
                for b, x in new.items():
                    if b in ix: q[:, ix[b]] = np.round(x * 1e4, 1)
                T['f'][i]['q'] = [int(x) if x == int(x) else x for x in q.ravel().tolist()]; done.append(k)
    if out: json.dump(d, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *dict.fromkeys(done))


if __name__ == '__main__':
    main(sys.argv[1:])
