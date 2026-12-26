"""讓我們的頭去貼外來的頭（Tripo 等）。在選手的工作資料夾裡跑（要先跑完 face.sh、hair.py、shape.py）：
  python fithead.py 外來.glb 標點.json [--write]
標點.json：{"yaw":0, "front":{"36":[x,y],…}, "left":{…}}，座標是 fitmesh.py view 出的圖、每格各自從左上角算的像素。
  號碼是 68 點編號：36/39/42/45 眼角、30 鼻尖、33 鼻底、48/54 嘴角、51 上唇、57 下唇、8 下巴、27 鼻樑。至少 6 點，正面要有兩眼、嘴角、下巴。
  可選：ears 耳朵的位置和大小要跟外來的多少（0～1，預設 1；形狀一律留我們的）、sym 左右平均多少（0～1）、keep_scale true＝倍率只用標點不微調。
輸出：fit_ext.npz、fit_ext.jpg（原本｜外來｜貼完，四個方向）。加 --write 才寫回 cari.npz（原檔留在 cari_photo.npz），貼圖綁在頂點上，會跟著新臉型走，不用重貼；要跟照片並排看就跑 paint.py 再 render.js。
脖子下半和切口鎖住不動，接法由 newhead.py 決定。"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fitmesh import *


def fit(work, ext, marks, quiet=False):
    J = marks if isinstance(marks, dict) else json.load(open(marks)); W = work.rstrip('/')+'/'
    B = np.load(W+'base_fit.npz'); C = np.load(W+('cari_photo.npz' if os.path.exists(W+'cari_photo.npz') else 'cari.npz')); D = np.load(W+'v2/disp.npz'); T = np.load(W+'uv.npz')['T'].astype(int); mi = np.load(W+'mirror.npy')
    bare = C['vb'].astype(float); lm = C['lmb'].astype(float); pc = B['v'].astype(float)
    th = vnormal(bare, T)*D['d'][:, None]+(D['off'] if 'off' in D.files else 0); v = bare+th                   # 外來的頭含頭髮、鬍子的厚度，所以拿我們的外表面去比
    _, ev, eT = load(ext); ev, eT = clean(ev, eT); R0 = yrot(-J.get('yaw', 0)); O = render(ev, eT, yaw=J.get('yaw', 0)); ks, P = [], []
    for view in VIEWS:
        for k, xy in J.get(view, {}).items():
            q = pick(O[view][1], xy)
            if int(k) not in ks: ks.append(int(k)); P.append(q)
    P = np.array(P); assert len(ks) >= 6, '標點至少 6 個'
    R, s, t = umeyama(P, lm[ks]); f = lambda x: s*x@R.T+t; e = np.linalg.norm(f(P)-lm[ks], axis=1)*1e3; print('標點對齊 倍率', round(s, 4), '每點差 mm', dict(zip(ks, e.round(1).tolist())))
    if np.median(e) > 9: raise SystemExit('標點差太多：檢查左右有沒有標反、yaw 對不對')
    used = np.zeros(len(v), bool); used[np.unique(T)] = 1; g = lambda k: B[k] > .5 if k in B.files else np.zeros(len(v), bool)
    hide = g('eye_sockets') | g('scleras') | g('irises') | g('mouth_sock') | g('left_eye') | g('right_eye'); ears = B['ears'].astype(float); y = pc[:, 1]+.25*np.clip(.06-pc[:, 2], 0, .09)*(pc[:, 1] < .30)
    low = ss(.125, .098, y); w = used*(1-hide)*(1-ss(0, .5, ears))*ss(.150, .176, y); face = w*(pc[:, 2] > .02)   # 下巴底到切口之間沒有目標，由平滑度自己接順
    m = vnormal(v, T); E = f(ev); sc = np.linalg.norm
    R1, s1, t1 = icp(v, m, face, Target(E, eT), scale=not J.get('keep_scale', False)); E = s1*E@R1.T+t1; Pt = s1*f(P)@R1.T+t1; print('微調 倍率', round(s1, 4), '轉', round(np.degrees(np.arccos(np.clip((np.trace(R1)-1)/2, -1, 1))), 2), '度')
    tg = Target(E, eT); k = np.array(ks); front = np.where(used & (ears < .3) & ~hide)[0]; vi = front[cKDTree(bare[front]).query(lm[k])[1]]
    out = nonrigid(v, T, tg, w, low, marks=(vi, Pt, np.full(len(k), 1.5))); d = out-v
    for sg in (-1, 1):                                                                 # 耳朵不逐點貼（會變粗、餃子耳會糊）：整隻只搬、轉、放大去對外來的耳朵，形狀留我們自己的
        I = np.where(used & (ears > .5) & (v[:, 0]*sg > 0))[0]; o_ = np.where(used & (ears <= .5) & (v[:, 0]*sg > 0))[0]; rd = cKDTree(v[I]).query(v[o_])[0]; ring = o_[rd < .008]
        A, a_, b_ = umeyama(v[ring], out[ring]); x = a_*v[I]@A.T+b_; base_ = x.copy(); mI = m[I]@A.T
        for _ in range(25*(J.get('ears', 1) > 0)):
            i, e = tg.near(x, mI); ok = e < .02
            if ok.sum() < 50: break
            ok &= e <= np.quantile(e[ok], .75); Q, q, t_ = umeyama(np.r_[x[ok], out[ring]], np.r_[tg.p[i[ok]], out[ring]], w=np.r_[np.ones(ok.sum())/ok.sum(), np.full(len(ring), .5/len(ring))]); x = q*x@Q.T+t_; mI = mI@Q.T
        x = base_+(x-base_)*J.get('ears', 1); k_ = ss(0, .010, cKDTree(v[ring]).query(v[I])[0])[:, None]; d[I] = d[I]*(1-k_)+(x-v[I])*k_
        print('耳朵', '右左'[sg > 0], '大小', round(float(np.sqrt(((x-x.mean(0))**2).sum()/((v[I]-v[I].mean(0))**2).sum())), 3), '移動 mm', round(float(np.linalg.norm(x-v[I], axis=1).mean()*1e3), 1))
    sy = J.get('sym', 0); d2 = d[mi]*[-1, 1, 1]; d = d*(1-sy/2)+d2*sy/2
    L = laplace(T, len(v)); d = d*(1-low)[:, None]
    for nm in ('left_eye', 'right_eye'):                                                                          # 眼球整顆跟著眼眶走，不變形
        eb = g(nm); c = v[eb].mean(0); rim = used & ~hide & (np.linalg.norm(v-c, axis=1) < .024); d[eb] = d[rim].mean(0)
    for nm in ('mouth_sock',): h = g(nm); r = np.where(used & ~hide)[0]; dd, ii = cKDTree(v[r]).query(v[h], k=8); a = 1/(dd+1e-4)**2; d[h] = (d[r[ii]]*a[..., None]).sum(1)/a.sum(1, keepdims=True)
    new = v+d; i, e = tg.near(new, vnormal(new, T)); r = tg.p[i]-new; e = np.abs((r*tg.n[i]).sum(1)); ok = (w > .5) & np.isfinite(e); rep = dict(中位=float(np.median(e[ok])*1e3), 九成=float(np.quantile(e[ok], .9)*1e3), 最大移動=float(np.linalg.norm(d, axis=1).max()*1e3), 翻面=flips(v, new, T), 鎖住的點移動=float(np.linalg.norm(d[low > .99], axis=1).max()*1e3), 標點=dict(zip(map(str, ks), (np.linalg.norm(new[vi]-Pt, axis=1)*1e3).round(1).tolist())))
    print('貼完離外來表面 mm', {k: v if isinstance(v, (dict, int)) else round(v, 2) for k, v in rep.items()})
    return dict(v=v, new=new, d=d, T=T, E=E, eT=eT, vi=vi, low=low, w=w, rep=rep, C=C, base=B)


if __name__ == '__main__':
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    from PIL import Image
    o = fit('.', sys.argv[1], sys.argv[2]); W0 = o['T'][(o['base']['v'][o['T']][:, :, 1] > .10).all(1)]; rows = []
    lo, hi = o['v'][np.unique(W0)].min(0), o['v'][np.unique(W0)].max(0); eT = o['eT'][(o['E'][o['eT']][:, :, 1] > lo[1]).all(1)]
    for v, T in ((o['v'], W0), (o['E'], eT), (o['new'], W0)):
        im = render(v, T, 600, n=2_000_000); rows.append(np.hstack([im[k][0] for k in ('front', 'left', 'right', 'back')]))
    Image.fromarray(np.vstack(rows)).save('fit_ext.jpg', quality=90); np.savez('fit_ext.npz', d=o['d'], new=o['new'])
    if '--write' in sys.argv:
        if not os.path.exists('cari_photo.npz'): os.replace('cari.npz', 'cari_photo.npz')
        C = dict(np.load('cari_photo.npz')); lmd = o['d'][cKDTree(o['v']-0).query(C['lmb'])[1]]
        for k in C: C[k] = C[k]+(o['d'] if k.startswith('v') else lmd)
        np.savez('cari.npz', **C); print('已寫入 cari.npz（照片版留在 cari_photo.npz）')
