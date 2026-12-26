"""自動把不合人體的手臂擺回來。手碰到東西（打中、抓住、撐地）時手掌位置不動；手懸空時才小幅移動。
python3 armfix.py 動作.json 骨頭.json m.glb t.glb [輸出.json] [段…] [--only 段:人:邊,…]（骨頭.json＝bones.js 倒出來的；沒給輸出＝只列出不過的）
做法：手掌釘住以後，手肘還能繞著「肩膀到手腕」轉、鎖骨還能抬和前後送。把這些可能全部算一次，
用人體活動範圍、會不會穿進身體、離原本多遠來打分數，再用動態規劃挑一條整段平順的路。
第一輪手掌全程釘住；還有過不去的，第二輪才讓「沒碰到東西」的手移動，手肘本來碰著對手（肘擊、夾住）就留在原地。
最後手腕折太多、前臂轉太多的，把手掌轉回來（碰著東西最多轉 30 度）。
只改有問題的手臂（--only 或分數超過 START），其他手臂一個數字都不動。KEEP 裡的段落（定案或別人在做）只量不改。"""
import json, os, struct, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import swing, un, dot, deg, SIDE

HERE = 3                      # 每 3 格（20fps）挑一次
DEL = np.arange(-26, 27) * 5  # 手肘繞圈的候選角度（相對原本）；不頭尾相接，手肘就不可能繞一整圈
MID = len(DEL) // 2
CEL = np.array([-6, 0, 6, 12, 18, 24])      # 鎖骨多抬幾度
CPR = np.array([-24, -18, -12, -6, 0, 6, 12, 18])     # 鎖骨多往前送幾度
OFF = [np.array(x) for x in ([-.06, 0, .06, .12], [-.06, 0, .06], [-.24, -.18, -.12, -.06, 0, .06, .12, .18])] # 手懸空時可以移多少（公尺：前、上、外）
DEL2, CEL2 = np.arange(-9, 10) * 10, np.array([-6, 0, 8, 16])
START, OKAY = 10, 5


KEEP = set('gnp_m gnp_t bod_m kim_m gpu_m hgp_m hgn_m sel_m kob_m cru_m mel_m bak_m dfn_m lift_m'.split())


def glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); N = g['nodes']
    nm = lambda i: N[i].get('name', '').replace('mixamorig:', '')
    par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; J = g['skins'][0]['joints']; I = {j: k for k, j in enumerate(J)}
    S = dict(names=[nm(j) for j in J], par=[I.get(par.get(j), -1) for j in J], t=np.array([N[j].get('translation', [0, 0, 0]) for j in J], float),
             r=np.array([N[j].get('rotation', [0, 0, 0, 1]) for j in J], float))
    S['ix'] = {n: k for k, n in enumerate(S['names'])}
    dep = lambda k: 0 if S['par'][k] < 0 else 1 + dep(S['par'][k])
    S['order'] = sorted(range(len(J)), key=dep)
    return S


def fk(S, bones, f, n):
    q = np.array(f['q'], float).reshape(n, len(bones), 4); q /= np.linalg.norm(q, axis=-1, keepdims=True); p = np.array(f['p'], float).reshape(n, 3)
    ix = {b.replace('mixamorig', ''): k for k, b in enumerate(bones)}; R, P = {}, {}
    for k in S['order']:
        name, a = S['names'][k], S['par'][k]
        loc = Rot.from_quat(q[:, ix[name]]) if name in ix else Rot.from_quat(np.tile(S['r'][k], (n, 1)))
        if a < 0: R[name], P[name] = loc, p; continue
        pn = S['names'][a]; R[name] = R[pn] * loc; P[name] = P[pn] + R[pn].apply(S['t'][k])
    return R, P, q, ix, None


def limits(elev):
    """肩膀內外旋的舒服範圍，手臂垂著時外旋少、抬起來多（度）"""
    er = np.interp(elev, [0, 40, 90, 180], [45, 55, 80, 80]); return -80, er


