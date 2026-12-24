"""讓開手臂時的修正量只在幾格內變化會抽動：把「讓開前後的差」做時間平滑。python3 armsm.py 前.json 現在.json 招..."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]));B=[x.replace('mixamorig','') for x in b['bones']]
for k in sys.argv[3:]:
    for i in(0,1):
        x,y=[np.array(d['takes'][k]['f'][i]['q'],float).reshape(-1,len(B),4) for d in(a,b)]
        for j,n in enumerate(B):
            if n[4:] not in('Arm','ForeArm','Hand') and n[5:] not in('Arm','ForeArm','Hand'): continue
            p=R.from_quat(x[:,j]);d=(p.inv()*R.from_quat(y[:,j])).as_rotvec()
            if abs(d).max()<.01: continue
            q=(p*R.from_rotvec(G1(d,3.5,axis=0,mode='nearest'))).as_quat(); q*=np.sign((q*y[:,j]).sum(1))[:,None]; y[:,j]=np.round(q*1e4)
        b['takes'][k]['f'][i]['q']=y.astype(int).reshape(-1).tolist()
json.dump(b,open(sys.argv[2],'w'))
