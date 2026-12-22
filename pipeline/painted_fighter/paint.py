"""手繪上色：在 3D 座標上一筆一筆畫（大到小、每筆單色、後畫的蓋前面的），再寫回各部位貼圖。
用法：paint.py [flesh shorts gloves hair eyes]（可分組平行跑）。讀 low_*.npz（減面＋UV＋AO）與高模，輸出 $OPUS_WORK/tex/<部位>.png。
皮膚的四塊（身體、臉、兩拳）共用同一批筆觸，接縫兩邊才會是同一筆。"""
import sys, time
from core import *
from numba import njit, prange
from scipy.spatial import cKDTree
import head, gear, importlib
FT = importlib.import_module(FIGHTER) if FIGHTER else None
from body import TH
TEX = W + '/tex'; os.makedirs(TEX, exist_ok=True); P = guard()
SIZE = dict(skin=3072 if FIGHTER else 2048, face=2048, shorts=1024, hair=1024, gloveL=512, gloveR=512, fistL=512, fistR=512, beard=512, brows=256, eyes=512)
inv = lambda b, X: (X - P.t[b]) @ P.R[b]   # 架式座標 → 靜止座標
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.

@njit(cache=True)
def raster(UV, n):
    T = np.full((n, n), -1, np.int32); B = np.zeros((n, n, 3), np.float32)
    for f in range(len(UV)):
        x0, y0, x1, y1, x2, y2 = UV[f, 0, 0] * n, (1 - UV[f, 0, 1]) * n, UV[f, 1, 0] * n, (1 - UV[f, 1, 1]) * n, UV[f, 2, 0] * n, (1 - UV[f, 2, 1]) * n; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        for j in range(max(0, int(min(y0, y1, y2) - 1)), min(n, int(max(y0, y1, y2) + 2))):
            for i in range(max(0, int(min(x0, x1, x2) - 1)), min(n, int(max(x0, x1, x2) + 2))):
                px, py = i + .5, j + .5; b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / d; c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / d; a = 1 - b - c
                if min(a, b, c) >= -.02: T[j, i] = f; B[j, i, 0] = a; B[j, i, 1] = b; B[j, i, 2] = c
    return T, B
@njit(cache=True)
def binlist(S, R, lo, c, dim):
    """每筆筆觸登記到它碰得到的格子（CSR）"""
    n = dim[0] * dim[1] * dim[2]; cnt = np.zeros(n + 1, np.int64)
    for ps in range(2):
        if ps == 1:
            cnt[1:] = np.cumsum(cnt[1:]); pos = cnt[:-1].copy(); out = np.empty(cnt[-1], np.int32)
        for s in range(len(S)):
            a = [max(0, int((S[s, k] - R - lo[k]) / c)) for k in range(3)]; b = [min(dim[k] - 1, int((S[s, k] + R - lo[k]) / c)) for k in range(3)]
            for i in range(a[0], b[0] + 1):
                for j in range(a[1], b[1] + 1):
                    for k in range(a[2], b[2] + 1):
                        q = (i * dim[1] + j) * dim[2] + k
                        if ps == 0: cnt[q + 1] += 1
                        else: out[pos[q]] = s; pos[q] += 1
    return cnt, out