def human(u, f):
    """手臂姿勢的不合理程度（0＝舒服）。u、f：上臂、前臂方向（前,上,外）"""
    n = u.shape[:-1]; U, V = u.reshape(-1, 3), f.reshape(-1, 3); m = len(U)
    elev = deg(np.arccos(np.clip(-U[:, 1], -1, 1))); bend = deg(np.arccos(np.clip(dot(U, V), -1, 1)))
    ref = swing(np.tile([0, -1., 0], (m, 1)), U, np.tile([1., 0, 0], (m, 1))); fp = un(V - U * dot(V, U)[:, None])
    rot = deg(np.arctan2(dot(np.cross(ref, fp), U), dot(ref, fp)))
    lo, hi = limits(elev); w = np.clip((bend - 20) / 20, 0, 1) * np.clip((165 - elev) / 25, 0, 1)
    c = (np.maximum(0, rot - hi) / 12) ** 2 * w + (np.maximum(0, lo - rot) / 12) ** 2 * w
    c += (np.maximum(0, elev - 130) / 10) ** 2
    c += (np.maximum(0, bend - 155) / 3.5) ** 2 # 手肘彎到前臂和上臂疊在一起
    c += (np.maximum(0, -U[:, 2] - .35) / .12) ** 2 + (np.maximum(0, -U[:, 0] - .6) / .12) ** 2
    c += (np.maximum(0, -U[:, 2] - .04) / .04) ** 2 * np.clip((.35 - U[:, 0]) / .2, 0, 1) * np.clip((60 - elev) / 15, 0, 1) # 手垂著時手肘夾進自己肋骨
    return c.reshape(n), elev.reshape(n), rot.reshape(n)


def skincost(tw, sw):
    """上臂相對肩胛的自轉、抬離鎖骨的角度。角度從「皮膚綁定時的姿勢」算起
    （不是模型檔裡的預設姿勢）。89 段實測：自轉在 -55～65、擺開 85 以內皮膚正常，超過就被擰細、凹下去"""
    return (np.maximum(0, tw - 60) / 9) ** 2 + (np.maximum(0, -52 - tw) / 3.8) ** 2 + (np.maximum(0, sw - 84) / 8) ** 2


def reach(c, u):
    """鎖骨往前送的同時上臂往後拉：真人的肩胛骨會跟著往後收，不會這樣，肩膀後面會折出一道溝。c、u：鎖骨、上臂方向（前,上,外）"""
    return (np.maximum(0, c[..., 0] - .15) * np.maximum(0, -u[..., 0] - .1) / .025) ** 2


def twsw(rest, ax, L, g):
    """骨頭區域旋轉 L 拆成（自轉、擺開的角度）"""
    e = (rest.inv() * L); q = e.as_quat(); a = 2 * np.arctan2(q[:, :3] @ ax, q[:, 3]); a = (a + np.pi) % (2 * np.pi) - np.pi
    return deg(a) * g, deg(np.arccos(np.clip(e.apply(ax) @ ax, -1, 1)))


def frame(d, v):
    d = un(d); l = v - d * dot(v, d)[:, None]; z = np.linalg.norm(l, axis=1) < 1e-7 # 手臂全直、沒有彎曲平面時隨便挑一個
    if z.any(): l[z] = np.cross(d[z], np.eye(3)[np.abs(d[z]).argmin(1)])
    l = un(l); return Rot.from_matrix(np.stack([d, l, np.cross(d, l)], -1))


def wristcost(u, f, hm, hc):
    """前臂翻轉和手腕彎；hm 手指方向、hc 小指到食指"""
    c = un(hc - f * dot(hc, f)[..., None]); z = un(-u + f * dot(u, f)[..., None])
    pr = deg(np.arctan2(dot(np.cross(z, c), f), dot(z, c))); wr = deg(np.arccos(np.clip(dot(f, hm), -1, 1)))
    b = np.clip((deg(np.arccos(np.clip(dot(u, f), -1, 1))) - 15) / 20, 0, 1)
    return ((np.maximum(0, pr - 80) / 14) ** 2 + (np.maximum(0, -70 - pr) / 14) ** 2) * b + (np.maximum(0, wr - 62) / 10) ** 2, pr, wr


