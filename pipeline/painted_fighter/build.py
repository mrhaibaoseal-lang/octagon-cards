"""各部位取網格：build.py [部位…]。輸出 $OPUS_WORK/p/<部位>.npz（架式姿勢的 V,F）。"""
import sys, time
from core import *
import body, head, gear, importlib
FT = importlib.import_module(FIGHTER) if FIGHTER else None
if FT: HEAD, NECK, SHELL = FT.head, FT.neck, FT.SHELL
else: HEAD, NECK, SHELL = head.head, head.neck, {}
def shape(n):
    S = Shape()
    if n == 'skin': body.torso(S); body.arm(S); body.leg(S); NECK(S); HEAD(S); gear.hand(S)
    elif n == 'face': body.torso(S); NECK(S); HEAD(S)   # 不含手，拳頭才不會和臉融在一起
    elif n == 'fist': body.arm(S); gear.hand(S)
    elif n in SHELL: HEAD(S)
    else: getattr(gear, n)(S)
    return S
REST = bool(os.environ.get('REST'))   # REST=1：頭擺正、不擺架式，拿來和正面照比對
if REST: OUT = W + '/rest'; os.makedirs(OUT, exist_ok=True)
P = Pose() if REST else guard(); hc = P.pt('head', (0, -.04, 1.72)); CUT = P.pt('neck', NK); CN = P.R['neck'] @ nz(A(0, -NS, 1))
mr = lambda s, v: np.asarray(v) if s == 'L' else MX @ np.asarray(v)
Hs = lambda s, t, f=0, o=0: mr(s, gear.H(t, f, o))
def bounds(n):
    if n == 'skin': return A(-.42, -.60, -.02), A(.42, .50, 1.66), .0034
    if n == 'face': return hc - A(.125, .15, .19), hc + A(.125, .15, .14), .00115
    if n in ('hair', 'beard', 'brows'): return hc - A(.12, .17, .26 if n == 'hair' else .19), hc + A(.12, .19, .14), .0011 if n != 'brows' or FT else .0008
    if n == 'shorts': c = P.pt('pelvis', (0, 0, .85)); return c - A(.32, .36, .27), c + A(.32, .36, .27), .0028
    raise KeyError(n)
def post(V, F, n):
    k = dict(skin=(2, 6, .26, 6, .8), face=(3, 10, .20, 10, .85), fist=(2, 5, .25, 6, .6), glove=(2, 6, .25, 6, .8), shorts=(3, 8, .30, 8, .9), hair=(1, 5, .3, 5, .7), beard=(1, 5, .3, 5, .7), brows=(1, 4, .3, 4, .7))[n]
    V = smooth(V, F, k[0]); return carve(V, F, k[1], k[2], k[3], k[4])
def ring(V, F, cuts, seed, neck=None):
    """切一圈再留下靠近 seed 的連通塊。cuts：[(點, 軸, 半徑)]，只切軸線附近，不會誤傷同高度的肩膀、前臂"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    keep = np.ones(len(V), bool) if neck is None else ~neck
    for c, a, r in cuts: h = (V - c) @ a; keep &= ~((np.abs(h - .006) < .006) & (np.linalg.norm(V - c - h[:, None] * a, axis=1) < r))
    G = F[keep[F].all(1)]; _, lab = connected_components(coo_matrix((np.ones(3 * len(G)), (G.ravel(), np.roll(G, 1, 1).ravel())), shape=(len(V),) * 2), directed=False)
    idx = np.flatnonzero(keep); return keep & (lab == lab[idx[np.argmin(((V[idx] - seed) ** 2).sum(1))]])
def clip(V, F, keep): m = keep[F].all(1); F = F[m]; u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)
def run(n):
    t = time.time(); S = shape(n); R = []
    if n in ('fist', 'glove'):
        for s in 'LR': c = P.pt('hand' + s, Hs(s, .02)); R.append((c - .16, c + .16, .0014))
    else: R.append(bounds(n))
    for i, (lo, hi, vx) in enumerate(R):
        D = S.eval(P, lo, hi, vx)
        if n in SHELL:   # 頭部曲面往外推一層；厚度為負的地方藏在皮膚下，最後裁掉
            g = np.stack(np.meshgrid(*[lo[q] + vx * np.arange(D.shape[q]) for q in range(3)], indexing='ij'), -1); near_ = np.abs(D) < .02; q = (g[near_] - P.t['head']) @ P.R['head']; th = SHELL[n](np.abs(q[:, 0]), q[:, 1], q[:, 2]); D[near_] -= th.astype(np.float32); V, F = mesh(D, lo, vx); V = smooth(V, F, 5); q = (V - P.t['head']) @ P.R['head']; V, F = clip(V, F, SHELL[n](np.abs(q[:, 0]), q[:, 1], q[:, 2]) > -.0005)
            np.savez(f'{OUT}/{n}.npz', V=V, F=F); print(n, D.shape, len(V), round(time.time() - t, 1), flush=True); continue
        V, F = mesh(D, lo, vx); V = post(V, F, n); h, nr = neckh(V, P)
        if FT and n in ('skin', 'face'):   # 脖子接縫：兩片都往內收一點，邊緣才不會浮成一條疤
            nr = nr < .13; V = V - vnormals(V, F) * (nr * (.0010 * ss(-.024, -.007, h) if n == 'skin' else .0004 * ss(.012, -.005, h)))[:, None]
        if FT and hasattr(FT, 'plump') and n in ('skin', 'face', 'shorts'): V = FT.plump(V, F, vnormals(V, F), P, n, smooth)
        if n == 'skin':
            V, F = clip(V, F, ring(V, F, [(P.pt('hand' + s, Hs(s, -.03)), P.R['hand' + s] @ mr(s, gear.ax), .06) for s in 'LR'], P.pt('spine', (0, -.1, 1.1)), (np.abs(h - .006) < .006) & (neckh(V, P)[1] < .13)))
        if n == 'face': V, F = clip(V, F, h > -.006)
        if n == 'fist': s = 'LR'[i]; x = P.pt('hand' + s, Hs(s, -.035)); V, F = clip(V, F, ((V - x) @ (P.R['hand' + s] @ mr(s, gear.ax)) > 0) & (np.linalg.norm(V - x, axis=1) < .23))
        np.savez(f"{OUT}/{n}{'LR'[i] if len(R) > 1 else ''}.npz", V=V, F=F); print(n, D.shape, len(V), round(time.time() - t, 1), flush=True)
def eyes():
    """眼球：單純的球，UV 之後用 3D 座標畫虹膜"""
    from skimage.measure import marching_cubes
    r = head.ER * .955; g = np.linspace(-1.1, 1.1, 48); X = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1); v, f, _, _ = marching_cubes(np.linalg.norm(X, axis=-1) - 1, 0); v = v * (g[1] - g[0]) - 1.1; v /= np.linalg.norm(v, axis=1)[:, None]
    V = np.vstack([np.array([P.pt('head', p) for p in v * r + head.EYE * np.array([x, 1, 1])]) for x in (1, -1)]); np.savez(f'{OUT}/eyes.npz', V=V, F=np.vstack([f, f + len(v)]))
if __name__ == '__main__':
    eyes()
    for n in sys.argv[1:] or ('skin', 'face', 'fist', 'glove', 'shorts', 'hair', 'beard', 'brows'): run(n)
