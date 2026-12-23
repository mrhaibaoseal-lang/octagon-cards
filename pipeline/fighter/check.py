# 交圖前檢查：同一個鏡頭下跟照片比。python check.py [前綴]，先跑 render.js … cam。有 ✗ 就不能交
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cfg; CF = cfg.load()
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as GF, binary_opening as BO, label
from skimage.color import rgb2lab
pre = sys.argv[1] if len(sys.argv) > 1 else 'k'
R = []
def rule(name, val, lim, unit):          # lim=None：只給數字參考，不擋
    R.append(dict(name=name, value=round(float(val), 2), limit=lim, unit=unit, ok=lim is None or bool(abs(val) <= lim)))
K = np.load('cari.npz'); lm3 = K['lmb']; pose = json.load(open('view/pose.json'))
def proj(k):
    M = np.array(pose[str(k)]).reshape(4, 4).T; q = (np.c_[lm3, np.ones(68)] @ M.T)[:, :3]
    return np.c_[384 + 5760 * q[:, 0] / -q[:, 2], 480 - 5760 * q[:, 1] / -q[:, 2]]
def edges(m, rows):
    out = []
    for y in rows:
        x = np.where(m[y])[0]; out.append((x[0], x[-1]) if len(x) else (np.nan, np.nan))
    return np.array(out, float)
bg = np.array([0x2a, 0x22, 0x44])
for k in (0, 1):
    ph = Image.open(f'v2/p{k}.png').resize((768, 960), Image.LANCZOS); a = np.asarray(ph).astype(float); mp = a[..., 3] > 128
    lp = rgb2lab(np.where(mp[..., None], a[..., :3], 128) / 255.)[..., 0]
    r = np.asarray(Image.open(f'{pre}c{k}.png').convert('RGB')).astype(float); mr = np.abs(r - bg).sum(2) > 14; mr = BO(mr, iterations=1)
    lr = rgb2lab(r / 255.)[..., 0]; q = proj(k); brow = int(q[[19, 24], 1].mean()); chin = int(q[8, 1]); face = np.ptp(q[[0, 16], 0])
    tp, tr = np.where(mp.any(1))[0][0], np.where(mr.any(1))[0][0]; hk = k in CF['check']['hair_photos']      # 髮型跟這次要做的不同的照片只列參考
    rule(f'照片{k} 頭頂高度差', (tr - tp) / face * 100, 4 if hk else None, '% 臉寬')
    rows = np.arange(max(tp, tr) + int(.12 * face), brow - 4); d = edges(mr, rows) - edges(mp, rows)
    rule(f'照片{k} 眉上頭寬差（髮量）', np.nanmean(d[:, 1] - d[:, 0]) / face * 100, 6 if hk else None, '% 臉寬')
    if k == 0:
        # 只看打亮的那半臉（畫面左側），陰影側的暗色不是鬍子。臉頰膚色與下巴鬍子的中間值＝毛髮界線
        mo = q[48:68]; cx = q[33, 0]; pt = lambda L, c, r=8: np.median(L[int(c[1])-r:int(c[1])+r, int(c[0])-r:int(c[0])+r]); ck = q[[2, 31]].mean(0)
        def dark(L):
            sk = pt(L, ck); return np.clip((sk - GF(L, 2)) / max(sk - 18, 1), 0, 1)
        dp, dr = dark(lp), dark(lr)
        def cover(m, y0, y1, x0, x1): return m[int(y0):int(y1), int(x0):int(x1)].mean() * 100
        box = (q[33, 1] + 14, mo[:, 1].min() - 6, mo[:, 0].min() + 8, cx); d_ = cover(dr, *box) - cover(dp, *box); rule('人中鬍子濃度差', max(d_, 0) if CF['head']['photo'] else d_, 15, '個百分點')   # 用照片細節時只擋太濃，淡是照片本身的樣子
        box = (mo[:, 1].mean(), chin, q[5, 0], cx); rule('下半臉鬍子濃度差', cover(dr, *box) - cover(dp, *box), 15, '個百分點')   # 抓得到太滿、下巴太尖；抓不到太稀
        con = []
        def line(L):                                  # 額頭膚色與頭頂髮色的中間值＝髮線
            c = int(q[27, 0]); ys = []; top = tp + int(.10 * face); L = GF(L, 2)
            for x in range(c - int(.18 * face), c + int(.18 * face), 3):
                col = L[top:brow - 14, x]; hi_, lo_ = np.percentile(col[-25:], 50), np.percentile(col[:12], 50); mid = (hi_ + lo_) / 2; con.append(hi_ - lo_)
                ys.append(top + np.where(col < mid)[0].max() if (col < mid).any() else top)
            return np.median(ys)
        dl = (line(lr) - line(lp)) / face * 100; n_ = len(con) // 2
        rule('額頭髮線高度差', dl, 7 if min(np.median(con[:n_]), np.median(con[n_:])) > 20 else None, '% 臉寬')      # 光頭、髮根跟膚色太接近時量不準，改看 close.jpg 疊圖
