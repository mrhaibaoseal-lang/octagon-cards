# 沒有去背的照片（jpg）先去背：raw/cut/檔名.png。設定檔 photos 第 5 格可寫 [x0, x1]，範圍外的人一律去掉（對峙照用）
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cfg
import numpy as np
from PIL import Image
from rembg import new_session, remove
S = new_session('isnet-general-use'); os.makedirs('raw/cut', exist_ok=True)
for f, cx, y0, y1, *lim in cfg.load()['photos']:
    im = Image.open('raw/' + f)
    if im.mode == 'RGBA': continue
    im = im.convert('RGB'); h = (y1 - y0) / .57; box = [max(0, int(cx - h * .6)), max(0, int(y0 - .25 * h)), min(im.width, int(cx + h * .6)), min(im.height, int(y0 + h * .85))]
    m = np.asarray(remove(im.crop(box), session=S, only_mask=True)); a = np.zeros((im.height, im.width), np.uint8); a[box[1]:box[3], box[0]:box[2]] = m
    if lim: a[:, :lim[0][0]] = 0; a[:, lim[0][1]:] = 0
    im.putalpha(Image.fromarray(a)); im.save(f'raw/cut/{os.path.splitext(f)[0]}.png')
