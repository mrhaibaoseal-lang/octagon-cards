# 同鏡頭放大對照：python close.py 輸出.jpg [前綴]。左照片、中模型、右各半疊合；上排照片 1、下排照片 0
import sys; from PIL import Image
pre = sys.argv[2] if len(sys.argv) > 2 else 'k'; b = (150, 170, 620, 800); s = (705, 945); S = Image.new('RGB', (s[0] * 3, s[1] * 2))
for r, k in enumerate((1, 0)):
    p, c = Image.open(f'set/{k}.png').convert('RGB'), Image.open(f'{pre}c{k}.png').convert('RGB')
    for i, im in enumerate((p, c, Image.blend(p, c, .5))): S.paste(im.crop(b).resize(s, Image.LANCZOS), (i * s[0], r * s[1]))
S.save(sys.argv[1], quality=90)
