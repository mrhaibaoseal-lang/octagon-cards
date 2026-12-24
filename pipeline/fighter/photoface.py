# 把本人照片的五官細節投到臉的貼圖上（眉、眼皮、唇、鬍渣、皺紋都是他自己的，不是手畫的）
# 先在照片上減掉大範圍的明暗，只留細節，才能接到手繪的光影上。設定：head.photo = {"use": [照片編號與權重], "amount": 細節強度, "crisp": 筆觸之後疊回多少清楚的細節}
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as GF, map_coordinates as MC, minimum_filter as MIN, zoom
from skimage.color import rgb2lab
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def _low(L, m, wide):    # 只算膚色的大範圍平均，縮 4 倍算比較快
    q = lambda x: x[:x.shape[0] // 4 * 4, :x.shape[1] // 4 * 4].reshape(x.shape[0] // 4, 4, x.shape[1] // 4, 4).mean((1, 3)); g = GF(q(m), wide / 4) + 1e-4
    return np.stack([zoom(GF(q(L[..., c] * m), wide / 4) / g, 4, order=1) for c in range(3)], 2)

def detail(k, wide=110, keep=0., dark=None):
    a = np.asarray(Image.open(f'v2/p{k}.png').convert('RGBA')); L = rgb2lab(a[..., :3]); m = (a[..., 3] > 128).astype(float)
    if dark: m = m * ss(dark[0], dark[1], L[..., 0])    # 濃鬍、黑髮佔一大片時，先用明度把毛髮排除，不然整片會被當成膚色減掉
    for _ in range(3):                                  # 反覆排除比四周暗的（眉、眼、鬍、唇），剩下的才算膚色
        s = _low(L, m, wide); m = (a[..., 3] > 128) * ss(-14, -5, L[..., 0] - s[..., 0]) * ss(16, 8, L[..., 0] - s[..., 0]) * (ss(dark[0], dark[1], L[..., 0]) if dark else 1)
    d = L - s; d[..., 0] = np.where(d[..., 0] > 0, 5 * np.tanh(d[..., 0] / 5), d[..., 0])    # 反光壓低
    if keep: hl = ss(0, 8, (L - s)[..., 0]); d[..., 1:] = np.where(d[..., 1:] < 0, d[..., 1:] * (1 - hl[..., None]), d[..., 1:])    # 反光處顏色會變灰，不要帶進貼圖
    return d * (a[..., 3:4] > 128)

def project(tri, W, T, use, wide=110, keep=0., dark=None):
    m = np.load('mesh.npz'); num = 0; den = 1e-6
    for k, g in use:
        P = m[f'c{k}'].astype(float); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); o = np.zeros_like(P); [np.add.at(o, T[:, i], n) for i in range(3)]; o /= np.linalg.norm(o, axis=1, keepdims=True).clip(1e-12)
        q = (P[tri] * W[..., None]).sum(1); nt = (o[tri] * W[..., None]).sum(1); x, y = 11520 * q[:, 0] / q[:, 2] + 768, 11520 * q[:, 1] / q[:, 2] + 960
        f = -(nt * q).sum(1) / np.linalg.norm(q, axis=1)                    # 面向鏡頭的程度
        xi, yi = np.clip(x / 4, 0, 383).astype(int), np.clip(y / 4, 0, 479).astype(int); Z = np.full((480, 384), 9e9); np.minimum.at(Z, (yi, xi), np.abs(q[:, 2])); vis = np.abs(q[:, 2]) < MIN(Z, 3)[yi, xi] + .012
        w = g * (ss(.42, .75, f) if keep else ss(.30, .62, f)) * vis;
        if keep: al = np.asarray(Image.open(f'v2/p{k}.png').convert('RGBA'))[::4, ::4, 3] > 128; w = w * MC(GF(MIN(al.astype(float), 9), 3), [y / 4, x / 4], order=1, mode='nearest')    # 靠輪廓的地方有背景和邊光，不用
        d = detail(k, wide, keep, dark); num = num + w[:, None] * np.stack([MC(d[..., c], [y, x], order=1, mode='nearest') for c in range(3)], 1); den = den + w
    return num / den[:, None], np.clip(den / max(g for _, g in use) * 1.5, 0, 1)
