# 每人一張：照片｜模型（全身）＋（臉放大）
from PIL import Image,ImageDraw,ImageFont; import json
f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',44); R=[]
for k,n in zip('hpa',('HOLLOWAY','POIRIER','PEREIRA')):
    a=Image.open(json.load(open(f'/tmp/bodies/marks_{k}.json'))['photo']).convert('RGBA'); b=Image.open(f'/tmp/ph_{k}.png').convert('RGBA').resize(a.size,3); W=a.width; H=a.height; o=Image.new('RGB',(2360,1700),(46,50,56)); x=0
    for im in(a,b): c=im.resize((int(W*1700/H),1700),3); o.paste(c,(x,0),c); x+=c.width+8
    s=(2360-x-8)//2
    for i,im in enumerate((a,b)):
        m=(W-660)//2; c=im.crop((m,0,m+660,int(660*1700/s))).resize((s,1700),3); o.paste(c,(x,0),c); x+=s+8
    d=ImageDraw.Draw(o); d.text((14,1640),n,font=f,fill=(255,255,255)); o.save(f'/tmp/full_{k}.jpg',quality=90); R.append(o)
S=Image.new('RGB',(2360,5120),(20,20,24)); [S.paste(o,(0,i*1710)) for i,o in enumerate(R)]; S.save('/tmp/full_all.jpg',quality=88)
