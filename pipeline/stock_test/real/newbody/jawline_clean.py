"""擦掉頭部法線圖裡沿著下巴的一道刮痕（照片輪廓留下來的），轉頭時脖子旁邊才不會出現鋸齒小疤。
python3 jawline_clean.py 輸入_HeadN.webp 輸出_HeadN.webp [從圖的哪個高度開始，0～1，預設 .57] [輸入_Head.webp 輸出_Head.webp]（底色同一道也抹平）"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,maximum_filter
src,out=sys.argv[1:3]; v0=float(sys.argv[3]) if len(sys.argv)>3 else .57
a=np.asarray(Image.open(src).convert('RGB')).astype('f4'); h,w=a.shape[:2]
e=np.abs(a[...,:2]-128).max(-1); m=gaussian_filter((e>9).astype('f4'),h/500)>.12           # 刮痕：一整串都很陡的地方
vy,ux=np.mgrid[:h,:w]/np.array([h,w]).reshape(2,1,1); m=m&(vy>np.where(np.abs(ux-.5)<.14,v0+.09,v0))   # 下巴正面的鬍渣毛孔不動
m=gaussian_filter(maximum_filter(m,int(h/70)).astype('f4'),h/400)[...,None]
b=a*(1-m)+np.array([128,128,255.],'f4')*m
Image.fromarray(b.clip(0,255).astype('u1')).save(out,quality=92,method=6); print('擦掉 %.2f%% 的面積'%(m.mean()*100))
if len(sys.argv)>5:
    c=np.asarray(Image.open(sys.argv[4]).convert('RGB')); H,W=c.shape[:2]; k=np.asarray(Image.fromarray((m[...,0]*255).astype('u1')).resize((W,H)),'f4')/255; ux=np.abs(np.arange(W)/W-.5)[None]; k=k*np.clip((ux-.14)/.04,0,1)
    g=k<.05; n=gaussian_filter(g.astype('f4'),H/60)+1e-4; f=np.dstack([gaussian_filter(c[...,q].astype('f4')*g,H/60)/n for q in range(3)]); k=k[...,None]; Image.fromarray((c*(1-k)+f*k).clip(0,255).astype('u1')).save(sys.argv[5],quality=93,method=6)
    # 下顎角兩邊的黑點（照片輪廓的陰影）：比周圍大範圍的膚色暗很多就換成周圍的顏色
    c=np.asarray(Image.open(sys.argv[5]).convert('RGB')); v,u=np.mgrid[:H,:W]/np.array([H,W]).reshape(2,1,1); box=(np.abs(u-.5)>.15)&(np.abs(u-.5)<.32)&(v>.585)&(v<.69); L=c.mean(-1).astype('f4')
    g=(~box|(L>np.median(L[box])-6)).astype('f4')*(v>.56); r=H/45; n=gaussian_filter(g,r)+1e-4; f=np.dstack([gaussian_filter(c[...,q]*g,r)/n for q in range(3)]); k=np.clip((f.mean(-1)-L-3)/8,0,1)*box; k=np.clip(gaussian_filter(maximum_filter(k,9),H/300)*1.3,0,1)*np.clip((np.abs(u-.5)-.15)/.02,0,1); k=k[...,None]
    Image.fromarray((c*(1-k)+f*k).clip(0,255).astype('u1')).save(sys.argv[5],quality=93,method=6); print('黑點 %.2f%%'%(k.mean()*100))
