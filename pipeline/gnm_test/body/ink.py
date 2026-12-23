# 刺青（程式畫的，不是照片）：胸口與左臂花臂，輸出 RGBA 畫布
import numpy as np; from PIL import Image, ImageDraw, ImageFilter
rg=np.random.default_rng(4)
def chest(W=1200,H=560):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); cx=W//2; K=(26,24,30)
    body=[(cx-10,60),(cx-150,40),(cx-330,70),(cx-470,30),(cx-500,110),(cx-455,200),(cx-470,300),(cx-440,400),(cx-330,470),(cx-180,480),(cx-60,440),(cx-8,420)]
    m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m)
    for s in(1,-1): dm.polygon([(cx+s*(x-cx),y) for x,y in body],fill=115)
    n=np.array(Image.fromarray((rg.random((18,38))*255).astype(np.uint8)).resize((W,H),3))/255.; a=np.array(m.filter(ImageFilter.GaussianBlur(9)))*(.45+1.0*n); w=np.zeros((H,W,4),np.uint8); w[...,:3]=(44,40,48); w[...,3]=np.clip(a,0,200); im.alpha_composite(Image.fromarray(w))
    g=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(g)
    for s in(1,-1):
        for x,y,r in((400,150,52),(420,265,48),(385,380,60),(300,120,40),(345,215,36)): dg.ellipse([cx+s*x-r,y-r,cx+s*x+r,y+r],fill=(228,120,40,150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16))); d=ImageDraw.Draw(im)
    P=lambda s,pts:[(cx+s*x,y) for x,y in pts]
    for s in(1,-1):
        for x,b,h,w0 in((478,235,150,30),(440,225,175,32),(400,240,140,26),(368,210,110,20),(462,330,120,26)):      # 松樹
            for k in range(8): t=k/8; d.polygon(P(s,[(x-w0*(t+.12),b-h*(1-t)+h*.18),(x,b-h*(1-t)-8),(x+w0*(t+.12),b-h*(1-t)+h*.18)]),fill=K+(235,))
        d.polygon(P(s,[(60,190),(105,140),(150,120),(178,150),(235,165),(290,230),(300,310),(262,392),(190,440),(90,440),(60,430)]),fill=(196,150,112,215))   # 虎臉
        d.polygon(P(s,[(150,122),(172,72),(212,96),(232,160)]),fill=K+(225,)); d.polygon(P(s,[(170,122),(180,92),(204,108),(212,146)]),fill=(170,120,92,230))
        for y0,dy,l in((168,-14,60),(190,-10,80),(214,-6,52),(330,10,70),(356,18,62),(384,26,50)):                    # 條紋
            d.polygon(P(s,[(292,y0+dy-6),(292-l*.5,y0+dy*.3-7),(292-l,y0),(292-l*.5,y0+dy*.3+7),(296,y0+dy+9)]),fill=K+(240,))
        for x0,y0 in((92,150),(118,136),(144,134)): d.polygon(P(s,[(x0-7,y0),(x0+4,y0+62),(x0+10,y0)]),fill=K+(235,))
        d.polygon(P(s,[(100,232),(140,212),(196,226),(212,246),(160,262),(110,256)]),fill=K+(250,)); d.ellipse([cx+s*158-20,222,cx+s*158+20,258],fill=(60,34,24,255)); d.ellipse([cx+s*158-7,230,cx+s*158+7,250],fill=(8,8,8,255))
        d.polygon(P(s,[(60,300),(108,292),(120,318),(84,336),(60,334)]),fill=(40,28,30,250)); d.polygon(P(s,[(60,344),(150,336),(214,352),(206,412),(140,430),(60,428)]),fill=(30,18,22,250))
        for x0,y0,h in((92,342,46),(184,350,40),(120,428,-34),(170,424,-26)): d.polygon(P(s,[(x0-9,y0),(x0,y0+h),(x0+9,y0)]),fill=(228,214,188,255))
        for k in range(5): d.line(P(s,[(120,330+k*5),(260+k*6,300+k*24)]),fill=(230,220,205,150),width=2)
        for k in range(9):                                                                                            # 翅膀
            a=-.25-.13*k; L=250-14*k; x0,y0=92,104; e=(x0+L*np.cos(a),y0+L*.42*np.sin(a)-4+k*1.5); d.line(P(s,[(x0,y0-k*2),e]),fill=(34,32,40,240),width=13-k//2); d.line(P(s,[(x0+18,y0-k*2-2),(e[0]-6,e[1]-3)]),fill=(170,158,150,200),width=3)
        for k in range(26): x0=300+rg.random()*165; y0=290+rg.random()*160; r=6+rg.random()*12; d.arc([cx+s*x0-r,y0-r,cx+s*x0+r,y0+r],rg.integers(0,180),rg.integers(200,360),fill=K+(210,),width=4)
    n2=np.array(Image.fromarray((rg.random((22,46))*255).astype(np.uint8)).resize((W,H),3))/255.; q=np.zeros((H,W,4),np.uint8); q[...,:3]=(36,30,36); xx=np.abs(np.arange(W)-cx)[None]; yy=np.arange(H)[:,None]; q[...,3]=np.clip((n2-.30)*330+60*(xx>215),0,170)*((xx>56)&(xx<300)&(yy>125)&(yy<440)); im.alpha_composite(Image.fromarray(q).filter(ImageFilter.GaussianBlur(2))); d=ImageDraw.Draw(im)
    for s in(1,-1): d.ellipse([cx+s*158-15,226,cx+s*158+15,254],fill=(240,150,40,255)); d.ellipse([cx+s*158-5,232,cx+s*158+5,248],fill=(8,8,8,255))
    d.rectangle([cx-52,170,cx+52,440],fill=(130,88,68,215))                                                         # 中間的人臉
    for s in(1,-1): d.polygon(P(s,[(8,262),(44,252),(50,266),(14,278)]),fill=K+(240,)); d.ellipse([cx+s*28-7,272,cx+s*28+7,284],fill=K+(255,))
    d.polygon([(cx-46,340),(cx+46,340),(cx+50,440),(cx-50,440)],fill=K+(215,))
    o=[(cx+66*np.cos(t),112+66*np.sin(t)) for t in np.pi/8+np.arange(8)*np.pi/4]; d.polygon(o,fill=(206,158,124,250)); d.line(o+[o[0],o[1]],fill=K+(255,),width=9)
    d.rectangle([cx-30,78,cx+30,90],fill=K+(255,)); d.rectangle([cx-7,78,cx+7,146],fill=K+(255,)); d.rectangle([cx-17,140,cx+17,148],fill=K+(255,)); d.polygon([(cx-30,78),(cx-34,104),(cx-24,90)],fill=K+(255,)); d.polygon([(cx+30,78),(cx+34,104),(cx+24,90)],fill=K+(255,))
    d.polygon([(cx-30,38),(cx-38,4),(cx-18,20),(cx,0),(cx+18,20),(cx+38,4),(cx+30,38)],fill=K+(255,)); return im.filter(ImageFilter.GaussianBlur(.8))
def arm(W=1400,H=700):
    """橫向＝肩到手腕，縱向＝繞手臂一圈（中間是正面）。"""
    n=sum(np.array(Image.fromarray((rg.random((h,w))*255).astype(np.uint8)).resize((W,H),3))/255.*k for h,w,k in((5,9,.5),(11,24,.32),(26,56,.18))); w=np.zeros((H,W,4),np.uint8); w[...,:3]=(38,35,42); w[...,3]=np.clip((n-.22)*430,40,215); im=Image.fromarray(w); d=ImageDraw.Draw(im); K=(20,18,24)
    for y0 in(90,350,600):                                                                                          # 石柱
        d.rectangle([120,y0-52,440,y0+52],fill=(150,112,88,190))
        for k in range(6): d.line([(130,y0-44+k*17),(430,y0-44+k*17)],fill=K+(230,),width=6)
        d.rectangle([108,y0-64,136,y0+64],fill=K+(235,)); d.rectangle([428,y0-64,452,y0+64],fill=K+(235,))
    for y in range(20,690,26):                                                                                      # 手寫字
        x=490
        while x<760: l=rg.integers(14,48); d.line([(x+t,y+7*np.sin(t*.55+y)) for t in range(0,l,3)],fill=(16,14,20,235),width=3); x+=l+12
    for y in(180,430,650):
        x=500
        for k in range(6): d.line([(x,y+24),(x+14,y-22),(x+26,y+20),(x+38,y-16)],fill=(176,24,30,245),width=9); x+=44
    for y0 in(180,520):                                                                                             # 時鐘
        c=(1010,y0); r=150; d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=(190,146,112,225),outline=K+(255,),width=14); d.ellipse([c[0]-r*.62,c[1]-r*.62,c[0]+r*.62,c[1]+r*.62],outline=K+(220,),width=5)
        for k in range(12): t=k*np.pi/6; d.line([(c[0]+r*.70*np.cos(t),c[1]+r*.70*np.sin(t)),(c[0]+r*.92*np.cos(t),c[1]+r*.92*np.sin(t))],fill=K+(255,),width=12)
        d.line([c,(c[0]-70,c[1]-34)],fill=K+(255,),width=11); d.line([c,(c[0]+30,c[1]-92)],fill=K+(255,),width=8)
    return im.filter(ImageFilter.GaussianBlur(.8))
if __name__=='__main__':
    a,b=chest(),arm(); a.save('v3/ink_chest.png'); b.save('v3/ink_arm.png'); s=Image.new('RGB',(1400,1270),(200,150,115)); s.paste(a,(100,0),a); s.paste(b,(0,565),b); s.save('v3/ink.jpg')
