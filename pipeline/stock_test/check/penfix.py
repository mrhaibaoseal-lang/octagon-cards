"""把穿進身體的手臂推出來（對方的身體、自己的軀幹、墊子）。gate.cjs --fix 會自動叫它；單獨跑：
python3 penfix.py 動作.json 骨頭.json 外皮資料夾 m.glb t.glb 輸出.json 段:人:邊,…      （外皮資料夾裡每段一個 段.json，是 skin.js 倒的）
做法跟 armfix.py 一樣，把手的位置、手肘繞圈、鎖骨的可能全部算一次再挑一條平順的路，差別是：
用真的外皮量裡外（不是圓柱）、連手指也量、只有「正在穿」的前後那一小段手才可以動，而且本來貼著對方的手推出來之後還是要貼著。"""
import base64, json, os, sys
import numpy as np
from itertools import product
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armfix as af
from armfix import un, dot, frame, twsw, human, skincost, HERE

GRID = np.arange(-3, 4) * .04                 # 手可以往前後、上下、內外移多少（公尺）
SWV, CLV = np.arange(-6, 7) * 15, np.array([0, 10])
FORE, UPPER = (.15, .4, .65, .9), (.7, .9)    # 量前臂、上臂的哪幾點


class Skin:
    """一個人在每個取樣格的外皮；sd()＝離外皮多遠，負的是在裡面"""
    def __init__(s, d, P, drop, grid, M, GAP):
        s.gap, s.G = GAP, [(np.array(c), np.frombuffer(base64.b64decode(x), np.uint8).reshape(M, M, M) == 1) for c, x in grid]
        b = np.array(d['bone']); m = ~np.isin(b, [x for x in np.unique(b) if any(k in x for k in drop)]); X = [np.frombuffer(base64.b64decode(x), np.float32).reshape(-1, 6) for x in d['data']]
        sh = np.array(d['shorts']) > 0; v = X[0]; ax = np.stack([P[k][0] for k in ('LeftUpLeg', 'RightUpLeg')]); kn = np.stack([P[k][0] for k in ('LeftLeg', 'RightLeg')])
        best = np.full(len(v), 9.); out = np.zeros((len(v), 3)) # 短褲有內外兩層，只留外面那層
        for a, k in [(ax[0], kn[0]), (ax[1], kn[1]), (P['Hips'][0], P['Spine'][0] if 'Spine' in P else P['Spine1'][0])]:
            t = np.clip((v[:, :3] - a) @ (k - a) / ((k - a) @ (k - a)), 0, 1); r = v[:, :3] - a - t[:, None] * (k - a); q = np.linalg.norm(r, axis=1); w = q < best; best[w] = q[w]; out[w] = r[w]
        m &= ~(sh & (dot(out, v[:, 3:]) < 0)); s.X = [x[m] for x in X]; s.T = [cKDTree(x[:, :3]) for x in s.X]
    def sd(s, t, Q):
        q = Q.reshape(-1, 3); d, i = s.T[t].query(q, k=4, workers=1); x = s.X[t][i]; v = ((q[:, None] - x[..., :3]) * x[..., 3:]).sum(-1).mean(1); d = d[:, 0]
        c, G = s.G[t]; k = np.clip(np.round((q - c) / s.gap).astype(int), 0, len(G) - 1); far = G[k[:, 0], k[:, 1], k[:, 2]] # 離外皮遠的看格子（跟關卡同一種量法），貼近外皮的看法線
        return np.where(np.where(d < .035, v < 0, far), -d, d).reshape(Q.shape[:-1])

