"""照片姿勢 → 試看頁用：python posejson.py 代號 → /tmp/pose_代號.json（每根骨頭的全身旋轉四元數、髖部位置、鏡頭）"""
import sys,json; K=sys.argv[1]; import fitpose as fp; from fitpose import *
x=np.load(H+f'pose_{K}.npz')['x']; rot,root=un(x); R_,t_=G.fk({**G.fist,**rot},root); RE=json.load(open(S+K+'_rest.json')); q={}; D_,acc=load(S+K+'.glb'); ib=acc(D_['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
for i,n in enumerate(G.names): q[n]=(Ro.from_matrix(R_[i])*Ro.from_quat(RE[n]['g']).inv()*Ro.from_matrix(np.linalg.inv(ib[i])[:3,:3])).as_quat().tolist()
order=[]; 
def go(i):
    if i in order: return
    if G.par[i]>=0: go(G.par[i])
    order.append(i)
[go(i) for i in range(len(G.names))]; h=G.ix['Hips']; hp=(R_[h]@G.J[h]+t_[h])/G.sc
jw={n:(R_[i]@G.J[i]+t_[i]).tolist() for i,n in enumerate(G.names)}
json.dump(dict(jw=jw,sc=G.sc.tolist(),order=[G.names[i] for i in order],q=q,hip=hp.tolist(),cy=float(cy),dist=DST,F=float(F),W=Ww,H=Hh),open(f'/tmp/pose_{K}.json','w'))
