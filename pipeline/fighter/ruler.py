# 量尺：把設定檔用的座標（角度 deg、高度 y）畫在照片上，直接讀髮際線、鬢角、鬍子邊界的數字，不用猜。
# python ruler.py 照片編號… → ruler_k.jpg（左：原照片，右：加格線；紅線每 0.05 公尺、黃線每 0.01、藍線每 10 度）
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cfg
import numpy as np
from PIL import Image, ImageDraw, ImageFont
B = np.load('base_fit.npz'); m = np.load('mesh.npz'); T = np.load('uv.npz')['T']; q = cfg.canon(B['v'], B)
th = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2] - .030)); y = q[:, 1]; Z = 2
F = ImageFont.load_default(18)
for k in map(int, sys.argv[1:]):
    P = m[f'c{k}'].astype(float); s = np.c_[5760 * P[:, 0] / P[:, 2] + 384, 5760 * P[:, 1] / P[:, 2] + 480] * Z
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); vis = (n * P[T].mean(1)).sum(1) < 0
    zb = {}; c = s[T].mean(1); d = P[T].mean(1)[:, 2]; g = (c // 24).astype(int)
    for i in np.where(vis)[0]: zb[tuple(g[i])] = min(zb.get(tuple(g[i]), 9), d[i])
    vis &= np.array([d[i] < zb.get(tuple(g[i]), 9) + .02 for i in range(len(T))])
    im = Image.open(f'set/{k}.png').resize((768 * Z, 960 * Z), Image.LANCZOS); o = im.copy(); D = ImageDraw.Draw(im, 'RGBA'); lab = {}
    def iso(f, v, col, w, name):
        a = f[T] - v; best = None
        for i in np.where(vis & (a.min(1) < 0) & (a.max(1) > 0) & (np.ptp(f[T], axis=1) < 40))[0]:
            pts = []
            for a0, b0 in ((0, 1), (1, 2), (2, 0)):
                if a[i, a0] * a[i, b0] < 0: t = a[i, a0] / (a[i, a0] - a[i, b0]); pts.append(tuple(s[T[i, a0]] * (1 - t) + s[T[i, b0]] * t))
            if len(pts) == 2:
                D.line(pts, fill=col, width=w)
                if best is None or (pts[0][0] > best[0] if f is y else pts[0][1] < best[1]): best = pts[0]
        if best and name: D.text((best[0] + 4, best[1] - 20), name, fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    for v in np.arange(.15, .43, .01): big = round(v * 100) % 5 == 0; iso(y, v + 1e-6, (255, 40, 40, 230) if big else (255, 230, 0, 130), 3 if big else 1, f'{v:.2f}')
    for v in range(10, 180, 10): iso(th, v, (40, 170, 255, 170), 1, str(v))
    S = Image.new('RGB', (1536, 1000)); b = (200, 260, 1340, 1740); S.paste(o.crop(b).resize((768, 1000)), (0, 0)); S.paste(im.crop(b).resize((768, 1000), Image.LANCZOS), (768, 0)); S.save(f'ruler_{k}.jpg', quality=90)