CAPS = [('Hips', 'Spine1', .115), ('Spine1', 'Neck', .125), ('Neck', 'Head', .06), ('LeftUpLeg', 'LeftLeg', .068), ('RightUpLeg', 'RightLeg', .068), ('LeftLeg', 'LeftFoot', .045), ('RightLeg', 'RightFoot', .045),
        ('LeftArm', 'LeftForeArm', .042), ('RightArm', 'RightForeArm', .042), ('LeftForeArm', 'LeftHand', .034), ('RightForeArm', 'RightHand', .034)]


def segdist(X, A, B):
    d = B - A; t = np.clip(((X - A) * d).sum(-1) / ((d * d).sum(-1) + 1e-9), 0, 1); return np.linalg.norm(X - A - d * t[..., None], axis=-1)


class Arm:
    def __init__(s, sk, FK, i, S, g):
        s.S, s.g, s.i, s.sk = S, g, i, sk[i]; R, P, s.q, s.ix = FK[i][:4]; s.R, s.P, s.FK = R, P, FK; s.bind = FK[i][4]
        up = un(P['Neck'] - P['Spine1']); l = P['LeftArm'] - P['RightArm']; l = un(l - up * dot(l, up)[:, None]); s.F, s.U, s.O = np.cross(l, up), up, l * g
        s.C, s.A, s.E, s.W = [P[S + b] for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand')]
        s.L1, s.L2 = np.linalg.norm(s.E - s.A, axis=1).mean(), np.linalg.norm(s.W - s.E, axis=1).mean()
        H = R[S + 'Hand']; t = lambda b: s.sk['t'][s.sk['ix'][S + b]]
        s.hm, s.hc = un(H.apply(t('HandMiddle1'))), un(H.apply(t('HandIndex1') - t('HandPinky1')))
        if s.bind: # 皮膚綁定時，上臂相對鎖骨的方向
            B = {b: Rot.from_quat(s.bind[S + b][:4]) for b in ('Shoulder', 'Arm')}; s.rest = B['Shoulder'].inv() * B['Arm']; s.ax = B['Arm'].inv().apply(un(np.subtract(s.bind[S + 'ForeArm'][4:], s.bind[S + 'Arm'][4:])))
        s.touch = s.hold = None
    def contact(s):
        s.touch = np.stack([s.near(n) for n in range(len(s.W))]); s.hold = np.clip((.05 - s.touch[:, 1]) / .03, 0, 1) # 手、手肘離對手或墊子多遠
    def loc(s, v, n): return np.stack([(v * s.F[n]).sum(-1), (v * s.U[n]).sum(-1), (v * s.O[n]).sum(-1)], -1)
    def caps(s, n):
        for j in range(len(s.FK)):
            P = s.FK[j][1]
            for a, b, r in CAPS:
                if j == s.i and (a.startswith(s.S) and 'Arm' in a): continue
                A, B = P[a][n], P[b][n]
                yield j, a, A, B, r
    def pen(s, n, A, E, W):
        """上臂後半、前臂離各部位多深（公尺，負＝沒碰到）；shape (候選, 部位)"""
        X = np.concatenate([[A + (E - A) * x for x in (.55, .8, 1)], [E + (W - E) * x for x in (.25, .5, .75)]]); out = []
        for j, a, P, Q, r in s.caps(n):
            m = np.array([.040] * 2 + [.036] + [.033] * 3)[:, None] + r - segdist(X, P, Q)
            if j == s.i and a in ('Spine1', 'Hips'): m = m - .012 # 手臂貼著自己的身體是正常的
            out.append(m.max(0))
        return np.stack(out, -1), X[..., 1].min(0)
    def near(s, n):
        """手掌、手肘表面離對手（手掌也算墊子）多遠"""
        X = np.stack([s.W[n] + s.hm[n] * .08, s.W[n], s.E[n]]); d = np.full(3, 9.)
        for j, a, P, Q, r in s.caps(n):
            if j != s.i: d = np.minimum(d, segdist(X, P, Q) - r - .035)
        d[:2] = np.minimum(d[:2], X[:2, 1] - .04); return np.array([d[:2].min(), d[2]])
    def options(s, n):
        ce, cp = [x.ravel() for x in np.meshgrid(CEL, CPR, indexing='ij')]
        Rc = Rot.from_rotvec(np.radians(ce)[:, None] * (s.F[n] * s.g)) * Rot.from_rotvec(np.radians(cp)[:, None] * (-s.U[n] * s.g))
        A = s.C[n] + Rc.apply(s.A[n] - s.C[n]); ax = s.W[n] - A; D = np.linalg.norm(ax, axis=1); ok = D < (s.L1 + s.L2) * .9995; ax = un(ax); D = np.minimum(D, (s.L1 + s.L2) * .9995)
        x = (s.L1 ** 2 - s.L2 ** 2 + D * D) / (2 * D); h = np.sqrt(np.maximum(s.L1 ** 2 - x * x, 0))
        e0 = s.E[n] - A; b1 = un(e0 - ax * dot(e0, ax)[:, None]); b2 = np.cross(ax, b1); t = np.radians(DEL)
        E = A[:, None] + (ax * x[:, None])[:, None] + h[:, None, None] * (b1[:, None] * np.cos(t)[None, :, None] + b2[:, None] * np.sin(t)[None, :, None])
        A = np.repeat(A[:, None], len(DEL), 1); return ce, cp, ok, A.reshape(-1, 3), E.reshape(-1, 3), Rc
    def score(s, n, detail=False):
        ce, cp, ok, A, E, Rc = s.options(n); W = np.tile(s.W[n], (len(E), 1)); u, f = un(E - A), un(W - E); lu, lf = s.loc(u, n), s.loc(f, n)
        c, elev, rot = human(lu, lf); wc, pr, wr = wristcost(lu, lf, np.tile(s.loc(s.hm[n], n), (len(E), 1)), np.tile(s.loc(s.hc[n], n), (len(E), 1)))
        S, k = s.S, len(DEL); K = frame((s.E - s.A)[n:n + 1], np.cross((s.E - s.A)[n:n + 1], (s.W - s.E)[n:n + 1])).inv() * s.R[S + 'Arm'][n:n + 1]
        Ra = frame(u, np.cross(u, f)) * K[0]; PI = (Rc * s.R[S + 'Shoulder'][n]).inv(); tw, sw = twsw(s.rest, s.ax, PI[np.repeat(np.arange(len(ce)), k)] * Ra, s.g); sc = skincost(tw, sw)
        p, low = s.pen(n, A, E, W); p0, low0 = s.pen(n, s.A[n:n + 1], s.E[n:n + 1], s.W[n:n + 1])
        col = (np.maximum(0, p - np.maximum(p0, 0) - .004) / .012) ** 2; col = col.sum(-1) + (np.maximum(0, np.minimum(.045, low0 - .005) - low) / .012) ** 2
        dev = .25 * (DEL / 25.) ** 2; cl = .10 * ((ce / 8.) ** 2 + (cp / 8.) ** 2)
        el = (np.linalg.norm(E - s.E[n], axis=1) / .03) ** 2 * s.hold[n] + .5 * (np.maximum(0, (E - s.E[n])[:, 1] - .04) / .05) ** 2 # 手肘貼著對手就留著；沒事不要把手肘抬起來
        rise = np.interp(elev, [40, 90, 150], [0, 6, 16]); c0 = deg(np.arcsin(np.clip(dot(s.loc(un(A - s.C[n]), n), np.array([0, 1., 0])), -1, 1)))
        shr = (np.maximum(0, c0 - 32) / 6) ** 2 + .15 * (np.maximum(0, rise - 4 - c0) / 8) ** 2 # 手抬高時肩膀要跟著抬，但不要聳到耳朵
        c = c + reach(s.loc(un(A - s.C[n]), n), lu)
        T = el + 1.5 * sc + c + .8 * wc + col + shr + np.tile(dev, len(ce)) + np.repeat(cl, k) + np.repeat(np.where(ok, 0, 1e3), k)
        return T.reshape(len(CEL), len(CPR), k)
    def solve(s, NF):
        fr = list(range(0, NF, HERE)); fr += [NF - 1] if fr[-1] != NF - 1 else []; C = np.stack([s.score(n) for n in fr]).astype(np.float32); T, a, b, k = C.shape
        step = [(i, j, m) for i in (-1, 0, 1) for j in (-1, 0, 1) for m in range(-4, 5)]; cost = [.10 * (i * i + j * j) + .035 * m * m for i, j, m in step]
        best = C[0].copy(); back = np.zeros(C.shape, np.uint8)
        for t in range(1, T):
            pad = np.pad(best, ((1, 1), (1, 1), (4, 4)), constant_values=1e6); cand = np.stack([pad[1 - i:1 - i + a, 1 - j:1 - j + b, 4 - m:4 - m + k] + c for (i, j, m), c in zip(step, cost)])
            w = cand.argmin(0); back[t] = w; best = np.take_along_axis(cand, w[None], 0)[0] + C[t]
        x = np.unravel_index(best.argmin(), best.shape); path = [x]
        for t in range(T - 1, 0, -1):
            i, j, m = step[back[t][x]]; x = (x[0] - i, x[1] - j, x[2] - m); path.append(x)
        path = path[::-1]; de = DEL[[p[2] for p in path]]
        z = np.stack([CEL[[p[0] for p in path]], CPR[[p[1] for p in path]], de], 1).astype(float); i0, j0 = list(CEL).index(0), list(CPR).index(0)
        s.before, s.after = C[:, i0, j0, MID], np.array([C[t][path[t]] for t in range(T)]); s.fr = fr
        full = np.stack([np.interp(np.arange(NF), fr, z[:, c]) for c in range(3)], 1); return gaussian_filter1d(full, 3.2, axis=0, mode='nearest')
    def solve2(s, NF):
        """第二輪：手懸空時，手的位置也一起挑"""
        fr = list(range(0, NF, HERE)); fr += [NF - 1] if fr[-1] != NF - 1 else []; nd, nc = len(DEL2), len(CEL2); no = [len(x) for x in OFF]
        o = np.stack(np.meshgrid(*OFF, indexing='ij'), -1).reshape(-1, 3); free = np.clip((s.touch[:, 0] - .02) / .06, 0, 1); C = []
        for n in fr:
            B = np.stack([s.F[n], s.U[n], s.O[n]]); W = s.W[n] + o @ B; Rc = Rot.from_rotvec(np.radians(CEL2)[:, None] * (s.F[n] * s.g)); A = s.C[n] + Rc.apply(s.A[n] - s.C[n])
            E, ok = s.elbow(n, A[None, :], W[:, None], DEL2) # (手, 鎖骨, 手肘, 3)
            sh = E.shape[:3]; A3, W3 = np.broadcast_to(A[None, :, None], E.shape).reshape(-1, 3), np.broadcast_to(W[:, None, None], E.shape).reshape(-1, 3); E = E.reshape(-1, 3); u, f = un(E - A3), un(W3 - E)
            c, elev, rot = human(s.loc(u, n), s.loc(f, n)); c = c + reach(s.loc(un(A3 - s.C[n]), n), s.loc(u, n)); K = frame((s.E - s.A)[n:n + 1], np.cross((s.E - s.A)[n:n + 1], (s.W - s.E)[n:n + 1])).inv() * s.R[s.S + 'Arm'][n:n + 1]
            PI = (Rc * s.R[s.S + 'Shoulder'][n]).inv(); ci = np.broadcast_to(np.arange(nc)[None, :, None], sh).ravel(); tw, sw = twsw(s.rest, s.ax, PI[ci] * (frame(u, np.cross(u, f)) * K[0]), s.g)
            p, low = s.pen(n, A3, E, W3); p0, low0 = s.pen(n, s.A[n:n + 1], s.E[n:n + 1], s.W[n:n + 1]); col = ((np.maximum(0, p - np.maximum(p0, 0) - .004) / .012) ** 2).sum(-1) + (np.maximum(0, np.minimum(.045, low0 - .005) - low) / .012) ** 2
            T = 1.5 * skincost(tw, sw) + c + col + (np.linalg.norm(E - s.E[n], axis=1) / .03) ** 2 * s.hold[n]; T = T.reshape(sh) + np.where(ok, 0, 1e3)[..., None]
            T += 2 * (np.maximum(0, (E - s.E[n])[:, 1] - .04) / .05).reshape(sh) ** 2 + .25 * (DEL2 / 25.) ** 2 + (.10 * (CEL2 / 8.) ** 2)[None, :, None] + ((o ** 2 * [1, 3, .7]).sum(-1) * (.10 + 80 * (1 - free[n])) / .06 ** 2)[:, None, None]; C.append(T.reshape(*no, nc, nd))
        C = np.stack(C).astype(np.float32); from itertools import product
        step = [x for x in product((-1, 0, 1), repeat=5) if sum(map(abs, x[:3])) <= 2]; cost = [.30 * sum(map(abs, x[:3])) + .1 * abs(x[3]) + .10 * abs(x[4]) for x in step]; best = C[0]; back = np.zeros(C.shape, np.uint8)
        cut = lambda pad, x: pad[tuple(slice(1 - m, 1 - m + k) for m, k in zip(x, C.shape[1:]))]
        for t in range(1, len(fr)):
            pad = np.pad(best, 1, constant_values=1e6); w = np.zeros(best.shape, np.uint8); m = np.full(best.shape, 1e9, np.float32)
            for q, (x, c) in enumerate(zip(step, cost)): v = cut(pad, x) + c; b = v < m; m = np.where(b, v, m); w[b] = q
            back[t] = w; best = m + C[t]
        x = np.unravel_index(best.argmin(), best.shape); path = [x]
        for t in range(len(fr) - 1, 0, -1): x = tuple(np.array(x) - step[back[t][x]]); path.append(x)
        path = np.array(path[::-1]); z = np.stack([CEL2[path[:, 3]], 0 * path[:, 0], DEL2[path[:, 4]], OFF[0][path[:, 0]], OFF[1][path[:, 1]], OFF[2][path[:, 2]]], 1).astype(float)
        full = gaussian_filter1d(np.stack([np.interp(np.arange(NF), fr, z[:, c]) for c in range(6)], 1), 4, axis=0, mode='nearest'); full[:, 3:] *= free[:, None]; return full
    def elbow(s, n, A, W, dl):
        """給肩膀和手腕，算出每個繞圈角度的手肘位置（0＝跟原本同一側）"""
        ax = W - A; D = np.linalg.norm(ax, axis=-1, keepdims=True); ok = D[..., 0] < (s.L1 + s.L2) * .9995; ax = un(ax); D = np.minimum(D, (s.L1 + s.L2) * .9995); x = (s.L1 ** 2 - s.L2 ** 2 + D * D) / (2 * D); h = np.sqrt(np.maximum(s.L1 ** 2 - x * x, 0))
        e0 = s.E[n] - A; b1 = un(e0 - ax * dot(e0, ax)[..., None]); b2 = np.cross(ax, b1); t = np.radians(dl)[:, None]
        return np.broadcast_to(A, W.shape[:1] + A.shape[1:])[:, :, None] + (ax * x)[:, :, None] + h[:, :, None] * (b1[:, :, None] * np.cos(t) + b2[:, :, None] * np.sin(t)), ok
    def judge(s):
        """現在這條手臂每一格的分數（不含穿模）"""
        S = s.S; L = lambda v: np.stack([dot(v, s.F), dot(v, s.U), dot(v, s.O)], -1); u, f = L(un(s.E - s.A)), L(un(s.W - s.E)); tw, sw = twsw(s.rest, s.ax, s.R[S + 'Shoulder'].inv() * s.R[S + 'Arm'], s.g)
        return human(u[:, None], f[:, None])[0][:, 0] + reach(L(un(s.A - s.C)), u) + 1.5 * skincost(tw, sw) + .8 * wristcost(u, f, L(s.hm), L(s.hc))[0]
    def relax(s, E, W, H, cap):
        """前臂轉超過 -65～75 度、手腕折超過 58 度的部分，把手掌轉回來，最多 cap 度"""
        L = lambda v: np.stack([dot(v, s.F), dot(v, s.U), dot(v, s.O)], -1); A = s.A2; u, f = un(E - A), un(W - E); t = lambda b: s.sk['t'][s.sk['ix'][s.S + b]]
        hm, hc = un(H.apply(t('HandMiddle1'))), un(H.apply(t('HandIndex1') - t('HandPinky1'))); c, pr, wr = wristcost(L(u), L(f), L(hm), L(hc)); b = np.clip((deg(np.arccos(np.clip(dot(u, f), -1, 1))) - 15) / 20, 0, 1)
        ex = gaussian_filter1d((np.maximum(0, pr - 75) - np.maximum(0, -65 - pr)) * b, 4, mode='nearest'); ex = np.clip(ex, -cap, cap); sg = dot(np.cross(s.F, s.U), s.O); H = Rot.from_rotvec(f * np.radians(-ex * sg)[:, None]) * H
        hm = un(H.apply(t('HandMiddle1'))); wr = deg(np.arccos(np.clip(dot(f, hm), -1, 1))); ew = np.minimum(gaussian_filter1d(np.maximum(0, wr - 58), 4, mode='nearest'), cap); return Rot.from_rotvec(un(np.cross(hm, f)) * np.radians(ew)[:, None]) * H
    def apply(s, z, plan=None):
        """plan：照「頁面實際播的骨架」算好的手掌轉法；None＝自己就是頁面骨架，算出 plan 就回傳"""
        """z：每格（鎖骨抬、鎖骨前送、手肘繞圈）。回傳四根骨頭新的區域旋轉"""
        S, sk = s.S, s.sk; w = np.clip(np.abs(z * ([1, 1, 1] + [100] * (z.shape[1] - 3))).max(1) / 4, 0, 1); w = w * w * (3 - 2 * w)
        Rc = Rot.from_rotvec(np.radians(z[:, :1]) * s.F * s.g) * Rot.from_rotvec(np.radians(z[:, 1:2]) * -s.U * s.g); A = s.C + Rc.apply(s.A - s.C)
        mv = np.zeros((len(z), 3)) if z.shape[1] < 6 else z[:, 3:4] * s.F + z[:, 4:5] * s.U + z[:, 5:6] * s.O
        ax = s.W + mv - A; D = np.linalg.norm(ax, axis=1); ax = un(ax); D = np.minimum(D, (s.L1 + s.L2) * .9998); x = (s.L1 ** 2 - s.L2 ** 2 + D * D) / (2 * D); h = np.sqrt(np.maximum(s.L1 ** 2 - x * x, 0))
        e0 = s.E - A; b1 = un(e0 - ax * dot(e0, ax)[:, None]); b2 = np.cross(ax, b1); t = np.radians(z[:, 2:3]); E = A + ax * x[:, None] + h[:, None] * (b1 * np.cos(t) + b2 * np.sin(t)); W = A + ax * D[:, None]
        # 上臂、前臂：骨頭方向換新的，自轉維持「相對手肘彎的平面」跟原本一樣；前臂再補上手腕多出來的一部分
        pole0, pole1 = np.cross(s.E - s.A, s.W - s.E), np.cross(E - A, W - E)
        Ra = frame(E - A, pole1) * frame(s.E - s.A, pole0).inv() * s.R[S + 'Arm']; Rf = frame(W - E, pole1) * frame(s.E * 0 + s.W - s.E, pole0).inv() * s.R[S + 'ForeArm']
        H = s.R[S + 'Hand']; k = np.clip(np.linalg.norm(mv, axis=1) / .05, 0, 1) # 手移開了就跟著前臂走
        fo = (Rf * s.R[S + 'ForeArm'].inv()).as_rotvec(); H = Rot.from_rotvec(fo * k[:, None]) * H; 
        if plan is None: s.A2 = A; return (s.relax(E, W, H, np.interp(s.touch[:, 0], [.02, .08], [30, 90])) * H.inv()).as_rotvec()
        H = Rot.from_rotvec(plan) * H; w = np.maximum(w, np.clip(deg(np.linalg.norm(plan, axis=1)) / 4, 0, 1))
        rest = Rot.from_quat(sk['r'][sk['ix'][S + 'Hand']]); f = un(W - E)
        def tw(Rfo, d): q = (H * (Rfo * rest).inv()).as_quat(); a = 2 * np.arctan2(dot(q[:, :3], d), q[:, 3]); return (a + np.pi) % (2 * np.pi) - np.pi
        t0, t1 = tw(s.R[S + 'ForeArm'], un(s.W - s.E)), tw(Rf, f); add = np.unwrap((t1 - t0 + np.pi) % (2 * np.pi) - np.pi); Rf = Rot.from_rotvec(f * (add * .65)[:, None]) * Rf
        new = {S + 'Shoulder': Rc * s.R[S + 'Shoulder'], S + 'Arm': Ra, S + 'ForeArm': Rf, S + 'Hand': H}; par = {S + 'Shoulder': s.R['Spine2'], S + 'Arm': new[S + 'Shoulder'], S + 'ForeArm': Ra, S + 'Hand': Rf}
        out = {}
        for b, R in new.items():
            q = (par[b].inv() * R).as_quat(); q0 = s.q[:, s.ix[b]]; q *= np.sign(dot(q, q0) + 1e-12)[:, None]; m = q0 + (q - q0) * w[:, None]; out[b] = np.where((w > .999)[:, None], q, m / np.linalg.norm(m, axis=1, keepdims=True))
        return out


def page(T, sk, ix):
    """bones.js 倒出來的骨架（頁面實際播的，已含抬鎖骨、修姿勢）→ 跟 fk() 同樣的格式"""
    B = T['bones']; n = T['n']; out = []
    for i, f in enumerate(T['f']):
        q, p = np.array(f['q'], float).reshape(n, -1, 4), np.array(f['p'], float).reshape(n, -1, 3); out.append(({b: Rot.from_quat(q[:, j]) for j, b in enumerate(B)}, {b: p[:, j] for j, b in enumerate(B)}, None, ix, T['bind'][i]))
    return out


def run(k):
    d, D, G, only, judge = JOB; T = d['takes'][k]; n = T['n']; who = T['who']; sk = [G[w[0]] for w in who]; ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}
    PG = page(D[k], sk, ix); RAW = [fk(sk[i], d['bones'], T['f'][i], n) for i in range(2)]; msg, res = [], {}
    for i in ([0] if T.get('solo') else [0, 1]):
        for S, z, g in SIDE:
            if only is not None and (k, str(i), S) not in only: continue
            ar = Arm(sk, PG, i, S, g); b = ar.judge(); top = b.max(); m = f"{k} {'紅藍'[i]}{z}：最差 {top:.1f}（{b.argmax() / 60:.2f} 秒）"
            if judge or (only is None and k in KEEP):
                if top >= OKAY: msg.append(m)
                continue
            if only is None and top < START: continue
            ar.contact(); bad = b > OKAY; free = np.median(ar.touch[bad, 0]) > .06 if bad.any() else False
            p = (ar.solve2 if free else ar.solve)(n); q = Arm(sk, RAW, i, S, g).apply(p, ar.apply(p))
            for name, v in q.items(): res[(i, name)] = np.round(v * 1e4, 1)
            msg.append(m + f"→手肘轉 {np.abs(p[:, 2]).max():.0f} 度、鎖骨 {np.abs(p[:, :2]).max():.0f} 度" + (f"、手移 {np.linalg.norm(p[:, 3:], axis=1).max() * 100:.0f} 公分" if free else "、手釘住"))
    return k, res, msg


