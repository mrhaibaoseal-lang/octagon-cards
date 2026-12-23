# 每候選一列：側面 9 格＋斜正面 9 格。sh3.py out dt id:wS@t ...
import sys; from sm import *; from PIL import Image,ImageDraw
o,dt=sys.argv[1],float(sys.argv[2]); W,H=150,165; n=9; rows=[]
for a in sys.argv[3:]:
    i,r=a.split(':'); w=int(r[0]); t=float(r.split('@')[1]); Z=two(i); (Ga,A),(Gb,B)=Z; f0=int(t*60); d=B[f0,0]-A[f0,0]; d[1]=0; d/=np.linalg.norm(d); z=np.cross(d,[0,1,0]); fl=np.percentile(np.r_[A[:,[7,8],1],B[:,[7,8],1]],3)-.08
    im=Image.new('RGB',(W*n*2,H),(18,18,26)); D=ImageDraw.Draw(im)
    for vi,e in enumerate((d,z*(-.8)+d*.6)):
        for k in range(n):
            f=int((t+(k-5)*dt)*60); f=max(0,min(len(A)-1,f)); m=(A[f0,0]+B[f0,0])/2; ox=W*(k+vi*n)+W/2; oy=H-8; s=78
            D.line([(ox-W/2+3,oy),(ox+W/2-3,oy)],fill=(70,70,80))
            for q_,(X,G,cl,c2) in enumerate(((A,Ga,(255,110,90),(150,60,50)),(B,Gb,(110,170,255),(50,90,160)))):
                x=(X[f]-m)@e; y=X[f][:,1]-fl
                for j in range(1,22): p=PA[j]; D.line([(ox+x[p]*s,oy-y[p]*s),(ox+x[j]*s,oy-y[j]*s)],fill=c2 if j in(1,4,7,10,13,16,18,20) else cl,width=3)
                h=X[f][15]+G[f][15]@[0,.07,.02]; hx=ox+((h-m)@e)*s; hy=oy-(h[1]-fl)*s; D.ellipse([hx-9,hy-11,hx+9,hy+11],outline=cl,width=2)
                for v in(20,21): D.ellipse([ox+x[v]*s-4,oy-y[v]*s-4,ox+x[v]*s+4,oy-y[v]*s+4],fill=c2 if v==20 else cl)
            D.text((ox-W/2+4,2),f'{f/60:.2f}'+('*' if k==5 else ''),fill=(200,200,120))
    D.text((60,2),a,fill=(255,255,0)); rows.append(im)
s=Image.new('RGB',(rows[0].width,sum(r.height+3 for r in rows)),(255,255,0)); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+3
s.save(o,quality=85)
