# 給人看的總圖：python sheet.py 輸出.jpg。上排照片、下排模型，最右邊是遊戲裡的大小（畫面 844×390，頭約 44 px 高）再放大 4 倍
import sys; from PIL import Image
W, H = 480, 576; S = Image.new('RGB', (W * 4 + 300, H * 2), (20, 20, 22))
for i, k in enumerate((1, 2, 5, 3)): S.paste(Image.open(f'set/{k}.png').convert('RGB').crop((48, 60, 720, 866)).resize((W, H), Image.LANCZOS), (i * W, 0))
for i in range(4): S.paste(Image.open(f'k{i}.jpg').resize((W, H), Image.LANCZOS), (i * W, H))
for y, f in ((60, 'set/3.png'), (H + 60, 'k2.jpg')):
    im = Image.open(f).convert('RGB'); s = 75 / im.height; S.paste(im.resize((round(im.width * s), 75), Image.LANCZOS).resize((round(im.width * s) * 4, 300), Image.NEAREST), (W * 4 + 30, y))
S.save(sys.argv[1], quality=92)
