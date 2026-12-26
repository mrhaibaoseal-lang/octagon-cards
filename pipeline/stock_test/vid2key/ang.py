# BVH → 我們的 (朝向固定, 前傾, 側倒, 轉) 角度與身體座標；python ang.py 名稱 哪個人 固定朝向 [地面傾斜]
import sys; from lib import *; from kf import body; from scipy.optimize import least_squares
X180=np.diag([1.,-1,-1]); Z=np.array([[0,0,1.],[0,1,0],[1,0,0]]).T # 站直面向 z：前,上,左
def frames(n,w,cam=np.eye(3)):
    nm,R,P=bvh(f'/tmp/vid/{n}_{w}.bvh'); o={}
    for b in('Hips','Spine2','Head'): o[b]=np.array([cam@r@Z for r in R[nm.index(b)].as_matrix()])
    return o
def solve(M,yaw,x0): # 固定朝向，解前傾、側倒、轉
    f=lambda x:(body(yaw,*x)-M).ravel(); r=[least_squares(f,q) for q in(x0,(x0[0],x0[1]+60,x0[2]),(x0[0],x0[1]-60,x0[2]),(-60,0,0),(60,0,0))]; ok=[q for q in r if q.cost<.02] or r
    return min(ok,key=lambda q:np.abs(q.x-x0).sum()).x
if __name__=='__main__':
    n,w,yaw=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); F=frames(n,w); T=[float(x) for x in open(f'/tmp/vid/{n}.t').read().split()]; p={b:np.array([-80 if yaw==0 else 40,0,0.]) for b in F}
    for k in range(len(F['Hips'])):
        s=f'{T[k]:5.2f} '
        for b in F: p[b]=solve(F[b][k],yaw,p[b]); s+=f"{b[:4]} "+' '.join(f'{v:5.0f}' for v in p[b])+' ｜'
        print(s)
