"""核心：骨架＋曲面場。每個控制點都掛在某根骨頭上，先擺姿勢再融合，所以肌肉在關節處自然相連，不需要現成人體。
座標：公尺，z 向上，角色面向 -Y，角色左手邊 +X。形狀都寫在對稱的靜止姿勢，再由骨頭帶到架式。"""
import numpy as np, math, os
from numba import njit, prange
from scipy.spatial import ConvexHull
W = os.environ.get('OPUS_WORK', '/tmp/painted_fighter'); FIGHTER = os.environ.get('FIGHTER', '')  # 空＝原創選手；否則載入 <名字>.py
if FIGHTER: W += '/' + FIGHTER
OUT = W + '/p'; os.makedirs(OUT, exist_ok=True)
A = lambda *v: np.array(v, float)
def nz(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rot(ax, deg):
    x, y, z = nz(ax); a = math.radians(deg); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def euler(r): return rot((0, 0, 1), r[2]) @ rot((0, 1, 0), r[1]) @ rot((1, 0, 0), r[0])

# ───────── 骨架 ─────────
J = dict(pelvis=A(0, .012, .985), spine=A(0, .012, 1.09), chest=A(0, .02, 1.22), neck=A(0, .008, 1.50), head=A(0, -.012, 1.60), clav=A(.03, -.02, 1.455), sho=A(.196, .016, 1.448), elb=A(.300, .024, 1.180), wri=A(.390, .010, .938), hip=A(.094, .008, .945), knee=A(.108, -.006, .510), ank=A(.114, .030, .085), toe=A(.128, -.115, .02))
BONES = ['pelvis', 'spine', 'chest', 'neck', 'head'] + [b + s for s in 'LR' for b in ('clav', 'uarm', 'farm', 'hand', 'thigh', 'shin', 'foot')]
PARENT = dict(pelvis=None, spine='pelvis', chest='spine', neck='chest', head='neck')
for s in 'LR': PARENT.update({'clav' + s: 'chest', 'uarm' + s: 'clav' + s, 'farm' + s: 'uarm' + s, 'hand' + s: 'farm' + s, 'thigh' + s: 'pelvis', 'shin' + s: 'thigh' + s, 'foot' + s: 'shin' + s})
MX = np.diag([-1., 1, 1])
def jp(n, s='L'): p = J[n]; return p if s == 'L' else MX @ p
HEADJ = dict(clav='clav', uarm='sho', farm='elb', hand='wri', thigh='hip', shin='knee', foot='ank')
def origin(b): return jp(b) if b in J else jp(HEADJ[b[:-1]], b[-1])
def frame(ax, front):
    ax = nz(ax); f = np.asarray(front, float); f = nz(f - ax * (f @ ax)); return np.stack([ax, f, np.cross(ax, f)], 1)
def ik(a, c, l1, l2, pole):
    d = c - a; L = min(np.linalg.norm(d), (l1 + l2) * .9995); u = nz(d); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); p = nz(pole - u * (pole @ u)); return a + u * x + p * h, a + u * L
TOP = FIGHTER == 'topuria'; DROP = A(0, .004, -.038) if TOP else A(0, 0, 0)   # 頭往下坐進肩膀（脖子縮短）
NK, NS, NC = (A(0, -.012, 1.524), .40, .55) if TOP else (A(0, -.012, 1.562), .25, 0.)   # 頸部接縫：點、前傾、兩側往上收（斜方肌留給身體那片）
def neckh(X, P):
    """到頸部接縫的高度（>0 是頭那一片）與離軸半徑"""
    c = P.pt('neck', NK); a = P.R['neck'] @ nz(A(0, -NS, 1)); d = X - c; h = d @ a; r = np.linalg.norm(d - h[:, None] * a, axis=1); h = h - NC * np.maximum(r - .06, 0) * ss(-.050, -.010, d @ P.R['neck'][:, 1])
    if TOP: h = h - ss(.120, .095, d @ a) * 4 * np.maximum(r - .098, 0) * ss(.045, .075, np.abs(d @ P.R['neck'][:, 0]))   # 架式抬肩時肩膀會高過切面：過了脖子就陡降，肩膀一律歸身體
    return h, r
