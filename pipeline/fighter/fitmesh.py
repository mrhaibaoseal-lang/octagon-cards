"""外來模型（Tripo 之類生成的頭或身體）當「形狀目標」：讓我們自己的網格去貼它的外形。
我們的頂點排列、UV、骨架權重都不變，只換位置；外來模型的網格和骨架不進遊戲。
  python fitmesh.py view 外來.glb 輸出資料夾 [--yaw 度]      正面、左右側、背面的灰模圖（標點用），視角存在 views.npz
頭用 fithead.py，身體用 newbody/fitbody.py，都用這裡的函式。"""
import sys, os, json, numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
VIEWS = {'front': 0, 'left': 90, 'back': 180, 'right': 270}   # 鏡頭繞到他本人的左手邊＝left（畫面上鼻子朝左）


def load(path):
    """讀 glb／obj／stl／ply。FBX 請先轉 GLB。回傳合併後的網格（保留貼圖座標）"""
    import trimesh
    s = trimesh.load(path, process=False)
    m = s.to_geometry() if hasattr(s, 'to_geometry') else s
    v = np.asarray(m.vertices, float); f = np.asarray(m.faces, int)
    if not np.isfinite(v).all() or len(f) < 100: raise SystemExit('外來模型是空的或有壞點：' + path)
    return m, v, f


def vnormal(v, T):
    f = np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]); o = np.zeros_like(v)
    for k in range(3): np.add.at(o, T[:, k], f)
    return o/np.linalg.norm(o, axis=1, keepdims=True).clip(1e-15)


def weld(v, eps):
    _, i, w = np.unique(np.round(v/eps).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    return i, w.ravel()


def clean(v, T):
    """焊起接縫，丟掉飛散的小碎片（面積不到最大塊的 3%）"""
    i, w = weld(v, np.ptp(v, axis=0).max()*1e-5); V = v[i]; F = w[T]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    n = len(V); g = sp.csr_matrix((np.ones(len(F)*2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n))
    c = sp.csgraph.connected_components(g, directed=False)[1][F[:, 0]]
    a = np.bincount(c, np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1))
    keep = a[c] >= .03*a.max(); print('外來模型', n, '點', len(F), '面，丟掉碎片', int((~keep).sum()), '面')
    return V, F[keep]


def sample(v, T, n, seed=0):
    """表面均勻取點：位置、平滑法線、三角形編號、重心座標"""
    r = np.random.default_rng(seed); a = np.linalg.norm(np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]), axis=1)
    t = r.choice(len(T), n, p=a/a.sum()); u = r.random((n, 2)); s = u.sum(1) > 1; u[s] = 1-u[s]; b = np.c_[1-u.sum(1), u]
    N = vnormal(v, T); q = (N[T[t]]*b[..., None]).sum(1); q /= np.linalg.norm(q, axis=1, keepdims=True).clip(1e-12)
    return (v[T[t]]*b[..., None]).sum(1), q, t, b


def yrot(d):
    a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def render(v, T, size=900, yaw=0., n=3_000_000):
    """正交灰模：y 朝上，鏡頭在 +z。回傳每個視角的圖、每像素的 3D 位置"""
    p, q, _, _ = sample(v, T, n); lo, hi = v.min(0), v.max(0); c = (lo+hi)/2; k = size*.92/np.linalg.norm((hi-lo)[[0, 2]]).clip((hi-lo)[1]); out = {}
    for nm, d in VIEWS.items():
        R = yrot(-d-yaw); x = (p-c)@R.T; m = q@R.T; ij = np.round(np.c_[size/2+k*x[:, 0], size/2-k*x[:, 1]]).astype(int)
        ok = (ij >= 0).all(1) & (ij < size).all(1); id_ = np.where(ok)[0]; id_ = id_[np.argsort(x[id_, 2])]
        P = np.full((size, size, 3), np.nan); im = np.full((size, size), 40, 'u1'); L = np.array([-.35, .5, .8]); L /= np.linalg.norm(L)
        a, b = ij[id_, 1], ij[id_, 0]; P[a, b] = p[id_]; im[a, b] = (70+175*np.clip(m[id_]@L, 0, 1)).astype('u1'); out[nm] = (im, P)
    return out


def pick(P, xy, r=4):
    """畫面上一點 → 表面 3D 位置（附近幾個像素取中位數）"""
    x, y = int(round(xy[0])), int(round(xy[1])); w = P[max(y-r, 0):y+r+1, max(x-r, 0):x+r+1].reshape(-1, 3); w = w[np.isfinite(w[:, 0])]
    if not len(w): raise SystemExit(f'標點 {xy} 沒點到模型')
    return np.median(w, axis=0)


def umeyama(a, b, scale=True, w=None):
    """a → b 的旋轉、倍率、平移：b ≈ s·R·a + t"""
    w = np.ones(len(a)) if w is None else np.asarray(w, float); w = w/w.sum(); ca, cb = w@a, w@b; x, y = a-ca, b-cb
    U, D, Vt = np.linalg.svd((y*w[:, None]).T@x); S = np.diag([1, 1, np.sign(np.linalg.det(U@Vt))]); R = U@S@Vt
    s = (D*np.diag(S)).sum()/(w@(x**2).sum(1)) if scale else 1.
    return R, s, cb-s*R@ca


class Target:
    """外來表面：給一點和法線，找最近而且朝向一致的表面"""
    def __init__(s, v, T, n=600_000):
        s.p, s.n, s.t, s.b = sample(v, T, n); s.tree = cKDTree(s.p)
    def near(s, x, m, k=8, cosmin=.4):
        d, i = s.tree.query(x, k=k, workers=-1); ok = (s.n[i]*m[:, None]).sum(2) > cosmin; j = np.where(ok, d, np.inf).argmin(1); r = np.arange(len(x))
        return i[r, j], np.where(ok.any(1), d[r, j], np.inf)


