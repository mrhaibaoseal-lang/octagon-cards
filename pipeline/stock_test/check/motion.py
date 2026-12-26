"""動作合不合理：吃 bones.js 倒出來的骨頭，量手臂角度、關節範圍、出拳方向、一格一格、定住不動、修完有沒有跑掉。平常由 gate.cjs 一起跑。
角度都用解剖學的說法，不看骨架自己的座標軸，所以換身體、換骨架都能用。"""
import json, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
FPS = 60
SIDE = (('Left', '左', 1), ('Right', '右', -1))
un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
dot = lambda a, b: (a * b).sum(-1)
deg = np.degrees


class Take:
    def __init__(s, name, T):
        s.name, s.n, s.T, s.B = name, T['n'], T, {b: i for i, b in enumerate(T['bones'])}
        s.P = [np.array(f['p'], float).reshape(s.n, len(s.B), 3) for f in T['f']]
        s.who = [0] if T.get('solo') else [0, 1]
        s.hits = [h['t'] if isinstance(h, dict) else h[0] for h in T['hits']]

    def p(s, i, b):
        return s.P[i][:, s.B[b]]

    def chest(s, i):
        """胸口座標：前、上、左（每格三個單位向量）"""
        up = un(s.p(i, 'Neck') - s.p(i, 'Spine1'))
        l = s.p(i, 'LeftArm') - s.p(i, 'RightArm')
        l = un(l - up * dot(l, up)[:, None])
        return np.cross(l, up), up, l


def swing(u0, u, v):
    """把 v 用「u0 轉到 u 的最短路徑」轉過去"""
    ax = np.cross(u0, u); s = np.linalg.norm(ax, axis=-1, keepdims=True); c = dot(u0, u)[:, None]
    k = ax / (s + 1e-9)
    return v * c + np.cross(k, v) * s + k * dot(k, v)[:, None] * (1 - c)


def arm(T, i, S, g):
    """上臂抬高、往前／往外、內外旋；前臂翻轉；手腕彎"""
    F, U, L = T.chest(i); a, e, w = [T.p(i, S + b) for b in ('Arm', 'ForeArm', 'Hand')]
    out = L * g
    loc = lambda v: np.stack([dot(v, F), dot(v, U), dot(v, out)], -1)
    u, f = loc(un(e - a)), loc(un(w - e))
    n = len(u); down, fwd = np.tile([0, -1., 0], (n, 1)), np.tile([1., 0, 0], (n, 1))
    elev = deg(np.arccos(np.clip(-u[:, 1], -1, 1)))
    bend = deg(np.arccos(np.clip(dot(u, f), -1, 1)))
    ref = swing(down, u, fwd); fp = un(f - u * dot(f, u)[:, None])
    # 負＝內旋（前臂往身體中線），正＝外旋
    rot = deg(np.arctan2(dot(np.cross(ref, fp), u), dot(ref, fp)))
    ok = (bend > 25) & (elev < 150)
    # 前臂翻轉：手的橫向（小指→食指）相對手肘彎的平面。拇指朝上（握拳直立）＝0，正＝掌心朝下
    hx = un(np.cross(u, f)) # 手肘的軸
    m = loc(un(T.p(i, S + 'HandMiddle1') - w)); c = loc(T.p(i, S + 'HandIndex1') - T.p(i, S + 'HandPinky1'))
    c = un(c - f * dot(c, f)[:, None]); z = un(-u + f * dot(u, f)[:, None]) # 手肘彎的方向，中立時食指側朝這邊
    pron = deg(np.arctan2(dot(np.cross(z, c), f), dot(z, c)))
    # np.cross 是右手系，(前,上,外) 在左邊是左手系、右邊是右手系，兩邊都轉成同一個意思
    wrist = deg(np.arccos(np.clip(dot(f, m), -1, 1)))
    cl = loc(un(a - T.p(i, S + 'Shoulder')))
    return dict(elev=elev, bend=bend, rot=np.where(ok, rot, np.nan), pron=np.where(bend > 25, pron, np.nan), wrist=wrist,
                clav=deg(np.arcsin(np.clip(cl[:, 1], -1, 1))), u=u, f=f)


