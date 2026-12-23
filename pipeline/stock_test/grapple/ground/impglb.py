"""把外面做好的雙人 GLB 接進試看頁格式：python3 impglb.py 檔.glb [段名]，印出內容；給 --take 樣板.json 段名 就寫成 t_段名.json
逐格照抄骨頭旋轉和 Hips 位移，不平滑、不改節奏"""
import json,struct,sys
import numpy as np
def load(p,bones):
    b=open(p,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+L]); o=20+L; B=b[o+8:o+8+struct.unpack('<I',b[o:o+4])[0]]; N=g['nodes']
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; assert a['componentType']==5126 and 'byteStride' not in v
        return np.frombuffer(B,'<f4',a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float)
    A=g['animations'][0]; n=None; out=[]; C={}
    for c in A['channels']: s=A['samplers'][c['sampler']]; C[N[c['target']['node']]['name'],c['target']['path']]=(acc(s['input'])[:,0],acc(s['output']))
    n=int(round(max(t[-1] for t,_ in C.values())*60))+1; T=np.arange(n)/60; rest={x['name']:x for x in N}
    for w in('Red','Blue'):
        q=np.zeros((n,len(bones),4))
        for j,u in enumerate(bones):
            k=f"{w}:mixamorig:{u.replace('mixamorig','').lstrip(':')}"
            if (k,'rotation') in C:
                t,v=C[k,'rotation']; v=v.copy()
                for i in range(1,len(v)):
                    if v[i]@v[i-1]<0: v[i]*=-1
                r=np.stack([np.interp(T,t,v[:,c]) for c in range(4)],1); q[:,j]=r/np.linalg.norm(r,axis=1,keepdims=True)
            else: q[:,j]=rest[k].get('rotation',[0,0,0,1]); print('沒有動畫，用預設',k)
        t,v=C[f'{w}:mixamorig:Hips','translation']; out.append((q,np.stack([np.interp(T,t,v[:,c]) for c in range(3)],1)))
    return n,out
if __name__=='__main__':
    src,k,tpl,meta=sys.argv[1:5]; d=json.load(open(tpl)); n,P=load(src,d['bones'])
    t=json.loads(open(meta).read()); t['n']=n; t['f']=[dict(q=[round(float(x),1) for x in (q*1e4).ravel()],p=[round(float(x),4) for x in p.ravel()],g=[0]*(n*10)) for q,p in P]
    d['takes']={k:t}; json.dump(d,open(f't_{k}.json','w'),separators=(',',':')); print(k,n)
