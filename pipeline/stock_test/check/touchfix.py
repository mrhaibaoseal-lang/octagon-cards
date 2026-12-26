"""手扶著對方卻隔著一段空隙：整隻手順著最近的皮膚方向貼過去（掌心方向不變）。gate.cjs --fix 會自動叫它。
python3 touchfix.py 動作.json m.glb t.glb 輸出.json 空隙.json   （空隙.json：[[段, 人, 邊, [起, 迄], [[秒, 公分, 手骨座標的方向 x, y, z],…]],…]）"""
import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from push import glb, shift


def main(a):
    d = json.load(open(a[0])); G = {'m': glb(a[1]), 't': glb(a[2])}
    for k, i, S, (t0, t1), L in json.load(open(a[4])):
        n = d['takes'][k]['n']; t = np.arange(n) / 60; L = np.array(L); g = np.stack([np.interp(t, L[:, 0], L[:, c]) for c in range(1, 5)], 1); c = np.clip(t, t0, t1); g = np.stack([np.interp(c, t, g[:, j]) for j in range(4)], 1) # 頭尾照最近的那一格
        w = np.clip(np.minimum((t - t0 + .2) / .2, (t1 + .2 - t) / .2), 0, 1); w = w * w * (3 - 2 * w); v = gaussian_filter1d(g[:, 1:] * np.clip(1 - .3 / np.maximum(g[:, :1], .3), 0, 1), 4, axis=0, mode='nearest') * w[:, None]
        print(k, '紅藍'[i], S, f"貼過去 {shift(d, G, k, i, [S + 'Arm', S + 'ForeArm', S + 'Hand'], lambda R: R[S + 'Hand'].apply(v)):.1f} 公分")
    json.dump(d, open(a[3], 'w'), separators=(',', ':'), ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1:])