def ang(a, b):
    return float(deg(np.arccos(np.clip(dot(un(a), un(b)), -1, 1))))


J = ['Hips', 'Spine2', 'Head', 'LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg']
CN = dict(Hips='骨盆', Spine2='胸', Head='頭', LeftHand='左手', RightHand='右手', LeftFoot='左腳', RightFoot='右腳', LeftForeArm='左手肘', RightForeArm='右手肘', LeftLeg='左膝', RightLeg='右膝')


def striker(T, h):
    """打中那一刻是誰的哪個部位：頁面有寫就照寫的，沒寫就挑最快又離對手最近的"""
    t = h['t'] if isinstance(h, dict) else h[0]; m = min(T.n - 2, round(t * FPS)); a = max(0, m - 8); best = None; L = [x for x in J[3:7] + J[9:]]
    if isinstance(h, dict) and 'l' in h: L = [h['l'].replace('Elbow', 'ForeArm').replace('Knee', 'Leg')]
    for i in ([h['w']] if isinstance(h, dict) and 'w' in h else T.who):
        for l in L:
            if l not in T.B: continue
            P = T.p(i, l); d = min(np.linalg.norm(P[m] - T.p(1 - i, b)[m]) for b in ('Head', 'Neck', 'Spine2', 'Spine1', 'Hips')); s = np.linalg.norm(P[m] - P[a]) * FPS / max(1, m - a) - 6 * max(0, d - .3)
            if best is None or s > best[0]: best = s, i, l
    if best is None: return t, m, None, None
    i, l = best[1:]
    if l.endswith('Hand') and not (isinstance(h, dict) and 'l' in h): # 手肘比手近就是肘擊
        d = lambda b: min(np.linalg.norm(T.p(i, b)[m] - T.p(1 - i, x)[m]) for x in ('Head', 'Neck', 'Spine2'))
        if d(l[:-4] + 'ForeArm') < d(l) - .05: l = l[:-4] + 'ForeArm'
    return t, m, i, l


def punches(T):
    """出拳方向：前臂要順著揮出去的方向、手腕要直；打躺著的人時前臂要往下，不能是平的"""
    out, note = [], []
    for h in T.hits_:
        t, m, i, l = striker(T, h)
        if l is None or not l.endswith('Hand') or len(T.who) < 2: continue
        S = l[:-4]; E, W, M = [T.p(i, S + b) for b in ('ForeArm', 'Hand', 'HandMiddle1')]; v = W[m] - W[max(0, m - 4)]; sp = np.linalg.norm(v) * FPS / 4
        near = lambda X: min(np.linalg.norm(X[m] - T.p(1 - i, b)[m]) for b in ('Head', 'Neck', 'Spine2', 'Spine1'))
        if sp < 2 or near(W) > .45 or near(E) < near(W) + .08: continue # 慢的是抓、推；手肘比較近的是肘擊
        r = min(T.n - 1, m + 24); O_ = [T.p(1 - i, b) for b in ('Head', 'Spine2', 'Spine1', 'Hips')]; o = min(O_, key=lambda X: np.linalg.norm(W[m] - X[m]))
        if np.linalg.norm((W[r] - o[r]) - (W[m] - o[m])) < .12: continue # 碰到之後留在對方身上的是抱、壓，不是拳
        who = '紅藍'[i] + ('左' if S == 'Left' else '右') + '拳'; f = E * 0 + W - E; a, b = ang(f[m], v), ang(M[m] - W[m], f[m]); pit = lambda n: float(deg(np.arcsin(un(f[n])[1])))
        w = max(0, m - 30) + int(np.linalg.norm(W[max(0, m - 30):m + 1] - T.p(1 - i, 'Head')[m], axis=1).argmax()); r = min(T.n - 1, m + 18)
        note.append(dict(t=t, who=who, windup=round(w / FPS, 2), text=f'前臂俯仰 蓄力{pit(w):+.0f}° 打中{pit(m):+.0f}° 收回{pit(r):+.0f}°'))
        if a > 110: continue # 手往手肘的方向退，是收手或抱住，不是出拳
        if a > 50: out.append(dict(bad=a > 65, who=who, t=t, text=f'前臂跟揮拳方向差 {a:.0f} 度，像用甩的'))
        if b > 32: out.append(dict(bad=b > 45, who=who, t=t, text=f'打中時手腕折了 {b:.0f} 度'))
        F, U, _ = T.chest(1 - i); down = abs(U[m][1]) < .5; high = T.p(i, 'Spine2')[m][1] - T.p(1 - i, 'Spine2')[m][1]
        if down and high > .25 and pit(m) > -25: out.append(dict(bad=pit(m) > -5, who=who, t=t, text=f'人在上面往下打，前臂卻是平的（俯仰 {pit(m):+.0f} 度，定案的騎乘砸拳約 -52 度）'))
    return out, note