@njit(cache=True)
def hsh(a, b): x = math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - math.floor(x)
@njit(parallel=True, cache=True)
def stamp(X, N, col, S, T, NS, CS, L, wd, lo, c, dim, cnt, lst):
    for i in prange(len(X)):
        q = 0
        for k in range(3): q = q * dim[k] + min(dim[k] - 1, max(0, int((X[i, k] - lo[k]) / c)))
        for e in range(cnt[q + 1] - 1, cnt[q] - 1, -1):   # 從最後畫的往回找
            s = lst[e]; dx, dy, dz = X[i, 0] - S[s, 0], X[i, 1] - S[s, 1], X[i, 2] - S[s, 2]; u = (dx * T[s, 0] + dy * T[s, 1] + dz * T[s, 2]) / (L * S[s, 3])
            if abs(u) > 1: continue
            h = dx * NS[s, 0] + dy * NS[s, 1] + dz * NS[s, 2]
            if abs(h) > wd * 1.6 + L * .25 or N[i, 0] * NS[s, 0] + N[i, 1] * NS[s, 1] + N[i, 2] * NS[s, 2] < .25: continue
            v = (dx * (NS[s, 1] * T[s, 2] - NS[s, 2] * T[s, 1]) + dy * (NS[s, 2] * T[s, 0] - NS[s, 0] * T[s, 2]) + dz * (NS[s, 0] * T[s, 1] - NS[s, 1] * T[s, 0])) / (wd * S[s, 3]) + .25 * math.sin(u * 1.9 + s)
            if abs(v) > 1: continue
            b = math.floor(v * 5 + 5); r = hsh(b, s * .37)   # 鬃毛：兩端參差、側邊略不齊
            if abs(u) > 1 - .45 * r * (.4 + .6 * abs(v)) - .35 * v * v or abs(v) > .92 + .08 * math.sin(u * 9 + s): continue
            g = 1 + (r - .5) * .055
            for k in range(3): col[i, k] = CS[s, k] * g
            break

def part(n):
    d = np.load(f'{OUT}/low_{n}.npz'); V, Nv, F, UV, A_ = (d[k] for k in ('V', 'N', 'F', 'UV', 'AO')); T, B = raster(UV.astype(np.float64), SIZE[n]); m = T >= 0; f = F[T[m]]; b = B[m][..., None]
    X = (V[f] * b).sum(1); ao = (A_[f][..., None] * b).sum(1)[:, 0]; h = np.load(f'{OUT}/{n}.npz'); HV, HF = h['V'], h['F']; HN = vnormals(HV, HF)
    if not (FT and n in FT.SHELL): assert np.einsum('ij,ij->', HV[HF[:, 0]] - HV.mean(0), np.cross(HV[HF[:, 1]] - HV.mean(0), HV[HF[:, 2]] - HV.mean(0))) > 0, n + ' 面朝內'
    M = adj(HF, len(HV)); Q = HV.copy()
    for _ in range(50): Q = M @ Q
    cv = ((HV - Q) * HN).sum(1); cv = np.clip(cv / (np.percentile(np.abs(cv), 88) + 1e-9), -1.6, 1.6); i = cKDTree(HV).query(X, workers=2)[1]
    return dict(n=n, m=m, X=X.astype(np.float64), N=HN[i].astype(np.float64), cv=cv[i], ao=ao, V=V, F=F)
AXES = [(P.pt(b, origin(b)), P.R[b] @ (jp(e, s) - origin(b))) for s in 'LR' for b, e in (('uarm' + s, 'elb'), ('farm' + s, 'wri'), ('thigh' + s, 'knee'), ('shin' + s, 'ank'))] + [(P.pt('pelvis', J['pelvis']), P.pt('neck', J['neck']) - P.pt('pelvis', J['pelvis']))]
def flow(X):
    """筆觸走向：最近那根骨頭的方向"""
    best = np.full(len(X), 9.); D = np.zeros_like(X)
    for a, v in AXES: t = np.clip(((X - a) @ v) / (v @ v), 0, 1); r = np.linalg.norm(X - a - t[:, None] * v, axis=1); m = r < best; best[m] = r[m]; D[m] = nz(v)
    return D
