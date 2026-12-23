# 給使用者看的對照圖：python compare.py 輸出.jpg 工作資料夾1:顯示名稱:0,1,5 …   每位一列，每個角度左照片右模型，同一個鏡頭
import sys; from PIL import Image, ImageDraw, ImageFont
W, H, B, T = 460, 575, (100, 135, 720, 910), 56; f = ImageFont.load_default(38); L = [a.split(':') for a in sys.argv[2:]]
n = max(len(a[2].split(',')) for a in L); S = Image.new('RGB', ((W * 2 + 10) * n - 10, (H + T) * len(L)), (18, 18, 22)); d = ImageDraw.Draw(S)
for r, (w, name, ks) in enumerate(L):
    d.text((14, r * (H + T) + 6), name, fill='white', font=f)
    for c, k in enumerate(ks.split(',')):
        for j, p in enumerate((f'{w}/set/{k}.png', f'{w}/kc{k}.png')): S.paste(Image.open(p).convert('RGB').crop(B).resize((W, H), Image.LANCZOS), (c * (W * 2 + 10) + j * W, r * (H + T) + T))
S.save(sys.argv[1], quality=88)
