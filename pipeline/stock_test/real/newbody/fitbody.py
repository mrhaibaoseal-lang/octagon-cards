"""讓標準身體去貼外來的身體（Tripo 等）。只寫新的測試檔，標準身體的原檔不動。
  python fitbody.py 外來.glb 標點.json 網頁資料夾 輸出資料夾 [--k m] [--tex 2048] [--strength 1]
網頁資料夾要有 nb_<k>.json／.bin；輸出資料夾寫出 nb_<k>.*（骨架、權重、UV、面都相同，只換位置和法線）、fit_body.jpg（擺成外來姿勢的原本｜外來｜貼完）、
  report.json（各段骨頭比例、誤差）。--tex 另外把外來的皮膚顏色和立體細節轉到我們的 UV：ext_Body.webp、ext_BodyN.webp。
標點.json：{"yaw":0,"front":{"neck":[x,y],"LA":…}}，座標從 pipeline/fighter/fitmesh.py view 的正面那格左上角算。
  neck 脖子根，LA/RA 肩關節，LE/RE 手肘，LW/RW 手腕，LH/RH 髖關節，LK/RK 膝蓋，LF/RF 腳踝；L＝他本人的左邊（正面圖的右邊）。前後深度自動取前後表面的中間。
手掌、腳掌、短褲底下、脖子切口鎖住不動：手套、短褲、頭的接法都沿用標準身體。骨頭長度也沿用我們的，外來的比例只寫進 report.json，要改比例走 body.json。"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../../../fighter']
from fitmesh import *
LIMB = [('LeftArm', 'LA', 'LeftForeArm', 'LE'), ('LeftForeArm', 'LE', 'LeftHand', 'LW'), ('RightArm', 'RA', 'RightForeArm', 'RE'), ('RightForeArm', 'RE', 'RightHand', 'RW'),
        ('LeftUpLeg', 'LH', 'LeftLeg', 'LK'), ('LeftLeg', 'LK', 'LeftFoot', 'LF'), ('RightUpLeg', 'RH', 'RightLeg', 'RK'), ('RightLeg', 'RK', 'RightFoot', 'RF')]
JN = dict(neck='Neck', LA='LeftArm', RA='RightArm', LE='LeftForeArm', RE='RightForeArm', LW='LeftHand', RW='RightHand', LH='LeftUpLeg', RH='RightUpLeg', LK='LeftLeg', RK='RightLeg', LF='LeftFoot', RF='RightFoot')


class NB:
    """網頁用的身體檔：讀、換掉位置和法線、另存"""
    def __init__(s, d, k):
        s.k = k; s.ix = json.load(open(f'{d}/nb_{k}.json')); s.raw = bytearray(open(f'{d}/nb_{k}.bin', 'rb').read()); r = lambda q, t, c: np.frombuffer(bytes(s.raw), t, s.ix[q][1], s.ix[q][0]).reshape(-1, c)
        s.p = r('p', '<f4', 3).astype(float); s.n = r('n', '<f4', 3).astype(float); s.u = r('u', '<f4', 2).astype(float); s.w = r('w', '<f4', 4).astype(float); s.j = r('j', '<u1', 4).astype(int); s.T = r('i', '<u2', 3).astype(int)
        s.J = {n: np.linalg.inv(np.array(m).reshape(4, 4).T)[:3, 3] for n, m in zip(s.ix['bones'], s.ix['inv'])}; s.w /= s.w.sum(1, keepdims=True)
    def save(s, d, p, n):
        for q, a in (('p', p), ('n', n)): b = a.astype('<f4').tobytes(); s.raw[s.ix[q][0]:s.ix[q][0]+len(b)] = b
        open(f'{d}/nb_{s.k}.bin', 'wb').write(s.raw); json.dump(s.ix, open(f'{d}/nb_{s.k}.json', 'w'), separators=(',', ':'))


def turn(a, b):
    """把方向 a 轉到 b 的最短旋轉"""
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)


def pose(nb, X):
    """每根骨頭的仿射矩陣：關節搬到外來的位置，沿骨頭方向伸縮，粗細不變"""
    G = {n: np.eye(4) for n in nb.ix['bones']}; ratio = {}
    def aff(a, xa, R, k, d): S = np.eye(3)+(k-1)*np.outer(d, d); A = np.eye(4); A[:3, :3] = R@S; A[:3, 3] = xa-A[:3, :3]@a; return A
    hip = (nb.J['LeftUpLeg']+nb.J['RightUpLeg'])/2; xh = (X['LH']+X['RH'])/2; nk = nb.J['Neck']; d = nk-hip; L = np.linalg.norm(d); D = X['neck']-xh; trunk = aff(hip, xh, turn(d, D), np.linalg.norm(D)/L, d/L); ratio['軀幹'] = np.linalg.norm(D)/L
    for n in G: G[n] = trunk
    for a, xa, b, xb in LIMB:
        d = nb.J[b]-nb.J[a]; L = np.linalg.norm(d); D = X[xb]-X[xa]; ratio[a] = np.linalg.norm(D)/L; G[a] = aff(nb.J[a], X[xa], turn(d, D), ratio[a], d/L)
    for s in ('Left', 'Right'):                                                       # 手掌、腳掌跟著上一節轉，不伸縮；鎖骨跟肩膀走
        q = s[0]; a = f'{s}ForeArm'; R = turn(nb.J[f'{s}Hand']-nb.J[a], X[q+'W']-X[q+'E']); H = aff(nb.J[f'{s}Hand'], X[q+'W'], R, 1, np.ones(3))
        for n in G:
            if n.startswith(s+'Hand'): G[n] = H
        for n in (f'{s}Foot', f'{s}ToeBase'): G[n] = aff(nb.J[f'{s}Foot'], X[q+'F'], np.eye(3), 1, np.ones(3))
        c = f'{s}Shoulder'; x0 = trunk[:3, :3]@nb.J[c]+trunk[:3, 3]; d = nb.J[f'{s}Arm']-nb.J[c]; D = X[q+'A']-x0; G[c] = aff(nb.J[c], x0, turn(d, D), np.linalg.norm(D)/np.linalg.norm(d), d/np.linalg.norm(d)); ratio[c] = np.linalg.norm(D)/np.linalg.norm(d)
    help_ = [G[f'{s}Shoulder']*(1-t)+G[f'{s}Arm']*t for s in ('Left', 'Right') for t in (.25, .5, .75)]      # 網頁載入時才加的肩膀輔助骨（編號接在 52 根後面），介於鎖骨和上臂之間
    return np.array([G[n] for n in nb.ix['bones']]+help_), ratio


def fit(nb, ext, marks, strength=1.):
    mesh, ev0, eT0 = load(ext); ev, eT = clean(ev0, eT0); yaw = marks.get('yaw', 0); O = render(ev, eT, yaw=yaw); N = O['front'][1].shape[0]; M = marks['front']; miss = set(JN)-set(M); assert not miss, ('少標', miss)
    P = {k: (pick(O['front'][1], xy)+pick(O['back'][1], (N-xy[0], xy[1])))/2 for k, xy in M.items()}; R = yrot(-yaw); up = lambda q: ((q['neck']-(q['LF']+q['RF'])/2)[1])
    s = up({k: nb.J[n] for k, n in JN.items()})/up(P); X = {k: s*R@v for k, v in P.items()}; t = (nb.J['LeftUpLeg']+nb.J['RightUpLeg'])/2-(X['LH']+X['RH'])/2; X = {k: v+t for k, v in X.items()}; E = s*ev@R.T+t
    if X['LA'][0] < X['RA'][0]: raise SystemExit('左右標反了：L 是他本人的左邊，在正面圖的右邊')
    own = render(nb.p, nb.T, n=1_500_000); c = (nb.p.min(0)+nb.p.max(0))/2; n0 = own['front'][1].shape[0]; z = np.ptp(nb.p, axis=0); k_ = n0*.92/max(np.linalg.norm(z[[0, 2]]), z[1])   # 關節不一定在厚度正中間：量我們自己偏多少，一樣偏過去
    for q in ('neck', 'LA', 'RA', 'LH', 'RH', 'LK', 'RK', 'LF', 'RF'):
        j = nb.J[JN[q]]; x, y = n0/2+k_*(j[0]-c[0]), n0/2-k_*(j[1]-c[1])
        try: X[q][2] += j[2]-(pick(own['front'][1], (x, y))[2]+pick(own['back'][1], (n0-x, y))[2])/2
        except SystemExit: pass
    G, ratio = pose(nb, X); _, wd = weld(nb.p, 1e-5); idx = np.unique(wd, return_index=True)[1]; W = wd[nb.T]; W = W[(W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 2] != W[:, 0])]
    p0 = nb.p[idx]; A = np.einsum('ij,ijkl->ikl', nb.w[idx], G[nb.j[idx]]); v = np.einsum('ijk,ik->ij', A[:, :3, :3], p0)+A[:, :3, 3]
    B = nb.ix['bones']+['LeftArm']*3+['RightArm']*3; part = lambda f: (nb.w[idx]*np.isin(nb.j[idx], [i for i, n in enumerate(B) if f(n)])).sum(1); y = p0[:, 1]; hand = part(lambda n: 'Hand' in n); foot = part(lambda n: 'Foot' in n or 'Toe' in n); arm = part(lambda n: 'Arm' in n or 'Hand' in n)
    neck = nb.J['Neck'][1]; short = ss(.62, .70, y)*ss(1.05, .99, y)*(1-np.clip(arm*2, 0, 1)); lock = np.maximum.reduce([ss(.15, .6, hand), ss(.10, .05, y), short, ss(neck-.035, neck-.005, y)*(np.abs(p0[:, 0]) < .12)])
    w = (1-lock)*(1-ss(neck-.15, neck-.07, y)*ss(.20, .13, np.abs(p0[:, 0])))*(1-(1-np.clip(arm*2, 0, 1))*ss(1.17, 1.06, y)*ss(.66, .8, y))*(1-ss(.60, .68, y)*(y < .8))*(1-ss(.0, .15, hand))*ss(.11, .24, y)   # 鎖住的地方旁邊留一段只靠平滑度接過去，不然會折出一圈
    tg = Target(E, eT); L = laplace(W, len(v))
    for turn_ in range(3):                                                             # 腋下、膝窩會抓錯面：貼完有折到或拉太開的地方就不信外來表面，附近幾圈改靠平滑度，再貼一次
        new = nonrigid(v, W, tg, w, lock, steps=((400, .10), (120, .07), (40, .05), (12, .035), (4, .025), (1.2, .018)), verbose=False); f0, f1 = (np.cross(x[W[:, 1]]-x[W[:, 0]], x[W[:, 2]]-x[W[:, 0]]) for x in (v, new)); a0, a1 = np.linalg.norm(f0, axis=1), np.linalg.norm(f1, axis=1)
        bad = ((f0*f1).sum(1) < .3*a0*a1) | (a1 > 5*a0) | (a1 < .12*a0); b = np.zeros(len(v)); b[W[bad & (a0 > 1e-8)]] = 1
        if b.sum() < 12: break
        for _ in range(4): b = np.minimum(1, b+(sp.identity(len(v))-L)@b*1.0)
        w = w*(1-np.clip(b*1.5, 0, 1)); print(f'  第 {turn_+1} 次：{int(bad.sum())} 個面折到，附近改靠平滑度')
    d = (new-v)*(1-lock)[:, None]*strength; new = v+d
    q0 = p0+np.einsum('ijk,ik->ij', np.linalg.inv(A[:, :3, :3]), d); m0, m1 = vnormal(p0, W), vnormal(q0, W); n2 = nb.n+(m1-m0)[wd]; n2 /= np.linalg.norm(n2, axis=1, keepdims=True); p2 = nb.p+(q0-p0)[wd]
    i, e = tg.near(new, vnormal(new, W)); e = np.abs(((tg.p[i]-new)*tg.n[i]).sum(1)); ok = (w > .8) & np.isfinite(e)
    rep = dict(骨頭長度倍率={k: round(float(v), 3) for k, v in ratio.items()}, 離外來表面mm=dict(中位=round(float(np.median(e[ok])*1e3), 2), 九成=round(float(np.quantile(e[ok], .9)*1e3), 2)), 最大移動mm=round(float(np.linalg.norm(q0-p0, axis=1).max()*1e3), 1), 鎖住的點移動mm=round(float(np.linalg.norm((q0-p0)[lock > .99], axis=1).max()*1e3), 4), 翻面=flips(p0, q0, W))
    print(json.dumps(rep, ensure_ascii=False)); return dict(p=p2, n=n2, rep=rep, v=v, new=new, W=W, E=E, eT=eT, wd=wd, lock=lock, mesh=mesh, A=A, s=s, R=R, t=t, raw=(ev0, eT0))


def bake(nb, o, R, far=.02):
    """外來的皮膚顏色和立體細節 → 我們的 UV（貼圖第一列＝v 0，跟網頁的貼圖一致）。
    立體細節＝外來表面法線（含它的法線貼圖）相對我們平滑法線的差，存成切線空間法線圖。外來表面離太遠的像素不取，顏色從旁邊補、法線填平"""
    from scipy import ndimage as nd
    wd = o['wd']; nw = vnormal(o['new'], o['W'])[wd]; X, hit = raster(nb.T, nb.u, np.c_[o['new'][wd], nw], R); P = X[..., :3]; N = X[..., 3:]/np.linalg.norm(X[..., 3:], axis=-1, keepdims=True).clip(1e-9)
    ev, eT = o['raw']; E = o['s']*ev@o['R'].T+o['t']; tg = Target(E, eT, 2_500_000); i, d = tg.near(P[hit], N[hit]); t, b, en = tg.t[i], tg.b[i], tg.n[i]; good = np.isfinite(d) & (d < far)
    vis = getattr(o['mesh'], 'visual', None); uv = getattr(vis, 'uv', None); mat = getattr(vis, 'material', None); col = getattr(mat, 'baseColorTexture', None) or getattr(mat, 'image', None); nm = getattr(mat, 'normalTexture', None); out = {}
    def look(im):
        a = np.asarray(im.convert('RGB'), np.float32); h, w = a.shape[:2]; st = (np.asarray(uv)[eT[t]]*b[..., None]).sum(1); c = np.array([(1-st[:, 1]) % 1*h-.5, st[:, 0] % 1*w-.5]); return np.stack([nd.map_coordinates(a[..., k], c, order=1, mode='grid-wrap') for k in range(3)], 1)
    if uv is not None and nm is not None:
        a = look(nm)/127.5-1; e1, e2 = E[eT[t, 1]]-E[eT[t, 0]], E[eT[t, 2]]-E[eT[t, 0]]; U = np.asarray(uv)[eT[t]]; a1, a2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; det = a1[:, 0]*a2[:, 1]-a2[:, 0]*a1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]
        tx = (e1*a2[:, 1:]-e2*a1[:, 1:])/det; tx -= en*(tx*en).sum(1, keepdims=True); tx /= np.linalg.norm(tx, axis=1, keepdims=True).clip(1e-12); by = np.cross(en, tx)*np.sign(det); en = tx*a[:, :1]+by*a[:, 1:2]+en*a[:, 2:]; en /= np.linalg.norm(en, axis=1, keepdims=True).clip(1e-12)
    if uv is not None and col is not None:
        c = np.zeros((R, R, 3), np.float32); k = np.zeros((R, R), bool); k[hit] = good; c[hit] = look(col); c = c[tuple(nd.distance_transform_edt(~k, return_distances=False, return_indices=True))]; out['Body'] = c.clip(0, 255).astype('u1')
    Pu, Pv = np.gradient(P, axis=1), np.gradient(P, axis=0); Gu, Gv = np.cross(Pv, N), np.cross(N, Pu); D = np.sign((Pu*Gu).sum(-1, keepdims=True)); Gu = Gu*D/np.linalg.norm(Gu, axis=-1, keepdims=True).clip(1e-15); Gv = Gv*D/np.linalg.norm(Gv, axis=-1, keepdims=True).clip(1e-15)
    q = np.stack([(en*Gu[hit]).sum(1), (en*Gv[hit]).sum(1), (en*N[hit]).sum(1).clip(.25)], 1); edge = nd.binary_erosion(hit, iterations=2)[hit]; q[~(good & edge)] = [0, 0, 1]; q /= np.linalg.norm(q, axis=1, keepdims=True); im = np.zeros((R, R, 3), np.float32); im[..., 2] = 1; im[hit] = q; out['BodyN'] = ((im*.5+.5)*255).round().astype('u1')
    print('皮膚：取到', round(float(good.mean()*100), 1), '% 的像素；', '有' if 'Body' in out else '外來模型沒有', '顏色貼圖，', '有' if nm is not None else '沒有', '法線貼圖'); return out


if __name__ == '__main__':
    import argparse; from PIL import Image
    if len(sys.argv) < 5: raise SystemExit(__doc__)
    A = argparse.ArgumentParser(); [A.add_argument(x) for x in ('ext', 'marks', 'site', 'out')]; A.add_argument('--k', default='m'); A.add_argument('--tex', type=int, default=0); A.add_argument('--strength', type=float, default=1.); a = A.parse_args()
    if os.path.realpath(a.site) == os.path.realpath(a.out): raise SystemExit('輸出資料夾不能跟原檔同一個')
    os.makedirs(a.out, exist_ok=True); nb = NB(a.site, a.k); o = fit(nb, a.ext, json.load(open(a.marks)), a.strength); nb.save(a.out, o['p'], o['n']); json.dump(o['rep'], open(a.out+'/report.json', 'w'), ensure_ascii=False, indent=1)
    rows = []
    for v, T in ((o['v'], o['W']), (o['E'], o['eT']), (o['new'], o['W'])): im = render(v, T, 700, n=2_000_000); rows.append(np.hstack([im[k][0][:, 110:590] for k in ('front', 'left', 'back')]))
    Image.fromarray(np.hstack(rows)).save(a.out+'/fit_body.jpg', quality=90)
    if a.tex:
        for k, im in bake(nb, o, a.tex).items(): Image.fromarray(im).save(f'{a.out}/ext_{k}.webp', quality=92)
