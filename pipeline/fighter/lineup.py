# 認人測試出題：python lineup.py 本人的去背照 其他人1 其他人2 … --out 資料夾
# 產生 A.jpg… 與 answer.txt。把 model.jpg 和 A.jpg… 交給不知道名字的看圖者，問「哪一張最像」，選中本人才算過
import argparse, pathlib, secrets
import numpy as np
from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('target'); a.add_argument('others', nargs='+'); a.add_argument('--out', required=True); a = a.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
def head(f):                                       # 去背照：從頭頂往下取頭部，灰底、同樣大小
    im = Image.open(f).convert('RGBA'); m = np.asarray(im)[..., 3] > 128; ys = np.where(m.sum(1) > 3)[0]; top = ys[0]
    w = max(np.ptp(np.where(m[top + d])[0]) for d in range(5, max(8, int(im.width * .16)))); xs = np.where(m[top + w // 2])[0]; cx = (xs[0] + xs[-1]) // 2; h = int(w * 1.55)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im); t = top - int(.08 * h); s = int(h * .55)
    return bg.convert('RGB').crop((cx - s, t, cx + s, t + int(h * 1.12))).resize((480, 489), Image.LANCZOS)
fs = [a.target, *a.others]; order = sorted(range(len(fs)), key=lambda _: secrets.randbits(32))
for c, i in zip('ABCDEFGHIJKL', order): head(fs[i]).save(out / f'{c}.jpg', quality=92)
(out.parent / f'{out.name}_answer.txt').write_text('ABCDEFGHIJKL'[order.index(0)])