class Pose:
    """R[b], t[b]：靜止座標 x → R x + t"""
    def __init__(s): s.R = {b: np.eye(3) for b in BONES}; s.t = {b: np.zeros(3) for b in BONES}; s.t['head'] = s.t['head'] + DROP
    def set(s, b, R, at): s.R[b] = R; s.t[b] = np.asarray(at) - R @ origin(b)
    def pt(s, b, p): return s.R[b] @ np.asarray(p, float) + s.t[b]
def guard(ph=0.):
    """架式。ph：0～1 的待機循環相位"""
    P = Pose(); b1, b2 = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
    yaw = -24; pel = A(.0, .030, .905 + .006 * b1)
    R = rot((0, 0, 1), yaw) @ rot((1, 0, 0), 3); P.set('pelvis', R, pel)
    R1 = rot((0, 0, 1), yaw - 4) @ rot((1, 0, 0), 9 + .5 * b2); P.set('spine', R1, P.pt('pelvis', J['spine']))
    R2 = rot((0, 0, 1), yaw - 8 + 1.2 * b2) @ rot((1, 0, 0), 15 + .8 * b1); P.set('chest', R2, P.pt('spine', J['chest']))
    R3 = rot((0, 0, 1), -16) @ rot((1, 0, 0), 14); P.set('neck', R3, P.pt('chest', J['neck']))
    R4 = rot((0, 0, 1), -5) @ rot((0, 1, 0), 2) @ rot((1, 0, 0), 7 + .8 * b2); P.set('head', R4, P.pt('neck', J['head'] + DROP))
    T = dict(L=(A(.150, -.430 + .008 * b2, 1.425 + .012 * b1), A(.42, .1, -1), A(-.18, .05, 1), 14), R=(A(-.190, -.300, 1.400 + .010 * b1), A(-.50, .30, -1), A(.16, .10, 1), 10))
    if TOP: T = {s: (v[0] + A(.012 if s == 'L' else -.012, -.012, -.040), *v[1:]) for s, v in T.items()}   # 頭坐低了，拳頭跟著降，不擋嘴
    for s, sg in (('L', 1), ('R', -1)):
        CR = R2 @ rot((0, 0, 1), -sg * 10) @ rot((0, 1, 0), -sg * (11 if TOP else 7)); P.set('clav' + s, CR, P.pt('chest', jp('clav', s))); a = P.pt('clav' + s, jp('sho', s))
        w, pole, th, fl = T[s]; l1, l2 = np.linalg.norm(J['elb'] - J['sho']), np.linalg.norm(J['wri'] - J['elb']); e, w = ik(a, w, l1, l2, pole)
        F0 = frame(jp('elb', s) - jp('sho', s), (0, -1, 0)); P.set('uarm' + s, frame(e - a, (w - e)) @ F0.T, a)
        F0 = frame(jp('wri', s) - jp('elb', s), (0, -1, 0)); ax = nz(w - e); half = nz(th) * .6 + nz(-(a - e)) * -.0 + nz(e - a) * -.9
        P.set('farm' + s, frame(ax, half) @ F0.T, e); P.set('hand' + s, frame(nz(ax + .14 * nz(th) * -1), th) @ F0.T, w)
    Ft = dict(L=(A(.150, -.235, .085), A(.12, -1, .1), -8, 0), R=(A(-.185, .290, .110), A(-.55, -1, .1), -46, 16))
    for s in 'LR':
        a = P.pt('pelvis', jp('hip', s)); w, pole, fy, lift = Ft[s]; l1, l2 = np.linalg.norm(J['knee'] - J['hip']), np.linalg.norm(J['ank'] - J['knee']); e, w2 = ik(a, w, l1, l2, pole)
        k = nz(pole); F0 = frame(jp('knee', s) - jp('hip', s), (0, -1, 0)); P.set('thigh' + s, frame(e - a, k) @ F0.T, a); fd = rot((0, 0, 1), fy) @ A(0, -1, 0)
        F0 = frame(jp('ank', s) - jp('knee', s), (0, -1, 0)); P.set('shin' + s, frame(w2 - e, k * .5 + fd * .5) @ F0.T, e); P.set('foot' + s, rot((0, 0, 1), fy + (6 if s == 'R' else -6) * -1) @ rot((1, 0, 0), lift), w2)
    return P

