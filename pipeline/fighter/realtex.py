# 高解析照片貼圖：在工作資料夾裡跑 FIGHTER=<名字> python realtex.py → site2/Real_face.webp（顏色 4096→2048）、Real_bump.webp、EyeReal.webp
# 眉毛、眼皮、唇、鬍渣、皺紋、痣全部直接取自本人照片（photoface.py 去掉大範圍明暗），不手畫。寫實版和 2000 年主機風都用這張，低解析版從這張縮。
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg, photoface as pf, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as EDT, gaussian_filter as GF
from skimage.color import lab2rgb
CF = cfg.load(); PH = CF['head'].get('real') or {}; ss = pf.ss; rg = np.random.default_rng(7); S = 2048
u = np.load('uv.npz'); T, tri, W, ys, xs = u['T'], u['tri'], u['W'], u['ys'], u['xs']
B = np.load('base.npz'); lm = B['lm']; p = (B['v'][tri] * W[..., None]).sum(1); q = cfg.canon(p, np.load('base_fit.npz'))
A = np.load('v2/alb.npz'); C = A['C'].copy(); rm = A['rm'].copy() + PH.get('skin', [0, 0, 0]); hair = np.load('mask.npz')['hair'].astype(float); bm = np.load('beard.npz')['bm']; sc = np.load('beard.npz')['scalp']
m = np.zeros((S, S), bool); m[ys, xs] = 1; ix = EDT(~m, return_distances=False, return_indices=True)
def grid(a): g = np.zeros((S, S) + a.shape[1:], np.float32); g[ys, xs] = a; return g[ix[0], ix[1]]
def blur(a, s): return GF(grid(a), s)[ys, xs]
noise = lambda s: (lambda n: n / n.std())(GF(rg.normal(size=(S, S)), s))[ys, xs]
use = PH.get('use', [[0, 1.], [1, 1.], [2, 1.]]); d, w = pf.project(tri, W, T, use, PH.get('wide', 150), 1., PH.get('dark')); uh = PH.get('hair', use); dh, wh = (d, w) if uh == use else pf.project(tri, W, T, uh, PH.get('wide', 150), 1., PH.get('dark'))
if PH.get('mirror'):        # 側面照只有一邊：另一邊拍不到的地方借鏡像
    from scipy.spatial import cKDTree
    i_ = np.where((w < .6) & (np.abs(p[:, 0]) > .02) & (q[:, 1] < PH['mirror']))[0]; _, k_ = cKDTree(p[::2]).query(p[i_] * [-1, 1, 1], eps=.3, workers=4); k_ *= 2; g_ = np.zeros(len(p)); g_[i_] = np.maximum(w[k_] - w[i_], 0); D_ = d.copy(); D_[i_] = d[k_]; g_ = np.clip(blur(g_, 6), 0, 1); t_ = (g_ / np.maximum(g_ + np.clip(w, 0, 1), 1e-3))[:, None]; d = d * (1 - t_) + D_ * t_; w = np.clip(w + g_, 0, 1)
if PH.get('neck'): nk_ = ss(PH['neck'][0], PH['neck'][1], q[:, 1] - .045 * ss(.055, .02, q[:, 2]) * (q[:, 1] < .25)); w = w * nk_; wh = wh * nk_    # 肩上有腰帶、衣領時，這個高度以下不用照片
if PH.get('dark'):          # 鬍子下緣以下是脖子：照片裡下巴的影子不是鬍子，不用
    BQ = CF['beard']; tq = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2] - .030)); bq = np.interp(tq, BQ['deg'], BQ['bottom_y']); nk_ = np.where((q[:, 1] < .262) & (tq > 20), ss(bq - .010, bq - .001, q[:, 1]), 1.); w = w * nk_; wh = wh * nk_
