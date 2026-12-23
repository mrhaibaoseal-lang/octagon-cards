import sys; sys.path.insert(0,'/tmp/m/gm')
from gm import *
E=load(); P=[e for e in E if len(e[2])==1]; T=[e for e in E if len(e[2])>1]
S=[];I=[]
for i,p in enumerate(P):
    for s,m,q in variants(p[2][0]): S.append(sig(q));I.append(i)
S=np.array(S,np.float32)
def near(q):
    d=np.abs(S-sig(q)).max(1);k=d.argmin();return I[k],float(d[k])
G=[]
for t in T: a,da=near(t[2][0]);b,db=near(t[2][-1]);G.append((a,b,da,db))
print('matched',np.mean([max(g[2:])<.06 for g in G]), 'frames',sum(len(t[2]) for t in T))
import pickle;pickle.dump((P,T,G),open('/tmp/m/gm/g.pkl','wb'))
import re
for i,p in enumerate(P):
    if re.search(r'rear naked choke|^rnc|armbar|^mount$|^triangle|guillotine|heel hook|^back|seated back|full guard$|standing rnc|seated rnc',p[0]):
        print('\n#',i,p[0],'\n  IN ',[(k,T[k][0][:30],len(T[k][2]),P[g[0]][0][:30]) for k,g in enumerate(G) if g[1]==i][:7],'\n  OUT',[(k,T[k][0][:30],len(T[k][2]),P[g[1]][0][:30]) for k,g in enumerate(G) if g[0]==i][:7])
