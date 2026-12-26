"""把定案的 GPT 騎乘砸拳（gnp）當底：每一格的胸口、頭、骨盆朝向和兩手（手腕、手肘、手掌、握拳）倒出來，給其他砸拳段落沿用。
為什麼：自己猜手和手肘的位置，前臂會朝天或朝地。GPT 版舉拳全程前臂是平的，這個關係要整條照搬，不能只學拳頭高度。
GNP 指到放 takes.json（含 gnp）和 bold.glb 的資料夾（不在 repo）。手腕、手肘都是出拳者胸口座標（前,上,左，公尺）。"""
import os,json,functools
from kf import *
D=os.environ.get('GNP','/home/user/groundpub'); HITS=(.80,1.333,2.067) # 右、左、重右
@functools.lru_cache(None)
def raw(who=0):
    d=json.load(open(D+'/takes.json')); r=Rig(D+'/bold.glb',d['bones']); k=d['takes']['gnp']; f=k['f'][who]; n=k['n']; q=np.array(f['q'],float).reshape(n,-1,4); P=np.array(f['p']).reshape(n,3); g=np.array(f['g'],float).reshape(n,2,5)/100; o=[]
    for a in range(n):
        R=[None]*len(r.J); p=np.zeros((len(r.J),3)); L={b:q2m(q[a,i]) for i,b in enumerate(r.keys)}
        for j in r.order:
            b=r.par[j]; l=L.get(r.J[j],r.r[j]); R[j]=l if b<0 else R[b]@l; p[j]=P[a] if b<0 else p[b]+R[b]@r.t[j]
        ax=lambda b:R[r.i[b]]@r.A[b]; C=ax('Spine2'); w=lambda b:C.T@((p[r.i[b]]-p[r.i['Spine2']])*r.S)
        o.append(dict(C=C,H=ax('Head'),P=ax('Hips'),**{s:dict(w=w(s+'Hand'),a=w(s+'Arm'),e=w(s+'ForeArm')-(w(s+'Arm')+w(s+'Hand'))/2,d=C.T@ax(s+'Hand')[:,0],n=C.T@ax(s+'Hand')[:,1],g=g[a,i],c=C.T@ax(s+'Shoulder')) for i,s in enumerate(('Left','Right'))}))
    return o
def track(b,extra=None,share=0): # 朝向軌跡（C 胸、H 頭、P 骨盆）；extra(t) 回傳要多加的世界旋轉；share：骨盆跟著胸口彎和轉幾成（原版骨盆固定不動，腰會全擠在中段，背看起來鼓）
    O=raw(); f=lambda o:slerp(o[b],o['C'],share) if share else o[b]; return lambda t:((extra(t) if extra else np.eye(3))@f(O[min(max(int(round(t*60)),0),len(O)-1)])).ravel()
def hand(me,s,mix=(),out=(),sw=()): # 一隻手的逐格關鍵格。mix：[(落點, 開始靠近, 貼上, 放開, 離開完[, 打中的時間])]。有打中的時間：整條拳路平移到新落點；沒有：手腕貼到落點（撐住）。out：[(時間, 往外幾公尺, 前後幾秒)]，護臉的拳頭離臉遠一點。sw：[(時間, 度, 前後幾秒)]，手不動、手肘繞著肩膀到手腕轉（正的是往下收）
    S='Left' if s>0 else 'Right'; o=[]; sm=lambda x:(lambda x:x**3*(x*(6*x-15)+10))(min(max(x,0),1))
    for a,O in enumerate(raw()):
        t=a/60; h=O[S]; p=('c',me,h['w']+np.array([0,0,s*sum(d*np.exp(-((t-c)/w)**2) for c,d,w in out)]))
        for q,t0,t1,t2,t3,*hit in mix:
            u=sm((t-t0)/max(t1-t0,1e-6))*sm((t3-t)/max(t3-t2,1e-6))
            if u>0: p=('off',u,p,q,('f',hit[0],('c',me,raw()[int(round(hit[0]*60))][S]['w']))) if hit else ('mix',u,p,q)
        c=lambda v:(me,'Spine2',v); dg=sum(d*np.exp(-((t-x)/w)**2) for x,d,w in sw); e=rot(h['w']-h['a'],-s*dg)@h['e'] if abs(dg)>.1 else h['e']; o.append((t,p,c(e),c(h['d']),c(h['n']),h['g']))
    return o
def clav(t,s): # 鎖骨在胸口座標的朝向。打中時 GPT 版的鎖骨幾乎不動；讓算式自己轉會往後扭 30 度，肩胛鼓出來
    O=raw(); return O[min(max(int(round(t*60)),0),len(O)-1)][s]['c']
