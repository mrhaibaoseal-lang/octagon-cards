import sys,numpy as np
from PIL import Image,ImageDraw
W=140;C=[(230,90,60),(60,120,230)]
def draw(f,st,cols=9):
    z=np.load(f'd_{f}.npz'); a,b=z['0_vertices'],z['1_vertices']; nm=z['names']; ids=list(range(LO,min(HI,len(a)),st)); R=-(-len(ids)//cols); im=np.full((R*W,cols*W,3),255,np.uint8)
    for n,i in enumerate(ids):
        V=[a[i],b[i]]; fl=min(v[:,2].min() for v in V); ce=[v[:,:2].mean(0) for v in V]; d=ce[1]-ce[0]; d/=np.linalg.norm(d)+1e-6; m=(ce[0]+ce[1])/2; q=np.array([-d[1],d[0]]); P=np.concatenate([np.c_[(v[:,:2]-m)@d,v[:,2]-fl,(v[:,:2]-m)@q,np.full(len(v),k)] for k,v in enumerate(V)]); P=P[np.argsort(P[:,2])]; X=(W/2+P[:,0]*66).astype(int).clip(0,W-3)+n%cols*W; Y=(W-6-P[:,1]*66).astype(int).clip(0,W-3)+n//cols*W; s=.5+.5*(P[:,2]-P[:,2].min())/np.ptp(P[:,2]); col=(np.array(C)[P[:,3].astype(int)]*s[:,None]).astype(np.uint8)
        for u in(0,1):
            for v in(0,1): im[Y+u,X+v]=col
    I=Image.fromarray(im); D=ImageDraw.Draw(I)
    for n,i in enumerate(ids): D.text((n%cols*W+3,n//cols*W+2),f'{f[:6]} {i}/{nm[i]}',fill=0)
    return I
L=[]
for x in sys.argv[2:]:
    f,LO,HI,st=x.split(":"); LO,HI=int(LO),int(HI); L.append(draw(f,int(st)))
O=Image.new('RGB',(L[0].width,sum(x.height for x in L)),'white'); y=0
for x in L: O.paste(x,(0,y)); y+=x.height
O.save(sys.argv[1]); print(O.size)