# 膚色底：均勻膚色＋自然的紅暈（鼻、頰、耳偏紅，額偏黃）＋細顆粒
base = np.tile(rm, (len(p), 1)).astype(float); r2 = lambda c, s: np.exp(-((np.c_[np.abs(p[:, 0]), p[:, 1:]] - c) ** 2).sum(1) / s ** 2)
red = r2(lm[30], .016) + .8 * r2(np.r_[abs(lm[46, 0]), lm[30, 1], lm[46, 2]], .024); base[:, 1] += 3 * red; base[:, 0] -= 1.5 * red; base[:, 0] += .7 * noise(1.) + 1.0 * noise(7)
# 照片拍不到的地方（下巴底、頸側）：照鬍渣密度補短鬍
st = np.maximum(bm, blur(bm, 16)) * (1 - np.clip(w, 0, 1)) * (np.clip(.95 + .10 * noise(1.2), 0, 1.4) if PH.get('dark') else np.clip(.75 + .35 * noise(.8), 0, 1.4)); beard = np.array(PH.get('beard', [22, 5, 7])); base += (beard - base) * np.clip(st * PH.get('under', .8), 0, .9)[:, None]
if PH.get('strand'): sn_ = GF(rg.normal(size=(S, S)), (3.2, .8))[ys, xs]; base[:, 0] += PH['strand'] * sn_ / sn_.std() * np.clip(st, 0, 1)    # 補的鬍子加一根根的明暗，不然是一整片平塗
sc_ = np.clip(sc if sc.max() > 0 else hair, 0, 1) ** PH.get('fade', 1.); hb = blur(ss(0, .1, sc_), 36) if uh != use else 0 * w    # 靠近頭髮的皮膚只用髮型相同的照片
d = d * (1 - hb)[:, None] + dh * hb[:, None]; w = np.clip(w, 0, 1) * (1 - hb) + np.clip(wh, 0, 1) * hb; P_ = lm[np.r_[17:68]]; far = ss(.010, .026, np.min(np.stack([((p - c) ** 2).sum(1) for c in P_]), 0) ** .5) * (1 - .85 * ss(.15, .5, bm))    # 臉頰、額頭：照片裡的大塊明暗是打光，不是膚色，減輕；五官和鬍渣照留
soft = np.stack([blur(d[:, c] * w, 14) for c in range(3)], 1) / (blur(w, 14)[:, None] + 1e-3); mane = blur(ss(-16, -30, d[:, 0]) * ss(0, .3, w), 8) if PH.get('dark') else 0.; far = far * (1 - mane); d = d - soft * (far * np.maximum(PH.get('flat', .35), .85 * ss(lm[17:27, 1].max() + .004, lm[17:27, 1].max() + .016, p[:, 1])) * ss(0, .3, w))[:, None]
sk = far * (1 - ss(.02, .3, sc_)); d[:, 1:] *= (1 - .75 * sk)[:, None]; d[:, 0] *= 1 - .6 * sk * (d[:, 0] > 0)    # 臉頰側邊的白色、紫色邊光不是膚色
if PH.get('socket'):         # 眉骨投在眼窩的影子遊戲會自己打，照片裡的先減輕（眉毛、睫毛留著）
    bw_ = np.load('mask.npz')['brow']; ez = np.max([np.exp(-(((p - lm[a:a + 6].mean(0) - [0, .004, 0]) / [.021, .011, .03]) ** 2).sum(1)) for a in (36, 42)], 0); d[:, 0] -= PH['socket'] * np.minimum(blur(d[:, 0], 9), 0) * np.clip(1.3 * ez, 0, 1) * (1 - np.clip(blur(bw_, 4) * 2, 0, 1))
lips = np.exp(-((p - lm[48:60].mean(0)) ** 2 / np.array([.024, .011, .03]) ** 2).sum(1)); d[:, 1] = np.where(d[:, 1] > 0, d[:, 1] * (1 + (PH.get('lips', 1.) - 1) * lips), d[:, 1])
near = blur(w, 12)[:, None]; fill = np.stack([blur(d[:, c] * w, 12) for c in range(3)], 1) / (near + 1e-3)    # 鼻孔邊、鼻底、耳後：照片只拍到一部分，往外暈開，不留白線
out = base + (d * w[:, None] + fill * (1 - w)[:, None] * ss(.03, .35, near[:, 0])[:, None])
top = blur(ss(.02, .35, sc_), 14)    # 頭髮那一帶（含髮際線）
hc = C.copy(); wh = np.clip(wh, 0, 1)
if PH.get('hair_photo'):    # 頭髮夠長、跟皮膚分得開：拍得到的地方（含髮際線）直接用照片，頭頂和後腦用畫的
    out = out + (base + dh - out) * (top * wh)[:, None]; k = sc_ * (1 - wh)
else:                       # 剃短的頭：頭皮顏色用 hair.py 量的，疊上照片的細紋；髮際線用雜訊咬邊
    fine = np.stack([dh[:, c] - blur(dh[:, c], 14) for c in range(3)], 1); hc += (fine - .0) * wh[:, None] * .9
    k = np.clip(blur(sc_, PH.get('soft', 9)) + .13 * noise(1.6) * ss(0, .3, sc_) * ss(1, .7, sc_), 0, 1)
