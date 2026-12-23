from sm import *; import sys
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d as gf
BO=[(j,PA[j]) for j in range(1,22)]
def strip(i,t0,n,dt,W=236,Hh=200,cols=8):
    (Ga,A),(Gb,B)=two(i); d=gf(B[:,0]-A[:,0],60,axis=0); d[:,1]=0; d/=np.linalg.norm(d,axis=1)[:,None]; z=np.cross(d,[0,1,0])
    fl=min(A[:,[10,11],1].min(),B[:,[10,11],1].min()); im=Image.new('RGB',(W*cols,Hh*-(-n//cols)),(18,18,26)); D=ImageDraw.Draw(im)
    for k in range(n):
        f=int((t0+k*dt)*60); 
        if f>=len(A): break
        c=(A[f,0]+B[f,0])/2; ox=W*(k%cols)+W/2; oy=Hh*(k//cols)+Hh-14
        D.line([(ox-W/2+3,oy),(ox+W/2-3,oy)],fill=(60,60,70))
        for X,G,col,c2 in((A,Ga,(255,110,90),(150,60,50)),(B,Gb,(110,170,255),(50,90,160))):
            q=X[f]-c; x=q@d[f]; y=X[f][:,1]-fl; dp=q@z[f]; s=98
            for a,b in BO: D.line([(ox+x[a]*s,oy-y[a]*s),(ox+x[b]*s,oy-y[b]*s)],fill=c2 if a in(1,4,7,10,13,16,18,20) else col,width=4)
            h=X[f][15]+G[f][15]@[0,.07,.02]; hx=ox+(h-c)@d[f]*s; hy=oy-(h[1]-fl)*s; D.ellipse([hx-11,hy-13,hx+11,hy+13],outline=col,width=3)
            for w in(20,21): D.ellipse([ox+x[w]*s-6,oy-y[w]*s-6,ox+x[w]*s+6,oy-y[w]*s+6],fill=col)
        D.text((ox-W/2+4,oy-Hh+18),f'{t0+k*dt:.2f}',fill=(200,200,120))
    return im
if __name__=='__main__':
    ims=[strip(a.split('@')[0],float(a.split('@')[1]),int(sys.argv[2]),float(sys.argv[3])) for a in sys.argv[4:]]
    s=Image.new('RGB',(ims[0].width,sum(i.height+6 for i in ims)),(255,255,0)); y=0
    for i in ims: s.paste(i,(0,y)); y+=i.height+6
    s.save(sys.argv[1])
