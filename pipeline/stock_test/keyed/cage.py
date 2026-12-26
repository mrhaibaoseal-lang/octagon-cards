"""籠邊共用：籠面在 x=W（藍方背後），藍方面向 -x。以下是「藍方背貼籠、紅方低頭頂住抱腰」的共同姿勢"""
from grips import *
W=.17
R=lambda *L:[(t,v) for t,v in L]
def hip(t,s,al=.75): o=-s; return (t,('b',1,'Hips',al,(-.8,0,.68*o),.05),(0,'Spine2',(-.25,-.2,1.*s)),(1,'Hips',(-.25,-.1,-o)),(1,'Hips',(.95,0,-.3*o)),.8)
def rib(t,s,al=1.9): o=-s; return (t,('b',1,'Hips',al,(-.12,0,o),.06),(0,'Spine2',(-.2,.05,1.*s)),(1,'Hips',(-.45,.85,-.25*o)),(1,'Hips',(.1,0,-o)),.9)
def sho(t,s,al=.55): return (t,('b',0,'Spine2',al,(-.85,0,-.75*s),.035),(1,'Spine2',(.1,-.35,1.*s)),(0,'Spine2',(0,-1,.35*s)),(0,'Spine2',(.85,0,.75*s)),.75)
def grab(t,me,s,al=.75): o=-s; w=1-me; return (t,('b',w,'Hips',al,(-.8,0,.68*o),.05),(me,'Spine2',(-.25,-.2,1.*s)),(w,'Hips',(-.25,-.1,-o)),(w,'Hips',(.95,0,-.3*o)),.8)
def over(t,me,s,al=.55): o=-s; w=1-me; return (t,('b',w,'Spine2',al,(-.85,0,.75*o),.035),(me,'Spine2',(.1,-.35,1.*s)),(w,'Spine2',(0,-1,-.35*o)),(w,'Spine2',(.85,0,-.75*o)),.75)
def side(t,me,s,al=.0): o=-s; w=1-me; return (t,('b',w,'Spine2',al,(.35,0,o),.045),(me,'Spine2',(-.2,-.8,.8*s)),(w,'Spine2',(-.7,.6,0)),(w,'Spine2',(-.2,0,-o)),.8)
def neck(t,me,s): w=1-me; return (t,('b',w,'Head',.15,(-.7,0,-.8*s),.04),(me,'Spine2',(.1,-.3,1.*s)),(w,'Head',(-.75,.05,.75*s)),(w,'Head',(.7,0,.7*s)),.6)
def ft(P,yaw,f,l,y=.078,dy=0,heel=0): h=np.radians(yaw); a=np.array([np.cos(h),np.sin(h)]); b=np.array([np.sin(h),-np.cos(h)]); q=np.array([P[0],P[-1]])+a*f+b*l; return (round(q[0],3),y,round(q[1],3),yaw+dy,heel)
def waist(t,me,s,al=.95): o=-s; w=1-me; return (t,('b',w,'Hips',al,(.6,0,o),.075),(me,'Spine2',(-.35,-.8,.75*s)),(w,'Hips',(-.6,.5,0)),(w,'Hips',(-.1,0,-o)),.8)
def cap(t,me,s,al=.75,g=.095): o=-s; w=1-me; return (t,('b',w,'Spine2',al,(.35,0,o),g),(me,'Spine2',(-.1,.05,1.*s)),(w,'Spine2',(-.8,.45,.1*o)),(w,'Spine2',(-.2,-.3,-o)),.92)
def thighc(t,s,al=.72,g=.055): # 籠邊版：手肘往外開大一點，前臂從大腿外側繞過去
    b='RightUpLeg' if s>0 else 'LeftUpLeg'; o=-s
    return (t,('b',1,b,al,(-.5,0,.87*o),g),(0,'Spine2',(-.2,-.2,1.*s)),(1,b,(-.8,.1,-.5*o)),(1,b,(.5,0,-.87*o)),.75)
def waistx(t,me,s,al=.95): o=-s; w=1-me; return (t,('b',w,'Hips',al,(-.1,0,o),.13),(me,'Spine2',(-.35,-.8,.75*s)),(w,'Hips',(-.6,.5,0)),(w,'Hips',(-.1,0,-o)),.8)
def press2(t,me,s,al=.5,g=.085): o=-s; w=1-me; return (t,('b',w,'Spine2',al,(1,0,.7*o),g),(me,'Spine2',(-.1,.1,1.*s)),(w,'Spine2',(-.15,1,.15*o)),(w,'Spine2',(-1,0,-.5*o)),.95)
def breathe(K,t0,T):
    """結尾不要僵住：t0 以後骨盆微微沉浮、胸口跟著呼吸用力，兩人不同步"""
    for i,k in enumerate(K):
        for n,amp in(('P',(.004,.010,.003)),('C',(1.5,2.2,.8)),('H',(1.,2.,.6))):
            L=k[n]; b=[x for x in L if x[0]<=t0]; e=[x[1] for x in L if x[0]>t0] or [L[-1][1]]; m=np.ravel(e[0]).astype(float); t=t0+.24; q=0; out=[]
            while t<T+.12: a=(1 if q%2 else -1)*(1 if i==0 else -.8); out.append((round(min(t,T),3),tuple(np.round(m+a*np.r_[amp,np.zeros(len(m)-3)],4)))); t+=.27+.03*i; q+=1
            k[n]=b+out
    return K
def nape2(t,s,al=.72): return (t,('b',0,'Spine2',al,(-.9,0,-.6*s),.035),(1,'Spine2',(.1,-.3,1.*s)),(0,'Spine2',(-.15,-.9,.45*s)),(0,'Spine2',(.8,0,.6*s)),.7)

def adj(K,TW):
    """套用 tune.py 找到的小幅修正：每項是 (誰,欄位,t0,t1,{第幾個數:加多少})"""
    import copy
    K=copy.deepcopy(K)
    for w,f,t0,t1,D in TW:
        f0,_,sub=f.partition('.'); L=K[w][f0]
        for i,k in enumerate(L):
            if not t0-1e-6<=k[0]<=t1+1e-6: continue
            k=list(k)
            if not sub: v=[float(q) for q in np.ravel(k[1])]
            elif sub=='e': st=isinstance(k[2][1],str); v=list(map(float,k[2][-1] if st else k[2]))
            elif sub=='w': # 世界座標的落點（公尺），只動 'w' 種類
                if k[1][0]!='w': continue
                v=[float(q) for q in k[1][1]]
            else:
                q=list(k[1]); 
                if q[0]!='b': continue
                j={'p':4,'g':5,'a':3}[sub]; v=list(map(float,q[j])) if sub=='p' else [float(q[j])]
            for z,x in D.items(): v[z]+=x
            if not sub: k[1]=tuple(v)
            elif sub=='w': k[1]=('w',tuple(v))
            elif sub=='e': k[2]=(*k[2][:-1],tuple(v)) if st else tuple(v)
            else: q[j]=tuple(v) if sub=='p' else v[0]; k[1]=tuple(q)
            L[i]=tuple(k)
    return K
