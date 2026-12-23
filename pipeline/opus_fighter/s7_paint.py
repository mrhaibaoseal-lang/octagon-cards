"""7. 在 3D 靜止座標上畫貼圖：顏色、法線（由高度場算出）、粗糙度。用法：s7_paint.py Head Body Shorts GloveL GloveR Eye"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
from boot import OUT
from s2_sculpt import ss, sdpoly, rounded, spline, rod
import s4_gear as G
J = json.load(open(OUT + '/marks.json'))['joints']
rg = np.random.default_rng(5); LAT = rg.random((64, 64, 64)).astype(np.float32)
def vn(p, f, o=0.): return map_coordinates(LAT, ((p + o) * f).T % 64, order=1, mode='grid-wrap') * 2 - 1
def fbm(p, f, n=4, g=.5): return sum(g ** i * vn(p, f * 2 ** i, i * 3.7) for i in range(n)) / sum(g ** i for i in range(n))
def cells(p, size, jit=.85):
    """Worley：回傳 (最近距離, 細胞亂數)，距離以細胞大小為單位。"""
    q = p / size; b = np.floor(q).astype(np.int64); d = np.full(len(p), 9., np.float32); r = np.zeros(len(p), np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = b + [dx, dy, dz]; i = c % 64; h = LAT[i[:, 0], i[:, 1], i[:, 2]]; h2 = LAT[i[:, 1], i[:, 2], i[:, 0]]; h3 = LAT[i[:, 2], i[:, 0], i[:, 1]]
                e = (((c + .5 + jit * (np.stack([h, h2, h3], 1) - .5)) - q) ** 2).sum(1); m = e < d; d[m] = e[m]; r[m] = (h[m] * 7.13 + h2[m] * 3.7) % 1
    return np.sqrt(d), r
lin = lambda c: ((np.array(c) / 255 + .055) / 1.055) ** 2.4
def srgb(a): a = np.clip(a, 0, 1); return np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def mix(c, t, w): return c + (np.asarray(t) - c) * np.clip(w, 0, 1)[:, None]

class Tex:
    def __init__(s, n):
        L = lambda w: np.load(f'{OUT}/m_{n}_{w}.npy'); s.n = n; R = L('rest'); s.N = R.shape[0]; s.R = R; s.m = np.abs(R).sum(2) > 1e-6; s.p = R[s.m].astype(np.float64); s.nr = L('rnor')[s.m].astype(np.float64)
        if n in ('Head', 'Body', 'Head0'): s.cav = L('cav')[s.m][:, 0]
        if 'Glove' in n: s.zone = L('zone')[s.m]
    def grid(s, v, fill=0):
        a = np.full((s.N, s.N) + v.shape[1:], fill, np.float32); a[s.m] = v; return a
    def fill(s, a):
        """島外往外擴，避免接縫漏色"""
        from scipy.ndimage import distance_transform_edt as D
        i = D(~s.m, return_distances=False, return_indices=True); return a[i[0], i[1]]
    def save(s, col, h, rough, metal=None):
        N = s.N; c = s.fill(s.grid(srgb(col))); Image.fromarray((c[::-1] * 255 + .5).astype(np.uint8)).save(f'{OUT}/t_{s.n}_col.png')
        H = s.fill(s.grid(h)); P = s.R; nm = np.zeros((N, N, 3), np.float32); nm[..., 2] = 1
        for ax, k in ((1, 0), (0, 1)):
            dP = np.linalg.norm(np.roll(P, -1, ax) - np.roll(P, 1, ax), axis=2); dH = np.roll(H, -1, ax) - np.roll(H, 1, ax); ok = s.m & np.roll(s.m, 1, ax) & np.roll(s.m, -1, ax) & (dP < .012) & (dP > 1e-7)
            g = np.zeros((N, N), np.float32); g[ok] = -dH[ok] / dP[ok]; nm[..., k] = np.clip(g, -1.6, 1.6)
        nm /= np.linalg.norm(nm, axis=2)[..., None]; Image.fromarray(((nm[::-1] * .5 + .5) * 255 + .5).astype(np.uint8)).save(f'{OUT}/t_{s.n}_nrm.png')
        ao = np.asarray(Image.fromarray(np.load(f'{OUT}/m_{s.n}_ao.npy')[..., 0]).resize((N, N), Image.BILINEAR)); r = s.fill(s.grid(rough)); o = np.stack([s.fill(ao), r, np.zeros_like(r)], 2)
        Image.fromarray((np.clip(o[::-1], 0, 1) * 255).astype(np.uint8)).resize((min(N, 2048),) * 2, Image.LANCZOS).save(f'{OUT}/t_{s.n}_orm.png'); print(s.n, 'done')

def armchart(p, a, b, hint):
    a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); ax = (b - a) / L; up = np.array([0, 0, 1.]); e2 = up - (up @ ax) * ax; e2 /= np.linalg.norm(e2); e1 = np.cross(e2, ax); e1 *= np.sign(e1 @ hint); w = p - a
    return w @ ax / L, np.degrees(np.arctan2(w @ e2, w @ e1)), np.linalg.norm(w - (w @ ax)[:, None] * ax, axis=1)

VEINS = [  # 手臂靜脈：(t, 角度) 上臂 U、前臂 F
 ('U', [(.05, 48), (.25, 46), (.5, 45), (.75, 40), (.95, 24)], .0019), ('U', [(.62, 8), (.78, 14), (.95, 24)], .0014), ('U', [(.5, -48), (.75, -44), (1., -36)], .0016),
 ('F', [(-.05, 26), (.12, 48), (.3, 62), (.5, 78), (.75, 88), (.95, 96)], .0019), ('F', [(-.04, 24), (.15, 8), (.35, -8), (.6, 4), (.85, -4)], .0018), ('F', [(.15, 8), (.3, 24), (.5, 34), (.72, 60), (.95, 90)], .0014),
 ('F', [(-.02, -40), (.2, -52), (.45, -44), (.7, -60), (.95, -58)], .0016), ('F', [(.2, 110), (.42, 122), (.65, 108), (.9, 122)], .0014), ('F', [(.45, -44), (.6, -22), (.8, -26)], .0012)]
def skin(t):
    p, n = t.p, t.nr; X = p.copy(); X[:, 0] = np.abs(X[:, 0]); z = p[:, 2]; hd = t.n.startswith('Head'); N = len(p)
    q = p + .012 * np.stack([vn(p, 60, 1), vn(p, 60, 2), vn(p, 60, 3)], 1)
    c = np.tile(lin((152, 104, 80)), (N, 1)); a = fbm(q, 14, 4); c *= (1 + .12 * a)[:, None]
    c = mix(c, lin((156, 88, 68)), .28 * ss(-.1, .6, fbm(q, 45, 3) + .1)); c = mix(c, lin((186, 140, 98)), .22 * ss(0, .6, fbm(p + 5, 26, 3)))
    c *= (1 + 14 * np.clip(t.cav, -.004, .0018) * (1 if hd else 1.3) * 3.0)[:, None]                        # 凹處暗、凸處亮
    pr, pid = cells(p, .00115 if hd else .0019); c *= (1 - .13 * ss(.32, .10, pr))[:, None]
    fd, fid = cells(p, .0065); c = mix(c, c * .62, .55 * ss(.22, .10, fd) * (fid > (.93 if hd else .90)))     # 雀斑與小痣
    h = -.000050 * ss(.42, .08, pr) + .000035 * fbm(p, 900, 2) + .00016 * fbm(p, 190, 2) * (0.5 if hd else 1); r = np.full(N, .50) + .05 * a
    J_ = lambda k: np.array(J[k]); red = lin((172, 76, 58))
    blob = lambda c0, rad: np.exp(-(((X - c0) ** 2).sum(1)) / rad ** 2)
    if hd:
        c = mix(c, red, .38 * blob([0, -.185, 1.672], .016) + .22 * blob([.045, -.14, 1.683], .024) + .40 * blob([.09, -.045, 1.695], .024))
        c = mix(c, lin((96, 58, 48)), .55 * blob([.032, -.155, 1.705], .015) + .30 * blob([.018, -.155, 1.713], .011))   # 眼窩
        lx, lz = X[:, 0], z - 1.6375; up = .0112 * (1 - (lx / .031) ** 2) * (1 - .16 * np.exp(-(lx / .004) ** 2)); lo = .0148 * (1 - (lx / .029) ** 2)
        lip = np.where(lz > 0, ss(1.06, .86, lz / np.maximum(up, 1e-5)), ss(1.06, .86, -lz / np.maximum(lo, 1e-5))) * (lx < .0295) * (p[:, 1] < -.14)
        c = mix(c, lin((139, 74, 64)), .80 * lip); c = mix(c, lin((70, 34, 30)), .75 * np.exp(-((lz + .0006 - .0) / .0011) ** 2) * (lx < .029) * (p[:, 1] < -.14))
        h += lip * (.00012 * np.sin(p[:, 0] * 3600 + 2 * vn(p, 300)) * ss(-.2, .5, vn(p, 700))); r -= .14 * lip
        b = G.beard_mask(p); fz = vn(p, 1500, 9) * .5 + .5; c = mix(c, lin((42, 30, 27)), b * (.60 + .32 * fz)); r += .08 * b
        f = G.fade_mask(p); c = mix(c, lin((38, 28, 25)), f * (.70 + .2 * fz)); r += .26 * f; lam, ph = G.polar(p)
        sc = ss(math.radians(66), math.radians(63), lam) * ss(np.interp(lam, G.LAM, G.PH0) - .02, np.interp(lam, G.LAM, G.PH0) + .10, ph) * ss(np.interp(lam, G.LAM, G.PH1) + .06, np.interp(lam, G.LAM, G.PH1) - .02, ph) * (z > 1.66)
        dl = np.min([np.abs(lam - l) for l in G.LAM], 0) / math.radians(6.4); strand = vn(np.stack([lam * .3, ph * .02, np.sign(p[:, 0]) * .1], 1), 900) * .5 + .5
        c = mix(c, lin((34, 25, 23)), sc * (.94 - .62 * ss(.72, .98, dl) + .12 * (strand - .5))); r += .22 * sc; h += sc * .00012 * strand
        bs = ss(-.0012, .0012, G.brow_sd(p)) * (p[:, 1] < -.12); c = mix(c, lin((48, 32, 27)), .6 * bs)
        for P, w in (([(.041, -.158, 1.749), (.046, -.155, 1.7395), (.049, -.151, 1.729)], .0017), ([(-.050, -.139, 1.694), (-.043, -.146, 1.6875), (-.039, -.148, 1.6865)], .0016)): c = mix(c, lin((196, 138, 118)), .75 * rod(p, P, w, 1., .2))
        oil = blob([0, -.17, 1.77], .045) + blob([0, -.18, 1.69], .018) + blob([.05, -.14, 1.70], .018); r -= .13 * np.clip(oil, 0, 1); wet = .35 + .6 * blob([0, -.16, 1.78], .06)
        tv = rod(X, [(.070, -.10, 1.752), (.074, -.088, 1.765), (.071, -.092, 1.780), (.072, -.075, 1.795)], .0019, .0009, .3); h += tv
    else:
        ht = np.array([0, -1., 0]); tu, au, ru = armchart(X, J['l-shoulder'], J['l-elbow'], ht); tf, af, rf = armchart(X, J['l-elbow'], J['l-hand'], np.array([-1., 0, 0])); isA = X[:, 0] > .235
        inF = isA & (tf > -.02) & (z < 1.31); inU = isA & ~inF | ((tu > .0) & (X[:, 0] > .2) & ~inF)
        v = np.zeros(N)
        for w, P, rad in VEINS:
            T, A, rr, on = (tu, au, .050, inU) if w == 'U' else (tf, af, .040, inF); L = .267 if w == 'U' else .283
            wob = .0035 * np.stack([vn(p, 38, 4), vn(p, 38, 6)], 1); S = np.stack([T * L, np.radians(A) * rr], 1) + wob; v[on] = np.maximum(v[on], rod(np.c_[S[on], np.zeros(on.sum())], [(t_ * L, math.radians(a_) * rr, 0) for t_, a_ in P], rad * 1.15, 1., .12))
        for P, rad in (([(.05, -.12, 1.00), (.075, -.12, 1.05), (.07, -.13, 1.09)], .0016), ([(.10, -.11, 1.0), (.115, -.105, 1.06)], .0014), ([(.12, -.1, 1.50), (.14, -.12, 1.46), (.13, -.14, 1.42)], .0014)): v = np.maximum(v, .7 * rod(X + .005 * vn(p, 40, 4)[:, None], P, rad, 1., .3) * (n[:, 1] < 0))
        Kn, An = J_('l-knee'), J_('l-ankle')
        for P in ([Kn + [-.05, .0, -.05], Kn + [-.035, .01, -.17], An + [-.03, -.01, .16], An + [-.035, -.02, .03]], [Kn + [.045, .0, -.10], Kn + [.04, .02, -.2], An + [.03, .0, .12]]): v = np.maximum(v, .6 * rod(X + .008 * vn(p, 30, 4)[:, None], P, .0034, 1., .3))
        h += .00115 * v; c = mix(c, lin((112, 88, 82)), .20 * v)
        c = mix(c, red, .32 * blob(J_('l-elbow') + [.02, .03, -.01], .035) + .28 * blob(Kn + [0, -.06, .01], .04) + .22 * ss(.09, .02, z))
        c = mix(c, lin((104, 60, 48)), .85 * ss(.0135, .0095, np.hypot(X[:, 0] - .1035, (z - 1.325) * 1.15)) * (p[:, 1] < -.05))           # 乳暈
        ti = tattoo(p, tu, au, inU & (p[:, 0] > 0)); ink = np.clip(ti * (.88 + .12 * vn(p, 400)), 0, 1); c = mix(c, c * .10 + lin((24, 30, 36)) * .9, .87 * ink); r -= .02 * ink
        bt = backtat(p) * (n[:, 1] > .0) * (X[:, 0] < .23); c = mix(c, c * .1 + lin((24, 30, 36)) * .9, .84 * bt)
        sole = ss(-.3, -.8, n[:, 2]) * (z < .06); c = mix(c, lin((196, 146, 120)), .7 * sole)
        nails = 0; wet = .45 * ss(.3, -.3, n[:, 1]) * (z > 1.0) + .25; r -= .10 * ss(-.2, .5, fbm(p, 9, 3)) * (z > 1.)
        h += .00010 * np.sin((z * 1.0 + .3 * vn(p, 30) * .01) * 2600) * blob(J_('l-elbow') + [.02, .03, -.01], .02)
    if hd: wet = 0
    sd_, sid = cells(p, .0042, .9); br = .20 + .16 * (sid * 13 % 1); drop = np.sqrt(np.clip(1 - (sd_ / br) ** 2, 0, 1)) * (sid < .16 * wet * 1.6) * ss(-.1, .4, vn(p, 28, 8)); h += .00042 * drop; r = r * (1 - .72 * (drop > 0)); c *= (1 - .10 * (drop > 0))[:, None]
    t.save(c, h, np.clip(r, .08, .95))

def octd(x, y): a = np.arctan2(y, x); k = np.pi / 4; return np.hypot(x, y) * np.cos((a % k) - k / 2) / np.cos(k / 2)
def ring(d, r, w, s=.0006): return ss(w / 2 + s, w / 2 - s, np.abs(d - r))
def tattoo(p, T, A, on):
    """左上臂刺青：肩頭八角徽、下面三條幾何帶。"""
    o = np.zeros(len(p)); t, a = T[on], A[on]; x = np.radians(a - 82) * .055; y = (t - .12) * .267; d = octd(x, y); th = np.arctan2(y, x); k = np.zeros(len(t))
    k = np.maximum(k, ring(d, .044, .0030)); k = np.maximum(k, ring(d, .0385, .0012)); k = np.maximum(k, ring(d, .0245, .0022))
    s8 = np.abs(((th / (np.pi / 4) - .5) % 1) - .5) * 2; k = np.maximum(k, ss(0, .0008, .0375 - d) * ss(0, .0008, d - .0255) * ss(.05, .0, s8 - (d - .0255) / .012 * .95))   # 尖角圈
    k = np.maximum(k, ss(0, .0008, .0165 * (.62 + .38 * np.cos(th * 4)) - np.hypot(x, y) + .004)); k *= 1 - ring(np.hypot(x, y), .006, .002)
    band = lambda a0, b0: ss(a0 - .003, a0 + .003, t) * ss(b0 + .003, b0 - .003, t); u = (a / 360 * 22)
    lim = octd(x, y) > .047
    b1 = band(.36, .385) + band(.535, .55) + band(.66, .685) + band(.815, .84) + band(.86, .868); tri = np.abs((u % 1) - .5) * 2; tt = (t - .39) / .14; b1 = b1 + band(.395, .53) * ss(-.03, .03, tri - tt)
    m = np.abs(((u * .5) % 1) - .5) * 2; tt = (t - .555) / .10; b1 = b1 + band(.56, .655) * (ring(m * .012, tt * .012, .0022) + ring(m * .012, tt * .012 - .005, .0012)); w = (u * .5 + (t - .69) * 0) % 1
    di = np.abs(w - .5) * 2 + np.abs((t - .75) / .058); b1 = b1 + band(.69, .81) * (ss(1.02, .96, di) * (1 - ss(.66, .60, di) + ss(.34, .28, di)))
    k = np.maximum(k, np.clip(b1, 0, 1) * lim); o[on] = np.clip(k, 0, 1); return o
def backtat(p):
    """背後大八角：同心環＋放射尖。"""
    x, y = p[:, 0], p[:, 2] - 1.415; d = octd(x, y); r = np.hypot(x, y); th = np.arctan2(y, x); s = np.abs(((th / (np.pi / 8)) % 1) - .5) * 2; s4 = np.abs(((th / (np.pi / 4) - .5) % 1) - .5) * 2
    k = ring(d, .100, .0045, .0008) + ring(d, .091, .0016) + ring(d, .060, .0030) + ring(d, .055, .0012) + ring(r, .024, .0022) + (r < .009)
    k = k + (d < .090) * (d > .0615) * ss(.06, -.02, s - (.090 - d) / .0285) + (d < .054) * (r > .026) * ss(.05, -.03, s4 - (d - .026) / .028 * .9); k = k + (d > .1035) * (d < .128) * ss(.06, -.02, s4 * 2.1 - (.128 - d) / .0245)
    return np.clip(k, 0, 1)

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(s, h=160):
    try: f = ImageFont.truetype(FONT, h)
    except OSError: f = ImageFont.load_default(h)
    b = f.getbbox(s); im = Image.new('L', (b[2] - b[0] + 20, h + 40)); ImageDraw.Draw(im).text((10 - b[0], (h + 40 - b[3] - b[1]) // 2), s, 255, f); return np.asarray(im, np.float32) / 255
def stamp(T, u, v):
    """u,v ∈ 0..1（v 往上）"""
    H, W = T.shape; o = map_coordinates(T, [(1 - v) * (H - 1), u * (W - 1)], order=1, cval=0); return o * ((u > 0) & (u < 1) & (v > 0) & (v < 1))
def shorts(t):
    p, n = t.p, t.nr; x, y, z = p.T; s = np.sign(x); X = np.abs(x); W, H = 1.035, .665
    blk, red, wht = lin((27, 27, 31)), lin((158, 22, 30)), lin((226, 220, 208)); c = np.tile(blk, (len(p), 1))
    # 側片：以腿軸為中心的角度
    cx = np.interp(z, [.66, .98], [.140, .095]); ang = np.degrees(np.arctan2(X - cx, -(y + .035))); lim = 58 - 26 * ss(.98, .72, z); d = np.minimum(ang - lim, 142 + 10 * ss(.98, .72, z) - ang) * .0016
    side = ss(-.0006, .0006, d); c = mix(c, red, side); c = mix(c, wht, ss(.0042, .0034, np.abs(d + .0008)))
    oc = octd(((ang - 97) * .0017) % .034 - .017, z % .034 - .017); c = mix(c, red * .55, side * (ss(.0005, -.0005, np.abs(oc - .0125) - .0012) + ss(.0005, -.0005, oc - .005)) * .8)
    hem = ss(H + .0205, H + .0195, z); c = mix(c, c * .75, hem); st = lambda zz: ss(.0007, .0003, np.abs(z - zz)) * (np.sin(np.arctan2(X - cx, y) * 260) > -.2)
    c = mix(c, wht, .7 * (st(H + .0165) + st(H + .0135)))
    band = ss(W - .0445, W - .0435, z); a2 = np.arctan2(x, -y); c = mix(c, wht, band); L = .235; q = ((a2 * .15 + .41 * L) % L) / L; tx = stamp(text('OCTAGON'), (q - .10) / .62, (z - (W - .0385)) / .031); tx = np.maximum(tx, ss(.0006, -.0006, np.abs(octd((q - .86) * L, z - (W - .0225)) - .0095) - .0022))
    c = mix(c, blk, band * tx); c = mix(c, red, ss(.0004, -.0004, np.abs(z - (W - .0415)) - .0014) + ss(.0004, -.0004, np.abs(z - (W - .004)) - .0014))
    # 左大腿前徽章
    e = np.stack([x - .135, z - .775], 1); od = octd(e[:, 0], e[:, 1]); fr = (y < -.05) & (x > 0); em = (ring(od, .034, .0045) + ring(od, .0275, .0014)) * fr
    pt = sdpoly(np.stack([(e[:, 0] * math.cos(.21) + e[:, 1] * math.sin(.21)), (-e[:, 0] * math.sin(.21) + e[:, 1] * math.cos(.21))], 1), [(-.0105, -.015), (.0105, -.015), (.0105, .015), (-.0105, .015)]); em = em + fr * (ss(-.0004, .0004, pt) - ss(.0018, .0026, pt) + ss(.0004, -.0004, octd(e[:, 0], e[:, 1]) - .0048)); c = mix(c, wht, np.clip(em, 0, 1))
    wv = np.sin((x * .7 + z * .7) * 5200) * np.sin((x * .7 - z * .7) * 5200); h = .00005 * wv; f = fbm(p * [1, 1, .45] + .03 * vn(p, 14)[:, None], 26, 4); h = h + .0022 * f + .0014 * (1 - np.abs(fbm(p * [1, 1, .5] + 3, 17, 3)) * 2) * ss(.70, .95, z) * (1 - band)
    h -= .0007 * ss(.0022, .0, np.abs(d + .0045)) * (1 - band); h -= .0006 * ss(.0015, 0, np.abs(z - (H + .020))); h += band * .0004 * np.sin(a2 * 260); c *= (1 + .10 * f + .05 * wv)[:, None]
    t.save(c, h, np.clip(.74 - .10 * side + .06 * band + .05 * f, 0, 1))

def glove(t):
    p, n = t.p, t.nr; X = p.copy(); X[:, 0] = np.abs(X[:, 0]); zo = t.zone; El, Wr = np.array(J['l-elbow']), np.array(J['l-hand']); L = np.linalg.norm(Wr - El); ax = (Wr - El) / L; A = (X - Wr) @ ax
    c = np.tile(lin((28, 28, 31)), (len(p), 1)); red, wht = lin((158, 22, 30)), lin((226, 220, 208)); g, gi = cells(p, .0016); cr = fbm(p, 120, 3)
    h = .00016 * ss(.05, .6, g) * -1 + .00022 * cr; c *= (1 + .18 * (gi - .5) + .12 * cr)[:, None]
    st = zo[:, 1]; c = mix(c, red, ss(.35, .65, st)); up = np.array([0, 0, 1.]); e2 = up - (up @ ax) * ax; e2 /= np.linalg.norm(e2); e1 = np.cross(e2, ax); an = np.arctan2((X - Wr) @ e2, (X - Wr) @ e1) * np.sign(p[:, 0]); q = (an * .034 % .107) / .107; q = 1 - q
    tx = stamp(text('OCTAGON'), 1 - (q - .08) / .84, 1 - (-A - .0165) / .024); c = mix(c, wht, tx * ss(.4, .7, st))
    for a0 in (-.0135, -.0445): c = mix(c, wht, .8 * ss(.0006, .0003, np.abs(A - a0)) * (np.sin(an * 120) > -.2))
    pd = zo[:, 0]; e = ss(.12, .02, np.abs(pd - .5)); c = mix(c, c * .5, .6 * e); r = .44 + .10 * cr - .06 * pd; h -= .0003 * e
    t.save(c, h, np.clip(r + .08 * st, 0, 1))

def eye():
    N = 1024; y, x = np.mgrid[0:N, 0:N]; x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2; r = np.hypot(x, y) * 180; th = np.arctan2(y, x); P = np.stack([np.cos(th) * 2, np.sin(th) * 2, r * .01], -1).reshape(-1, 3); fib = (fbm(P * [3, 3, .6], 6, 4)).reshape(N, N); fib2 = vn(P * [1, 1, .15], 40).reshape(N, N)
    q = np.stack([x, y, x * 0], -1).reshape(-1, 3); c = np.zeros((N, N, 3)) + lin((222, 208, 196)); v = np.abs(fbm(q + .05 * vn(q, 9)[:, None], 12, 4)).reshape(N, N); M = lambda c, t, w: c + (np.asarray(t) - c) * np.clip(w, 0, 1)[..., None]
    c = M(c, lin((186, 92, 80)), ss(.05, .0, v) * ss(28, 70, r) * .7); c = M(c, lin((190, 130, 112)), ss(38, 75, r) * .6)
    ir = lin((74, 42, 20)) * (1 + .9 * fib + .35 * fib2)[..., None]; ir = M(ir, lin((132, 84, 36)), ss(17, 9.5, r + 3 * fib) * .8); ir = M(ir, lin((16, 9, 6)), ss(18.5, 23, r)); w = ss(24.5, 21.5, r); c = c * (1 - w)[..., None] + ir * w[..., None]
    c = M(c, (.002, .002, .002), ss(9.6, 8.4, r)); Image.fromarray((srgb(c) * 255).astype(np.uint8)).save(OUT + '/t_Eye_col.png')
if __name__ == '__main__':
    for n in sys.argv[1:]: {'Head': skin, 'Head0': skin, 'Body': skin, 'Shorts': shorts, 'GloveL': glove, 'GloveR': glove}[n](Tex(n)) if n != 'Eye' else eye()
