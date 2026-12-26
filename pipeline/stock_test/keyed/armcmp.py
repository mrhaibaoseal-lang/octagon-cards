"""出拳手臂逐格跟參考段比：前臂仰角、上臂仰角（世界座標，0 水平、正往上）、拳速。差太多就不能交。
python3 armcmp.py 動作檔.json 參考段 新段 秒:手 …　例：python3 armcmp.py /tmp/kf/site/takes.json gnp hgn .8:R 1.333:L 2.067:R
看每拳打中前 0.4 秒到打中後 0.1 秒。前臂差超過 10 度、上臂差超過 15 度、最快拳速差超過 1.5 m/s 標 ✗，結束碼 1。
參考段和新段的打中時間要一樣；骨架和身體大小用 bold.glb（SRC 環境變數指資料夾）。"""
import os,sys,json
from kf import *
def load(r,d,k):
    D=d['takes'][k]; f=D['f'][0]; q=np.array(f['q'],float).reshape(D['n'],-1,4); P=np.array(f['p']).reshape(-1,3); o=[]
    for a in range(D['n']):
        L={b:q2m(q[a,i]) for i,b in enumerate(r.keys)}; R=[None]*len(r.J); p=np.zeros((len(r.J),3))
        for j in r.order:
            b=r.par[j]; l=L.get(r.J[j],r.r[j]); R[j]=l if b<0 else R[b]@l; p[j]=P[a] if b<0 else p[b]+R[b]@r.t[j]
        o.append(p*r.S)
    return o
def arm(r,F,T,s):
    A=[F[min(max(int(round((T+x)*60)),0),len(F)-1)] for x in np.arange(-.4,.11,1/60)]; g=lambda p,b:p[r.i[s+b]]; el=lambda u:np.degrees(np.arcsin(np.clip(un(u)[1],-1,1)))
    return np.array([el(g(p,'Hand')-g(p,'ForeArm')) for p in A]),np.array([el(g(p,'ForeArm')-g(p,'Arm')) for p in A]),np.linalg.norm(np.diff([g(p,'Hand') for p in A],axis=0),axis=1)*60
if __name__=='__main__':
    f,ref,new,*H=sys.argv[1:]; d=json.load(open(f)); r=Rig(os.environ.get('SRC','/home/user/groundpub')+'/bold.glb',d['bones']); X,Y=load(r,d,ref),load(r,d,new); bad=0
    for h in H:
        t,s=h.split(':'); s={'R':'Right','L':'Left'}[s]; a,b=arm(r,X,float(t),s),arm(r,Y,float(t),s); D=[np.abs(b[i]-a[i]).max() for i in(0,1)]+[abs(b[2].max()-a[2].max())]; x=D[0]>10 or D[1]>15 or D[2]>1.5; bad|=x
        print('✗' if x else '✓',h,f'前臂最多差 {D[0]:.0f} 度、上臂 {D[1]:.0f} 度、拳速 {a[2].max():.1f} → {b[2].max():.1f} m/s'); print('  參考前臂',*[round(v) for v in a[0][::3]]); print('  新段前臂',*[round(v) for v in b[0][::3]])
    sys.exit(bad)
