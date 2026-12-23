"""每位選手自己的貼圖內容（設定在 ../fighters/*.json）：及膝白褲的圖案、體毛。p1c_paint.py 會呼叫。
座標 r 是靜止姿勢（公尺）：x 左右、-y 正面、z 高度。"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.color import rgb2lab

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lab = lambda *c: rgb2lab(np.array([[c]]) / 255.)[0, 0]


def name_canvas(text, font):
    f = ImageFont.truetype(font, 200)
    x0, y0, x1, y1 = f.getbbox(text)
    im = Image.new('L', (x1 - x0 + 20, y1 - y0 + 20), 0)
    ImageDraw.Draw(im).text((10 - x0, 10 - y0), text, font=f, fill=255)
    return np.asarray(im) / 255.


def white_mountain_shorts(r, inner, fbm, cfg):
    """inner：1＝褲管裡面那層。回傳 (Lab 底色, 線稿濃度, 要保持銳利的範圍)。後兩個等筆觸畫完再疊，才不會糊掉。"""
    from scipy.ndimage import map_coordinates
    waist, hem = cfg['waist'], cfg['hem']
    z, A, side = r[:, 2], np.abs(r[:, 0]), np.sign(r[:, 0])
    a = np.arctan2(A - .125, -(r[:, 1] + .01))          # 0＝正面，90 度＝外側
    s = a * .092                                        # 繞著腿的弧長
    C = np.tile(lab(196, 190, 206), (len(r), 1)).astype(float)
    line = np.zeros(len(r)); crisp = np.zeros(len(r))
    # 山景：一層一層的稜線，每一層自己的灰階與斜線方向
    p = np.c_[r[:, 0], r[:, 1], np.zeros(len(r))]
    tone = [(188, 182, 200), (150, 144, 164), (204, 199, 214), (128, 122, 142), (182, 176, 194), (146, 140, 160)]
    for k, c in enumerate(tone):
        q = p + [0, 0, 3.1 * k]
        top = .800 - .046 * k + .050 * fbm(q, 9, 2) + .016 * np.abs(fbm(q, 34, 2))
        d = top - z; m = ss(-.0012, .0012, d)
        C += (lab(*c) - C) * m[:, None]
        t = .6 + .9 * np.sin(k * 2.4)
        hatch = ss(.55, .85, np.sin((z * np.cos(t) + s * np.sin(t) + .004 * fbm(q, 25, 2)) * 2 * np.pi / .0085))
        line = line * (1 - m) + m * hatch * .55 * ss(.0, .5, fbm(q + 5, 14, 2) + .35)
        line = np.maximum(line, np.exp(-(d / .0016) ** 2))
    # 大腿上段的淡藤蔓紋
    v = fbm(r + 2, 55, 2); vine = np.exp(-(v / .10) ** 2) * ss(.78, .82, z) * ss(.92, .87, z)
    C[:, 0] -= 7 * vine
    gold, black, grey = lab(206, 158, 62), lab(26, 23, 28), lab(92, 84, 104)
    def band(sel, c, w, z0, slope, edge):
        """斜帶：s 是弧長、z 是高度；回傳帶子裡的座標。"""
        n = np.hypot(1, slope); u = ((z - z0) + slope * 0 - slope * s) / n; l = (s + slope * (z - z0)) / n
        m = ss(w + .0008, w - .0008, np.abs(u)) * sel; C[:] += (c - C) * m[:, None]
        e = ss(.0022, .0012, np.abs(np.abs(u) - w)) * sel; C[:] += (gold - C) * (e * edge)[:, None]
        line[:] = line * (1 - np.maximum(m, e)); crisp[:] = np.maximum(crisp, np.maximum(m, e)); return u, l, m
    fr = ss(-2.0, -1.8, a) * ss(2.55, 2.4, a)
    u, l, m = band((side > 0) * fr, black, .034, .640, 1.05, 1.)
    T = name_canvas(cfg['name'], cfg['font']); H, W = T.shape; L0, L1, hh = .000, .222, .0165
    # u 向上是字的上緣，l 往外上方是閱讀方向
    tx = map_coordinates(T, [(hh - u) / (2 * hh) * (H - 1), (l - L0) / (L1 - L0) * (W - 1)], order=1, mode='constant')
    C += (gold - C) * (tx * m)[:, None]
    band((side < 0) * fr, grey, .026, .640, 1.05, 1.); band((side < 0) * fr, black, .008, .640, 1.05, 0.)
    # 褲襠到內側褲口的黑色三角
    g = ss(.002, -.002, A - (.026 + np.clip(.865 - z, 0, 1) * .19)) * ss(.868, .862, z)
    C += (black - C) * g[:, None]; line *= 1 - g
    # 黑腰帶，正面往下凹一片
    low = waist - .047 - .030 * np.exp(-(A / .062) ** 4) * (r[:, 1] < 0)
    b = ss(low - .001, low + .001, z); C += (black - C) * b[:, None]; line *= 1 - b
    st = np.exp(-((z - hem - .018) / .0010) ** 2) * .5
    C += (lab(70, 64, 82) - C) * inner[:, None]; line = np.maximum(line, st) * (1 - inner); crisp *= 1 - inner
    return C, np.clip(line * .8, 0, 1), np.maximum(crisp, .8 * np.maximum(g, b) * (1 - inner))


def body_hair(r, rn, t, isarm, fbm, cfg):
    """回傳 (濃度, 生長方向的純量場)：毛順著純量場變小的方向長。"""
    A, z = np.abs(r[:, 0]), r[:, 2]; n = .75 + .5 * fbm(r, 30, 2)
    front = ss(.0, .45, -rn[:, 1]) * ~isarm
    chest = front * np.exp(-((A - .045) / .075) ** 2) * ss(1.27, 1.33, z) * ss(1.49, 1.42, z)
    belly = front * np.exp(-(A / .018) ** 2) * ss(1.30, 1.24, z) * ss(1.0, 1.03, z) * .8
    fore = isarm * ss(.52, .66, t) * ss(1.0, .95, t)
    leg = ~isarm * ss(.72, .60, z) * ss(.085, .16, z) * (1 - .55 * ss(.03, .0, np.abs(z - .534)))
    dens = cfg.get('chest', 0) * chest + cfg.get('belly', 0) * belly + cfg.get('forearm', 0) * fore + cfg.get('leg', 0) * leg
    return np.clip(dens * n, 0, 1), np.where(isarm, -t * .5, z - .35 * A * (z > .95))
