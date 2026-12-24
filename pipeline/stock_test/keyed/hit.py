"""地面打擊共用：舉手、轉肩、砸下去、停住、收回。數字照 GPT 騎乘砸拳逐格量的結果（使用者說做得非常好）：
拳頭舉到高過頭、離對方臉約 1 公尺；肩膀從後甩到前約 55～70 度；0.17 秒內打到，最快 7～8 m/s；打中後上身再往下跟 0.08 秒。
s=+1 左手、-1 右手；me 是打的人，it 是被打的人。朝向都以打的人面向 yaw 為準。"""
from grips import *
from cage import adj,breathe
E=lambda me,v,s:(me,'Spine2',(v[0],v[1],v[2]*s))
def hk(t,p,e,f,n,g=0): return (t,p,e,f,n,g)
def rdy(t,me,s,x=.30,y=.12,z=.17): # 沒出拳的手：握拳擋在自己下巴前
    return hk(t,('c',me,(x,y,z*s)),E(me,(.3,-1,.45),s),E(me,(.35,.9,-.3),s),E(me,(-.5,.2,-.8),s))
def cock(t,me,s,x=.24,y=.25,z=.43,e=(-.03,.12,1)): return hk(t,('c',me,(x,y,z*s)),E(me,e,s),'f',E(me,(.35,-.95,-.05),s)) # 舉到最高
def face(it,side=.35,al=.32,g=.075): return ('b',it,'Head',al,(1,0,side),g) # 臉頰：side>0 是被打的人的左臉
def land(t,me,s,p,e=(.99,.10,.25)): return hk(t,p,E(me,e,s),'f',E(me,(0,-.9,.45),s))
def punch(T,me,s,p,wind=.17,hold=.07,**k): # 出拳手的三個關鍵格：舉高、打中、停住
    return [cock(T-wind,me,s,**k),land(T,me,s,p),land(T+hold,me,s,('f',T,p))]
def swing(T,s,yaw,up,down,wind=.20,tw=40,roll=16,push=3): # 出拳時胸口的關鍵格：(朝向,前傾,側傾)
    return [(T-wind,(yaw-s*tw,up,s*roll)),(T-.005,(yaw+s*tw*.42,down,-s*roll)),(T+.085,(yaw+s*tw*.72,down+push,-s*roll*1.5))]
def snap(T,s,H,turn=44,up=10): # 被打中的頭：甩向一側、下巴抬起來，再慢慢轉回來
    y,l,r=H; return [(T-.02,(y,l,r,0)),(T+.05,(y,l+up*.6,r,-s*turn*.8)),(T+.11,(y,l+up,r,-s*turn)),(T+.34,(y,l+up*.3,r,-s*turn*.35))]
def seq(*L): # 合併關鍵格，依時間排好，同時間的後面蓋前面
    d={}
    for x in L:
        for k in (x if isinstance(x,list) else [x]): d[round(k[0],3)]=k
    return [(t,*d[t][1:]) for t in sorted(d)]
def ecock(t,me,s,v=(.17,.26,.24),e=(.05,.55,1)): return hk(t,('c',me,(v[0],v[1],v[2]*s)),E(me,e,s),E(me,(-.2,.5,-.75),s),E(me,(.3,-.8,-.4),s)) # 肘擊蓄力：手收到耳邊、手肘抬高
def elbow(T,me,s,p,wind=.17,hold=.07,d=(-.25,.45,-.85),**k): # 肘擊：手肘落在 p，前臂橫過自己胸前
    q=('e',p,E(me,d,s)); n=E(me,(.3,-.8,-.4),s)
    return [ecock(T-wind,me,s,**k),hk(T,q,'e','f',n),hk(T+hold,('f',T,q),'e','f',n)]
def cover(t,it,s,x=.32,y=.13,z=.21): return hk(t,('c',it,(x,y,z*s)),E(it,(.6,-.45,.65),s),E(it,(.1,.7,-.2),s),E(it,(-.35,.2,-.8),s)) # 躺著護臉
def onchest(t,me,s,it,side,al=.45,g=.035): # 掌心壓在對方胸口
    return hk(t,('b',it,'Spine2',al,(1,0,side),g),E(me,(-.1,-.3,1),s),(it,'Spine2',(0,1,-side*.6)),(it,'Spine2',(-1,0,-side)),.9)
# 仰躺在墊子上：膝蓋彎著、腳踩地
def supine(T,x=0,H=(180,-66,0)): return dict(P=[(0,(x,.10,0)),(T,(x,.10,0))],Pd=[(0,(180,-90,0)),(T,(180,-90,0))],C=[(0,(180,-98,0)),(T,(180,-98,0))],H=[(0,(*H,0)),(T,(*H,0))],
 FL=[(0,(x-.62,.085,.15,178,0)),(T,(x-.62,.085,.15,178,0))],FR=[(0,(x-.62,.085,-.15,184,0)),(T,(x-.62,.085,-.15,184,0))],KL=[(0,(-.2,1,.1)),(T,(-.2,1,.1))],KR=[(0,(-.2,1,-.1)),(T,(-.2,1,-.1))],SH=[(0,(6,)),(T,(6,))])
