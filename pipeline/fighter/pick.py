# 讀點：python pick.py 照片編號 x,y x,y …（座標是 ruler_k.jpg 左半張的像素）→ 每點的 角度 deg、高度 y、左右 x（公尺，照片左側為負）
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cfg
import numpy as np
B = np.load('base_fit.npz'); m = np.load('mesh.npz'); T = np.load('uv.npz')['T']; q = cfg.canon(B['v'], B); k = sys.argv[1]
P = m[f'c{k}'].astype(float); s = np.c_[5760 * P[:, 0] / P[:, 2] + 384, 5760 * P[:, 1] / P[:, 2] + 480]; e = 1140 / 768; f = 1480 / 1000
A, U, V = s[T[:, 0]], s[T[:, 1]] - s[T[:, 0]], s[T[:, 2]] - s[T[:, 0]]; det = U[:, 0] * V[:, 1] - U[:, 1] * V[:, 0]; det[abs(det) < 1e-9] = 1e-9
for a in sys.argv[2:]:
    x, y = map(float, a.split(',')); d = np.array([(200 + x * e) / 2, (260 + y * f) / 2]) - A
    u = (d[:, 0] * V[:, 1] - d[:, 1] * V[:, 0]) / det; v = (U[:, 0] * d[:, 1] - U[:, 1] * d[:, 0]) / det; h = np.where((u >= 0) & (v >= 0) & (u + v <= 1))[0]
    if not len(h): print(a, '在頭外'); continue
    i = min(h, key=lambda i: P[T[i], 2].mean()); r = q[T[i]].T @ [1 - u[i] - v[i], u[i], v[i]]
    print(a, f'deg {np.degrees(np.arctan2(abs(r[0]), r[2] - .03)):.0f}  y {r[1]:.4f}  x {r[0]:+.4f}')
