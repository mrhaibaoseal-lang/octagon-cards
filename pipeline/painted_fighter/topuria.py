"""托普利亞：只寫和預設選手不同的地方。比例量自官方正面照（眼距／頭寬、鼻底、嘴、髮線、眉高）。
毛髮不另外捏形狀：直接把頭部曲面往外推一層（厚度由遮罩決定），所以一定貼著臉。刺青、上色也在這裡。"""
from core import *
import head as H0, body, gear
import ref_head
EYE, ER = A(.0303, -.1218, 1.7150), .0145; H0.EYE, H0.ER = EYE, ER   # 眼窩比原創選手深約 1 cm
def head(S):
    """臉型來自使用者認可過的頭（ref_head，只在本機）；眼睛自己刻：眼縫、上眼皮摺線、眼球"""
    H = 'head'; S.fn(H, lambda x, y, z: np.maximum(face_sdf(x, y, z), 1.575 + .25 * (y + .06) - z), (-.110, -.200, 1.545), (.110, .080, 1.860), .006, 0, both=False)
    yy = np.arange(-.20, -.08, .0003); ys = lambda x, z: float(yy[np.argmax(face_sdf(np.full(len(yy), x), yy, np.full(len(yy), z)) < 0)]); M_ = lambda x, z, o, q: (x, ys(x, z) + o, z, q)
    S.tube(H, [M_(0, 1.6335, .0026, .0040), M_(.010, 1.6338, .0026, .0038), M_(.021, 1.6360, .0022, .0020)], .003); S.tube(H, [M_(0, 1.6420, .0020, .0024), M_(.006, 1.6432, .0018, .0027), M_(.020, 1.6405, .0016, .0016)], .003)
    S.tube(H, [M_(0, 1.6383, -.0002, .0008), M_(.010, 1.6388, -.0002, .0008), M_(.021, 1.6384, .0000, .0008), M_(.0265, 1.6380, .0002, .0008)], .0026, 1)
    E_ = lambda x, dz, dy: (x, EYE[1] - math.sqrt(max((ER + dy) ** 2 - (x - EYE[0]) ** 2 - dz ** 2, 1e-8)), EYE[2] + dz)
    S.ell(H, EYE, (ER + .0010,) * 3, .0045)
    S.tube(H, [E_(.0173, .0010, .0012) + (.0008,), E_(.0238, .0056, .0014) + (.0013,), E_(.0318, .0066, .0014) + (.0014,), E_(.0393, .0048, .0014) + (.0013,), E_(.0433, .0005, .0010) + (.0009,)], .0025)
    def slit(x, y, z):
        u = x - EYE[0]; cu = EYE[2] - .0002 + u * .05; up = z - (cu + .0041 * np.clip(1 - (np.abs(u + .001) / .0132) ** 2.4, 0, 1)); dn = (cu - .0036 * np.clip(1 - (np.abs(u - .001) / .0132) ** 2., 0, 1)) - z; return np.maximum(np.maximum(np.maximum(up, dn), np.abs(u) - .0128), y + .122)
    S.fn(H, slit, (.013, -.160, 1.704), (.049, -.118, 1.726), .0008, 1); S.ell(H, EYE, (ER,) * 3, .0006, 1)
def neck(S):
    # 胸骨、鎖骨下補厚：胸口是一整片，刺青才不會被溝吃掉
    S.ell('chest', (0, -.062, 1.365), (.105, .050, .085), .03, both=False); S.ell('clav*', (.095, -.034, 1.440), (.075, .034, .034), .035); S.tube('chest', [(.04, -.070, 1.430, .026), ('clav*', .10, -.050, 1.430, .028), ('clav*', .150, -.030, 1.440, .026)], .03)
    H0.neck(S); S.tube('neck', [('chest', 0, .002, 1.45, .076), (0, .000, 1.52, .0665), ('head', 0, -.016, 1.62, .057)], .02)
    S.tube('neck', [('chest', .030, .060, 1.47, .030), (.036, .040, 1.54, .030), ('head', .036, .018, 1.62, .026)], .03)