# ───────── 曲面場 ─────────
@njit(parallel=True, fastmath=True, cache=True)
def _run(D, lo, vx, i0, i1, kind, dat, k, op, sq, sn, rr):
    # kind 0 膠囊鏈 dat[n,4]；1 凸多面體 dat[m,4]=(法線,d)；2 橢球 dat[0]=中心,dat[1]=半徑,dat[2:5]=旋轉
    n = dat.shape[0]
    for i in prange(i0[0], i1[0]):
        x = lo[0] + i * vx
        for j in range(i0[1], i1[1]):
            y = lo[1] + j * vx
            for m in range(i0[2], i1[2]):
                z = lo[2] + m * vx; a = D[i, j, m]
                if kind == 0:
                    e = 1e9; b0 = x * sn[0] + y * sn[1] + z * sn[2]; g = 1 / sq - 1
                    for q in range(n - 1):
                        ax, ay, az, ar = dat[q, 0], dat[q, 1], dat[q, 2], dat[q, 3]; bx, by, bz = dat[q + 1, 0] - ax, dat[q + 1, 1] - ay, dat[q + 1, 2] - az; px, py, pz = x - ax, y - ay, z - az
                        if g > 0:
                            u = (px * sn[0] + py * sn[1] + pz * sn[2]) * g; px += u * sn[0]; py += u * sn[1]; pz += u * sn[2]; u = (bx * sn[0] + by * sn[1] + bz * sn[2]) * g; bx += u * sn[0]; by += u * sn[1]; bz += u * sn[2]
                        t = (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz + 1e-12); t = min(1., max(0., t)); r = ar + t * (dat[q + 1, 3] - ar)
                        dx, dy, dz = px - t * bx, py - t * by, pz - t * bz; l = math.sqrt(dx * dx + dy * dy + dz * dz); d = l - r
                        if g > 0:
                            u = (dx * sn[0] + dy * sn[1] + dz * sn[2]) / (l + 1e-9); d /= math.sqrt(1 + u * u * (1 / (sq * sq) - 1))
                        if d < e: e = d
                elif kind == 1:
                    mx = -1e9
                    for q in range(n):
                        d = dat[q, 0] * x + dat[q, 1] * y + dat[q, 2] * z + dat[q, 3]
                        if d > mx: mx = d
                    if mx > 4 * k + 6 * rr: continue
                    s = 0.
                    for q in range(n):
                        d = dat[q, 0] * x + dat[q, 1] * y + dat[q, 2] * z + dat[q, 3]; s += math.exp((d - mx) / rr)
                    e = mx + rr * math.log(s) - rr * .9
                else:
                    px, py, pz = x - dat[0, 0], y - dat[0, 1], z - dat[0, 2]; s1 = 0.; s2 = 0.
                    for q in range(3):
                        u = (dat[2 + q, 0] * px + dat[2 + q, 1] * py + dat[2 + q, 2] * pz) / dat[1, q]; s1 += u * u; s2 += u * u / dat[1, q] / dat[1, q]
                    s1 = math.sqrt(s1); e = s1 * (s1 - 1) / max(math.sqrt(s2), 1e-6)
                if op == 0: h = max(k - abs(a - e), 0.) / k; D[i, j, m] = min(a, e) - h * h * h * k / 6
                elif op == 1: e = -e; h = max(k - abs(a - e), 0.) / k; D[i, j, m] = max(a, e) + h * h * h * k / 6
                else: h = max(k - abs(a - e), 0.) / k; D[i, j, m] = max(a, e) + h * h * h * k / 6