def paint(names, target, layers, seed, direction=flow):
    t0 = time.time(); R = [part(n) for n in names]; rg = np.random.default_rng(seed); X, N, cv, ao = (np.concatenate([r[k] for r in R]) for k in ('X', 'N', 'cv', 'ao'))
    tri = [r['V'][r['F']] for r in R]; tri = np.concatenate(tri); ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; tree = cKDTree(X); col = target(X, N, cv, ao, 1.).astype(np.float64)
    lo = X.min(0) - .01; print(names, len(X), 'texels', round(time.time() - t0, 1), flush=True)
    for L, wd, cover, ang, jit, sel in layers:
        k = int(cover * ar.sum() / (4 * L * wd)); f = rg.choice(len(tri), k, p=ar / ar.sum()); b = rg.dirichlet((1, 1, 1), k); s = (tri[f] * b[..., None]).sum(1); i = tree.query(s, workers=2)[1]; sx = X[i]; keep = rg.random(k) < sel(sx, cv[i]); i = i[keep]; sx = X[i]; n = N[i]
        d = direction(sx); d = d - n * (d * n).sum(1)[:, None]; bad = np.linalg.norm(d, axis=1) < .15; d[bad] = np.cross(n[bad], (1., .3, 0)); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.radians(rg.normal(0, ang, len(d)) + 90 * (rg.random(len(d)) < .22))[:, None]; d = d * np.cos(a) + np.cross(n, d) * np.sin(a)
        c = target(sx, n, cv[i], ao[i], L) * (1 + rg.normal(0, jit, (len(d), 1))) + rg.normal(0, jit * .35, (len(d), 3)); S = np.c_[sx, rg.uniform(.65, 1.15, len(d))]; cell = max(L * .8, .004); dim = np.ceil((X.max(0) - lo) / cell).astype(np.int64) + 1; cnt, lst = binlist(S, L * 1.2, lo, cell, dim)
        stamp(X, N, col, S, d, n, np.clip(c, .01, 1), L, wd, lo, cell, dim, cnt, lst); print(' ', L, len(d), round(time.time() - t0, 1), flush=True)
    if FT and 'skin' in names: col = FT.overlay(X, N, P, col)
    o = 0
    for r in R: save(r['n'], r['m'], col[o:o + len(r['X'])]); o += len(r['X'])
