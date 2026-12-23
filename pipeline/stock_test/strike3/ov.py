# 整段縮圖：每 step 秒一格。ov.py out step id[:t0-t1] ...
import sys; from sm import *; from PIL import Image,ImageDraw
o,dt=sys.argv[1],float(sys.argv[2]); W,H=120,150; rows=[]; n=22
for a in sys.argv[3:]:
    i,_,r=a.partition(':'); Z=two(i); L=len(Z[0][1])/60; t0,t1=map(float,r.split('-')) if r else (0,L); t1=min(t1,L); fl=min(np.percentile(X[:,[7,8],1],3) for G,X in Z)-.08
    im=Image.new('RGB',(W*n,H),(18,18,26)); D=ImageDraw.Draw(im); T=np.arange(t0,t1,max(dt,(t1-t0)/n))[:n]
    for k,t in enumerate(T):
        f=min(int(t*60),len(Z[0][1])-1); A,B=Z[0][1][f],Z[1][1][f]; m=(A[0]+B[0])/2; d=B[0]-A[0]; d[1]=0; d/=np.linalg.norm(d)+1e-6; e=d*.94+np.cross(d,[0,1,0])*.34; ox=W*k+W/2
        for X,G,cl,c2 in((A,Z[0][0][f],(255,110,90),(150,60,50)),(B,Z[1][0][f],(110,170,255),(50,90,160))):
            x=((X-m)@e)*60+ox; y=H-8-(X[:,1]-fl)*62
            for j in range(1,22): p=PA[j]; D.line([(x[p],y[p]),(x[j],y[j])],fill=c2 if j in(1,4,7,10,13,16,18,20) else cl,width=2)
            hx,hy=x[15],y[15]-5; D.ellipse([hx-7,hy-8,hx+7,hy+8],outline=cl,width=2); nz=X[15]+G[15]@[0,.07,.18]; D.line([hx,hy,((nz-m)@e)*60+ox,H-8-(nz[1]-fl)*62],fill=(255,255,140),width=2)
        D.text((ox-W/2+3,2),f'{t:.2f}',fill=(200,200,120))
    D.text((45,2),a,fill=(255,255,0)); rows.append(im)
s=Image.new('RGB',(W*n,(H+3)*len(rows)),(255,255,0))
for k,r in enumerate(rows): s.paste(r,(0,k*(H+3)))
s.save(o,quality=85)