def fists(T, w):
    """握著拳定在那裡時手背要跟前臂一直線。使用者認可的站架 3～14 度；19 度定住不動他一眼看出來。揮拳途中快速帶過的不算"""
    out = []
    for i in T.who:
        g = w['f'][i].get('g'); g = np.array(g, float).reshape(T.n, 2, -1).mean(-1) if g else np.zeros((T.n, 2))
        for j, (S, z, _) in enumerate(SIDE):
            E, W, M = [T.p(i, S + b) for b in ('ForeArm', 'Hand', 'HandMiddle1')]; b = deg(np.arccos(np.clip(dot(un(W - E), un(M - W)), -1, 1))); slow = np.linalg.norm(np.gradient(W, axis=0), axis=1) * FPS < 1.5
            hot = (b > 15) & (g[:, j] < 10) & slow; run = [0, 0]
            for n in range(T.n):
                m = n
                while m < T.n and hot[m]: m += 1
                if m - n > run[0]: run = [m - n, n]
            if run[0] >= 12: q = b[run[1]:run[1] + run[0]]; out.append(dict(bad=bool(run[0] >= 20 and np.median(q) > 16), who='紅藍'[i] + z + '拳', t=(run[1] + int(q.argmax())) / FPS, text=f'握拳時手腕折 {q.max():.0f} 度（{run[0] / FPS:.1f} 秒），手背要跟前臂一直線'))
    return out


def rhythm(T):
    """一格一格（動一下停一下）和定住不動"""
    sp = [np.linalg.norm(np.gradient(gaussian_filter1d(np.stack([T.p(i, b) for b in J], 1), 1.5, axis=0), axis=0), axis=-1).mean(1) * FPS for i in T.who]; s = np.max(sp, 0); g = gaussian_filter1d(s, 2); V = []
    for n in range(9, T.n - 9):
        if g[n] != g[n - 6 if n > 6 else 0:n + 7].min() or any(-.05 < n / FPS - h < .3 for h in T.hits): continue # 打中後停一下是對的
        k = min(g[max(0, n - 24):n].max(), g[n + 1:n + 25].max())
        if k > .25 and g[n] < .3 * k: V.append(n / FPS)
    x = sum(max(0, c - 1) for c in np.bincount(np.searchsorted(T.hits, V), minlength=1)) if V else 0 # 每兩次打擊之間停一次重新蓄力是正常的
    a = [dict(bad=x >= 2, who='兩人', t=V[0], text=f"動一下停一下 {len(V)} 次（{'、'.join(f'{x:.2f}' for x in V)} 秒）")] if x else []
    run = top = at = 0
    for n, x in enumerate(s < .02):
        run = run + 1 if x else 0
        if run > top: top, at = run, n
    return a, [dict(bad=top > FPS, who='兩人', t=(at - top) / FPS, text=f'整個停住 {top / FPS:.1f} 秒，像當機')] if top > .6 * FPS else []