def save(n, m, c):
    from PIL import Image; from scipy.ndimage import distance_transform_edt
    I = np.zeros(m.shape + (3,)); I[m] = c; j = distance_transform_edt(~m, return_distances=False, return_indices=True); Image.fromarray((np.clip(I[j[0], j[1]], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{TEX}/{n}.png')

# ───────── 顏色 ─────────
def tone(N, cv, ao, up=.17, k=.20, a=.75): return np.clip(.56 + up * N[:, 2] + k * np.clip(cv, -1.4, 1.2) - a * (1 - np.clip(ao * 1.06, 0, 1)), 0, 1)
def ramp(t, cs):
    x = np.linspace(0, 1, len(cs)); return np.stack([np.interp(t, x, [c[i] for c in cs]) for i in range(3)], 1)
def near(X, L, r):
    """到折線的距離 → 0～1"""
    d = np.full(len(X), 9.)
    for a, b in zip(L, L[1:]): a, b = A(*a), A(*b); v = b - a; t = np.clip(((X - a) @ v) / (v @ v), 0, 1); d = np.minimum(d, np.linalg.norm(X - a - t[:, None] * v, axis=1))
    return 1 - ss(r * .6, r, d)
SKIN = [C(x) for x in ('3a1f2e', '6b3540', 'a85f4e', 'd08e6c', 'e9b48c', 'f8d8b0')]
# 皮膚
SPOTS = [(P.pt(b + s, jp(j, s) + o * np.array([1 if s == 'L' else -1, 1, 1])), r, k) for s in 'LR' for b, j, o, r, k in (('farm', 'elb', A(0, .03, 0), .055, .45), ('shin', 'knee', A(0, -.05, 0), .065, .40), ('foot', 'toe', A(0, 0, 0), .06, .35), ('foot', 'ank', A(0, .04, -.02), .05, .3), ('uarm', 'sho', A(.02, 0, .03), .07, .22))]
NCK = P.pt('neck', (0, -.012, 1.562)); NCN = P.R['neck'] @ nz(A(0, -.25, 1))
def flesh(X, N, cv, ao, L):
    q = inv('head', X); inhead = ss(-.01, .02, (X - NCK) @ NCN) * (np.linalg.norm(X - NCK, axis=1) < .32) * (np.linalg.norm(q - A(0, -.05, 1.70), axis=1) < .19); cv = cv * ss(.004, .03, np.abs((X - NCK) @ NCN) + (np.linalg.norm(X - NCK, axis=1) > .14)); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    ao = np.maximum(.45 + .55 * ao, .95 * np.exp(-(((X - NCK) @ NCN) / .012) ** 2) * (np.linalg.norm(X - NCK, axis=1) < .14))   # 重疊的接縫 AO 會變 0，墊高
    t = tone(N, cv, ao); c = ramp(t, SKIN); red = np.zeros(len(X))
    for p, r, k in SPOTS: red = np.maximum(red, k * np.exp(-((X - p) ** 2).sum(1) / (2 * (r * .55) ** 2)))
    g = lambda px, py, pz, r: np.exp(-((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2) / (2 * r * r))
    red = np.maximum(red, inhead * np.maximum.reduce([.60 * g(0, -.182, 1.676, .013), .42 * g(.047, -.125, 1.680, .016), .60 * g(.092, -.045, 1.700, .018)])); c = mix(c, c * A(1.02, .66, .62) + A(.05, 0, .0), red)
    cool = inhead * np.maximum(.30 * ss(1.655, 1.625, z) * (y > -.16), .35 * g(.030, -.140, 1.704, .012)); c = mix(c, c * .72 + C('5b5468') * .28, cool); c = mix(c, c * .75 + C('f0c890') * .25, inhead * g(0, -.15, 1.775, .03) * .8)
    # 剃短的兩側（漸層）與辮子之間的頭皮
    hl = np.where(y < -.085, 1.812, np.interp(y, (-.085, -.078, -.058, -.030, .0, .06), (1.775, 1.735, 1.715, 1.745, 1.700, 1.668))); f = inhead * (ss(-.004, .038, z - hl) if not FT else np.maximum(ss(1.692, 1.756, z) * ss(-.106, -.096, y) * 1.05, ss(1.783, 1.788, z))); c = mix(c, C('1e181e' if FT else '38262c') * (.75 + .5 * t[:, None]), f * .88)
    # 鬍渣
    b = inhead * ss(1.668, 1.640, z) * ss(.0, -.02, y + .055) * (z > 1.585) * (1 - np.exp(-((x / .024) ** 2 + ((z - 1.6365) / .011) ** 2) * 1.2) * (y < -.15)); c = mix(c, C('5a3c3c') * (.7 + .6 * t[:, None]), b * .42)
    if FT:   # 鬍子與眉毛底下先鋪深色；刺青
        u = np.maximum.reduce([ss(.0, .0035, FT.t_beard(x, y, z)), ss(.0, .0015, FT.t_brows(x, y, z)), .7 * inhead * ss(.014, .0, z - np.interp(y, (-.158, -.150, -.140, -.125, -.100, -.075, -.055), (1.6215, 1.627, 1.633, 1.638, 1.648, 1.664, 1.684))) * (y < -.05) * (y > -.150) * ss(1.570, 1.590, z), .55 * inhead * ss(1.700, 1.660, z) * ss(-.046, -.056, y) * (y > -.09)]) * (x < .0745); c = mix(c, C('2a2026') * (.7 + .5 * t[:, None]), inhead * u * .9)
        d, warm = FT.ink(X, N, P); c = mix(c, c * .6 + C('e08848') * .4, warm * .6 * (1 - inhead)); c = mix(c, c * A(.80, .80, .88), np.clip(d * 2, 0, 1) * .6 * (1 - inhead))
    # 嘴唇、眼窩、線條
    lp = inhead * (y < -.150) * np.clip(1.5 - ((x / .0265) ** 2 + ((z - 1.6365 + .06 * x) / (.0066 if FT else .0082)) ** 2) * 1.1, 0, 1).clip(0, 1); c = mix(c, np.where((z > 1.6372)[:, None], C('8a4644'), C('b8655a')) * (.75 + .45 * t[:, None]), lp * .8)
    c = mix(c, c * A(.62, .52, .60), inhead * np.clip(1.35 * g(.0350, -.142, 1.7215, .0125), 0, .72))
    if L < .02 or L == 1.:
        E3 = lambda v: [(a[0], a[1], a[2]) for a in v]; m = np.c_[x, y, z]
        ln = np.maximum.reduce([near(m, E3([(.0165, -.1445, 1.7150), (.0250, -.1475, 1.7205), (.0360, -.1470, 1.7215), (.0450, -.1412, 1.7185), (.0535, -.1310, 1.7135)]), .0022), .8 * near(m, E3([(0, -.1765, 1.6373), (.0090, -.1755, 1.6374), (.0180, -.1690, 1.6358), (.0290, -.1570, 1.6325)]), .0017), .7 * near(m, E3([(.0060, -.171, 1.6625), (.0130, -.169, 1.6625)]), .0030)]); c = mix(c, C('24121a'), inhead * ln * .92)
        c = mix(c, C('ffe6c4'), inhead * np.maximum.reduce([near(m, [(0, -.187, 1.690), (0, -.189, 1.678)], .0030), .6 * near(m, [(.010, -.172, 1.6300), (0, -.174, 1.6305)], .0022), .45 * near(m, [(.046, -.129, 1.7055), (.058, -.110, 1.708)], .0030)]) * .75)
    return c
if FT: SKIN = FT.SKIN
CLOTH = [C(x) for x in ('0b0d1c', '1a2036', '2b3654', '46587c', '7d93b0')]; GOLD = [C(x) for x in ('4a2a26', '8a5a34', 'c8924a', 'eec878', 'fff0c0')]; RED = [C(x) for x in ('30081c', '6e0f26', 'b01f2c', 'dc4634', 'ff9468')]; HAIR = [C(x) for x in ('0d0913', '1e1520', '38262a', '5e4038', 'a0745a')]
if FT: CLOTH, RED, HAIR = FT.CLOTH, FT.GLOVE, FT.HAIR
def shorts(X, N, cv, ao, L):
    t = tone(N, cv, ao, .22, .24, .5)
    if FT: k = FT.shorts_mark(X, P)[:, None]; return np.where(k == 1, ramp(t, GOLD), np.where(k == 2, ramp(t, FT.GLOVE), ramp(t, CLOTH)))
    q = inv('pelvis', X); c = ramp(t, CLOTH); g = (q[:, 2] > 1.036)
    for s in 'LR':
        u = inv('thigh' + s, X) @ (np.eye(3) if s == 'L' else MX); a, b = J['hip'], J['knee']; F = frame(b - a, A(0, -1, 0)); o = F[:, 2] * np.sign(F[0, 2]); r = u - a; f, w, k = r @ F[:, 1], r @ o, (r @ F[:, 0]) / np.linalg.norm(b - a); side = (q[:, 0] > 0) == (s == 'L'); g |= side & (np.abs(f - .008) < .019) & (w > .03) & (q[:, 2] < 1.03); g |= side & (k > .605) & (k < .628)
    return np.where(g[:, None], ramp(t, GOLD), c)
def gloves(X, N, cv, ao, L): return ramp(tone(N, cv, ao, .20, .26, .6), RED)
def hair(X, N, cv, ao, L):
    t = tone(N, cv, ao, .20, .22, .7) - .08; q = inv('head', X); return ramp(t, HAIR) if FT else np.where((np.linalg.norm((q - gear.KNOT) / A(1.1, 1, .75), axis=1) < .0235)[:, None], ramp(t + .1, GOLD), ramp(t, HAIR))
def beard(X, N, cv, ao, L): return ramp(tone(N, cv, ao, .20, .20, .7) + (.06 if FT else -.10), HAIR)
def eyes():
    d = np.load(f'{OUT}/low_eyes.npz'); T, B = raster(d['UV'].astype(np.float64), 512); m = T >= 0; X = (d['V'][d['F'][T[m]]] * B[m][..., None]).sum(1); c = np.zeros_like(X); r = head.ER * .955; g = nz(A(.05, -1, -.03)); rt = nz(np.cross(g, (0, 0, 1))); up = np.cross(rt, g)
    for s in (1, -1):
        p = P.pt('head', head.EYE * np.array([s, 1, 1])); k = np.linalg.norm(X - p, axis=1) < r * 1.2; n = (X[k] - p) / r; u, v, w = n @ rt, n @ up, n @ g; a = np.hypot(u, v); a = np.where(w > 0, a, 9); q = mix(np.tile(C('d9c8bc'), (len(n), 1)), C('7a5a62'), ss(.02, .42, v)); q[a < .40] = C('1a1016'); i = a < .355; ir = FT.IRIS if FT else ('5e3a26', 'c08a44'); q[i] = np.where((v[i] < -.02)[:, None], C(ir[1]), C(ir[0])); q[a < .16] = C('0c080c'); q[np.hypot(u + .13, v - .14) < .075] = C('fff6e6'); c[k] = q
    save('eyes', m, c)
if __name__ == '__main__':
    ALL = lambda x, cv: np.ones(len(x)); EDGE = lambda x, cv: .35 + .65 * np.clip(np.abs(cv), 0, 1); HD = lambda x, cv: (np.linalg.norm(inv('head', x) - A(0, -.08, 1.69), axis=1) < .13) * 1.
    TAT = lambda x: ((FT.ink(x, np.tile(-P.R['chest'][:, 1], (len(x), 1)), P)[0] > .02) * 1.) if FT else 0.
    down = lambda X: np.tile(A(0, .1, -1), (len(X), 1))
    for g in sys.argv[1:] or ('flesh', 'shorts', 'gloves', 'hair', 'eyes'):
        if g == 'flesh': paint(['skin', 'face', 'fistL', 'fistR'], flesh, [(.042, .015, 5, 16, .05, lambda x, c: 1 - HD(x, c)), (.020, .0068, 4, 20, .045, lambda x, c: 1 - .0 * HD(x, c)), (.011, .0036, 3, 24, .04, lambda x, c: np.maximum(EDGE(x, c), HD(x, c))), (.0055, .0019, 3.5, 26, .035, lambda x, c: np.maximum(HD(x, c), TAT(x))), (.0030, .0010, 3, 26, .03, lambda x, c: HD(x, c) * EDGE(x, c))], 1)
        if g == 'shorts': paint(['shorts'], shorts, [(.040, .013, 5, 10, .07, ALL), (.020, .006, 3, 12, .06, ALL), (.010, .0030, 3, 14, .05, EDGE)], 2, down)
        if g == 'gloves': paint(['gloveL', 'gloveR'], gloves, [(.018, .006, 5, 18, .06, ALL), (.009, .0030, 3, 22, .05, ALL), (.005, .0016, 2, 22, .05, EDGE)], 3)
        if g == 'hair': paint(['hair'], hair, [(.007, .0022, 5, 22, .07, ALL), (.0045, .0011, 3, 22, .08, EDGE)], 4, down); paint(['beard'], beard, [(.008, .0018, 5, 12, .07, ALL), (.005, .0009, 3, 12, .08, EDGE)], 5, down); paint(['brows'], beard, [(.004, .0008, 5, 15, .06, ALL)], 6)
        if g == 'eyes': eyes()