def spline(P, n=8):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(P[-1:]); o = np.vstack(o)
    if o.shape[1] == 4: o[:, 3] = np.maximum(o[:, 3], 1e-4)
    return o
class Shape:
    """收集形狀（靜止姿勢、每點帶骨頭名稱），eval 時才擺姿勢。骨頭名稱結尾 '*' 代表左右各一份。"""
    def __init__(s): s.L = []
    def _add(s, kind, bones, pts, extra, k, op, both, bone0):
        for sd in ('LR' if both else 'L'):
            M = np.eye(3) if sd == 'L' else MX; bs = [b.replace('*', sd) for b in bones]; q = np.array(pts, float); q[:, :3] = q[:, :3] @ M; e = dict(extra)
            for key in ('n', 'rot'):
                if e.get(key) is not None: e[key] = M @ e[key] @ (M if key == 'rot' else 1) if key == 'rot' else M @ e[key]
            s.L.append((kind, bs, q, e, k, op, bone0.replace('*', sd)))
    def tube(s, b, P, k, op=0, sq=1., n=(0, 1, 0), both=None, res=8):
        """P：[(x,y,z,r) 或 (骨,x,y,z,r)]"""
        bs = [p[0] if isinstance(p[0], str) else b for p in P]; pts = [p[1:] if isinstance(p[0], str) else p for p in P]
        s._add(0, bs, pts, dict(sq=sq, n=nz(n), res=res), k, op, s.both(b, pts, both), b)
    def both(s, b, pts, both): return both if both is not None else ('*' in b or np.abs(np.asarray(pts)[:, 0]).max() > 1e-6)
    def hull(s, b, P, k, r=.006, op=0, both=None):
        bs = [p[0] if isinstance(p[0], str) else b for p in P]; pts = [p[1:] if isinstance(p[0], str) else p for p in P]; s._add(1, bs, pts, dict(r=r), k, op, s.both(b, pts, both), b)
    def sym(s, b, P, k, r=.006, op=0):
        """跨中線的多面體：給半邊，自動鏡射"""
        Q = [tuple(p) for p in P] + [(-p[0],) + tuple(p[1:]) for p in P if abs(p[0]) > 1e-6]; s.hull(b, Q, k, r, op, both=False)
    def ell(s, b, c, r, k, op=0, rot=(0, 0, 0), both=None): s._add(2, [b], [tuple(c)], dict(rad=A(*r), rot=euler(rot)), k, op, s.both(b, [c], both), b)
    def fn(s, b, f, lo, hi, k, op, both=True): s.L.append((3, [b], np.array([lo, hi], float), dict(f=f, both=both), k, op, b))
    def eval(s, P, lo, hi, vx, only=None):
        lo = np.asarray(lo, float); n = np.ceil((np.asarray(hi) - lo) / vx).astype(int) + 1; D = np.full(n, .3, np.float32)
        for kind, bs, q, e, k, op, b0 in s.L:
            if only and b0 not in only: continue
            sq, sn, rr = 1., A(0, 1, 0), .001
            if kind == 0:
                w = np.array([np.r_[P.pt(b, p[:3]), p[3]] for b, p in zip(bs, q)]); d = spline(w, e['res']) if len(w) > 2 else w; sq = e['sq']; sn = P.R[b0] @ e['n']; m = d[:, 3].max() + k; a, b = d[:, :3].min(0) - m, d[:, :3].max(0) + m
            elif kind == 1:
                w = np.array([P.pt(b, p) for b, p in zip(bs, q)]); d = np.unique(np.round(ConvexHull(w, qhull_options='QJ').equations, 5), axis=0); rr = e['r'] * .5; a, b = w.min(0) - k - .004, w.max(0) + k + .004
            elif kind == 2:
                R = P.R[b0] @ e['rot']; d = np.vstack([P.pt(b0, q[0]), e['rad'], R.T]); m = e['rad'].max() + k; a, b = d[0] - m, d[0] + m
            else:
                for M in ((np.eye(3), MX) if e['both'] else (np.eye(3),)):
                    c = np.array([[q[i, 0], q[j, 1], q[l, 2]] for i in (0, 1) for j in (0, 1) for l in (0, 1)]) @ M; c = np.array([P.pt(b0, x) for x in c]); i0 = np.clip(((c.min(0) - lo) / vx).astype(int), 0, n); i1 = np.clip(((c.max(0) - lo) / vx).astype(int) + 2, 0, n)
                    if (i1 <= i0).any(): continue
                    g = np.stack(np.meshgrid(*[lo[i] + vx * np.arange(i0[i], i1[i]) for i in range(3)], indexing='ij'), -1); x = ((g - P.t[b0]) @ P.R[b0]) @ M; E_ = e['f'](x[..., 0], x[..., 1], x[..., 2]).astype(np.float32); sl = tuple(slice(i, j) for i, j in zip(i0, i1)); aa = D[sl]
                    if op == 1: E_ = -E_
                    h = np.maximum(k - np.abs(aa - E_), 0) / k; D[sl] = np.minimum(aa, E_) - h ** 3 * k / 6 if op == 0 else np.maximum(aa, E_) + h ** 3 * k / 6
                continue
            i0 = np.clip(((a - lo) / vx).astype(int), 0, n); i1 = np.clip(((b - lo) / vx).astype(int) + 2, 0, n)
            if op == 2: i0, i1 = np.zeros(3, int), n
            if (i1 > i0).all(): _run(D, lo, vx, i0, i1, kind, np.ascontiguousarray(d, float), float(k), op, float(sq), sn, float(rr))
        return D
