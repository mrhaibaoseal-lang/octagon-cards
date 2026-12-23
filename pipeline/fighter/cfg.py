# 每位選手一份設定檔。用法：FIGHTER=makhachev，在工作資料夾執行各腳本
import json, os, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent

def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out

def check(user, base, path=''):
    for k, v in user.items():
        if k not in base: raise SystemExit(f'設定檔有不認得的欄位：{path}{k}')
        if isinstance(base[k], dict): check(v, base[k], f'{path}{k}.')

def load(name=None):
    p = pathlib.Path(os.environ.get('FIGHTER_CFG') or HERE / 'configs' / f"{name or os.environ['FIGHTER']}.json")
    base = json.loads((HERE / 'configs/defaults.json').read_text()); user = json.loads(p.read_text())
    check(user, base); return merge(base, user)

# Makhachev 的五官位置（公尺）：設定檔裡所有高度與寬度都以他為尺
REF = json.loads((HERE / 'configs/ref_landmarks.json').read_text())
def marks(b):
    lm, v = b['lm'], b['v']
    return dict(y=[lm[8,1], lm[57,1], lm[33,1], lm[36:48,1].mean(), lm[24,1], v[:,1].max()],
                x=[float(np.ptp(lm[[0,16],0]) / 2)], z=[lm[[0,16],2].mean(), lm[30,2]])

def canon(p, b):
    "把這位選手的座標換算到基準臉：下巴、嘴、鼻、眼、眉、頭頂各自對齊"
    m = marks(b); q = np.array(p, float)
    def warp(x, src, dst):
        src, dst = np.asarray(src, float), np.asarray(dst, float)
        d = np.interp(x, src, dst - src)          # 位移內插；兩端外側沿用端點的位移
        return x + d
    q[:,1] = warp(q[:,1], m['y'], REF['y']); q[:,2] = warp(q[:,2], m['z'], REF['z'])
    q[:,0] = q[:,0] * (REF['x'][0] / m['x'][0]); return q


def mouth(p, lm, CF):
    """嘴巴座標：u＝離中線多遠（1＝嘴角），q＝高度（0＝唇峰，1＝鼻子底），s＝離唇縫多遠（以半個嘴寬為單位）。照片上量到的比例直接能用"""
    hw = (lm[54, 0] - lm[48, 0]) / 2; cx = (lm[54, 0] + lm[48, 0]) / 2; seam = (lm[62, 1] + lm[66, 1]) / 2
    u = np.abs(p[:, 0] - cx) / hw; line = seam + (lm[[48, 54], 1].mean() - seam) * np.clip(u, 0, 1.2) ** 2
    s = (p[:, 1] - line) / hw; pk = seam + (CF['head']['lip_shape'] or [.3])[0] * hw
    return u, (p[:, 1] - pk) / (lm[33, 1] - pk), s
