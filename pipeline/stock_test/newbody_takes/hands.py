"""手的位置直接擺：每個關鍵時刻寫手腕在哪（胸口座標 c 或頭座標 h，公分，x 往左、y 往上、z 往前）和手肘朝向，中間平滑過去。
用法：pose_arms(M, {'Left':[(秒, 'h'或'c', (x,y,z), (手肘朝向), 前臂扭轉度), ...], 'Right':[...]})"""
from pose import *
from scipy.ndimage import gaussian_filter1d as G1
REST=np.array([0,-1.,0])
def frame(d,h): h=un(h-d*np.dot(h,d)); return np.stack([h,d,np.cross(h,d)],1)
def arm(m,n,sd,goal,pole,tw=0.):
    a,f,h=[sd+x for x in('Arm','ForeArm','Hand')]; ix=m.ix; A=m.P[n,ix[a]]; L1,L2=np.linalg.norm(m.off[f]),np.linalg.norm(m.off[h]); d=goal-A; l=np.linalg.norm(d); g=np.clip(l,L1*.72,(L1+L2)*.985); d=d/l
    x=(L1*L1-L2*L2+g*g)/(2*g); y=np.sqrt(max(L1*L1-x*x,0)); p=un(pole-d*np.dot(pole,d)); E=A+d*x+p*y; H=A+d*g; u,v=un(E-A),un(H-E); hx=un(np.cross(u,v)); R0=np.array([-1.,0,0]) # 手垂下時手肘往前彎的軸
    for b,c,w in((a,f,u),(f,h,v)): m.setD(b,n,R.from_matrix(frame(w,hx)@frame(un(m.U[b].apply(m.off[c])),R0).T))
    if tw: m.setD(f,n,R.from_rotvec(v*tw*(1 if sd=='Left' else -1),degrees=True)*m.D(f,n))
    m.setD(h,n,m.D(f,n)); m.fk(n); return max(0,l-g)
def pose_arms(m,keys,cl=None,s=1.5):
    miss=0
    for sd,K in keys.items():
        T=np.array([k[0] for k in K]); G=[];Pl=[];W=[]
        for n in range(m.n):
            C=m.D('Spine2',n); o=m.P[n,m.ix['Spine2']]; hp=m.P[n,m.ix['Head']]; Hd=m.D('Head',n)
            z=Hd.apply([0,0,1]); z=un(z-C.apply([0,1,0])*np.dot(z,C.apply([0,1,0]))*.7); yv=C.apply([0,1,0]); xv=un(np.cross(yv,z)); F=R.from_matrix(np.stack([xv,un(np.cross(z,xv)),z],1)) # 頭的朝向、胸口的上下
            pos=lambda k:C.inv().apply((o+C.apply(np.array(k[2])/100) if k[1]=='c' else hp+F.apply(np.array(k[2])/100))-o)
            t=n/60; j=int(np.clip(np.searchsorted(T,t)-1,0,len(K)-2)); u=np.clip((t-T[j])/(T[j+1]-T[j]),0,1); u=u*u*(3-2*u); a,b=K[j],K[j+1]
            G.append((1-u)*pos(a)+u*pos(b)); Pl.append((1-u)*np.array(a[3],float)+u*np.array(b[3],float)); W.append((1-u)*a[4]+u*b[4])
        G,Pl,W=[G1(np.array(x),s,axis=0,mode='nearest') for x in(G,Pl,W)]
        for n in range(m.n):
            C=m.D('Spine2',n); cl=='keep' or m.setD(sd+'Shoulder',n,C*(cl[sd] if cl else m.D0['Spine2'][0].inv()*m.D0[sd+'Shoulder'][0])); m.fk(n); miss=max(miss,arm(m,n,sd,m.P[n,m.ix['Spine2']]+C.apply(G[n]),C.apply(Pl[n]),W[n]))
    return miss*100
