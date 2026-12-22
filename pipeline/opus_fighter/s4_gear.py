"""4. 手套、眼球、辮子頭、鬍子、眉毛、睫毛（都在靜止姿勢做，跟著骨架走）。輸入 s2.blend，輸出 s4.blend。"""
from boot import *
import json, bmesh
from s2_sculpt import ss, sdpoly, rounded, spline
from mathutils.bvhtree import BVHTree
MK = json.load(open(OUT + '/marks.json')); J = MK['joints']; PRE = 'mixamorig:'
rng = np.random.default_rng(3)

def obj(name, V, F, m, uv=None, weights=None, attrs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    for p in me.polygons: p.use_smooth = True
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.asarray(uv, np.float32)[vi].ravel())
    for k, a in (attrs or {}).items():
        at = me.attributes.new(k, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[a, np.ones(len(a))].astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if weights:
        for b, w in weights.items(): o.vertex_groups.new(name=PRE + b).add(range(len(V)), w, 'REPLACE')
    a = o.modifiers.new('arm', 'ARMATURE'); a.object = bpy.data.objects['Rig']; o.parent = bpy.data.objects['Rig']; return o

def tubes(paths, radii, ns=6, close=False, ell=None, tw=None, up=None):
    """把很多條折線變成管子。paths: list[(n,3)]，radii: list[(n,)]"""
    V, F, U = [], [], []; b = 0
    for q, (P, R) in enumerate(zip(paths, radii)):
        n = len(P); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        if up is not None: A = up[q] - (up[q] * T).sum(1)[:, None] * T
        else:
            A = np.zeros_like(P); a = np.cross(T[0], [.31, .52, .79]); a /= np.linalg.norm(a)
            for i in range(n): a = a - (a @ T[i]) * T[i]; a /= np.linalg.norm(a); A[i] = a
        A /= np.linalg.norm(A, axis=1)[:, None] + 1e-12; B = np.cross(T, A); th = np.arange(ns) * 2 * np.pi / ns; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        ea, eb = (1, 1) if ell is None else ell
        for i in range(n):
            for k in range(ns): V.append(P[i] + R[i] * (A[i] * np.cos(th[k]) * ea + B[i] * np.sin(th[k]) * eb)); U.append((s[i], k / ns))
        for i in range(n if close else n - 1):
            for k in range(ns): i2 = (i + 1) % n; F.append((b + i * ns + k, b + i * ns + (k + 1) % ns, b + i2 * ns + (k + 1) % ns, b + i2 * ns + k))
        if not close:
            F.append([b + k for k in range(ns)][::-1]); F.append([b + (n - 1) * ns + k for k in range(ns)])
        b += n * ns
    return np.array(V), F, np.array(U)

def gloves(M):
    bpy.ops.wm.append(filepath=OUT + '/s1.blend', directory=OUT + '/s1.blend/Object/', filename='Body'); base = bpy.data.objects['Body.001']
    names = {g.index: g.name.replace(PRE, '') for g in base.vertex_groups if g.name.startswith(PRE)}; co = getco(base.data)
    W = [{names[g.group]: g.weight for g in v.groups if g.group in names} for v in base.data.vertices]
    R = bpy.data.objects['Rig'].data.bones; h = lambda n: np.array(R[PRE + n].head_local); t = lambda n: np.array(R[PRE + n].tail_local)
    for S in ('Left', 'Right'):
        keep = set(); Wr, El = h(S + 'Hand'), h(S + 'ForeArm')
        for i, w in enumerate(W):
            if not w: continue
            n = max(w, key=w.get)
            if not n.startswith(S): continue
            p = co[i]
            if n == S + 'Hand': keep.add(i)
            elif n == S + 'ForeArm' and ((p - El) @ (Wr - El)) / ((Wr - El) @ (Wr - El)) > .74: keep.add(i)
            elif 'Hand' in n and n.endswith('1'):
                a, b = h(n), h(n[:-1] + '2'); tt = (p - a) @ (b - a) / ((b - a) @ (b - a))
                if tt < (.70 if 'Thumb' not in n else .72): keep.add(i)
        g = base.copy(); g.data = base.data.copy(); g.name = 'Glove' + S[0]; bpy.context.scene.collection.objects.link(g)
        bm = bmesh.new(); bm.from_mesh(g.data); bm.verts.ensure_lookup_table()
        fk = [f for f in bm.faces if all(v.index in keep for v in f.verts)]; fs = set(fk)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in fs], context='FACES'); bm.to_mesh(g.data); bm.free()
        for m in list(g.modifiers): g.modifiers.remove(m)
        bpy.context.view_layer.objects.active = g; m = g.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s')
        c = getco(g.data); n = getno(g.data)
        I, Md, Rg, K, Th = (h(f'{S}Hand{q}1') for q in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')); d0 = Md - Wr; L = np.linalg.norm(d0); d0 /= L
        pn = np.cross(I - K, d0); pn /= np.linalg.norm(pn); pn *= np.sign(pn @ (t(S + 'HandThumb3') - I)); ac = np.cross(d0, pn); ac *= np.sign(ac @ (I - K))
        u, v = (c - Wr) @ d0, (c - Wr) @ ac; dor = ss(.15, .75, n @ -pn); kv = [(q - Wr) @ ac for q in (I, Md, Rg, K)]; ku = [(q - Wr) @ d0 for q in (I, Md, Rg, K)]
        order = np.argsort(kv); ku_i = np.interp(v, np.array(kv)[order], np.array(ku)[order])      # 指節線不是直的
        th_ = np.zeros(len(c)); th_ += .0026
        pd = np.stack([v, u - ku_i], 1); wv = max(kv) - min(kv); lo, hi = min(kv) - .010, max(kv) + .010
        sd = sdpoly(pd, rounded([(lo, -.050), (hi, -.056), (hi, .040), (lo, .034)], 2))
        tt = np.clip(sd / .012, 0, 1); padh = .0115 * np.sqrt(1 - (1 - tt) ** 2) * dor
        for a, b in ((0, 1), (1, 2), (2, 3)):                                                       # 指縫
            mid = (kv[a] + kv[b]) / 2; padh -= .0045 * np.exp(-((v - mid) / .0028) ** 2) * dor * (sd > 0) * ss(-.03, -.012, pd[:, 1])
        padh -= .0040 * np.exp(-((pd[:, 1] - .010) / .0026) ** 2) * dor * (sd > 0) + .0030 * np.exp(-((pd[:, 1] + .024) / .0024) ** 2) * dor * (sd > 0)
        th_ += padh
        A = (c - Wr) @ ((Wr - El) / np.linalg.norm(Wr - El))                                        # 沿前臂：<0 是袖口
        st = ss(-.050, -.047, A) * ss(-.008, -.011, A); th_ += .0042 * st + .0010 * ss(-.012, -.02, A)
        ang = np.arctan2((c - Wr) @ ac, (c - Wr) @ pn); th_ += .0018 * st * ss(.15, .19, ang) * ss(1.5, 1.46, ang)       # 魔鬼氈的搭片
        # 平滑厚度前的皮膚凹凸（指甲、掌紋不要透出來）
        E = np.empty(len(g.data.edges) * 2, np.int32); g.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); dg = np.bincount(E.ravel(), minlength=len(c)).astype(float)
        from s2_sculpt import smooth as SM
        c2 = SM(c, E, dg, 8); rim = np.zeros(len(c), bool); cnt = {}
        for p in g.data.polygons:
            for e in p.edge_keys: cnt[e] = cnt.get(e, 0) + 1
        be = [e for e, k in cnt.items() if k == 1]
        for e in be: rim[list(e)] = True
        c2[rim] = c[rim]; out = c2 + n * (th_ + .0010)[:, None]
        setco(g.data, out)
        z = np.stack([ss(.001, .004, padh), st, ss(.0, .01, -n @ -pn)], 1)
        at = g.data.attributes.new('zone', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[z, np.ones(len(z))].astype(np.float32).ravel())
        # 滾邊：沿開口邊界的紅色管子
        nb = {}
        for a, b in be: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
        seen, loops = set(), []
        for s0 in nb:
            if s0 in seen: continue
            lp = [s0]; seen.add(s0)
            while True:
                nx = [q for q in nb[lp[-1]] if q not in seen]
                if not nx: break
                lp.append(nx[0]); seen.add(nx[0])
            if len(lp) > 12: loops.append(lp)
        paths = [out[l] for l in loops]
        for _ in range(3): paths = [(np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4 for p in paths]
        V, F, U = tubes(paths, [np.full(len(p), .0017) for p in paths], 8, True)
        o = obj('Piping' + S[0], V, F, M['trim'], U); src = [i for l in loops for i in l for _ in range(8)]
        gn = {x.index: x.name for x in g.vertex_groups}
        for i, si in enumerate(src):
            for w in g.data.vertices[si].groups:
                nm = gn[w.group]; (o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)).add([i], w.weight, 'REPLACE')
        g.data.materials.clear(); g.data.materials.append(M['leather'])
        for p in g.data.polygons: p.use_smooth = True
        a = g.modifiers.new('arm', 'ARMATURE'); a.object = bpy.data.objects['Rig']; g.parent = bpy.data.objects['Rig']
        print(g.name, len(c), 'loops', [len(l) for l in loops])
    bpy.data.objects.remove(base)