# ───────── 毛髮：不做殼，濃度 0～1 畫在臉上，曲面跟著微微隆起。座標量自正面照（x,z；格線圖）─────────
f_ = np.interp; SHELL = {}
def h_beard(x, y, z):
    zl = f_(x, (0, .015, .020, .0255, .032, .042, .051, .058, .062), (1.6270, 1.6262, 1.6200, 1.6215, 1.6340, 1.6410, 1.6480, 1.6600, 1.7000)); lo = f_(y, (-.150, -.110, -.050), (1.574, 1.582, 1.602))
    yr = f_(z, (1.590, 1.606, 1.630, 1.655, 1.675, 1.70), (-.062, -.046, -.040, -.050, -.056, -.058)); jaw = ss(-.0020, .0045, zl - z) * ss(-.004, .010, z - lo) * ss(.006, -.008, y - yr) * np.maximum(ss(-.104, -.096, y), ss(1.668, 1.658, z)) * f_(z, (1.60, 1.640, 1.660, 1.685, 1.705), (1, .95, .78, .55, .36))
    up = f_(x, (0, .006, .016, .026, .034, .039), (1.6580, 1.6600, 1.6598, 1.6560, 1.6495, 1.6400)); dn = f_(x, (0, .010, .020, .0262, .0285, .031), (1.6452, 1.6460, 1.6432, 1.6395, 1.6300, 1.6200))
    return np.maximum(jaw, ss(-.0015, .0035, up - z) * ss(-.0008, .0020, z - dn) * ss(.0385, .0345, x) * (y < -.10))
def h_brow(x, y, z):
    z = z + .0026
    b = f_(x, (.008, .020, .035, .047, .057), (1.7222, 1.7240, 1.7262, 1.7262, 1.7235)); t = f_(x, (.008, .020, .035, .047, .057), (1.7315, 1.7328, 1.7348, 1.7342, 1.7262)); return ss(-.0006, .0016, z - b) * ss(-.0006, .0018, t - z) * ss(.0070, .0120, x) * ss(.0585, .0550, x) * (y < -.08)
def h_hair(x, y, z):
    fr = f_(x, (0, .007, .030, .046, .056), (1.7775, 1.7808, 1.7822, 1.7808, 1.7760)); xe = f_(z, (1.65, 1.70, 1.73, 1.750, 1.765, 1.780), (.0590, .0610, .0590, .0545, .0560, .0580)); top = ss(-.0015, .0030, z - fr); sd = np.maximum(ss(-.0010, .0030, x - xe) * np.maximum(ss(-.103, -.096, y), ss(1.728, 1.745, z)), y > -.055)
    k = np.maximum(top, sd * f_(z, (1.640, 1.665, 1.705, 1.742, 1.760, 1.776), (0, .28, .30, .40, .66, 1))); return k * (1 - h_ear(x, y, z))
def warp(x, y, z):
    """認可過的頭和正面照同一比例並排量到的差：下顎略寬、下巴長 .8 cm、鼻底高 .5 cm 又略寬"""
    a = np.abs(x); fr = ss(-.030, -.062, y); s = f_(z, (1.585, 1.60, 1.62, 1.65, 1.68, 1.715), (.88, .91, .89, .945, .98, 1.0)); xs = x * (1 + (1 / s - 1) * ss(.012, .042, a) * fr)
    n = np.exp(-(a / .024) ** 2) * ss(-.125, -.150, y); xs = xs * (1 + .17 * n * np.exp(-((z - 1.675) / .013) ** 2)); return xs, y, z - .008 * ss(1.625, 1.592, z) * fr + .005 * n * np.exp(-((z - 1.666) / .012) ** 2)
def base_sdf(x, y, z):
    """底頭整顆往 -x 偏 4～6 mm、左右臉寬差 8 mm：先擺正再對稱；臉取兩側平均，耳朵一帶用比較乾淨的 -x 側"""
    a = np.abs(x); u, v, w = warp(a, y, z); c = f_(w, (1.60, 1.625, 1.66, 1.71, 1.735, 1.76, 1.81), (-.0053, -.0045, -.0042, -.0041, -.0056, -.0060, -.0064)); k = .5 + .5 * ss(.046, .066, a); return ref_head.sdf(c - u, v, w) * k + ref_head.sdf(c + u, v, w) * (1 - k)
