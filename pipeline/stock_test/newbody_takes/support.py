"""支撐腿逐格數字：骨盆、胸、頭、腳尖、膝蓋的方向，傾斜，腿長，落點。python3 support.py dn.json 招,招 [每幾格]（只給高踢用）"""
import json,sys,numpy as np
from pose import *
d=json.load(open(sys.argv[1]));UP=json.load(open('upright.json'));B=d['bones'];st=int(sys.argv[3]) if len(sys.argv)>3 else 5
for k in sys.argv[2].split(','):
    T=d['takes'][k];i=0;m=Man(T,0,B,UP[T['who'][0]]);s='Left' if k=='high_t' else 'Right';o='Right' if s=='Left' else 'Left';g=1 if s=='Left' else -1
    yaw=lambda b,v=[0,0,1]:np.degrees(np.unwrap(np.arctan2(*m.D0[b].apply(v)[:,[2,0]].T)))*-g
    p=lambda b:m.P0[:,m.ix[b]]*[1,1,g]
    toe=p(s+'ToeBase')-p(s+'Foot');ty=np.degrees(np.unwrap(np.arctan2(toe[:,2],toe[:,0])))*-1
    H,C=yaw('Hips'),yaw('Spine2'); hd=yaw('Head')
    kn=p(s+'Leg')-(p(s+'UpLeg')+p(s+'Foot'))/2; ky=np.degrees(np.arctan2(-kn[:,2],kn[:,0])); L=np.linalg.norm(p(s+'UpLeg')-p(s+'Foot'),axis=1)
    lean=lambda b:np.degrees(np.arccos(m.D0[b].apply([0,1,0])[:,1]))
    print(k,'t 骨盆 胸 頭 腳尖 膝 | 傾H C | 胯高 腿長 膝折 | 支腳xyz | 趾根xyz | 踢腳xyz | 髖xyz')
    for n in range(0,T['n'],st):
        f=lambda v:' '.join(f'{x:5.2f}' for x in v)
        print(f"{n/60:.2f} {H[n]:5.0f} {C[n]:5.0f} {hd[n]:5.0f} {ty[n]:5.0f} {ky[n]:5.0f} | {lean('Hips')[n]:3.0f} {lean('Spine2')[n]:3.0f} | {m.P0[n,0,1]:.2f} {L[n]:.2f} {np.linalg.norm(kn[n])*100:3.0f} | {f(p(s+'Foot')[n])} | {f(p(s+'ToeBase')[n])} | {f(p(o+'Foot')[n])} | {f(p('Hips')[n])}")
