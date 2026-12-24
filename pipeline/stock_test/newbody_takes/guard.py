"""兩拳黏在一起、挨打沒反應的時段，改成看得出目的的手：架勢（前手往前、後手護下巴）、抱頭（兩拳分別護兩側臉頰）、護肚子。其他時段照原動作。
python3 guard.py 動作檔.json dn.json 輸出.json   （dn.json＝同一份動作用 dumpn.cjs 倒出來的）"""
import json,sys,os
from hands import *
# 目標：(前手, 後手)，每隻手＝(座標系, 位置, 手肘朝向)；x 正＝前手那一側
MODE={'架勢':(('h',(9,-6,34),(.5,-1,0)),('h',(-13,-9,20),(-.6,-1,.25))),
 '抱頭':(('h',(12,-6,22),(.6,-1,.2)),('h',(-13,-8,20),(-.6,-1,.25))),
 '護肚子':(('h',(8,-9,21),(.5,-1,.1)),('c',(-4,-11,28),(-1,-.35,.1)))}
# 招:{人(0 出手,1 對手):[(開始秒,結束秒,模式)]}；相鄰的時段會互相接過去
W={'teep':{0:[(-1,.28,'架勢'),(1.12,9,'架勢')],1:[(-1,.60,'架勢'),(.74,1.02,'護肚子'),(1.2,9,'架勢')]},
 'fly':{1:[(-1,.62,'架勢'),(1.18,9,'架勢')]},
 'hook':{0:[(-1,.24,'架勢'),(.92,9,'架勢')],1:[(.78,9,'抱頭')]},
 'upper':{0:[(-1,.14,'架勢'),(1.08,9,'架勢')],1:[(1.0,9,'抱頭')]},
 'heel':{1:[(-1,.36,'架勢')]},'feint':{1:[(.86,1.12,'抱頭')]}}
RAMP=.16
if __name__=='__main__':
    A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
    for k in A['takes']:
        for i,win in W.get(k[:-2],{}).items():
            T=d['takes'][k]; m=Man(T,i,B,UP[T['who'][i]]); O=Man(T,1-i,B,UP[T['who'][1-i]]); n=m.n; ix=m.ix; nv=0
            c=m.P0[:,ix['Hips']]; f=O.P0[:,ix['Hips']]-c; f=f/np.linalg.norm(f,axis=1)[:,None]; ld=((m.P0[:,ix['LeftArm']]-m.P0[:,ix['RightArm']])*f).sum(1)
            t=np.arange(n)/60; w=np.array([np.clip(np.minimum((t-a)/RAMP+1,(b-t)/RAMP+1),0,1) for a,b,_ in win]); w=w*w*(3-2*w)
            side=[1 if ld[w[j]>.9].mean()>0 else -1 for j in range(len(win))]
            for sd,sx in(('Left',1),('Right',-1)):
                goal=np.zeros((n,3)); pole=np.zeros((n,3))
                for q in range(n):
                    C=m.D0['Spine2'][q]; Hd=m.D0['Head'][q]; P=m.P0[q]; y=C.apply([0,1,0]); z=Hd.apply([0,0,1]); z=un(z-y*np.dot(z,y)*.7); xv=un(np.cross(y,z)); F=R.from_matrix(np.stack([xv,un(np.cross(z,xv)),z],1))
                    h=P[ix[sd+'Hand']]; a=P[ix[sd+'Arm']]; e=P[ix[sd+'ForeArm']]; g=C.inv().apply(h-P[ix['Spine2']]); p=C.inv().apply(un(e-(a+h)/2)); s=max(1,w[:,q].sum()); G0=g*(1-w[:,q].sum()/s); p0=p*(1-w[:,q].sum()/s)
                    for j,(_,_,md) in enumerate(win):
                        if w[j,q]<=0: continue
                        fr,pos,pl=MODE[md][0 if sx==side[j] else 1]; v=np.array(pos)/100*[side[j],1,1]; pl=un(np.array(pl)*[side[j],1,1])
                        v=C.inv().apply(P[ix['Head']]+F.apply(v)-P[ix['Spine2']]) if fr=='h' else v
                        G0=G0+v*w[j,q]/s; p0=p0+pl*w[j,q]/s
                    goal[q]=G0; pole[q]=p0
                tot=np.clip(w.sum(0),0,1)
                for q in np.where(tot>0)[0]:
                    C=m.D0['Spine2'][q]; o={b:m.Q[sd+b][q] for b in('Arm','ForeArm','Hand')}; arm(m,q,sd,m.P0[q,ix['Spine2']]+C.apply(goal[q]),C.apply(pole[q])); u=min(1,tot[q]*2)
                    if u<1:
                        for b in o: m.Q[sd+b][q]=sl(o[b],m.Q[sd+b][q],u)
                        m.fk(q)
                    nv+=1
            q_=np.array(A['takes'][k]['f'][i]['q'],float).reshape(n,len(B),4)
            for sd in('Left','Right'):
                for b in('Arm','ForeArm','Hand'):
                    b=sd+b; g=np.where(tot>0)[0]; X=lambda x:R.from_quat([m.Q[x][j].as_quat() for j in g]); L=(X(PAR[b]).inv()*X(b)).as_quat(); c=B.index(b); L*=np.sign((L*q_[g,c]).sum(1))[:,None]; q_[g,c]=L*1e4
            A['takes'][k]['f'][i]['q']=np.round(q_).astype(int).reshape(-1).tolist(); print(k,'出手' if i==0 else '對手',[(x[2],'左前' if s>0 else '右前') for x,s in zip(win,side)])
    json.dump(A,open(sys.argv[3],'w'))
