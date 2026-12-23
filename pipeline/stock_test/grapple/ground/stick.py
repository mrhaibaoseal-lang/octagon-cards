import json,sys,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'/tmp/m/gm'); src=open('/tmp/m/mgm.py').read().replace("out['takes'][k]=R","draw(k,X,Y)").replace("json.dump(out","0 and json.dump(out")
rows=[]
def draw(k,X,Y):
    n=len(X); im=Image.new('RGB',(200*10,200),'#181818'); d=ImageDraw.Draw(im)
    L=[(0,2),(1,3),(2,4),(3,5),(4,6),(5,7),(6,8),(7,9),(8,9),(8,20),(9,20),(20,21),(10,21),(11,21),(21,22),(10,12),(12,14),(14,16),(11,13),(13,15),(15,17)]
    for i,f in enumerate(np.linspace(0,n-1,10).astype(int)):
        c=X[f].mean((0,1)); 
        for w,col in ((0,'#ff5040'),(1,'#50a0ff')):
            p=X[f,w]-c; s=lambda j:(i*200+100+p[j,0]*95+p[j,2]*30,185-X[f,w,j,1]*95+p[j,2]*22)
            for a,b in L: d.line([s(a),s(b)],fill=col,width=4)
            x,y=s(22); d.ellipse([x-8,y-8,x+8,y+8],fill=col)
        d.text((i*200+4,4),f'{k} {f/60:.2f}',fill='white')
    rows.append(im)
exec(src); o=Image.new('RGB',(2000,200*len(rows))); [o.paste(r,(0,200*i)) for i,r in enumerate(rows)]; o.save('/tmp/m/stick.png')
