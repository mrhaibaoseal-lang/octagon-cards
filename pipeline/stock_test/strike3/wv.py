import sys; from walk100 import *; from PIL import Image,ImageDraw
W,H,n=95,150,20; rows=[]
for s in sys.argv[2:]:
    G,X=walk(s); h=X[:,0]; v=h[60:]-h[:-60]; sp=np.hypot(v[:,0],v[:,2]); d=v/np.linalg.norm(v,axis=1)[:,None]
    # 找最直的 4 秒
    k=240; best=max(range(0,len(h)-k-61,15),key=lambda i:np.linalg.norm((h[i+k]-h[i])[[0,2]])-.0*i) if len(h)>k+80 else 0
    fw=h[best+k]-h[best]; fw[1]=0; L=np.linalg.norm(fw); fw/=L; sd=np.cross([0,1,0],fw); print(s,len(h)/60,'起',best/60,'4秒走',round(L,2))
    im=Image.new('RGB',(W*n*2//2,H*2),(18,18,26)); D=ImageDraw.Draw(im); fl=np.percentile(X[:,[7,8],1],5)-.085
    for c in range(n):
        f=best+int(c*k/n/2)
        for r,e in enumerate((fw,sd)):
            x=((X[f]-X[f,0])@e)*68+W*c+W/2; y=H*(r+1)-8-(X[f][:,1]-fl)*72
            for j in range(1,22): p=PA[j]; D.line([(x[p],y[p]),(x[j],y[j])],fill=(150,60,50) if j in(1,4,7,10,13,16,18,20) else (255,110,90),width=3)
            D.ellipse([x[15]-8,y[15]-14,x[15]+8,y[15]+4],outline=(255,110,90),width=2)
    D.text((4,2),f'{s} {L/4:.2f} m/s',fill=(255,255,0)); rows.append(im)
s=Image.new('RGB',(rows[0].width,sum(r.height+3 for r in rows)),(255,255,0)); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+3
s.save(sys.argv[1],quality=85)
