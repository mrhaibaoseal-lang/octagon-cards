# 照設定檔的 photos（檔名、頭中心 x、頭頂 y、下巴 y）裁成同尺寸：set/k.png 推臉型用，v2/pk.png 是兩倍大、保留去背的版本
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cfg
from PIL import Image
L = cfg.load()['photos']; os.makedirs('set', exist_ok=True); os.makedirs('v2', exist_ok=True)
if len(L) != 6: raise SystemExit(f'photos 要剛好 6 張（正面 2、微側、四分之三 2、全側），現在 {len(L)} 張')
S = Image.new('RGB', (1152, 960))
for k, (f, cx, y0, y1, *_) in enumerate(L):
    cut = f'raw/cut/{os.path.splitext(f)[0]}.png'; im = Image.open(cut if os.path.exists(cut) else 'raw/' + f).convert('RGBA'); h = (y1 - y0) / .57; w = h * .8; at = (round(-(cx - w / 2)), round(-(y0 - .22 * h))); size = (round(w), round(h))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    c = Image.new('RGB', size, (128, 128, 128)); c.paste(bg.convert('RGB'), at); c = c.resize((768, 960), Image.LANCZOS); c.save(f'set/{k}.png'); S.paste(c.resize((384, 480)), ((k % 3) * 384, (k // 3) * 480))
    c = Image.new('RGBA', size, (0, 0, 0, 0)); c.paste(im, at); c.resize((1536, 1920), Image.LANCZOS).save(f'v2/p{k}.png')
S.save('set.jpg', quality=88)