def eyes(M):
    for s in 'lr':
        (c, r) = MK['eyes'][s]; c = np.array(c); r *= .985; n, m = 48, 32; V, U = [], []
        for i in range(m + 1):
            a = np.pi * i / m * (1 if i > 8 else 1)
            for k in range(n):
                b = 2 * np.pi * k / n; d = np.array([np.sin(a) * np.cos(b), -np.cos(a), np.sin(a) * np.sin(b)])
                bulge = 1 + .050 * np.exp(-(a / .42) ** 4)                                         # 角膜微凸
                e_ = math.radians(8); d = np.array([d[0], d[1] * math.cos(e_) + d[2] * math.sin(e_), -d[1] * math.sin(e_) + d[2] * math.cos(e_)]); V.append(c + d * r * bulge); U.append((.5 + a / np.pi * np.cos(b) * .5, .5 + a / np.pi * np.sin(b) * .5))
        F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m) for k in range(n)]
        obj('Eye' + s.upper(), V, F, M['eye'], U, {'Head': 1.})

C = np.array([0, -.052, 1.742])
def beard_mask(p):
    """p: 靜止座標。鬍子濃度 0～1（貼圖和鬍子幾何共用）。"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    line = np.interp(y, [-.165, -.150, -.130, -.105, -.085, -.068, -.055], [1.662, 1.652, 1.643, 1.643, 1.655, 1.690, 1.725])
    m = ss(.004, -.005, z - line) * ss(-.050, -.060, y) * ss(1.578, 1.592, z + .25 * np.maximum(0, y + .12))
    lip = ((x / .0275) ** 2 + ((z - 1.6345) / .0125) ** 2); m *= ss(.95, 1.35, lip)
    nose = ((x / .017) ** 2 + ((z - 1.668) / .0105) ** 2); m *= ss(.8, 1.3, nose)
    soul = ss(.018, .012, np.abs(x - .017)) * ss(.006, .003, np.abs(z - 1.6185)) * .75; return np.clip(m * (1 - soul), 0, 1)
def brow_sd(p):
    q = np.stack([np.abs(p[:, 0]), p[:, 2]], 1)
    return sdpoly(q, rounded([(.0115, 1.7225), (.0115, 1.7325), (.028, 1.7420), (.046, 1.7445), (.0615, 1.7360), (.046, 1.7395), (.029, 1.7345)], 2))

def hairs(M, bvh, tri, trin):
    """在皮膚上長毛：依濃度取樣，每根是三角斷面、尖頭的小刺。"""
    ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; ce = tri.mean(1)
    def sample(w, n):
        p = ar * w; p /= p.sum(); i = rng.choice(len(p), n, p=p); a, b = rng.random((2, n)); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]
        return tri[i, 0] + a[:, None] * (tri[i, 1] - tri[i, 0]) + b[:, None] * (tri[i, 2] - tri[i, 0]), trin[i]
    def grow(name, P, Nn, D, L, rad, lift, curl, m):
        V, F, U = [], [], []
        for j in range(len(P)):
            n, d = Nn[j], D[j]; d = d - (d @ n) * n; d = d / (np.linalg.norm(d) + 1e-9); d0 = d * (1 - lift[j]) + n * lift[j]; d0 /= np.linalg.norm(d0)
            s = np.cross(d0, n); s /= np.linalg.norm(s) + 1e-9; b = len(V); p0 = P[j] - n * .0006; p1 = P[j] + d0 * L[j] * .55; p2 = P[j] + d0 * L[j] * .8 + (d - n * curl[j]) * L[j] * .25 + s * L[j] * rng.normal() * .10
            for q, r in ((p0, rad), (p1, rad * .8)):
                for k in range(3): a = k * 2.094; V.append(q + r * (s * np.cos(a) + n * np.sin(a)))
            V.append(p2); U += [(0, rng.random())] * 3 + [(.5, .5)] * 3 + [(1, .5)]
            F += [(b + k, b + (k + 1) % 3, b + 3 + (k + 1) % 3, b + 3 + k) for k in range(3)] + [(b + 3 + k, b + 3 + (k + 1) % 3, b + 6) for k in range(3)]
        return obj(name, V, F, m, U, {'Head': 1.})
    hz = ce[:, 2] > 1.57
    w = np.where(hz, beard_mask(ce), 0) * (np.abs(ce[:, 0]) < .083); n = 9000; P, Nn = sample(w ** 1.3, n)
    ch = np.exp(-((P[:, 0]) / .03) ** 2) * ss(1.63, 1.60, P[:, 2]); L = (.0052 + .0075 * ch + .0018 * ss(1.65, 1.62, P[:, 2])) * rng.uniform(.65, 1.2, n)
    L *= .45 + .55 * beard_mask(P); mu = (P[:, 2] > 1.643) & (np.abs(P[:, 0]) < .034) & (P[:, 1] < -.14); L[mu] *= .85
    D = np.tile([0., -.15, -1.], (n, 1)); D[:, 0] = np.sign(P[:, 0]) * np.where(mu, 1.1, -.12); D[:, 1] += np.where(P[:, 1] > -.12, -.55, 0); D += rng.normal(0, .30, (n, 3))
    grow('Beard', P, Nn, D, L, .00038, rng.uniform(.25, .5, n), rng.uniform(.0, .5, n), M['hair'])
    w = np.where(hz & (ce[:, 1] < -.12), np.clip(brow_sd(ce) / .0022 + .35, 0, 1), 0); w *= 1 - .95 * np.exp(-(((ce[:, 0] - .0465) + (ce[:, 2] - 1.7395) * .35) / .0013) ** 2)   # 左眉斷疤
    n = 1500; P, Nn = sample(w, n); x = np.abs(P[:, 0]); D = np.stack([np.sign(P[:, 0]) * (.35 + ss(.012, .03, x)), np.zeros(n), 1.1 - 2.0 * ss(.013, .045, x) + np.where(P[:, 2] > 1.7375, -.35, .25)], 1) + rng.normal(0, .15, (n, 3))
    grow('Brows', P, Nn, D, rng.uniform(.0045, .0085, n) * (1 - .3 * ss(.045, .06, x)), .00026, rng.uniform(.08, .22, n), rng.uniform(.1, .3, n), M['hair'])
    # 兩側推短的髮渣
    w = fade_mask(ce) * hz; n = 12000; P, Nn = sample(w ** 1.5, n); D = np.tile([0., .6, -.8], (n, 1)) + rng.normal(0, .25, (n, 3))
    grow('Fade', P, Nn, D, rng.uniform(.0010, .0020, n), .00017, rng.uniform(.3, .6, n), rng.uniform(0, .3, n), M['hair'])

LAM = np.radians([6.2, 19, 32, 45.5, 59]); PH0 = np.radians([31, 30.5, 28, 28, 33]); PH1 = np.radians([212, 211, 208, 203, 196])
def polar(p):
    d = p - C; r = np.linalg.norm(d, axis=1); lam = np.arcsin(np.clip(np.abs(d[:, 0]) / r, 0, 1)); ph = np.arctan2(d[:, 2], -d[:, 1]); return lam, np.where(ph < -1.6, ph + 2 * np.pi, ph)
def fade_mask(p):
    """推短的區域：髮際線以上、辮子以外。越靠近髮際線越淡。"""
    lam, ph = polar(p); y, z = p[:, 1], p[:, 2]; lo = np.interp(y, [-.09, -.075, -.06, -.03, -.015, .0, .02, .05], [1.735, 1.720, 1.712, 1.716, 1.690, 1.668, 1.655, 1.650])
    out = np.maximum(ss(math.radians(61), math.radians(65), lam), ss(np.interp(lam, LAM, PH1) - .04, np.interp(lam, LAM, PH1) + .06, ph))
    return out * ss(lo - .002, lo + .030, z) ** .8 * ss(-.100, -.086, y + .10 * np.clip(z - 1.76, 0, 1)) * (1 - ss(.0855, .0875, np.abs(p[:, 0])))
def braid(M, bvh):
    P3, R3, UP = [], [], []; ties = []
    for q, (lam, a0, a1) in enumerate(zip(LAM, PH0, PH1)):
        for sg in (-1, 1):
            f = np.linspace(a0, a1, 90); pts, nn = [], []
            for a in f:
                l = lam * (1 - .10 * ss(math.radians(150), a1, a)); d = Vector((sg * math.sin(l), -math.cos(l) * math.cos(a), math.cos(l) * math.sin(a)))
                hit = bvh.ray_cast(Vector(C) + d * .2, -d, .2); pts.append(np.array(hit[0])); nn.append(np.array(hit[1]))
            tail = pts[-1]; nb = nn[-1]; td = np.array([sg * .02, .25, -1.]); L = .062 + .012 * rng.random() - .006 * q
            for i in range(1, 25):
                t = i / 24; pts.append(tail + td * L * t + nb * .010 * np.sin(min(1, t * 1.7) * np.pi / 2) + np.array([sg * .004 * t * t, 0, 0])); nn.append(nb * .9 + np.array([0, .3, .1]))
            pts, nn = np.array(pts), np.array(nn); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; S = np.arange(0, s[-1], .0019)
            ip = lambda A: np.stack([np.interp(S, s, A[:, k]) for k in range(3)], 1); c, nr = ip(pts), ip(nn)
            for _ in range(6): nr[1:-1] = (nr[:-2] + 2 * nr[1:-1] + nr[2:]) / 4
            nr /= np.linalg.norm(nr, axis=1)[:, None]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T, nr)
            w = (.0049 * (1 - .22 * (q / 4))) * ss(-.004, .022, S) * (1 - .45 * ss(s[-1] - .05, s[-1], S)); pit = .0170
            for k in range(3):
                p = 2 * np.pi * (S / pit + k / 3); o = B * (w * np.sin(p))[:, None] + nr * (w * (.40 + .42 * np.sin(2 * p)))[:, None]
                P3.append(c + o); R3.append(np.maximum(.0004, w * .80)); UP.append(nr)
            e = -4; ties.append((c[e - 3:e + 2], np.full(5, w[e] * 1.9)))
    V, F, U = tubes(P3, R3, 8, ell=(.82, 1.), up=UP); obj('Braids', V, F, M['braid'], U, {'Head': 1.})
    V, F, U = tubes([t[0] for t in ties], [t[1] for t in ties], 10); obj('Ties', V, F, M['trim'], U, {'Head': 1.})

def lashes(M, body):
    """找眼眶邊界環，往外長睫毛。"""
    me = body.data; bm = bmesh.new(); bm.from_mesh(me); be = [e for e in bm.edges if e.is_boundary]; V, F, U = [], [], []
    ps = np.array([(e.verts[0].co + e.verts[1].co) / 2 for e in be]); print('boundary', len(ps))
    for s in 'lr':
        c, r = MK['eyes'][s]; c = np.array(c)
        lid = np.array([v.co for v in bm.verts if (np.linalg.norm(np.array(v.co) - c) < r * 1.13) and v.co.y < c[1] - r * .55]); a = np.arctan2(lid[:, 2] - (c[2] - .003), (lid[:, 0] - c[0]))
        for up_, n in ((1, 90), (0, 50)):
            for i in range(n):
                t = (.10 + .80 * (i + rng.random() * .6) / n) * np.pi; ang = t if up_ else -t; near = np.abs((a - ang + np.pi) % (2 * np.pi) - np.pi) < .09
                if not near.any(): continue
                L = lid[near]; rr = np.hypot(L[:, 0] - c[0], L[:, 2] - c[2] + .003); f = np.linalg.norm(L - c, axis=1); score = -L[:, 1] - 1.2 * rr; p = L[np.argmax(score)]
                o = np.array([np.cos(ang) * .5, -1., (.55 if up_ else -.5)]); o /= np.linalg.norm(o); l = (.0068 if up_ else .0036) * rng.uniform(.75, 1.1); b = len(V)
                p1 = p + o * l * .55; p2 = p + o * l * .8 + np.array([np.cos(ang) * .3, 0, .9 if up_ else -.5]) * l * .4
                for q, rad in ((p, .00022), (p1, .00016)):
                    for k in range(3): V.append(q + rad * np.array([np.cos(k * 2.09), 0, np.sin(k * 2.09)]))
                V.append(p2); U += [(0, 0)] * 7; F += [(b + k, b + (k + 1) % 3, b + 3 + (k + 1) % 3, b + 3 + k) for k in range(3)] + [(b + 3 + k, b + 3 + (k + 1) % 3, b + 6) for k in range(3)]
    bm.free(); obj('Lashes', V, F, M['hair'], U, {'Head': 1.})

def mats():
    return dict(leather=mat('leather', (.018, .018, .02), .42), trim=mat('trim', (.32, .012, .016), .5), eye=mat('eye', (.6, .55, .5), .1), hair=mat('hair', (.010, .0065, .005), .62, **{'Specular IOR Level': .25}), braid=mat('braid', (.014, .0095, .007), .5, **{'Specular IOR Level': .35}))
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s2.blend'); body = bpy.data.objects['Body']; M = mats(); me = body.data; me.calc_loop_triangles()
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    co = getco(me); ti = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', ti); tri = co[ti.reshape(-1, 3)]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    k = tri[:, :, 2].mean(1) > 1.55; tri, n = tri[k], n[k]
    gloves(M); eyes(M); braid(M, bvh); hairs(M, bvh, tri, n); lashes(M, body)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s4.blend')
    from s3_pose import guard
    guard(bpy.data.objects['Rig'])
    body.data.materials.clear(); body.data.materials.append(mat('clay', (.24, .115, .07), .45)); fs = []
    for i, (a, t, d) in enumerate(((0, (0, -.1, 1.63), .95), (45, (0, -.1, 1.63), .95), (150, (0, -.05, 1.63), .95), (-25, (0, -.45, 1.42), .9))): fs.append(f'{OUT}/f{i}.png'); shot(fs[-1], a, t, d, 85, res=(620, 760), spp=12)
    sheet(fs, OUT + '/s4.jpg')
