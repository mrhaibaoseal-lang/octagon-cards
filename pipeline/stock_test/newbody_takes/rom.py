"""人體活動範圍檢查：每一格把各關節角度拆開，超過真人範圍就列出來。
python3 rom.py dn.json [招...]   （dn.json 由 dumpn.cjs 產生）；V=1 印每項最大值；AT=0.5 印那一秒的全部角度
角度都相對「站直」：x 往左、y 往上、z 往前。門檻＝一般人平均活動範圍再放寬到運動員，超過 ✗，接近 △。"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
# 名稱:(△,✗)
LIM={'軀幹扭轉(胸對骨盆)':(40,50),'軀幹前彎':(75,90),'軀幹後仰':(25,35),'軀幹側彎':(30,40),'腰往後折(一節)':(20,28),
'頭轉(對胸)':(70,80),'低頭':(50,60),'仰頭':(45,60),'頭側歪':(35,45),'頭對骨盆總扭轉':(100,115),
'髖前抬':(120,135),'髖後伸':(30,45),'髖外開':(65,80),'髖內收':(32,45),'髖內轉':(45,55),'髖外轉':(60,75),
'膝彎':(145,155),'膝反折':(5,10),'膝扭歪(膝蓋和小腿不在同一面)':(25,35),'踝下壓':(65,80),'踝上勾':(42,52),'踝側翻':(35,45),
'上臂往後':(45,60),'上臂越過胸口':(45,60),'肘彎':(148,158)}
def tw(r): # 對 y 的扭轉，和剩下的擺動（前彎 x、側彎 z）
    q=r.as_quat(); t=2*np.degrees(np.arctan2(q[:,1],q[:,3])); t=(t+180)%360-180
    s=(r*R.from_euler('y',t[:,None],degrees=True).inv()).as_rotvec(degrees=True); return t,s[:,0],s[:,2]
def angles(T,i,B,U):
    f=T['f'][i]; n=T['n']; ix={b:k for k,b in enumerate(B)}; Q=np.array(f['q']).reshape(n,len(B),4); P=np.array(f['p']).reshape(n,len(B),3)
    D={b:R.from_quat(Q[:,ix[b]])*R.from_quat(U[b]).inv() for b in B if b in U}; o={}
    def pn(a,b,v): o[a]=np.maximum(v,0); o[b]=np.maximum(-v,0)
    H,C,Hd=D['Hips'],D['Spine2'],D['Head']; t,x,z=tw(H.inv()*C); o['軀幹扭轉(胸對骨盆)']=abs(t); pn('軀幹前彎','軀幹後仰',x); o['軀幹側彎']=abs(z); o['_軀幹扭']=t
    t2,x,z=tw(C.inv()*Hd); o['頭轉(對胸)']=abs(t2); pn('低頭','仰頭',x); o['頭側歪']=abs(z); o['_頭扭']=t2; o['頭對骨盆總扭轉']=abs(t+t2)
    p=lambda b:P[:,ix[b]]; X=C.apply([1,0,0])+1.5*H.apply([1,0,0]); X/=np.linalg.norm(X,axis=1)[:,None]; sg=[p('Spine')-p('Hips'),p('Spine1')-p('Spine'),p('Spine2')-p('Spine1')] # 脊椎每一節往後折幾度
    o['腰往後折(一節)']=np.max([-np.degrees(np.arctan2((np.cross(a,b)*X).sum(1),(a*b).sum(1))) for a,b in((sg[0],sg[1]),(sg[1],sg[2]))],axis=0).clip(0)
    for s,S,g in(('Left','左',1),('Right','右',-1)):
        th=H.inv()*D[s+'UpLeg']; d=th.apply([0,-1,0]); ab=np.degrees(np.arcsin(np.clip(d[:,0]*g,-1,1))); fl=np.degrees(np.arctan2(d[:,2],-d[:,1])); fl=np.where(np.hypot(d[:,1],d[:,2])<.35,0,fl)
        pn(S+'髖前抬',S+'髖後伸',fl); pn(S+'髖外開',S+'髖內收',ab)
        # 大腿自轉：先把大腿從站直擺到現在方向（最短路徑），剩下的就是自轉
        sw=np.array([R.align_vectors([a],[[0,-1,0]])[0].as_quat() for a in d]); t=(R.from_quat(sw).inv()*th).as_rotvec(degrees=True)[:,1]*g; pn(S+'髖外轉',S+'髖內轉',t)
        L=D[s+'UpLeg'].inv()*D[s+'Leg']; x=L.apply([0,-1,0]); pn(S+'膝彎',S+'膝反折',(lambda v:np.where(v<-60,v+360,v))(np.degrees(np.arctan2(-x[:,2],-x[:,1]))))
        o[S+'膝扭歪(膝蓋和小腿不在同一面)']=np.degrees(np.arccos(np.clip(L.apply([1,0,0])[:,0],-1,1)))
        t,x,z=tw(D[s+'Leg'].inv()*D[s+'Foot']); pn(S+'踝下壓',S+'踝上勾',x); o[S+'踝側翻']=np.maximum(abs(z),abs(t)*.8)
        a,e,w=[P[:,ix[s+b]] for b in('Arm','ForeArm','Hand')]; u=e-a; u/=np.linalg.norm(u,axis=1)[:,None]; v=w-e; v/=np.linalg.norm(v,axis=1)[:,None]; c=C.inv().apply(u)
        o[S+'上臂往後']=np.degrees(np.arcsin(np.clip(-c[:,2],-1,1))).clip(0); o[S+'上臂越過胸口']=np.degrees(np.arcsin(np.clip(-c[:,0]*g,-1,1))).clip(0); o[S+'肘彎']=np.degrees(np.arccos(np.clip((u*v).sum(1),-1,1)))
    o['_骨盆朝向']=np.degrees(np.arctan2(*H.apply([0,0,1])[:,[0,2]].T)); o['_胸朝向']=np.degrees(np.arctan2(*C.apply([0,0,1])[:,[0,2]].T)); o['_頭朝向']=np.degrees(np.arctan2(*Hd.apply([0,0,1])[:,[0,2]].T)); o['_胸離直立']=np.degrees(np.arccos(C.apply([0,1,0])[:,1])); return o
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); bad=0
    for k in sys.argv[2:] or d['takes']:
        T=d['takes'][k]; r=[]
        for i in([0] if T.get('solo') else [0,1]):
            o=angles(T,i,d['bones'],UP[T['who'][i]]); w='出手' if i==0 else '對手'
            if 'AT' in os.environ:
                m=int(float(os.environ['AT'])*60); print(k,w,' '.join(f'{a}{v[m]:.0f}' for a,v in o.items() if abs(v[m])>8)); continue
            for a,v in o.items():
                if a[0]=='_': continue
                y,x=LIM[a.lstrip('左右')]; m=int(v.argmax()); 
                if v[m]>y or 'V' in os.environ: g=np.where(v>(x if v[m]>x else y))[0]; r.append((v[m]<=x,f"  {'✗' if v[m]>x else '△' if v[m]>y else '·'} {w} {a} {v[m]:.0f}度@{m/60:.2f}（上限{x}）"+(f" {g[0]/60:.2f}-{g[-1]/60:.2f}" if len(g) else '')))
        if 'AT' in os.environ: continue
        r.sort(); bad+=any(not a for a,_ in r); print('==',k,'過' if not r else ''); [print(t) for a,t in r if not a or 'A' in os.environ]
    print('超過的招',bad)
