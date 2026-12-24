"""纏抱共用：走步、站架、扣後頸（紅 0 在 -x 側面向 +x，藍 1 面向 -x）"""
from hit import *
from cage import *
from grips import air,onback
def foot(x,z,yaw,heel=0): return (x,round(.078+.0024*max(heel,0),3),z,yaw,heel)
def walk(p0,*S,T): # 走步：p0=(x,z,朝向,腳跟)，每步 (抬腳,落地,x,z,朝向,腳跟)；沒走的時候腳釘在原地
    o=[(0,foot(*p0))]; q=p0
    for t0,t1,*q1 in S:
        a,b=np.array(q),np.array(q1); m=a*.45+b*.55; o+=[(t0,foot(*q)),(round((t0+t1)/2,3),(round(m[0],3),.17,round(m[1],3),round(m[2],1),round(max(q[3],10)+8,1))),(t1,foot(*q1))]; q=tuple(q1)
    return o+[(T,foot(*q))]
def shift(L,dx,dt=0): return [(round(t+dt,3),(round(v[0]+dx,3),*v[1:])) for t,v in L]
free=lambda t,me,s,x=.42,y=.02,z=.36,g=.5: hk(t,('c',me,(x,y,z*s)),E(me,(-.1,-.6,1),s),E(me,(.9,.4,-.1),s),E(me,(-.1,-.3,-1),s),g) # 空手往前伸，準備去抓