def mesh(D, lo, vx, level=0.):
    from skimage.measure import marching_cubes
    D = np.pad(D, 1, constant_values=.05); V, F, _, _ = marching_cubes(D, level, spacing=(vx,) * 3); return V - vx + np.asarray(lo), F
def edges(F): e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return np.unique(e, axis=0)
def adj(F, n):
    from scipy.sparse import coo_matrix
    e = edges(F); w = np.ones(len(e)); M = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); d = np.asarray(M.sum(1)).ravel(); from scipy.sparse import diags
    return diags(1 / np.maximum(d, 1)) @ M
def fnormals(V, F): c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); a = np.linalg.norm(c, axis=1); return c / np.maximum(a, 1e-20)[:, None], a
def vnormals(V, F):
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n = np.stack([sum(np.bincount(F[:, i], c[:, a], len(V)) for i in range(3)) for a in range(3)], 1); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-20)[:, None]
def smooth(V, F, it, lam=.5):
    M = adj(F, len(V))
    for _ in range(it): V = V + lam * (M @ V - V); V = V - (lam + .03) * (M @ V - V)
    return V
def carve(V, F, it=12, sig=.30, vit=8, amt=1.):
    """雕刀面：雙邊法線濾波，讓緩坡變成平面、轉折變銳利（像木雕／手繪的大塊面）"""
    from scipy.sparse import coo_matrix, diags
    m = len(F); n0, a = fnormals(V, F); inc = coo_matrix((np.ones(3 * m), (np.tile(np.arange(m), 3), F.T.ravel())), shape=(m, len(V))).tocsr(); G = (inc @ inc.T).tocoo(); i, j = G.row, G.col; N = n0.copy()
    for _ in range(it):
        w = a[j] * np.exp(-((N[i] - N[j]) ** 2).sum(1) / (2 * sig * sig)); N = np.stack([np.bincount(i, w * N[j, c], m) for c in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None]
    X = V.copy(); dg = np.asarray(inc.sum(0)).ravel()
    for _ in range(vit):
        c = X[F].mean(1); up = np.zeros_like(X)
        for q in range(3): v = F[:, q]; h = ((c - X[v]) * N).sum(1)[:, None] * N; up += np.stack([np.bincount(v, h[:, c_], len(V)) for c_ in range(3)], 1)
        X += up / dg[:, None] * .8
    return V + (X - V) * amt