def main(a):
    """armfix.py 動作.json 骨頭.json m.glb t.glb [輸出.json] [段…] [--only 段:人:邊,…]；沒給輸出＝只列出不過的"""
    only = None
    if '--only' in a: i = a.index('--only'); only = {tuple(y.split(':')) for y in a[i + 1].split(',')}; a = a[:i] + a[i + 2:]
    out = a.pop(4) if len(a) > 4 and a[4].endswith('.json') else None; d, D = json.load(open(a[0])), json.load(open(a[1])); keep = a[4:]
    global JOB
    JOB = d, D, {'m': glb(a[2]), 't': glb(a[3])}, only, out is None; from multiprocessing import Pool
    ks = [k for k in (keep or sorted({x[0] for x in only} if only else d['takes'])) if k in D]; ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}; done = []
    with Pool(4) as P:
        for k, res, msg in P.imap_unordered(run, ks):
            if msg: print(*msg, sep='\n', flush=True)
            T = d['takes'][k]; done += [k] if res else []
            for (i, name), v in res.items():
                q = np.array(T['f'][i]['q'], float).reshape(T['n'], -1, 4); q[:, ix[name]] = v; T['f'][i]['q'] = [int(x) if x == int(x) else x for x in q.ravel().tolist()]
    if out: json.dump(d, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *done)


if __name__ == '__main__':
    main(sys.argv[1:])
