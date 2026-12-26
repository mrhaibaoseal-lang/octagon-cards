from ang import *
from kf import rot
def T(n): return np.array([float(x) for x in open(f'/tmp/vid/{n}.t').read().split()])
t1,t2=T('a1'),T('a2'); OFF=11.1
A1=frames('a1',0); A2=frames('a2',0); B1=frames('a1',1); B2=frames('a2',1)
# 角度一：躺平時骨盆的「上」要指向 -x
u=A1['Hips'][t1<=1.0][:,:,1].mean(0); a=np.degrees(np.arctan2(u[2],-u[0])); C1=min((rot([0,1,0],s*a) for s in(1,-1)),key=lambda R:abs((R@u)[2])); u=C1@u
print('修正後骨盆上',u.round(2),'前',(C1@A1['Hips'][t1<=1][:,:,0].mean(0)).round(2))
# 角度二→一：紅的胸、頭、骨盆朝向應該一樣，找繞直軸的旋轉
D=[]
for k,t in enumerate(t2):
    j=np.abs(t1+OFF-t).argmin()
    if abs(t1[j]+OFF-t)>.2: continue
    for b in('Spine2',):
        R=C1@A1[b][j]@A2[b][k].T; r=Ro.from_matrix(R).as_rotvec(degrees=True); D.append((t,np.degrees(np.arctan2(R[0,2]-R[2,0],R[0,0]+R[2,2])),R[1,1]))
for d in D: print(*np.round(d,2),end=' | ')
g=np.array([d[1] for d in D if d[2]>.8]); y=np.degrees(np.angle(np.exp(1j*np.radians(g)).mean())); print('\n角度二轉',y.round(0),'散',g.round(0)); C2=rot([0,1,0],y)
def show(nm,F,t,C,yaw,x0):
    print(nm); p={b:np.array(x0,float) for b in F}
    for k in range(len(F['Hips'])):
        s=f'{t[k]:5.2f} '
        for b in F: p[b]=solve(C@F[b][k],yaw,p[b]); s+=f"{b[:4]} "+' '.join(f'{v:5.0f}' for v in p[b])+' ｜'
        print(s)
if __name__=='__main__':
    show('紅 角度一',A1,t1,C1,0,(-85,0,0)); show('藍 角度一（前六格可信）',{b:B1[b][:6] for b in B1},t1,C1,180,(30,0,0)); show('藍 角度二',B2,t2-OFF,C2,180,(50,0,0))
    X1=load('a1')[1]@C1.T; X2=load('a2')[1]@C2.T
    np.savez('/tmp/vid/x.npz',X1=X1,X2=X2,t1=t1,t2=t2-OFF)
