import numpy as np; from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as EDT, map_coordinates as MC, zoom
from scipy.spatial import cKDTree as KD
from skimage.feature import match_template
# 高解析裁切：與舊裁切同框，輸出 1536x1920
S0={0:('raw/front.png',263,125,234),1:('raw/bodyL.png',520,290,500),2:('raw/n1.jpg',869,432,545),3:('raw/n4.jpg',232,159,162),4:('raw/n9.jpg',368,187,133),5:('raw/n2.jpg',286,138,130)}
HI={3:'hi/faceoff.jpg',4:'hi/hero.jpg',5:'hi/faceoff_wh.jpg'}
for k,(f,x,y,h) in S0.items():
    H=h*1.75;W=H*.8; box=[x-W/2,y-H/2,x+W/2,y+H/2]; i=Image.open(f)
    if k in HI:
        lo=i.convert('L'); hi=Image.open(HI[k]); best=None; pad=(int(x-h*.6),int(y-h*.6),int(x+h*.6),int(y+h*.6)); t=np.array(lo.crop(pad)).astype(float)
        for s in ([hi.width/i.width] if k!=4 else np.linspace(1.2,1.7,26)):
            g=np.array(hi.convert('L').resize((round(hi.width/s),round(hi.height/s)),Image.LANCZOS)).astype(float); r=match_template(g,t); q=np.unravel_index(r.argmax(),r.shape)
            if best is None or r.max()>best[0]: best=(r.max(),s,q[1]-pad[0],q[0]-pad[1])
        c,s,dx,dy=best; print(k,'match',round(float(c),3),round(s,3),dx,dy); box=[(box[0]+dx)*s,(box[1]+dy)*s,(box[2]+dx)*s,(box[3]+dy)*s]; i=hi
    i=i.convert('RGBA'); a=i.transform((1536,1920),Image.Transform.EXTENT,box,Image.Resampling.BICUBIC); a.save(f'v2/p{k}.png')
m=np.load('mesh.npz'); T=np.load('uv.npz')['T']; b=np.load('base.npz'); M=np.load('mask.npz'); v,lm=b['v'],b['lm']
def vn(v): 
    n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); o=np.zeros_like(v); [np.add.at(o,T[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
used=np.unique(T); rg=np.random.default_rng(0); s=rg.choice(len(M['p']),200000,False); dd,j=KD(M['p'][s]).query(v,k=6); H=M['hair'][s][j].mean(1); H[dd[:,0]>.004]=0; ear=b['ears']; H*=1-ear
y=v[:,1]; z=v[:,2]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); up=ss(lm[24,1]+.005,lm[24,1]+.03,y)
sc=(H>.25)&(y>lm[24,1]+.01)&np.isin(np.arange(len(v)),used); print('scalp verts',sc.sum())
d=.004*H*up; mir=KD(v[sc]).query(v[sc]*[-1,1,1])[1]; Kd=np.exp(-((v[sc][:,None]-v[sc][None])**2).sum(2)/2/.016**2) if sc.sum()<9000 else None
for it in range(6):
    num=np.zeros(sc.sum()); w=np.zeros(sc.sum())+1e-9
    for k in(0,1):
        P=m[f'c{k}'].astype(float); n=vn(P); P=P+n*d[:,None]; X=5760*P[:,0]/P[:,2]*2+768; Y=5760*P[:,1]/P[:,2]*2+960
        A=np.array(Image.open(f'v2/p{k}.png'))[...,3]>128; sd=np.where(A,EDT(A),-EDT(~A)); g=MC(sd,[Y,X],order=1,mode='nearest')*P[:,2]/11520; f=np.abs((n*P).sum(1)/np.linalg.norm(P,axis=1)); r=(f<.22)[sc]; num[r]+=g[sc][r]; w[r]+=1
    has=w>.5; gap=np.where(has,num/w,0); gg=(Kd@(gap*has))/(Kd@has.astype(float)+.15); gg=.5*(gg+gg[mir]); d[sc]+=.9*gg*np.minimum(1,H[sc]*1.2); d=np.clip(d,0,.018); print(it,'平均差 mm',round(float(np.abs(gap[has]).mean()*1e3),2))
dh=d.copy(); np.save('v2/dhair.npy',dh); print('hair mm max',dh.max()*1e3)
for k in(0,1,3,5):
    P=m[f'c{k}'].astype(float); c=lambda i:P[np.argmin(((v-lm[i])**2).sum(1))]; q=c(8); print(k,'chin px',round(5760*q[0]/q[2]*2+768),round(5760*q[1]/q[2]*2+960),'mm/px',round(q[2]/11520*1e3,3))
out=Image.new('RGB',(5*768,960))
for a,k in enumerate((0,1,2,3,5)):
    P=m[f'c{k}'].astype(float); P=P+vn(P)*d[:,None]; q=np.c_[5760*P[:,0]/P[:,2]+384,5760*P[:,1]/P[:,2]+480]; I=Image.open(f'v2/p{k}.png'); bg=Image.new('RGBA',I.size,(150,150,150,255)); bg.alpha_composite(I); I=bg.convert('RGB').resize((768,960)); L=Image.new('L',(768,960)); D=ImageDraw.Draw(L); [D.polygon([tuple(q[i]) for i in t],fill=255) for t in T]; L=np.array(L)>0; E=L&~(EDT(L)>2); A=np.array(I); A[E]=[0,255,80]; I=Image.fromarray(A); D=ImageDraw.Draw(I); cc=q[np.argmin(((v-lm[8])**2).sum(1))]; D.ellipse([cc[0]-4,cc[1]-4,cc[0]+4,cc[1]+4],fill=(255,0,0)); out.paste(I,(a*768,0))
out.resize((2400,600)).save('sil.jpg',quality=92)