def icp(v, m, w, tg, it=40, scale=True, trim=.8):
    """把外來模型對到我們的頭（剛體＋倍率）的微調：回傳對外來點作用的 R,s,t。v、m＝我們的點和法線"""
    R, s, t = np.eye(3), 1., np.zeros(3)
    for _ in range(it):
        x = (v-t)@R/s; i, d = tg.near(x, m@R); ok = np.isfinite(d) & (w > 0)
        if ok.sum() < 50: break
        ok &= d <= np.quantile(d[ok], trim); R, s, t = umeyama(tg.p[i[ok]], v[ok], scale, w[ok])
    return R, s, t


def laplace(T, n):
    i = np.r_[T[:, 0], T[:, 1], T[:, 2]]; j = np.r_[T[:, 1], T[:, 2], T[:, 0]]; A = sp.coo_matrix((np.ones(len(i)*2), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); A.data[:] = 1
    d = np.asarray(A.sum(1)).ravel(); return sp.identity(n)-sp.diags(1/np.maximum(d, 1))@A


def nonrigid(v, T, tg, w, lock, steps=((300, .04), (100, .03), (30, .02), (8, .012), (2, .008), (.6, .006)), marks=None, inner=3, verbose=True, normal=None):
    """v 去貼 tg。w＝每點相信外來表面的程度（0～1），lock＝不准動的程度（0～1）。
    steps＝(平滑度, 最遠距離公尺)，由粗到細。marks＝(頂點編號, 目標位置, 權重)。回傳新位置"""
    n = len(v); L = laplace(T, n); LL = (L.T@L).tocsc(); d = np.zeros_like(v); used = np.zeros(n, bool); used[np.unique(T)] = 1
    for q, (lam, far) in enumerate(steps):
        for _ in range(inner):
            x = v+d; m = vnormal(x, T) if normal is None else normal(x); i, e = tg.near(x, m); ok = np.isfinite(e) & (e < far)
            a = np.where(ok, w*np.exp(-(np.where(ok, e, 0)/(far*.6))**2), 0.)*used
            r = tg.p[i]-x; g = np.where(ok[:, None], r, 0.); slide = m*(g*m).sum(1, keepdims=True)
            want = d+slide+(.15*(g-slide))                                            # 主要沿法線走，切線方向只跟一點點，五官不會被拖走
            H = lam*LL+sp.diags(a+50.*lock+1e-5); b = a[:, None]*want
            if marks is not None:
                mi, mt, mw = marks; M = np.zeros(n); B = np.zeros_like(v); mw = np.asarray(mw)*(4. if q < 3 else 1.)
                np.add.at(M, mi, mw); np.add.at(B, mi, mw[:, None]*(mt-v[mi])); H = H+sp.diags(M); b = b+B
            d = splu(H.tocsc()).solve(b)
        if verbose: print(f'  平滑 {lam:>5}  有貼到 {ok.mean()*100:3.0f}%  中位 {np.median(e[ok & (w > .5)])*1e3:.2f} mm  最大移動 {np.linalg.norm(d, axis=1).max()*1e3:.1f} mm')
    return v+d


def raster(T, uv, A, R):
    """每個頂點的資料內插到展開圖的每個像素（第一列＝v 0），空白處補最近的"""
    from scipy import ndimage as nd
    o = np.zeros((R, R, A.shape[1]), np.float32); hit = np.zeros((R, R), bool)
    for t, q in zip(T, (uv*R-.5)[T]):
        x0, y0 = np.maximum(np.floor(q.min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)), R-1).astype(int); d = (q[1, 1]-q[2, 1])*(q[0, 0]-q[2, 0])+(q[2, 0]-q[1, 0])*(q[0, 1]-q[2, 1])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        X = np.arange(x0, x1+1)[None]; Y = np.arange(y0, y1+1)[:, None]; a = ((q[1, 1]-q[2, 1])*(X-q[2, 0])+(q[2, 0]-q[1, 0])*(Y-q[2, 1]))/d; b = ((q[2, 1]-q[0, 1])*(X-q[2, 0])+(q[0, 0]-q[2, 0])*(Y-q[2, 1]))/d; c = 1-a-b; ok = (a > -.02) & (b > -.02) & (c > -.02)
        if ok.any(): o[y0:y1+1, x0:x1+1][ok] = (a[..., None]*A[t[0]]+b[..., None]*A[t[1]]+c[..., None]*A[t[2]])[ok]; hit[y0:y1+1, x0:x1+1][ok] = 1
    return o[tuple(nd.distance_transform_edt(~hit, return_distances=False, return_indices=True))], hit


def flips(a, b, T):
    f = lambda v: np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]])
    return int(((f(a)*f(b)).sum(1) < 0).sum())


if __name__ == '__main__':
    if len(sys.argv) < 4 or sys.argv[1] != 'view': raise SystemExit(__doc__)
    from PIL import Image
    yaw = float(sys.argv[sys.argv.index('--yaw')+1]) if '--yaw' in sys.argv else 0.
    os.makedirs(sys.argv[3], exist_ok=True); _, v, T = load(sys.argv[2]); v, T = clean(v, T); o = render(v, T, yaw=yaw)
    Image.fromarray(np.hstack([o[k][0] for k in VIEWS])).save(sys.argv[3]+'/views.png'); np.savez_compressed(sys.argv[3]+'/views.npz', yaw=yaw, **{k: o[k][1].astype('f4') for k in VIEWS})
    print('圖：', sys.argv[3]+'/views.png（每格 900 像素，順序：正面、他的左側、背面、他的右側）', '尺寸', np.ptp(v, axis=0).round(3))
