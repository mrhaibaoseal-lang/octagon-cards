"""把試看頁的一段動作輸出成雙人 GLB（只有骨架和動畫）：python3 exglb.py takes.json 段名 bold.glb 輸出.glb
骨頭相對旋轉直接照抄；兩個人的外層各有縮放，位置就是墊子上的公尺座標"""
import json,struct,sys
import numpy as np
tk,k,bg,out=sys.argv[1:5]
d=json.load(open(tk)); T=d['takes'][k]; U=[b.replace('mixamorig','').lstrip(':') for b in d['bones']]; n=T['n']; m=len(U)
b=open(bg,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+L]); N=g['nodes']; par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
J=sorted({j for s in g['skins'] for j in s['joints']}); nm=lambda j:N[j]['name'].replace('mixamorig:','')
nodes=[];ani=[];B=bytearray();bv=[];ac=[]
def acc(a,t,mm=False):
    a=np.asarray(a,'<f4'); bv.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes)); B.extend(a.tobytes()); x=dict(bufferView=len(bv)-1,componentType=5126,count=len(a),type=t)
    if mm: x.update(min=[float(a.min())],max=[float(a.max())])
    ac.append(x); return len(ac)-1
ti=acc(np.arange(n)/60,'SCALAR',True); ch=[];sa=[];top=[]
for i,who in enumerate(('Red','Blue')):
    base=len(nodes)+1; ix={j:base+q for q,j in enumerate(J)}; hips=[j for j in J if nm(j)=='Hips'][0]
    nodes.append(dict(name=who,scale=[.912,.929,.925],children=[ix[hips]])); top.append(base-1)
    for j in J:
        x=dict(name=f'{who}:mixamorig:{nm(j)}'); x.update({a:N[j][a] for a in('translation','rotation') if a in N[j]})
        c=[ix[q] for q in N[j].get('children',[]) if q in ix]
        if c: x['children']=c
        nodes.append(x)
    q=np.array(T['f'][i]['q'],float).reshape(n,m,4); q/=np.linalg.norm(q,axis=2,keepdims=True)
    for t in range(1,n): q[t]*=np.where((q[t]*q[t-1]).sum(1,keepdims=True)<0,-1,1)
    p=np.array(T['f'][i]['p'],float).reshape(n,3)
    def add(j,path,o): sa.append(dict(input=ti,output=o,interpolation='LINEAR')); ch.append(dict(sampler=len(sa)-1,target=dict(node=ix[j],path=path)))
    for j in J:
        if nm(j) in U: add(j,'rotation',acc(q[:,U.index(nm(j))],'VEC4'))
    add(hips,'translation',acc(p,'VEC3'))
G=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=top)],nodes=nodes,animations=[dict(name=k,channels=ch,samplers=sa)],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))])
s=json.dumps(G,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); B+=b'\0'*(-len(B)%4)
open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(B))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(B),0x4E4942)+bytes(B)); print(out,n)