class Pen(af.Arm):
    def skins(s, B, tip):
        s.B = B; s.tip = tip # B：[(外皮, 是不是自己)]；tip：手腕到指尖、到指根
    def samples(s, A, E, W, H):
        """回傳 (…, 點, 3)、每點的留空、是不是手"""
        L = [A + (E - A) * x for x in UPPER] + [E + (W - E) * x for x in FORE] + [W + H * x for x in (.5, 1.)] + [W + H + (s.T_ - s.H_)]
        return np.stack(L, -2)
    MAR = np.array([.03, .03, .028, .028, .026, .024, .018, .016, .008]); HAND = 6
    def cost(s, t, A, E, W):
        X = s.samples(A, E, W, s.H_); c = 0; near = np.full(W.shape[:-1], 9.)
        for sk, own in s.B:
            d = sk.sd(t, X); m = s.MAR - (.01 if own else 0); e = np.maximum(0, m - d); e[..., :s.HAND][..., :3] *= 0 if own else 1
            c = c + ((e / .015) ** 2).sum(-1)
            if not own: near = d[..., s.HAND:].min(-1)
        return c, near
    def at(s, t, n):
        s.H_, s.T_ = s.tip[0][n], s.tip[1][n]
    def depth(s, fr):
        """每個取樣格最深插進去幾公尺（正的）"""
        o = []
        for t, n in enumerate(fr):
            s.at(t, n); X = s.samples(s.A[n], s.E[n], s.W[n], s.H_); o.append(max((-sk.sd(t, X)[2 if own else 0:]).max() for sk, own in s.B)); o[-1] = max(o[-1], .02 - min(s.E[n][1], s.W[n][1], (s.W[n] + s.T_)[1])) # 手肘、手陷進墊子也算
        return np.array(o)
    def solve3(s, NF, fr):
        dp = s.depth(fr); free = gaussian_filter1d(maximum_filter1d((dp > -.004).astype(float), 7), 1.2, mode='nearest'); o = np.stack(np.meshgrid(GRID, GRID, GRID, indexing='ij'), -1).reshape(-1, 3); C = []; g = len(GRID)
        for t, n in enumerate(fr):
            s.at(t, n); B = np.stack([s.F[n], s.U[n], s.O[n]]); W = s.W[n] + o @ B; Rc = Rot.from_rotvec(np.radians(CLV)[:, None] * (s.F[n] * s.g)); A = s.C[n] + Rc.apply(s.A[n] - s.C[n])
            if free[t] < .02: # 沒穿的時候不動
                z = np.full((len(o), len(CLV), len(SWV)), 60.); z[len(o) // 2, 0, len(SWV) // 2] = 0; C.append(z.reshape(g, g, g, len(CLV), len(SWV))); continue
            E, ok = s.elbow(n, A[None, :], W[:, None], SWV); sh = E.shape[:3]; A3, W3 = np.broadcast_to(A[None, :, None], E.shape), np.broadcast_to(W[:, None, None], E.shape); c, near = s.cost(t, A3, E, W3); s0 = s.cost(t, s.A[n], s.E[n], s.W[n])[1]
            if s0 < .025: c = c + (np.maximum(0, near - .03) / .03) ** 2 # 本來貼著的，推出來還是要貼著
            A3, E, W3 = [x.reshape(-1, 3) for x in (A3, E, W3)]; u, f = un(E - A3), un(W3 - E); h = human(s.loc(u, n), s.loc(f, n))[0] + af.reach(s.loc(un(A3 - s.C[n]), n), s.loc(u, n)); K = frame((s.E - s.A)[n:n + 1], np.cross((s.E - s.A)[n:n + 1], (s.W - s.E)[n:n + 1])).inv() * s.R[s.S + 'Arm'][n:n + 1]
            PI = (Rc * s.R[s.S + 'Shoulder'][n]).inv(); ci = np.broadcast_to(np.arange(len(CLV))[None, :, None], sh).ravel(); tw, sw = twsw(s.rest, s.ax, PI[ci] * (frame(u, np.cross(u, f)) * K[0]), s.g)
            T = c + (h + 1.5 * skincost(tw, sw) + (np.maximum(0, .04 - E[:, 1]) / .012) ** 2 + (np.maximum(0, .035 - W3[:, 1]) / .012) ** 2 + (np.maximum(0, .012 - W3[:, 1] - s.T_[1]) / .012) ** 2).reshape(sh) + np.where(ok, 0, 1e3)[..., None] + .3 * (SWV / 30.) ** 2 + (.2 * (CLV / 10.) ** 2)[None, :, None]
            T = T + ((o ** 2).sum(-1) / .05 ** 2 * (.6 + 60 * (1 - min(1, free[t] * 1.4))))[:, None, None]; C.append(np.minimum(T, 900).reshape(g, g, g, len(CLV), len(SWV)))
        C = np.stack(C).astype(np.float32); step = [x for x in product((-1, 0, 1), repeat=5) if sum(map(abs, x[:3])) <= 2]; cost = [.5 * sum(map(abs, x[:3])) + .2 * abs(x[3]) + .15 * abs(x[4]) for x in step]; best = C[0]; back = np.zeros(C.shape, np.uint8)
        for t in range(1, len(fr)):
            pad = np.pad(best, 1, constant_values=1e6); w = np.zeros(best.shape, np.uint8); m = np.full(best.shape, 1e9, np.float32)
            for q, (x, c) in enumerate(zip(step, cost)): v = pad[tuple(slice(1 - a, 1 - a + k) for a, k in zip(x, C.shape[1:]))] + c; b = v < m; m = np.where(b, v, m); w[b] = q
            back[t] = w; best = m + C[t]
        x = np.unravel_index(best.argmin(), best.shape); path = [x]
        for t in range(len(fr) - 1, 0, -1): x = tuple(np.array(x) - step[back[t][x]]); path.append(x)
        p = np.array(path[::-1]); z = np.stack([CLV[p[:, 3]], 0 * p[:, 0], SWV[p[:, 4]], GRID[p[:, 0]], GRID[p[:, 1]], GRID[p[:, 2]]], 1).astype(float)
        return gaussian_filter1d(np.stack([np.interp(np.arange(NF), fr, z[:, c]) for c in range(6)], 1), 3.5, axis=0, mode='nearest'), dp


def run(job):
    k, L = job; d, D, SK, G = JOB; T = d['takes'][k]; n = T['n']; sk = [G[w[0]] for w in T['who']]; ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}
    PG, RAW = af.page(D[k], sk, ix), [af.fk(sk[i], d['bones'], T['f'][i], n) for i in range(2)]; J = json.load(open(f'{SK}/{k}.json')); fr = J['frames']; res, msg = {}, []
    for i, S in L:
        P = PG[i][1]; ar = Pen(sk, PG, i, S, 1 if S == 'Left' else -1); ar.contact()
        g = J['grids'][J['arms'].index([i, S])]; ar.skins([(Skin(J['people'][1 - i], PG[1 - i][1], ('Hand',), g[0], J['M'], J['GAP']), False), (Skin(J['people'][i], P, ('Hand', 'ForeArm', 'Arm', 'Shoulder'), g[1], J['M'], J['GAP']), True)], (P[S + 'HandMiddle1'] - P[S + 'Hand'], P[S + 'HandMiddle3'] - P[S + 'Hand']))
        z, dp = ar.solve3(n, fr); keep = np.clip(np.linalg.norm(z[:, 3:], axis=1) / .05, 0, 1); plan = ar.apply(z); q = Pen(sk, RAW, i, S, ar.g).apply(z, plan)
        for name, v in q.items(): res[(i, name)] = np.round(v * 1e4, 1)
        msg.append(f"{k} {'紅藍'[i]}{'左' if S == 'Left' else '右'}：原本最深 {dp.max() * 100:.0f} 公分（{fr[int(dp.argmax())] / 60:.2f} 秒）→手移 {np.linalg.norm(z[:, 3:], axis=1).max() * 100:.0f} 公分、手肘轉 {np.abs(z[:, 2]).max():.0f} 度")
    return k, res, msg


def main(a):
    global JOB
    d, D = json.load(open(a[0])), json.load(open(a[1])); JOB = d, D, a[2], {'m': af.glb(a[3]), 't': af.glb(a[4])}; W = {}
    for x in a[6].split(','): k, i, S = x.split(':'); W.setdefault(k, []).append((int(i), S))
    ix = {b.replace('mixamorig', ''): j for j, b in enumerate(d['bones'])}; from multiprocessing import Pool
    with Pool(4) as P:
        for k, res, msg in P.imap_unordered(run, sorted(W.items(), key=lambda x: -d['takes'][x[0]]['n'] * len(x[1])), 1):
            print(*msg, sep='\n', flush=True); T = d['takes'][k]
            for (i, name), v in res.items(): q = np.array(T['f'][i]['q'], float).reshape(T['n'], -1, 4); q[:, ix[name]] = v; T['f'][i]['q'] = [int(x) if x == int(x) else x for x in q.ravel().tolist()]
    json.dump(d, open(a[5], 'w'), separators=(',', ':'), ensure_ascii=False); print('改了', *sorted(W))


if __name__ == '__main__':
    main(sys.argv[1:])
