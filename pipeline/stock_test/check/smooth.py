"""手突然抽動的地方，把那幾格前後的手臂轉動抹平一點（打中那一刻前後 0.07 秒不動，力量要留著）。
python3 smooth.py 動作.json 輸出.json 段:人:邊:秒,…"""
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d


def main(a):
    d = json.load(open(a[0])); ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}; done = []
    for x in a[2].split(','):
        k, i, S, t = x.split(':'); T = d['takes'][k]; n = T['n']; q = np.array(T['f'][int(i)]['q'], float).reshape(n, -1, 4); f = np.arange(n) / 60
        w = np.clip(1.6 - np.abs(f - float(t)) / .13, 0, 1)
        for h in T.get('hits') or []: h = h['t'] if isinstance(h, dict) else h[0]; w = np.minimum(w, np.clip(np.abs(f - h) / .07 - .3, 0, 1))
        for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand'):
            v = q[:, ix[S + b]].copy(); v /= np.linalg.norm(v, axis=1, keepdims=True); s = np.cumprod(np.r_[1, np.where((v[1:] * v[:-1]).sum(1) < 0, -1, 1)]); v *= s[:, None]
            m = v + (gaussian_filter1d(v, 2.2, axis=0, mode='nearest') - v) * w[:, None]; m /= np.linalg.norm(m, axis=1, keepdims=True); g = w > .01; q[g, ix[S + b]] = np.round((m * s[:, None])[g] * 1e4, 1)
        T['f'][int(i)]['q'] = [int(x) if x == int(x) else x for x in q.ravel().tolist()]; done.append(k)
    json.dump(d, open(a[1], 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *dict.fromkeys(done))


if __name__ == '__main__':
    main(sys.argv[1:])
