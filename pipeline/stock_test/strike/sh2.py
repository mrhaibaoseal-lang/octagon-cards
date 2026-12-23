# 兩個視角：側面＋正面(從紅方背後) 大圖
import sys; from sm import *; from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d as gf
o,c,n,dt=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); W,H=230,220; rows=[]
for a in sys.argv[5:]:
    i,t=a.split('@'); (Ga,A),(Gb,B)=two(i); f0=int(float(t)*60); d=B[f0,0]-A[f0,0]; d[1]=0; d/=np.linalg.norm(d); z=np.cross(d,[0,1,0]); fl=np.percentile(np.r_[A[:,[7,8],1],B[:,[7,8],1]],3)-.08
    for e in(d,-z*.9+d*.44):
        im=Image.new('RGB',(W*c,H*-(-n//c)),(18,18,26)); D=ImageDraw.Draw(im)
        for k in range(n):
            f=min(len(A)-1,int((float(t)+k*dt)*60)); m=(A[f0,0]+B[f0,0])/2; ox=W*(k%c)+W/2; oy=H*(k//c)+H-16; s=95
            D.line([(ox-W/2+3,oy),(ox+W/2-3,oy)],fill=(70,70,80))
            for X,G,cl,c2 in((A,Ga,(255,110,90),(150,60,50)),(B,Gb,(110,170,255),(50,90,160))):
                q=X[f]-m; x=q@e; y=X[f][:,1]-fl
                for j in range(1,22): p=PA[j]; D.line([(ox+x[p]*s,oy-y[p]*s),(ox+x[j]*s,oy-y[j]*s)],fill=c2 if j in(1,4,7,10,13,16,18,20) else cl,width=4)
                h=X[f][15]+G[f][15]@[0,.07,.02]; hx=ox+((h-m)@e)*s; hy=oy-(h[1]-fl)*s; D.ellipse([hx-11,hy-13,hx+11,hy+13],outline=cl,width=3); nz=X[f][15]+G[f][15]@[0,.07,.16]; D.line([hx,hy,ox+((nz-m)@e)*s,oy-(nz[1]-fl)*s],fill=(255,255,140),width=3)
                for w in(20,21): D.ellipse([ox+x[w]*s-5,oy-y[w]*s-5,ox+x[w]*s+5,oy-y[w]*s+5],fill=cl)
            D.text((ox-W/2+4,oy-H+18),f'{a.split("@")[0]} {f/60:.2f}',fill=(200,200,120))
        rows.append(im)
s=Image.new('RGB',(rows[0].width,sum(r.height+3 for r in rows)),(255,255,0)); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+3
s.save(o,quality=85)
