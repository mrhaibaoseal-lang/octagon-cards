from PIL import Image,ImageDraw,ImageFont
import numpy as np
D='/mnt/project-files/fighters/新身體比較/'; F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s); BG=(24,26,31)
def lab(o,x,y,t,s=40): ImageDraw.Draw(o).text((x,y),t,font=F(s),fill=(235,235,235))
P0,P1=Image.open('/tmp/P0.jpg'),Image.open('/tmp/P1.jpg'); cr=lambda im,i:im.crop((i*900+110,60,i*900+790,1790))
o=Image.new('RGB',(680*4,1730+70),BG)
for i,t in enumerate(('正面','側面','背面','另一側')): o.paste(cr(P1,i),(i*680,70)); lab(o,i*680+20,12,t)
o.save(D+'標準身體_1_四面.jpg',quality=90)
o=Image.new('RGB',(680*4+30,1730+70),BG)
for k,(im,i,t) in enumerate(((P0,0,'修正前　正面'),(P1,0,'標準身體　正面'),(P0,1,'修正前　側面'),(P1,1,'標準身體　側面'))): x=k*680+(30 if k>1 else 0); o.paste(cr(im,i),(x,70)); lab(o,x+20,12,t)
o.save(D+'標準身體_2_修正前後.jpg',quality=90)
m=Image.open('/tmp/P2.jpg').convert('RGB'); L=Image.open('/tmp/tph/mkL.png'); s=1690/3324*1.0
bg=np.asarray(m)[5,5]; L=L.resize((int(1163*s),1690),3); o=Image.new('RGB',(1500,1870),BG); q=Image.new('RGB',(740,1800),tuple(int(c) for c in np.asarray(m)[900,30])); q.paste(L,(70,85),L); o.paste(q,(0,70)); o.paste(m.crop((80,0,820,1800)),(760,70)); lab(o,20,12,'本人（UFC 官方照）'); lab(o,780,12,'標準身體，同角度'); o.save(D+'標準身體_3_對照本人.jpg',quality=90)
U,B,A,Q=[Image.open(f'/tmp/P{k}.jpg').convert('RGB') for k in (3,4,5,6)]; T=[A.crop((i*800,20,i*800+800,800)).resize((800,780)) for i in range(3)]
I=[(T[0],'高踢'),(T[1],'轉身後踢'),(T[2],'騎乘砸拳'),(B,'彎腰約 90 度'),(U.crop((0,0,800,800)),'手舉過頭 正面'),(U.crop((800,0,1600,800)),'手舉過頭 背面'),(Q.crop((0,0,800,800)),'深蹲 側前'),(Q.crop((800,0,1600,800)),'深蹲 背面')]
o=Image.new('RGB',(3200,1740),BG)
for k,(im,t) in enumerate(I): x,y=k%4*800,k//4*870; o.paste(im,(x,y+70)); lab(o,x+20,y+12,t)
o.save(D+'標準身體_4_極端動作.jpg',quality=90)
a,b=Image.open('/tmp/P7.jpg'),Image.open('/tmp/P8.jpg'); o=Image.new('RGB',(3000,1840),BG); o.paste(a,(0,70)); o.paste(b,(0,1140)); lab(o,20,12,'背面近拍'); lab(o,1020,12,'肩膀、腹部近拍'); lab(o,2020,12,'斜角'); lab(o,20,1082,'腳近拍'); o.save(D+'標準身體_5_近拍.jpg',quality=90)
o=Image.new('RGB',(2800+30+0,1470),BG)
for k,(n,t) in enumerate((('min','最小：肩 -4、腰 -4、髖 -3 公分'),('max','最大：肩 +4、腰 +6、髖 +3 公分'))):
    im=Image.open(f'/tmp/X{n}.jpg'); x=k*1430; [o.paste(im.crop((i*700+120,0,i*700+580,1400)),(x+i*460,70)) for i in range(3)]; lab(o,x+20,12,t)
o.save(D+'標準身體_6_體型最小最大.jpg',quality=90)