def face_sdf(x, y, z):
    a = np.abs(x); g = lambda p, q, m, n: np.exp(-((y - p) / q) ** 2 - ((z - m) / n) ** 2)
    return base_sdf(x, y, z) - .0016 * ss(1.774, 1.800, z) - .0035 * g(-.118, .040, 1.812, .024) - .0010 * h_brow(a, y, z) - .0010 * ss(1.655, 1.630, z) * ss(-.045, -.070, y) - .0045 * g(-.150, .035, 1.600, .014) * np.exp(-(a / .024) ** 2)
_E = None
def h_ear(x, y, z):
    """耳朵＝比旁邊頭皮凸出來的部分，直接從曲面量，不用橢圓猜（橢圓會在耳朵外留一圈膚色）"""
    global _E
    if _E is None:
        from scipy.ndimage import grey_opening, binary_closing, gaussian_filter
        ys, zs, xs = np.arange(-.15, .06, .002), np.arange(1.58, 1.82, .002), np.arange(.03, .105, .0008); Y, Z, X_ = np.meshgrid(ys, zs, xs, indexing='ij'); D = base_sdf(X_.ravel(), Y.ravel(), Z.ravel()).reshape(X_.shape) < 0
        M = np.where(D.any(-1), xs[len(xs) - 1 - np.argmax(D[..., ::-1], -1)], .03); O = grey_opening(M, size=(29, 41)); R = (M - O > .0035) & (np.abs(Y[..., 0] + .034) < .036) & (np.abs(Z[..., 0] - 1.689) < .040); _E = gaussian_filter(binary_closing(R, iterations=4).astype(float), .7), gaussian_filter(O, 1.)
    from scipy.ndimage import map_coordinates
    p = [(np.asarray(y) + .15) / .002, (np.asarray(z) - 1.58) / .002]; return ss(.35, .65, map_coordinates(_E[0], p, order=1)) * ss(-.0050, -.0030, x - map_coordinates(_E[1], p, order=1, mode='nearest'))

# ───────── 體型：身體縮 6%，頭維持原尺寸 → 約 7.2 頭身 ─────────
G = 1.24; K = .94
def fit(V, n, P):
    c = P.pt('neck', (0, -.012, 1.562)); a = P.R['neck'] @ nz(A(0, -.25, 1)); h = (V - c) @ a
    if n in ('face', 'hair', 'beard', 'brows', 'eyes', 'skin'): r = np.linalg.norm(V - c - h[:, None] * a, axis=1); s = K + (1 - K) * ss(-.075, .0, h) * (1 if n != 'skin' else ss(.135, .095, r))
    else: s = np.full(len(V), K)
    return c * K + (V - c) * s[:, None]

def plump(V, F, N, P, n, smooth):
    """軀幹加厚約 1 cm 並把腹肌、肋間磨順；短褲貼身，褲子底下的皮膚往內縮才不會穿出來"""
    z = lambda b: ((V - P.t[b]) @ P.R[b])
    if n == 'skin':
        q = z('spine'); c = z('chest'); w = ss(1.03, 1.12, q[:, 2]) * ss(1.42, 1.30, c[:, 2]) * ss(.060, .095, _arm(V, P)) * (np.abs(c[:, 0]) < .22); Q = smooth(V, F, 14); V = V + (Q - V) * (.55 * w)[:, None] + N * (.0125 * w)[:, None]
        hid = np.zeros(len(V))
        for sd in 'LR': u = z('thigh' + sd); a = jp('hip', sd); v = jp('knee', sd) - a; hid = np.maximum(hid, ss(.57, .50, (u - a) @ v / (v @ v)) * (np.linalg.norm(np.cross(u - a, nz(v)), axis=1) < .14))
        return V - N * (.016 * hid * ss(1.045, 1.02, z('pelvis')[:, 2]))[:, None]
    p = z('pelvis'); t = np.where(p[:, 0] > 0, *[((z('thigh' + sd) - jp('hip', sd)) @ (jp('knee', sd) - jp('hip', sd))) / ((jp('knee', sd) - jp('hip', sd)) @ (jp('knee', sd) - jp('hip', sd))) for sd in 'LR']); lat = np.abs(N @ P.R['pelvis'][:, 0])
    return V - N * (ss(1.040, 1.00, p[:, 2]) * (.006 + .012 * lat * ss(.55, .10, t)) * ss(.66, .56, t))[:, None]

