from PIL import Image,ImageDraw,ImageFont
W,H=480,576
S=Image.new('RGB',(W*4,H*2),(20,20,22))
for i,k in enumerate((1,2,5,3)):
    p=Image.open(f'set/{k}.png').convert('RGB').crop((48,60,720,866)).resize((W,H),Image.LANCZOS); S.paste(p,(i*W,0))
for i in range(4): S.paste(Image.open(f'view/r{i}.jpg').convert('RGB').resize((W,H),Image.LANCZOS),(i*W,H))
d=ImageDraw.Draw(S); f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',30)
for y,t in ((0,'照片'),(H,'手繪上色版')):
    d.rectangle((0,y,d.textlength(t,font=f)+24,y+44),fill=(0,0,0)); d.text((12,y+6),t,font=f,fill=(255,255,255))
S.save('/mnt/project-files/fighters/makhachev_color.jpg',quality=90)
