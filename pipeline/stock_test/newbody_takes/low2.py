"""低踢：對手左右對調站架，讓前腿大腿外側朝向踢來的腿。python3 low2.py 動作檔 輸出"""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R
A=json.load(open(sys.argv[1])); B=[b.replace('mixamorig','') for b in A['bones']]; sw=lambda b:b.replace('Left','#').replace('Right','Left').replace('#','Right')
for k in('low_m','low_t'):
    f=A['takes'][k]['f'][1]; q=np.array(f['q'],float).reshape(-1,len(B),4); r=np.empty_like(q)
    for j,b in enumerate(B): r[:,B.index(sw(b))]=q[:,j]*[1,-1,-1,1]
    h=B.index('Hips'); r[:,h]=(R.from_euler('y',180,degrees=True)*R.from_quat(r[:,h])).as_quat()*1e4
    for j in range(len(B)):
        g=np.sign((r[1:,j]*r[:-1,j]).sum(1)); r[1:,j]*=np.cumprod(np.where(g==0,1,g))[:,None]
    f['q']=np.round(r).astype(int).reshape(-1).tolist(); p=np.array(f['p'],float).reshape(-1,3); p[:,2]*=-1; f['p']=p.round(4).reshape(-1).tolist()
json.dump(A,open(sys.argv[2],'w'))