# ───────── 顏色 ─────────
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
SKIN = [C(x) for x in ('3a2030', '74404a', 'b06e58', 'd89a78', 'efc09a', 'fbe0bc')]
HAIR = [C(x) for x in ('0c0a12', '17131b', '261f26', '3a3034', '64544e')]
GLOVE = [C(x) for x in ('08080f', '14141e', '252633', '444a5e', '98a4b8')]
CLOTH = [C(x) for x in ('2c0618', '5e0c22', '9e1524', 'cc2c2c', 'f07048')]
IRIS = ('170d0b', '3f2416'); SCLERA = ('b8a49a', '5e4148')
def line2(x, z, L, r):
    d = np.full(len(x), 9.)
    for (a, b), (c, e) in zip(L, L[1:]): t = np.clip(((x - a) * (c - a) + (z - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - a - t * (c - a), z - b - t * (e - b)))
    return ss(r, r * .4, d)
def face_paint(x, y, z, t, c, L, inhead):
    """正面照量到的五官位置；x 已取絕對值"""
    mx = lambda c, b, k: c + (b - c) * np.clip(np.asarray(k) * inhead, 0, 1)[:, None]; F = (y < -.09) * 1.; g = lambda px, pz, r, q=None: F * np.exp(-((x - px) / r) ** 2 - ((z - pz) / (q or r)) ** 2); T = (.72 + .5 * t)[:, None]
    c = mx(c, c * A(1.03, .84, .76), .75 * g(0, 1.672, .016, .010)); c = mx(c, c * A(1.02, .86, .80), .45 * g(.046, 1.682, .016)); c = mx(c, c * A(1.02, .74, .68), .25 * h_ear(x, y, z))
    c = mx(c, c * A(.60, .50, .53), .75 * g(.017, 1.7190, .0075, .0065) + .60 * g(.031, 1.7215, .016, .0055)); c = mx(c, c * A(.74, .64, .66), .60 * g(.030, 1.7075, .013, .0045) + .35 * g(.016, 1.700, .006, .016)); c = mx(c, c * A(.80, .72, .70), .5 * line2(x, z, [(.0205, 1.672), (.028, 1.660), (.036, 1.648)], .0035) * F)
    c = mx(c, c * A(.80, .70, .68), F * .70 * line2(x, z, [(.0125, 1.712), (.0135, 1.695), (.0165, 1.683)], .0050) * (y < -.13))
    c = mx(c, C('c98a6c') * (.86 + .2 * t)[:, None], .75 * F * np.exp(-((x - .020) / .012) ** 4 - ((z - 1.631) / .011) ** 4))   # 嘴角凹處 AO 太重，提亮
    # 毛髮
    hb, hr, hw = h_beard(x, y, z), h_hair(x, y, z), h_brow(x, y, z); c = mx(c, C('9a8a90') * T, .30 * ss(.05, .30, hr) * ss(.75, .40, hr)); c = mx(c, C('221a1f') * T, np.maximum.reduce([hb * .88, hr * .93, hw * .94]))
    # 嘴唇
    m = 1.6386 - .10 * np.maximum(x - .018, 0); w = np.sqrt(np.clip(1 - (x / .0290) ** 2, 0, 1)); up = ss(-.0004, .0010, m + .0068 * w * (1 - .16 * np.exp(-(x / .003) ** 2)) - z) * (z > m); lo = ss(-.0004, .0012, z - (m - .0092 * w)) * (z <= m); lip = F * (x < .029)
    c = mx(c, C('a85a52') * T, .85 * up * lip); c = mx(c, C('cf7f74') * T, .80 * lo * lip); c = mx(c, c * .70, .7 * g(0, 1.6262, .016, .0022))
    if L < .012 or L == 1.:
        c = mx(c, C('22121a'), .85 * F * line2(x, z, [(.0065, 1.6635), (.0125, 1.6655), (.0160, 1.6668)], .0026)); c = mx(c, C('ffe9cc'), F * np.maximum.reduce([.55 * line2(x, z, [(0, 1.714), (0, 1.690)], .0024), .70 * g(0, 1.6785, .0040, .0050), .35 * line2(x, z, [(.036, 1.7030), (.050, 1.7060)], .0030)]))
    return c
def fine(h, col):
    """筆觸畫完後逐像素疊的細線：唇、唇線、睫毛、眼皮摺線。筆觸畫這些會變花、嘴像咧開"""
    sx, y, z = h.T; x = np.abs(sx); w_ = .0002 * np.sin(sx * 1900 + 2 * np.sin(z * 900)); z = z + w_; F = (y < -.09) * 1.; mx = lambda c, b, k: c + (b - c) * np.clip(k, 0, 1)[:, None]; T = np.clip(col.mean(1, keepdims=True) * 1.2 + .42, .55, 1.05)
    m = 1.6386 - .10 * np.maximum(x - .016, 0); w = np.sqrt(np.clip(1 - (x / .0272) ** 2, 0, 1)); hu = .0062 * w * (1 - .20 * np.exp(-(x / .0028) ** 2)); up = ss(-.0003, .0008, m + hu - z) * (z > m); lo = ss(-.0003, .0010, z - (m - .0088 * w)) * (z <= m); L_ = F * (x < .0272)
    col = mx(col, C('b56a5e') * T, .72 * up * L_); col = mx(col, C('d58c7e') * T, .72 * lo * L_); col = mx(col, C('f0b8a4') * T, .5 * L_ * np.exp(-((z - m + .0048) / .0013) ** 2) * ss(.015, .004, x)); col = mx(col, C('4a2024'), .92 * F * line2(x, z, [(0, 1.6384), (.008, 1.6389), (.018, 1.6385), (.0272, 1.6377)], .0011))
    lash = line2(x, z, [(.0160, 1.7128), (.0195, 1.7180), (.0240, 1.7204), (.0300, 1.7212), (.0365, 1.7200), (.0450, 1.7136)], .0015); col = mx(col, C('1a0e14'), .95 * F * lash); col = mx(col, C('5a2c2c'), .55 * F * line2(x, z, [(.0185, 1.7115), (.0300, 1.7096), (.0420, 1.7125)], .0010)); return mx(col, C('4a2428'), .50 * F * line2(x, z, [(.0185, 1.7210), (.0290, 1.7236), (.0425, 1.7206)], .0009))
def strands(x, y, z):
    """短毛的毛絲：一根根錯開的短線，-1～1。側面直的略往後斜，頭頂前後向"""
    rnd = lambda a, b: np.mod(np.sin(a * 127.1 + b * 311.7) * 43758.5453, 1); o = 0
    for wd, ln, sl in ((.00095, .0050, .30), (.0007, .0034, -.12)):
        top = z > 1.806 - .10 * np.maximum(np.abs(y + .03) - .05, 0); sd = np.abs(x) > .052; u = np.where(top, x + sl * .5 * y, np.where(sd, y + sl * z, x + sl * .4 * z * np.sign(x))) / wd; l = np.where(top, y, z) / ln; i = np.floor(u); l = l + rnd(i, 3.) ; k = np.floor(l); o = o + (rnd(i, k) * 2 - 1) * np.sin(np.pi * (u - i)) * np.sqrt(np.sin(np.pi * (l - k)).clip(0, 1))
    return o * .75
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
    h = (X - P.t['head']) @ P.R['head']; ah = np.abs(h[:, 0]); ih = ss(.0, .012, (X - P.pt('neck', (0, -.012, 1.562))) @ (P.R['neck'] @ nz(A(0, -.25, 1)))) * (np.linalg.norm(h - A(0, -.05, 1.70), axis=1) < .19); hd_ = np.maximum.reduce([h_beard(ah, h[:, 1], h[:, 2]), h_hair(ah, h[:, 1], h[:, 2]), h_brow(ah, h[:, 1], h[:, 2])]) * ih; col = col * (1 + strands(h[:, 0], h[:, 1], h[:, 2]) * .36 * np.sqrt(hd_))[:, None]; near_ = ih > .5; col[near_] = fine(h[near_], col[near_])
    Y = X + np.stack([_n3(X + k, 520) for k in (0, 3.1, 7.7)], 1) * .0007; d, _ = ink(Y, N, P); c = (X - P.pt('neck', (0, -.012, 1.562))) @ (P.R['neck'] @ nz(A(0, -.25, 1))); hd = (c > -.005) & (np.linalg.norm(X - P.pt('head', (0, -.05, 1.70)), axis=1) < .2); d = np.clip(d * 1.05, 0, 1) * ~hd * (.86 + .14 * _n3(X, 300)); return col + (C('1d2030') * (.7 + .5 * col.mean(1, keepdims=True)) - col) * (d * .90)[:, None]
def shorts_mark(X, P):
    """0 底色、2 黑腰頭（正面一塊紅）"""
    q = (X - P.t['pelvis']) @ P.R['pelvis']; m = np.zeros(len(X), int); m[(q[:, 2] > 1.036) & ~((np.abs(q[:, 0]) < .052 - .35 * np.maximum(1.05 - q[:, 2], 0)) & (q[:, 1] < 0))] = 2; return m
def overlay_shorts(X, N, P, col):
    """金色枝葉、斜紋、深色側片：逐像素畫，筆觸畫會糊掉。沒有任何商標"""
    q = (X - P.t['pelvis']) @ P.R['pelvis']; lum = (.55 + 1.3 * col.mean(1))[:, None].clip(.6, 1.25); gold, dark = np.zeros(len(X)), np.zeros(len(X)); wob = .0006 * _n3(X, 420)
    for sd in 'LR':
        sg = 1 if sd == 'L' else -1; u = (X - P.t['thigh' + sd]) @ P.R['thigh' + sd]; a = jp('hip', sd); v = jp('knee', sd) - a; L = np.linalg.norm(v); t = (u - a) @ v / L / L; r = u - a - t[:, None] * v; an = np.arctan2(-r[:, 1], r[:, 0] * sg); s_ = t * L; me = (q[:, 0] * sg > 0) & (q[:, 2] < 1.032)
        # 深色側片：外側下半，斜邊
        e = s_ - (.150 + .045 * an); pan = me * ss(-.001, .001, e) * (np.abs(an + .1) < 1.15); dark = np.maximum(dark, pan); gold = np.maximum(gold, me * (np.abs(an + .1) < 1.15) * ss(.0024, .0014, np.abs(e + wob)))
        k = np.abs(np.mod((s_ * .8 + an * .075) / .017 + .5 + .25 * np.sin(an * 5), 1) - .5) * .017; k2 = np.abs(np.mod((s_ - an * .07) / .026 + .5, 1) - .5) * .026; gold = np.maximum(gold, pan * np.maximum(ss(.0013, .0006, k + wob), ss(.0013, .0006, k2 + wob)) * .8)
        # 兩條枝葉
        for a0, sl, s0, s1 in ((1.45, -4.2, .010, .245), (-.55, -2.6, .000, .150)):
            c = a0 + sl * (s_ - s0) + .16 * np.sin(s_ * 32); w = (an - c) * .085; on = me * (s_ > s0) * (s_ < s1) * (1 - pan); gold = np.maximum(gold, on * ss(.0021, .0011, np.abs(w + wob)))
            for i in range(9):
                sc = s0 + .014 + i * .026
                if sc > s1: break
                for sx in (1, -1): x_, y_ = (w - sx * .0125), s_ - sc - (.010 if sx < 0 else 0) + .004; p1 = .72 * x_ * sx - .69 * y_; p2 = .69 * x_ * sx + .72 * y_; d = np.hypot(p1 / .0135, p2 / (.0050 * (1.05 - np.clip(p1 / .0135, -1, 1) * .5))); gold = np.maximum(gold, on * ss(1.10, .92, d) * np.where(np.abs(p2) < .0007, .35, 1))
        # 腰下三道斜紋
        for i in range(3): d = np.abs((s_ + .055 - i * .020) - .055 * (an - .2)); gold = np.maximum(gold, me * ss(.0044, .0034, d + wob) * (np.abs(an - .15) < .34) * (1 - pan))
    col = col + (C('3a0d16') * lum - col) * (dark * .80)[:, None]; g = np.where((N[:, 2] > .1)[:, None], C('f6cf6a'), C('d99a3a')) * lum; col = col + (g.clip(0, 1) - col) * (gold * .92)[:, None]
    fl = (shorts_mark(X, P) == 2) * ss(.55, .75, _n3(X, 380)); return col + (C('c89a48') - col) * (fl * .7)[:, None]
