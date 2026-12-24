import numpy as np,sys
from PIL import Image,ImageDraw
# 靜止高面數：四面，灰模打光。python3 rest.py 輸出 hi1.npz ...
S=460; L=np.array([.45,.55,.7]); L/=np.linalg.norm(L); rows=[]
for f in sys.argv[2:]:
    z=np.load(f); v=z['v']; n=z['n']; row=[]
    for a in (0,90,180,270):
        t=np.radians(a); R=np.array([[np.cos(t),0,-np.sin(t)],[0,1,0],[np.sin(t),0,np.cos(t)]]); p=v@R.T; m=n@R.T; k=(m[:,2]>0)&(np.abs(p[:,0])<.36)&(p[:,1]>.92)&(p[:,1]<1.62)
        p=p[k]; m=m[k]; o=np.argsort(p[:,2]); p=p[o]; m=m[o]; s=np.clip(m@L,0,1)*.8+.12+.1*m[:,2]; im=np.zeros((S,S)); X=((p[:,0]+.36)/.72*S).astype(int); Y=((1.62-p[:,1])/.72*S).astype(int)
        for dx in (0,1,-1):
            for dy in (0,1,-1): im[np.clip(Y+dy,0,S-1),np.clip(X+dx,0,S-1)]=s
        row.append(im)
    rows.append(np.hstack(row))
i=Image.fromarray((np.clip(np.vstack(rows),0,1)*255).astype('u1')); d=ImageDraw.Draw(i)
for k in range(12): y=(1.62-(1.6-k*.06))/.72*S; d.text((2,y),f'{1.6-k*.06:.2f}',fill=255)
i.save(sys.argv[1])
