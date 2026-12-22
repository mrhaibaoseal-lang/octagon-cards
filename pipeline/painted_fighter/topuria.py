"""托普利亞：只寫和預設選手不同的地方。比例量自官方正面照（眼距／頭寬、鼻底、嘴、髮線、眉高）。
毛髮不另外捏形狀：直接把頭部曲面往外推一層（厚度由遮罩決定），所以一定貼著臉。刺青、上色也在這裡。"""
from core import *
import head as H0, body, gear
import ref_head
EYE, ER = A(.0303, -.1218, 1.7150), .0145; H0.EYE, H0.ER = EYE, ER   # 眼窩比原創選手深約 1 cm
def head(S):
    """臉型來自使用者認可過的頭（ref_head，只在本機）；眼睛自己刻：眼縫、上眼皮摺線、眼球"""
    H = 'head'; S.fn(H, lambda x, y, z: np.maximum(ref_head.sdf(x, y, z), 1.575 + .25 * (y + .06) - z), (-.110, -.200, 1.545), (.110, .080, 1.860), .006, 0, both=False)
    ys = lambda x, z: float(ref_head.surf(x, z)); M_ = lambda x, z, o, q: (x, ys(x, z) + o, z, q)
    S.tube(H, [M_(0, 1.6305, .0030, .0040), M_(.010, 1.6305, .0030, .0040), M_(.020, 1.6330, .0025, .0022)], .004); S.tube(H, [M_(0, 1.6420, .0022, .0026), M_(.006, 1.6432, .0020, .0028), M_(.018, 1.6400, .0018, .0016)], .004)
    S.tube(H, [M_(0, 1.6368, -.0010, .0010), M_(.010, 1.6372, -.0010, .0010), M_(.020, 1.6368, -.0006, .0010), M_(.0270, 1.6355, -.0002, .0010)], .0022, 1)
    E_ = lambda x, dz, dy: (x, EYE[1] - math.sqrt(max((ER + dy) ** 2 - (x - EYE[0]) ** 2 - dz ** 2, 1e-8)), EYE[2] + dz)
    S.ell(H, EYE, (ER + .0010,) * 3, .0045)
    S.tube(H, [E_(.0173, .0010, .0012) + (.0008,), E_(.0238, .0056, .0014) + (.0013,), E_(.0318, .0066, .0014) + (.0014,), E_(.0393, .0048, .0014) + (.0013,), E_(.0433, .0005, .0010) + (.0009,)], .0025)
    def slit(x, y, z):
        u = x - EYE[0]; cu = EYE[2] - .0002 + u * .05; up = z - (cu + .0046 * np.clip(1 - (np.abs(u + .001) / .0132) ** 2.4, 0, 1)); dn = (cu - .0040 * np.clip(1 - (np.abs(u - .001) / .0132) ** 2., 0, 1)) - z; return np.maximum(np.maximum(np.maximum(up, dn), np.abs(u) - .0128), y + .122)
    S.fn(H, slit, (.013, -.160, 1.704), (.049, -.118, 1.726), .0008, 1); S.ell(H, EYE, (ER,) * 3, .0006, 1)
def neck(S):
    # 胸骨、鎖骨下補厚：胸口是一整片，刺青才不會被溝吃掉
    S.ell('chest', (0, -.062, 1.365), (.105, .050, .085), .03, both=False); S.ell('clav*', (.095, -.034, 1.440), (.075, .034, .034), .035); S.tube('chest', [(.04, -.070, 1.430, .026), ('clav*', .10, -.050, 1.430, .028), ('clav*', .150, -.030, 1.440, .026)], .03)
    H0.neck(S); S.tube('neck', [('chest', 0, .002, 1.45, .076), (0, .000, 1.52, .0705), ('head', 0, -.016, 1.62, .061)], .02)
    S.tube('neck', [('chest', .030, .060, 1.47, .030), (.036, .040, 1.54, .030), ('head', .036, .018, 1.62, .026)], .03)

# ───────── 毛髮：頭部曲面往外推 ─────────
f_ = np.interp
def t_hair(x, y, z):
    a = np.degrees(np.arctan2(x, -(y + .044))); zl = f_(a, (0, 6, 42, 50, 70, 110, 180), (1.7850, 1.7872, 1.7862, 1.7660, 1.7560, 1.7520, 1.7440)); w = f_(a, (0, 34, 60, 180), (.008, .009, .034, .040)); k = ss(0, 1, (z - zl) / w)
    t = k * .0016; n = np.sin(x * 900 + 3 * np.sin(y * 310)) * np.sin(y * 760 + 2 * np.sin(z * 420)) * .0001; return np.where(k > .03, t + n, -.003)