hc += PH.get('hair_tint', [0, 0, 0]); out = out + (hc - out) * k[:, None]
if PH.get('dark'):          # 濃鬍、黑髮：顏色收成同一種近黑的棕（減明暗時會偏藍），鬢角把頭髮和鬍子接起來
    mc = np.array(PH.get('mane', [14, 3, 4])); dkm = ss(48, 26, blur(out[:, 0], 2.5)); out[:, 1:] += (np.outer(np.clip(out[:, 0], 12, 60), mc[1:] / mc[0]) - out[:, 1:]) * dkm[:, None]; out[:, 0] -= PH.get('mane_dark', 0) * dkm; out[:, 0] = np.maximum(out[:, 0], 5 + 2 * noise(1.))
    th_ = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2] - .030)); br = blur(np.maximum(sc_, bm) * (1 - ss(.2, .6, np.load('mask.npz')['ear'])), 10) * ss(58, 73, th_ + 3 * noise(5)) * ss(100, 92, th_) * ss(.235, .25, q[:, 1]) * ss(*PH.get('burn_top', [.33, .315]), q[:, 1])
    tx = np.tile(mc * [.75, .8, .8], (len(p), 1)).astype(float); tx[:, 0] += 3 * noise(1.2) + 2 * noise(4); out += (tx - out) * np.clip(ss(.12, .85, br + .16 * noise(1.2) * ss(.03, .2, br) + .12 * noise(3.5) * ss(.05, .3, br)), 0, 1)[:, None]
    # 顴骨下面沒鬍子的地方：照片對不準會留一道黑痕，亮度拉回皮膚
    ck = ss(.30, .04, blur(np.maximum(bm, sc_), 12)) * ss(.243, .257, q[:, 1]) * ss(.302, .288, q[:, 1]) * ss(36, 43, th_) * ss(66, 60, th_); out[:, 0] += np.maximum(PH.get('cheek', 65) - blur(out[:, 0], 5), 0) * ck
    fl_ = ss(66, 52, out[:, 0]) * (1 - np.clip(lips, 0, 1)); out[:, 1:] += np.maximum(np.outer(out[:, 0], [.20, .28]) - out[:, 1:], 0) * fl_[:, None]    # 膚色到鬍子的過渡帶不能偏藍
G = grid(out); rgb = np.clip(lab2rgb(np.dstack([np.clip(G[..., 0], 2, 96), G[..., 1:]])), 0, 1)
os.makedirs('site2', exist_ok=True); sv = lambda a, n, q=94: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'site2/{n}.webp', quality=q)
sv(rgb, 'Real_face'); L = G[..., 0]; rough = np.clip(.45 + .4 * grid(np.maximum(sc_, bm * .5)), 0, 1); sv(np.dstack([rough * 0 + 1, rough, rough * 0]), 'Real_orm', 88); sv(np.repeat((.5 + (L - GF(L, 5)) / 40)[..., None], 3, 2), 'Real_bump', 88)
# 眼球：深棕虹膜、乾淨眼白、瞳孔；反光由燈光產生，不畫死
Y, X = np.mgrid[0:512, 0:512]; X = (X + .5) / 512 - .5; Y = .5 - (Y + .5) / 512; a = np.hypot(X, Y) * 3.8; ph = np.arctan2(Y, X); fib = GF(rg.normal(size=720), 1.2, mode='wrap'); fib = (fib / fib.std())[((ph + np.pi) / (2 * np.pi) * 719).astype(int)]
lin = lambda c: np.array(c) / 255.; ir = lin(PH.get('iris', [40, 23, 14])); R_ = PH.get('iris_size', .46)
E = np.tile(lin([182, 170, 164]), (512, 512, 1)) * (1 - .30 * ss(.55, 1.1, a))[..., None]; I = ir * (.75 + .5 * ss(R_, .22, a) + .10 * fib)[..., None] * (1 - .72 * ss(R_ - .10, R_, a))[..., None]
q_ = ss(R_ + .03, R_ - .02, a)[..., None]; E = E + (I - E) * q_; q_ = ss(.20, .165, a)[..., None]; E = E + (lin([7, 6, 6]) - E) * q_; E *= (1 - .45 * ss(.02, .12, Y))[..., None]; sv(E, 'EyeReal')
Image.fromarray((rgb * 255).astype(np.uint8)).resize((1000, 1000)).save('real_flat.jpg')
