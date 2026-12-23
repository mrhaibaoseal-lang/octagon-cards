# 整段抓 smpl（只留姿勢、位移、體型、關節）：python dens.py zip名 片段 [片段…]
import sys,io,zlib,struct,urllib.request,numpy as np,pickle
from rz import op
from safe import U
from concurrent.futures import ThreadPoolExecutor
f=sys.argv[1]; url=f'https://huggingface.co/datasets/Jyun-Ting/Harmony4D/resolve/main/{f}.zip'; z=op(url); I=z.infolist()
def r(i):
    for t in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(url,headers={'Range':f'bytes={i.header_offset}-{i.header_offset+i.compress_size+400}'}),timeout=20).read(); a1,a2=struct.unpack('<HH',b[26:30]); q=b[30+a1+a2:][:i.compress_size]; q=zlib.decompress(q,-15) if i.compress_type==8 else q
            d=U(io.BytesIO(q[10+int.from_bytes(q[8:10],'little'):])).load().item(); return {k:{m:np.asarray(v[m]) for m in('global_orient','transl','body_pose','betas','joints','vertices')} for k,v in d.items()}
        except Exception as e: x=e
    print(i.filename,x)
for s in sys.argv[2:]:
    L=sorted((i for i in I if f'/{s}/processed_data/smpl/' in i.filename and i.filename.endswith('.npy')),key=lambda i:i.filename)
    with ThreadPoolExecutor(24) as e: D=[d for d in e.map(r,L)]
    ks=sorted(D[0]); np.savez(f'd_{s}.npz',names=[i.filename[-9:-4] for i in L],**{f'{w}_{m}':np.stack([d[k][m] for d in D]).astype('f4') for w,k in enumerate(ks) for m in D[0][k]}); print(s,len(L),ks)