def t_beard(x, y, z):
    a = np.degrees(np.arctan2(x, -(y + .06))); zl = f_(a, (0, 9, 18, 30, 51, 72, 92), (1.6262, 1.6262, 1.6330, 1.6440, 1.6530, 1.6680, 1.6900)); lo_ = f_(a, (0, 45, 72, 95), (1.576, 1.580, 1.598, 1.632)); jaw = ss(0, .004, zl - z) * ss(-.002, .006, z - lo_) * ss(97, 92, a) * .0015
    up = 1.6600 - .30 * x - 6 * np.maximum(x - .02, 0) ** 2; lo = 1.6438 + .05 * x - np.maximum(x - .021, 0) * 2.6; mus = ss(0, .003, up - z) * ss(0, .0025, z - lo) * ss(.0400, .0360, x) * (y < -.12) * .0015; soul = 0 * ss(.0065, .003, x) * ss(1.627, 1.624, z) * (y < -.15) * .0012
    col = ss(.0262, .0285, x) * ss(.0420, .0380, x) * (z < 1.648) * (z > 1.615) * (y < -.12) * .0015; t = np.maximum.reduce([jaw, mus, soul, col]); n = np.sin(x * 1100 + y * 500) * np.sin(z * 800 + 2 * np.sin(x * 400)) * .0001; return np.where((t > .0007) & (x < .0745), t + n, -.004)
def t_brows(x, y, z):
    c = f_(x, (.0075, .019, .034, .046, .056), (1.7262, 1.7285, 1.7310, 1.7300, 1.7255)); h = f_(x, (.007, .011, .030, .046, .058), (.0040, .0056, .0062, .0052, .0020)); t = ss(1.0, .55, np.abs(z - c) / h) * ss(.0065, .0095, x) * ss(.059, .055, x) * (y < -.09) * .0012; return np.where(t > .0004, t + np.sin(x * 1500 + z * 900) * .0001, -.003)
SHELL = dict(hair=t_hair, beard=t_beard, brows=t_brows)

# ───────── 體型：身體縮 6%，頭維持原尺寸 → 約 7.2 頭身 ─────────
G = 1.24; K = .94
def fit(V, n, P):
    c = P.pt('neck', (0, -.012, 1.562)); a = P.R['neck'] @ nz(A(0, -.25, 1)); h = (V - c) @ a
    if n in ('face', 'hair', 'beard', 'brows', 'eyes', 'skin'): r = np.linalg.norm(V - c - h[:, None] * a, axis=1); s = K + (1 - K) * ss(-.075, .0, h) * (1 if n != 'skin' else ss(.135, .095, r))
    else: s = np.full(len(V), K)
    return c * K + (V - c) * s[:, None]