def drift(T, O):
    """修正前後比：打中的手腳相對對手不能跑掉，其他部位移太多要看"""
    out = []; n = min(T.n, O.n)
    for h in T.hits_:
        t, m, i, l = striker(O, h)
        if l is None or m >= n or len(T.who) < 2: continue
        rel = lambda X: min(((X.p(i, l)[m] - X.p(1 - i, b)[m]) for b in ('Head', 'Spine2', 'Hips')), key=lambda v: np.linalg.norm(v)); d = np.linalg.norm(rel(T) - rel(O)) * 100
        a = max(0, m - 5); b = min(('Head', 'Spine2', 'Hips'), key=lambda b: np.linalg.norm(O.p(i, l)[m] - O.p(1 - i, b)[m])); r = O.p(i, l) - O.p(1 - i, b)
        if np.linalg.norm(r[m] - r[a]) * FPS < 2.5 * (m - a): continue # 相對對手沒在動的是抓、抱，不是打擊
        if d > 3: out.append(dict(bad=d > 6, who='紅藍'[i] + CN[l], t=t, text=f'打中那刻的位置比修正前移了 {d:.0f} 公分，確認還打得到'))
    for i in T.who:
        for b in J:
            d = np.linalg.norm(T.p(i, b)[:n] - O.p(i, b)[:n], axis=1) * 100; m = int(d.argmax())
            if d[m] > 15: out.append(dict(bad=False, who='紅藍'[i] + CN[b], t=m / FPS, text=f'移了 {d[m]:.0f} 公分，跟影片再對一次'))
    return out


def main(a):
    """motion.py 骨頭.json 動作.json 站直.json m.glb t.glb [修正前骨頭.json]  → 印 JSON，給 gate.cjs 併進報告"""
    import armfix as af, rom
    D, W, UP = [json.load(open(x)) for x in a[:3]]; W = W['takes']; G = {'m': af.glb(a[3]), 't': af.glb(a[4])}; old = json.load(open(a[5])) if len(a) > 5 else {}; R = {}
    for k, d in D.items():
        w = W[k]; T = Take(k, d); T.hits_ = w.get('hits') or []; who = w['who']; o = R[k] = {}; P = af.page(d, None, None); A = o['手臂角度'] = []; B = o['關節範圍'] = []; o['_supine'] = []
        for i in T.who:
            for S, z, g in SIDE:
                c = af.Arm([G[x[0]] for x in who], P, i, S, g).judge(); m = int(c.argmax())
                if c[m] > af.OKAY: A.append(dict(bad=bool(c[m] > af.START), who='紅藍'[i] + z, t=m / FPS, text=f'肩膀手肘的角度真人做不到或會擰壞（{c[m]:.0f} 分，10 分以上不過；{(c > af.OKAY).mean() * T.n / FPS:.1f} 秒）'))
            for q, v in rom.angles(dict(d, who=who), i, d['bones'], UP[who[i][0]]).items():
                if q[0] == '_': continue
                lim = rom.LIM[q.lstrip('左右')][1]; m = int(v.argmax())
                if v[m] > lim: B.append(dict(bad=bool(v[m] > lim + 1), who='紅藍'[i], t=m / FPS, text=f'{q} {v[m]:.0f} 度（上限 {lim}）')) # 1 度以內是量測誤差
            F, U, _ = T.chest(i); o['_supine'].append([bool(x) for x in F[:, 1] > .75])
        o['出拳方向'], o['_punch'] = punches(T); o['握拳折腕'] = fists(T, w); o['一格一格'], o['定住不動'] = rhythm(T)
        if k in old: o['修完動作跑掉'] = drift(T, Take(k, old[k]))
    json.dump(R, sys.stdout, ensure_ascii=False, default=lambda x: x.item())


if __name__ == '__main__':
    HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, os.path.join(HD, '../newbody_takes')]; main(sys.argv[1:])