e0, e1 = lm3[36:42], lm3[[45, 44, 43, 42, 47, 46]] * [-1, 1, 1]
rule('兩眼高低差', (e0[:, 1].mean() - e1[:, 1].mean()) * 1e3, .4, 'mm'); e0, e1 = e0 - e0.mean(0), e1 - e1.mean(0)
rule('大小眼', np.sqrt(((e0 - e1)[:, :2] ** 2).sum(1).mean()) * 1e3, .2, 'mm')
# 頭型、眼皮、五官比例（2026-12-23 使用者一眼看出、認人測試卻沒抓到的三件事）：每個角度跟照片比
on = CF['shape']['on']; BF = np.load('base_fit.npz'); lf = BF['lm']
if on:
    import shape
    rule('頭頂正中央凹陷（正常的頭中間最高）', max(0, shape.dent(K['vb'])), .3 if on else None, 'mm')
    for nm, (md, p90) in shape.table(K['vb']).items():
        sk = '後腦' in nm; rule(f'{nm} 偏大偏小', md * -1, 2.5, 'mm'); rule(f'{nm} 最差的一成', p90, 4 if sk else 6, 'mm')
rule('上唇鬍和嘴唇沒照照片量（beard.stache、head.lip_shape，1＝漏了）', int(not (CF['head']['photo'] or (CF['beard']['stache'] and CF['head']['lip_shape']))), 0.5 if on else None, '')      # 用預設會變成一條平的橫帶，2026-12-23 使用者挑出來的
VL = np.load('v3/lids.npz')['v']; near = (np.minimum(*[np.linalg.norm(K['vb'] - lm3[s].mean(0), axis=1) for s in (slice(36, 42), slice(42, 48))]) < .03)
rule('上眼皮往下推多少（太多會像腫起來）', np.linalg.norm(VL - K['vb'], axis=1)[near].max() * 1e3, 1.6 if on else None, 'mm')
dist = lambda l, a, b: np.linalg.norm(l[a] - l[b]) / np.linalg.norm(l[0] - l[16])
for nm, a, b in (('兩眼間距', 39, 42), ('鼻寬', 31, 35), ('嘴寬', 48, 54), ('眉到眼', 19, 37), ('鼻長', 27, 33), ('嘴到下巴', 57, 8)): rule(f'{nm}比例差', (dist(lm3, a, b) / dist(lf, a, b) - 1) * 100, 6 if on else None, '%')
# 額頭接縫：膚色區內大範圍明暗的突變
u = np.load('uv.npz'); M = np.load('mask.npz'); b = np.load('base.npz'); y = M['p'][:, 1]; lm = b['lm']; A = np.load('v2/alb.npz')['C'][:, 0]
sel = (y > lm[24, 1] + .008) & (M['hair'] < .02) & (M['brow'] < .02) & (np.abs(M['p'][:, 0]) < .045) & (M['p'][:, 2] > .05)
g = np.zeros((2048, 2048)); w = np.zeros((2048, 2048)); g[u['ys'], u['xs']] = A * sel; w[u['ys'], u['xs']] = sel; s = GF(g, 4) / np.maximum(GF(w, 4), 1e-3); inner = GF(w, 6) > .98
gy, gx = np.gradient(s); rule('額頭接縫（最大明暗突變）', np.percentile(np.hypot(gx, gy)[inner], 99.8), .6, 'L/像素')
json.dump(R, open(f'{pre}check.json', 'w'), ensure_ascii=False, indent=1)
for r in R: print('·' if r['limit'] is None else '✓' if r['ok'] else '✗', r['name'], r['value'], r['unit'], '（參考）' if r['limit'] is None else f"（上限 {r['limit']}）")
sys.exit(0 if all(r['ok'] for r in R) else 1)
