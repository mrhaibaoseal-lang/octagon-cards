"""頸部接縫：把身體那片的上緣貼到臉那片的表面，兩片解析度不同也不會有縫。run.sh 在 skin、face 都建好後自動跑。"""
from core import *; from scipy.spatial import cKDTree
o = OUT if not os.environ.get('REST') else W + '/rest'; P = Pose() if os.environ.get('REST') else guard(); s, f = np.load(o + '/skin.npz'), np.load(o + '/face.npz'); V, F, G, H = s['V'].copy(), s['F'], f['V'], f['F']
h, r = neckh(V, P); hg = neckh(G, P)[0]; N, NG = vnormals(V, F), vnormals(G, H); e = np.flatnonzero((h > -.0045) & (r < .135)); g = np.flatnonzero(hg < .02)
d, i = cKDTree(G[g]).query(V[e], k=6); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); off = (((G[g][i] - V[e][:, None]) * NG[g][i]).sum(-1) * w).sum(1) - .0004; off = off.clip(-.006, .006)   # 沿法線差多少
b = np.flatnonzero((h > -.045) & (r < .15)); d, i = cKDTree(V[e]).query(V[b], k=12); w = 1 / (d + 2e-3) ** 2; w /= w.sum(1, keepdims=True); V[b] += N[b] * ((off[i] * w).sum(1) * ss(-.045, -.006, h[b]) * ss(.15, .13, r[b]))[:, None]
np.savez(o + '/skin.npz', V=V, F=F); print('seam', len(e), 'mean', round(float(np.abs(off).mean()) * 1000, 2), 'mm')
