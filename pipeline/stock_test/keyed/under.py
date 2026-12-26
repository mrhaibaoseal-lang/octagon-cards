"""下位（被壓住、躺著、龜式）的人也要動：頂髖、踩腳、推髖、扣手腕。各段在最後疊上去，不改原本的關鍵格。
全部直接改 K。w 是誰（0 紅、1 藍），f 是欄位（P、Pd、C、H、FL、FR、KL、KR），D 是 {第幾個數:加多少}"""
import numpy as np
from grips import *
def _put(K,w,f,T,D,g): # 在 T 這些時間補關鍵格，再加上 g(t)×D
    L=K[w][f]; ts=sorted({round(k[0],3) for k in L}|{round(t,3) for t in T}); n=len(np.ravel(L[0][1])); v={t:ch(L,t).copy() for t in ts}
    for t in ts:
        for i,x in D.items():
            if i<n: v[t][i]+=x*g(t)
    K[w][f]=[(t,tuple(np.round(v[t],4))) for t in ts]
sm=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
def bump(K,w,f,t0,tp,t1,D): _put(K,w,f,[t0,tp,t1],D,lambda t:sm((t-t0)/(tp-t0)) if t<=tp else sm((t1-t)/(t1-tp))) # 出去再回來
def shift(K,w,f,t0,t1,D): _put(K,w,f,[t0,t1],D,lambda t:sm((t-t0)/(t1-t0))) # t0 到 t1 之間移過去，之後留在那裡
def step(K,w,s,t0,t1,D,up=.05): # 抬腳換一個地方踩
    m=(t0+t1)/2; _put(K,w,'F'+s,[t0,m,t1],D,lambda t:sm((t-t0)/(t1-t0))); bump(K,w,'F'+s,t0,m,t1,{1:up})
def bridge(K,w,t0,tp,t1,y=.06,tilt=-9,roll=0,ride=None,k=.7,up=1): # 頂髖：骨盆抬高、肩膀留在墊子上；ride 是騎在上面、要跟著被頂起來的人；整個人滾過 180 度的段 up=-1
    bump(K,w,'P',t0,tp,t1,{1:y*up}); bump(K,w,'Pd',t0,tp,t1,{1:tilt,2:roll})
    if ride is not None: bump(K,ride,'P',t0,tp,t1,{1:y*k*up})
def hipf(t,me,s,al=.5): # 掌根推住對方髖部前側（兩人面對面，自己的左手對到對方的右邊）
    o=1-me; return (t,('b',o,'Hips',al,(.7,0,-.75*s),.085),(me,'Spine2',(.2,-.6,1.*s)),(o,'Hips',(-.3,.2,-1.*s)),(o,'Hips',(-.8,0,.6*s)),.8)
def elb(t,me,s,p): # 從外側扣住對方撐在自己胸口的那隻前臂。p 是自己胸口座標裡的一點，要先算好
    # （紅先解、藍後解：紅的手如果寫 ('a',1,…) 去抓藍的手臂，抓到的是藍還沒擺好的手臂）
    return (t,('c',me,p),(me,'Spine2',(.1,-.7,1.*s)),(me,'Spine2',(.8,.55,0)),(me,'Spine2',(0,-.1,-1.*s)),.7)
def fit(K,w,L,ride=None,h=.5): # 貼地修正（back.py --fit 算出來的）：L 是 [(秒, 骨盆高度加多少公尺, 胸口前後傾加多少度)…]，頭尾要是 0 或段落邊界；ride=(誰,比例) 讓上面的人跟著；h 是頭跟著胸口轉幾成，頭會陷進墊子就給負的（收下巴）
    T=[x[0] for x in L]; f=lambda c:(lambda t:float(ch([(x[0],(x[c],)) for x in L],t)[0]) if T[0]<=t<=T[-1] else 0.)
    _put(K,w,'P',T,{1:1},f(1)); _put(K,w,'C',T,{1:1},f(2)); _put(K,w,'H',T,{1:h},f(2))
    if ride: _put(K,ride[0],'P',T,{1:ride[1]},f(1))
