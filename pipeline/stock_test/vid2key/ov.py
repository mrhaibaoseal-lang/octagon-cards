# 把算出的骨架疊回影片：python ov.py 名稱 [圖寬]
import sys,cv2; from lib import *
n=sys.argv[1]; T,X=load(n); src=sys.argv[2] if len(sys.argv)>2 else n; w=640
B=[(5,6),(5,7),(7,9),(6,8),(8,10),(11,12),(5,11),(6,12),(11,13),(13,15),(12,14),(14,16),(0,17),(15,18),(16,19)]
c=cv2.VideoCapture(f'/tmp/vid/{src}.mp4'); th=[]
for k,t in enumerate(T):
    ok,i=c.read()
    for p,cs in((0,((60,60,255),(0,170,255))),(1,((255,140,0),(255,255,0)))):
        P=X[k,p]
        if np.isnan(P).any(): continue
        u=np.stack([P[:,0]/-P[:,2]*1900+960,-P[:,1]/-P[:,2]*1900+540],1)
        for a,b in B: cv2.line(i,tuple(map(int,u[a])),tuple(map(int,u[b])),cs[1] if (a in(6,8,12,14,16) and b in(8,10,14,16,19)) else cs[0],9)
    cv2.putText(i,f'{t:.2f}',(20,80),0,2.5,(0,255,255),6); th.append(cv2.resize(i,(480,270)))
C=5; th+=[th[0]*0]*(-len(th)%C); cv2.imwrite(f'/tmp/vid/{n}_ov.jpg',np.vstack([np.hstack(th[r:r+C]) for r in range(0,len(th),C)]))
