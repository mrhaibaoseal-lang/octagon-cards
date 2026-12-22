"""把一顆現成的頭（只在本機，不進 repo）轉成曲面場，讓 core.Shape 可以和脖子、眼睛融合。
輸入 .work/ref/ref_head.npz（V,F）；輸出靜止座標的距離格點快取 .work/ref/sdf.npz。對位：眼高、嘴高、鼻尖。"""
import os; from core import *; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
R = (W[:-len(FIGHTER) - 1] if FIGHTER else W) + '/ref'; SC = .4026; LO, HI, VX = A(-.115, -.205, 1.50), A(.115, .085, 1.865), .0015
def to_rest(V): return V * SC + A(0, -.0272, 1.7155 - .154 * SC)
def build():
    d = np.load(R + '/ref_head.npz'); V = to_rest(d['V'].astype(float)); _, i, inv = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True); V = V[i]; F = inv.ravel()[d['F']]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; col = d['C'][i]
    lum = col.mean(1); z, y = V[:, 2], V[:, 1]; hairy = ((z > 1.775) | ((y > -.095) & (z > 1.72)) | ((z < 1.668) & (z > 1.565) & (y < -.05) & (np.hypot(V[:, 0] / .030, (z - 1.637) / .008) > 1))).astype(float)
    M = adj(F, len(V))
    for _ in range(6): hairy = M @ hairy
    for k in range(26): X = M @ V - V; V = V + .5 * X * (hairy if k > 2 else 1)[:, None] if k > 2 else V + .5 * X   # 毛髮顆粒磨掉，臉只輕磨
    from scipy.ndimage import label, distance_transform_edt, gaussian_filter
    B = [(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)]; P_ = np.vstack([V] + [V[F[:, 0]] * a + V[F[:, 1]] * b + V[F[:, 2]] * c for a, b, c in B]); P_ = P_[((P_ > LO - .01) & (P_ < HI + .01)).all(1)]
    n = np.ceil((HI - LO) / VX).astype(int) + 1; g = np.stack(np.meshgrid(*[LO[q] + VX * np.arange(n[q]) for q in range(3)], indexing='ij'), -1).reshape(-1, 3); r = cKDTree(P_).query(g, distance_upper_bound=.012, workers=8)[0].reshape(n); r = np.minimum(r, .012)
    for w in (.0025, .0035, .0045, .006):   # 從外面灌水；網格有小洞，牆厚加到不漏為止
        lab, _ = label(r > w); O = lab == lab[0, 0, -1]; I = (r > w) & ~O
        if I.mean() > .08: break
    print('wall', w, 'inside', round(float(I.mean()), 3)); s = np.where(distance_transform_edt(~O) < distance_transform_edt(~I), r, -r); np.savez(R + '/sdf.npz', D=gaussian_filter(s, 1.15).astype(np.float32))
_D = None
def sdf(x, y, z):
    global _D
    if _D is None:
        if not os.path.exists(R + '/sdf.npz'): build()
        _D = np.load(R + '/sdf.npz')['D']
    p = np.stack([(np.asarray(q) - l) / VX for q, l in zip((x, y, z), LO)]); return map_coordinates(_D, p, order=1, mode='constant', cval=.05)
def surf(x, z): ys = np.arange(-.20, -.08, .0003); d = sdf(np.full(len(ys), x), ys, np.full(len(ys), z)); return ys[np.argmax(d < 0)]
if __name__ == '__main__':
    build(); print('inside', sdf(A(0), A(-.05), A(1.75)), 'outside', sdf(A(0), A(-.2), A(1.75))); print('nose', surf(0, 1.68), 'eye', [round(float(surf(s * x, 1.7155)), 4) for x in (.030, .035) for s in (1, -1)], 'chin', surf(0, 1.60))
