"""新身體 → GLB：沿用原本的骨架節點，Body 換成新身體（自己的綁定矩陣，手腳張開）。python3 glb_n.py 輸出.glb"""
import numpy as np,json,struct,sys,os
K=os.environ.get('FT','m')
b=open(f'site/{K}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=bytearray(b[28+n:]); lo=np.load(f'/tmp/bodies/lo_{K}.npz'); ix=json.load(open(f'site/nb_{K}.json')); nm=[J['nodes'][j]['name'].replace('mixamorig:','') for j in J['skins'][0]['joints']]; bn=[x.replace('mixamorig','').strip(':') for x in ix['bones']]; mp=np.array([nm.index(x) for x in bn],'u1')
def acc(a,ct,ty,tgt=None,mm=False):
    B.extend(b'\0'*(-len(B)%4)); v=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes); 
    if tgt: v['target']=tgt
    B.extend(a.tobytes()); J['bufferViews'].append(v); c=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=ty)
    if mm: c.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    J['accessors'].append(c); return len(J['accessors'])-1
inv=np.zeros((52,16),'<f4'); inv[mp]=np.array(ix['inv'],'<f4')
at=dict(POSITION=acc(lo['p'].astype('<f4'),5126,'VEC3',34962,True),NORMAL=acc(lo['n'].astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(lo['u'].astype('<f4'),5126,'VEC2',34962),JOINTS_0=acc(mp[lo['j']],5121,'VEC4',34962),WEIGHTS_0=acc(lo['w'].astype('<f4'),5126,'VEC4',34962))
J['meshes'].append(dict(name='BodyNew',primitives=[dict(attributes=at,indices=acc(lo['I'].astype('<u4').ravel(),5125,'SCALAR',34963),mode=4)])); J['skins'].append(dict(joints=J['skins'][0]['joints'],inverseBindMatrices=acc(inv,5126,'MAT4'),name='open'))
nd=[x for x in J['nodes'] if x.get('name')=='Body'][0]; nd.update(mesh=len(J['meshes'])-1,skin=len(J['skins'])-1,name='Body'); J['buffers'][0]['byteLength']=len(B); j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); B+=b'\0'*(-len(B)%4)
open(sys.argv[1],'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print('ok',len(B))
