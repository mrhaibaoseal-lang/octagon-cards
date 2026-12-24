"""頭部並排圖：python headshot.py 輸出.jpg → 上排照片、下排模型，同鏡頭放大"""
import sys,os,subprocess,json; OUT=sys.argv[1]
from PIL import Image
if len(sys.argv)>2:
    K=sys.argv[2]; sys.path.insert(0,'/tmp/bodies'); sys.argv=['x',K]
    import fitpose as fp; from fitpose import *
    x=np.load(H+f'pose_{K}.npz')['x']; rot,rt=un(x); R,t=G.fk({**G.fist,**rot},rt); L=np.load(H+f'lmi_{K}.npy'); ks=[int(k) for k in MK['lm68']]; q=cam(G.pose(G.parts['Head'],R,t,[L[k] for k in ks])[0])[:,:2]; V=np.array([MK['lm68'][str(k)] for k in ks],float)
    c=V.mean(0); c2=q.mean(0); w,h=470,520; f=lambda c:(int(c[0]-w/2),int(c[1]-h*.64)); ph=Image.open(MK['photo']).convert('RGBA'); a,b=f(c); bg=Image.new('RGBA',(w,h),(58,61,66,255)); bg.alpha_composite(ph.crop((a,b,a+w,b+h))); bg.convert('RGB').resize((900,996),3).save(f'/tmp/hs_{K}0.png')
    a,b=f(c2); vh=w*Hh/Ww; st={'h':('site_hp','t'),'p':('site_hp','m'),'a':('site_ap','t')}[K]
    subprocess.run(['node','/tmp/w/photo.cjs',f'/tmp/hs_{K}.png',st[1],f'/tmp/pose_{K}.json',str(Ww/900),os.environ.get('YAW','0')],env={**os.environ,'SITE':'/tmp/w/'+st[0],'VIEW':f'{a},{b},{w},{vh}'},check=True)
    im=Image.open(f'/tmp/hs_{K}.png').convert('RGB'); im.crop((0,0,im.width,int(im.width*h/w))).resize((900,996),3).save(f'/tmp/hs_{K}1.png')
else:
    KS=os.environ.get('KS','hpa')
    for k in KS: subprocess.run([sys.executable,__file__,OUT,k],check=True)
    o=Image.new('RGB',(900*len(KS),1992))
    for i,k in enumerate(KS): [o.paste(Image.open(f'/tmp/hs_{k}{r}.png'),(900*i,996*r)) for r in(0,1)]
    o.save(OUT,quality=93)
