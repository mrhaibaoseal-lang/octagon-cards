"""彎曲修正：骨頭轉動後被壓扁的肌肉撐回原本粗細，二頭肌、小腿收縮時再鼓一點；腋下、膝窩的皺摺磨順。"""
import numpy as np
from s2_sculpt import ss
from boot import CFG
PRE = 'mixamorig:'
def relax(P, w, n, E, deg):
    """只在 w>0 的地方反覆磨順（稀疏矩陣，比逐點加快很多）。"""
    import scipy.sparse as sp
    i = np.nonzero(w > 1e-4)[0]; N_ = len(P); M = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(N_, N_)).tocsr()[i]; M = sp.diags(1 / np.maximum(deg[i], 1)) @ M; k = .5 * w[i][:, None]; P = P.copy()
    j = np.union1d(M.indices, i); M = M[:, j]; Q = P[j]; at = np.searchsorted(j, i)
    for _ in range(int(n)): Q[at] += k * (M @ Q - Q[at])
    P[i] = Q[at]; return P
def hipfill(R):
    """[前腳, 後腳] 各補幾公尺；中心高度約在髖關節上緣。"""
    a = np.where((R[:, 0] > 0) != (CFG.get('stance') == 'southpaw'), *CFG['hip_fill']); return a * np.exp(-((R[:, 2] - .965) / .05) ** 2) * ss(.07, .135, np.abs(R[:, 0])) * (np.abs(R[:, 0]) < .30)
def fix(P, R, t, E, deg, rig):
    P = P.copy(); D = np.zeros_like(P)
    for S, s in (('Left', 1), ('Right', -1)):
        for a_, b_, c_, bulge, bt in (('Arm', 'ForeArm', 'Hand', .10, .60), ('ForeArm', 'Hand', None, .05, .25), ('UpLeg', 'Leg', 'Foot', .03, .5), ('Leg', 'Foot', None, .05, .28)):
            h0 = lambda n: np.array(rig.data.bones[PRE + S + n].head_local); h1 = lambda n: np.array(rig.pose.bones[PRE + S + n].head); A0, B0, A1, B1 = h0(a_), h0(b_), h1(a_), h1(b_); leg = 'Leg' in a_
            def rr(V, A, B): L = np.linalg.norm(B - A); d = (B - A) / L; w = V - A; q = w @ d; w = w - q[:, None] * d; r = np.linalg.norm(w, axis=1); return q / L, r, w / np.maximum(r, 1e-6)[:, None]
            t0, r0, _ = rr(R, A0, B0); t1, r1, u = rr(P, A1, B1); lim = .13 if leg else .085
            m = (t0 > .02) & (t0 < 1.02) & (r0 < lim) & (np.sign(R[:, 0]) == s); m &= (R[:, 2] > .95) if not leg else (R[:, 2] < .95)
            other = h1(c_) - B1 if c_ else h1({'ForeArm': 'Arm', 'Leg': 'UpLeg'}[a_]) - A1; d = (B1 - A1) / np.linalg.norm(B1 - A1); f = other - (other @ d) * d; bend = np.linalg.norm(f) / np.linalg.norm(other); f /= np.linalg.norm(f)
            side = np.clip(u @ f, 0, 1); lo, hi = (.30, .60) if a_ == 'UpLeg' and CFG.get('hip_blend') else (.02, .16); keep = (ss(1.02, .82, t0) if c_ else 1.) * ss(lo, hi, t0)   # 大腿根部不撐，不然髖部外側又會鼓出台階
            tgt = r0 * (1 + bulge * bend * side ** 1.5 * np.exp(-((t0 - bt) / .22) ** 2)); g = np.maximum(tgt - r1, 0) * keep * m; D += u * np.minimum(g, .03)[:, None]
    nb = lambda x: (lambda s_: (np.add.at(s_, E[:, 0], x[E[:, 1]]), np.add.at(s_, E[:, 1], x[E[:, 0]]), s_ / np.maximum(deg, 1)[:, None])[2])(np.zeros_like(x))
    for _ in range(25): D = .5 * D + .5 * nb(D)
    P += D * 1.1
    ar = lambda V: np.linalg.norm(np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]), axis=1); a = np.log2(np.maximum(ar(P), 1e-12) / np.maximum(ar(R), 1e-12)); v = np.zeros(len(P)); n = np.zeros(len(P))
    for k in range(3): np.add.at(v, t[:, k], a); np.add.at(n, t[:, k], 1)
    z = (np.clip(np.abs(v / np.maximum(n, 1)) - .7, 0, .8) / .8 * (R[:, 2] < 1.50) * (np.abs(R[:, 0]) < .42) * (R[:, 2] > .12))[:, None]     # 皺成一團的地方磨順（手、腳、臉不動）
    for _ in range(12): z = np.maximum(z, nb(z) * .98)
    for _ in range(20): P += .5 * np.minimum(z, 1) * (nb(P) - P)
    if CFG.get('hip_fill'):   # 髖部外側：腰帶下到大腿之間凹進去的一小段補肉
        fn = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); vn = np.zeros_like(P)
        for k in range(3): np.add.at(vn, t[:, k], fn)
        P += vn / np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None] * hipfill(R)[:, None]
    if CFG.get('knee_smooth'):   # 膝窩：小腿頂端整塊轉過去會在膝蓋後面凸成台階，只磨後側，彎越多磨越多
        for S, sg in (('Left', 1), ('Right', -1)):
            K0 = np.array(rig.data.bones[PRE + S + 'Leg'].head_local); K, H, F = (np.array(rig.pose.bones[PRE + S + n].head) for n in ('Leg', 'UpLeg', 'Foot'))
            c = (H - K) @ (F - K) / np.linalg.norm(H - K) / np.linalg.norm(F - K); bend = np.clip(np.degrees(np.arccos(-c)) / 45, 0, 1); q = R - K0 - np.array([0, .045, -.045])
            w = (np.exp(-((q[:, 0] / .07) ** 2 + (q[:, 1] / .055) ** 2 + (q[:, 2] / .11) ** 2)) * ss(-.015, .02, R[:, 1] - K0[1]) * (np.sign(R[:, 0]) == sg) * bend); P0 = P; P = relax(P, w, CFG['knee_smooth'], E, deg)
            print('膝窩', S, '彎', round(float(bend * 45)), '最多移動 cm', round(float(np.linalg.norm(P - P0, axis=1).max() * 100), 1))
    # 腋下前後緣：找出摺得最深的地方，周圍一起磨平
    ext = np.zeros(len(P)); e = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) / np.maximum(np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1), 1e-6); np.maximum.at(ext, E[:, 0], np.abs(np.log2(np.maximum(e, 1e-3)))); np.maximum.at(ext, E[:, 1], np.abs(np.log2(np.maximum(e, 1e-3))))
    zone = (np.abs(R[:, 0]) > .13) & (np.abs(R[:, 0]) < .27) & (R[:, 2] > 1.22) & (R[:, 2] < 1.42); from scipy.spatial import cKDTree
    for s in (1, -1):
        q = zone & (np.sign(R[:, 0]) == s); bad = np.nonzero(q & (ext > max(.9, np.percentile(ext[q], 98.5))))[0]
        if not len(bad): continue
        d, _ = cKDTree(R[bad]).query(R); w = np.exp(-(d / .022) ** 2)[:, None] * ss(.0, .02, np.abs(R[:, 0]) - .10)[:, None]; print('腋下', s, len(bad), R[bad].mean(0).round(3))
        for _ in range(120): P += .5 * w * (nb(P) - P)
    return P
