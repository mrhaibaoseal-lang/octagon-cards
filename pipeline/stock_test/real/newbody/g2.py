import numpy as np,json
from scipy.spatial.transform import Rotation as Ro
z=np.load('old.npz'); names=[str(x) for x in z['names']]; rest=json.load(open('/tmp/w/site/m_rest.json')); G=[]
for b,n in enumerate(names):
    hd=np.linalg.inv(z['ibm'][b])[:3,3]; q=rest[n]; R=Ro.from_quat(q['g']).as_matrix(); G.append((R,hd-R@np.array(q['h'])))
r=z['r']; p=z['p']; o=np.zeros_like(p)
for b,(R,t) in enumerate(G): o+=((z['W']*(z['JN']==b)).sum(1))[:,None]*(r@R.T+t)
e=np.linalg.norm(o-p,axis=1)[z['ok']]; print('重建誤差',np.percentile(e,[50,90,99,100]).round(4))
np.savez('guard.npz',R=np.array([a for a,_ in G]),t=np.array([b for _,b in G]))
