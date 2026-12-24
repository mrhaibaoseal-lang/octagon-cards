# python3 why.py 段 時間,… ：列出每根骨頭插進哪裡、差多少、該往哪個方向移
import sys; name,ts=sys.argv[1:3]; sys.argv=['x',name,ts,'1']
exec(open('tune.py').read().split("if __name__")[0])
for t in TS:
    O=solve(RG,m.K,t); M=[RG[i].mesh(o['p'],o['R']) for i,o in enumerate(O)]
    for i,o in enumerate(O):
        for sd in('Left','Right'):
            for a,b,st in(('Arm','ForeArm',.6),('ForeArm','Hand',0),('Hand','HandMiddle1',0),('UpLeg','Leg',.3),('Leg','Foot',0)):
                P,Q=[o['p'][rig.i[sd+x]]*RG[i].S for x in(a,b)]
                for who in(i,1-i):
                    if who==i and 'Leg' in a: continue
                    V=M[who]; g=RG[who]; k=~g.hand if who!=i else g.body; W=V[k]; NN=normals(V,g.F)[k]; T=cKDTree(W); dm=g.dom[k]; a0=st if who==i else .1
                    u=a0+(1-a0)*(np.arange(7)+.5)/7; X=P+(Q-P)*u[:,None]; d=sdist(X,T,W,NN); j=np.where(d<.0)[0]
                    if len(j): z=j[np.argmin(d[j])]; _,n=T.query(X[z]); print(t,'紅藍'[i],sd+a,'→','自己' if who==i else '對方',[f'{u[q]:.2f}:{-d[q]*100:.0f}' for q in j],dm[n],'往',np.round(un(W[n]-X[z]),1))