# ───────── 顏色 ─────────
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
SKIN = [C(x) for x in ('3a2030', '74404a', 'b06e58', 'd89a78', 'efc09a', 'fbe0bc')]
HAIR = [C(x) for x in ('0c0a12', '17131b', '261f26', '3a3034', '64544e')]
GLOVE = [C(x) for x in ('08080f', '14141e', '252633', '444a5e', '98a4b8')]
CLOTH = [C(x) for x in ('2c0618', '5e0c22', '9e1524', 'cc2c2c', 'f07048')]
IRIS = ('24140f', '6a3f24')
def ink_chart():
    """胸口刺青：在 (x,z) 平面手繪一張圖。範圍 x ±.20、z 1.26～1.48"""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = 1600, 880; I = Image.new('L', (w, h), 0); d = ImageDraw.Draw(I); X = lambda x: w / 2 + x * 4000; Z = lambda z: (1.48 - z) * 4000; rg = np.random.default_rng(5)
    def pl(p, wd, v=255, m=True):
        for s in ((1, -1) if m else (1,)): d.line([(X(s * a), Z(b)) for a, b in p], fill=v, width=wd, joint='curve')
    def pg(p, v, m=True):
        for s in ((1, -1) if m else (1,)): d.polygon([(X(s * a), Z(b)) for a, b in p], fill=v)
    # 煙霧底
    for _ in range(150): x, z, r = rg.uniform(-.165, .165), rg.uniform(1.292, 1.425), rg.uniform(.008, .024); d.ellipse((X(x - r), Z(z + r), X(x + r), Z(z - r)), fill=int(rg.uniform(40, 120)))
    I = I.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(I)
    # 樹林（兩側胸上緣）
    for x, b, t in ((.105, 1.372, .046), (.128, 1.362, .054), (.150, 1.350, .046), (.088, 1.380, .030), (-.108, 1.372, .042), (-.132, 1.360, .056), (-.154, 1.348, .046)):
        d.line([(X(x), Z(b)), (X(x), Z(b + t))], fill=240, width=6)
        for k in range(7): a = k / 7; ww = .013 * (1 - a) + .002; z = b + t * (.12 + .85 * a); pg([(x - ww, z), (x, z + t * .20), (x + ww, z), (x, z + .002)], 235, False)
    # 虎臉
    pg([(.030, 1.352), (.044, 1.360), (.050, 1.346), (.040, 1.338)], 200)                      # 耳
    pl([(.012, 1.330), (.026, 1.337), (.036, 1.332)], 16); pg([(.012, 1.327), (.024, 1.331), (.031, 1.326), (.020, 1.322)], 250); pg([(.018, 1.3265), (.023, 1.3275), (.024, 1.3245), (.020, 1.3240)], 60)
    pg([(0, 1.3010), (.010, 1.3060), (.012, 1.3110), (0, 1.3120)], 250); pl([(0, 1.301), (.002, 1.294), (.014, 1.290), (.024, 1.295)], 9); pg([(.002, 1.290), (.018, 1.286), (.014, 1.274), (0, 1.271)], 245); pg([(.006, 1.289), (.010, 1.288), (.0085, 1.279)], 20)
    for p in ([(.004, 1.345), (.010, 1.352), (.022, 1.354)], [(.003, 1.337), (.012, 1.343), (.026, 1.346)], [(0, 1.352), (0, 1.336)], [(.036, 1.325), (.050, 1.330), (.060, 1.340)], [(.034, 1.317), (.050, 1.318), (.064, 1.326)], [(.032, 1.309), (.048, 1.305), (.064, 1.310)], [(.030, 1.301), (.044, 1.293), (.060, 1.294)], [(.026, 1.292), (.038, 1.282), (.052, 1.280)], [(.007, 1.328), (.008, 1.318), (.006, 1.312)]): pl(p, int(rg.uniform(11, 17)))
    # 翅膀
    for k in range(9): a = k / 8; pl([(.021 + .004 * a, 1.392 - .012 * a), (.034 + .016 * a, 1.402 + .002 * a), (.050 + .026 * (1 - abs(a - .3)), 1.432 - .034 * a)], 9, 235)
    pl([(.021, 1.392), (.030, 1.412), (.052, 1.436), (.074, 1.440)], 10)
    # 八角框、T、皇冠
    o = [(.020 * math.cos(math.pi / 8 + i * math.pi / 4), 1.396 + .022 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(9)]; pg(o, 0, False); pl(o, 10, 255, False); pl([(-.009, 1.4045), (.009, 1.4045)], 13, 255, False); pl([(0, 1.4045), (0, 1.386)], 14, 255, False); pl([(-.005, 1.386), (.005, 1.386)], 8, 255, False); pl([(-.009, 1.4045), (-.009, 1.401)], 7, 255, False); pl([(.009, 1.4045), (.009, 1.401)], 7, 255, False)
    pg([(-.009, 1.424), (.009, 1.424), (.011, 1.434), (.005, 1.429), (0, 1.437), (-.005, 1.429), (-.011, 1.434)], 255, False); return np.asarray(I.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
INK = None
def _n3(p, s): q = p * s; return np.sin(q[:, 0] + 1.7 * np.sin(q[:, 1] * 1.3)) * np.sin(q[:, 1] + 1.9 * np.sin(q[:, 2] * .9)) * np.sin(q[:, 2] + 1.3 * np.sin(q[:, 0] * 1.1))
def _arm(X, P):
    d = np.full(len(X), 9.)
    for s in 'LR':
        p = [P.pt('uarm' + s, jp('sho', s) + .30 * (jp('elb', s) - jp('sho', s))), P.pt('uarm' + s, jp('elb', s)), P.pt('hand' + s, jp('wri', s))]
        for a, b in zip(p, p[1:]): v = b - a; t = np.clip(((X - a) @ v) / (v @ v), 0, 1); d = np.minimum(d, np.linalg.norm(X - a - t[:, None] * v, axis=1))
    return d
def ink(X, N, P):
    """回傳 (濃度, 暖色煙霧)"""
    global INK
    if INK is None: INK = ink_chart()
    q = (X - P.t['chest']) @ P.R['chest']; n = N @ P.R['chest']; j = ((q[:, 0] + .20) * 4000).astype(int); i = ((1.48 - q[:, 2]) * 4000).astype(int); ok = (j >= 0) & (j < 1600) & (i >= 0) & (i < 880) & (n[:, 1] < -.15) & (q[:, 1] < -.03) & (_arm(X, P) > .064)
    d = np.zeros(len(X)); d[ok] = INK[i[ok], j[ok]]; warm = ok * ss(.0, .5, _n3(q, 60)) * ss(1.33, 1.37, q[:, 2]) * (np.abs(q[:, 0]) > .07)
    # 左臂整條：圖騰塊面＋環帶
    for b, e in (('uarmL', 'elb'), ('farmL', 'wri')):
        u = (X - P.t[b]) @ P.R[b]; a = origin(b); v = J[e] - a; L = np.linalg.norm(v); t = (u - a) @ v / L / L; r = np.linalg.norm(u - a - t[:, None] * v, axis=1); m = (t > (.10 if b[0] == 'u' else -.02)) & (t < 1.02) & (r < .075) & (q[:, 0] > .16)
        k = np.maximum(ss(-.02, .10, _n3(u, 75)) * .85, ss(.70, .85, np.sin(t * (26 if b[0] == 'u' else 34) + 2.2 * _n3(u, 30)))); k = np.maximum(k * (np.abs(_n3(u, 75) - .28) > .05), .16); d = np.where(m, np.maximum(d, k * .95), d)
    # 上背：頸根圖騰
    nb = np.abs(q[:, 0]); bk = (q[:, 1] > .04) & (n[:, 1] > .1); zc = 1.462 - .16 * nb - .012 * np.sin(nb * 60); d = np.maximum(d, bk * (ss(.0055, .0035, np.abs(q[:, 2] - zc)) * (nb < .14) + ss(.004, .0025, np.abs(q[:, 2] - zc + .014)) * (nb > .02) * (nb < .11) + ss(.013, .010, nb) * ss(.034, .030, np.abs(q[:, 2] - 1.452)) * (np.abs(np.hypot(nb, q[:, 2] - 1.458) - .008) > .003)).clip(0, 1)); return d, warm
def overlay(X, N, P, col):
    """筆觸畫完後才疊的細線刺青：逐像素查圖，邊緣用雜訊抖一下"""
    Y = X + np.stack([_n3(X + k, 520) for k in (0, 3.1, 7.7)], 1) * .0007; d, _ = ink(Y, N, P); c = (X - P.pt('neck', (0, -.012, 1.562))) @ (P.R['neck'] @ nz(A(0, -.25, 1))); hd = (c > -.005) & (np.linalg.norm(X - P.pt('head', (0, -.05, 1.70)), axis=1) < .2); d = np.clip(d * 1.05, 0, 1) * ~hd * (.86 + .14 * _n3(X, 300)); return col + (C('1d2030') * (.7 + .5 * col.mean(1, keepdims=True)) - col) * (d * .90)[:, None]
def shorts_mark(X, P):
    """0 底色、1 金色火焰、2 黑腰頭"""
    q = (X - P.t['pelvis']) @ P.R['pelvis']; m = np.zeros(len(X), int); s = np.where(q[:, 0] > 0, 0, 1)
    for k, sd in enumerate('LR'):
        u = (X - P.t['thigh' + sd]) @ P.R['thigh' + sd]; a = jp('hip', sd); v = jp('knee', sd) - a; L = np.linalg.norm(v); t = (u - a) @ v / L / L; r = u - a - t[:, None] * v; ang = np.arctan2(r[:, 1], np.abs(r[:, 0]) + .001)
        fl = np.abs(np.sin(ang * 4 + 2.2 * np.sin(t * 13 + ang * 2))) < .13 + .10 * np.sin(t * 30 + ang * 7); m[(s == k) & (np.abs(ang + .1) < .95) & (r[:, 0] * (1 if sd == 'L' else -1) > .02) & fl & (t > .02)] = 1; m[(s == k) & (t > .612) & (t < .632)] = 1
    m[q[:, 2] > 1.040] = 2; return m
