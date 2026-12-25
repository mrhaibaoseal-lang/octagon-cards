"""從別張照片把刺青的墨水抽成透明圖（給 fillskin.py 的 decals 用）：python decal.py → 照下面的表。只留比周圍皮膚黑的線條，大片光影不會進來"""
import numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
P='/home/user/ph/'; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ink(src,box,poly,sc,k,lo,hi,out,sig=1.):
    im=Image.open(src).convert('RGB').crop(box); im=im.resize((round(im.width*sc),round(im.height*sc)),Image.Resampling.LANCZOS); L=np.asarray(im.convert('L'),'f4'); bg=nd.gaussian_filter(nd.grey_closing(nd.gaussian_filter(L,.6),size=(k,k)),k/3); a=ss(lo,hi,1-L/np.maximum(bg,12)); m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([((x-box[0])*sc,(y-box[1])*sc) for x,y in poly],fill=255); a*=nd.gaussian_filter(np.asarray(m,'f4')/255,3); Image.fromarray((nd.gaussian_filter(a,sig*.5)*255).astype('u1')).save(P+'decal/'+out); print(out,im.size)
f=lambda pts:[(1500+x/.6,800+y/.6) for x,y in pts]   # 背面照：以裁切圖的座標標點
ink(P+'h_back.jpg',(2100,1250,2860,3100),f([(540,280),(600,300),(700,440),(780,480),(795,570),(770,640),(775,800),(770,980),(715,1090),(690,1255),(600,1330),(470,1385),(430,1300),(425,1190),(480,1120),(440,1030),(395,830),(395,660),(370,650),(400,500),(430,380),(480,310)]),.6,31,.10,.42,'h_wing.png')
ink(P+'h_R.png',(300,1150,665,1335),[(302,1225),(395,1160),(530,1160),(660,1265),(655,1332),(560,1312),(485,1262),(380,1262),(340,1310),(305,1310)],2,61,.12,.40,'h_belly.png')
ink(P+'HOLLOWAY_MAX_L_04-13.png',(380,1170,720,1355),[(392,1235),(440,1195),(520,1170),(650,1170),(715,1200),(715,1262),(560,1262),(500,1285),(440,1312),(396,1312)],2,61,.12,.40,'h_bellyL.png')
