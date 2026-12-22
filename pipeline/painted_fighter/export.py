"""匯出網頁：low_*.npz＋貼圖 → .work/site/fighter.glb（貼圖內嵌 JPEG）＋ viewer/*。眼睛以外共用頂點 AO 不輸出（已畫進貼圖）。"""
import json, struct, io, shutil, os, numpy as np
import importlib
from core import OUT, W, FIGHTER, guard
FT = importlib.import_module(FIGHTER) if FIGHTER else None; NAME = FIGHTER or 'fighter'; POSE = guard()
from PIL import Image
S = (W[:-len(FIGHTER) - 1] if FIGHTER else W) + '/site'; os.makedirs(S, exist_ok=True); bv, ac, me, no, ma, im, tx = [], [], [], [], [], [], []; blob = bytearray(); tris = 0
def view(b, target=None):
    while len(blob) % 4: blob.append(0)
    d = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); d.update({'target': target} if target else {}); blob.extend(b); bv.append(d); return len(bv) - 1
def acc(a, ct, ty, target, norm=False, mm=False):
    d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=ty); d.update({'normalized': True} if norm else {}); d.update(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}); ac.append(d); return len(ac) - 1
for i, n in enumerate(('skin', 'face', 'fistL', 'fistR', 'gloveL', 'gloveR', 'shorts', 'hair', 'beard', 'brows', 'eyes')):
    if n in ('hair', 'beard', 'brows') and FT and not FT.SHELL: continue   # 毛髮畫在臉上的選手沒有這三塊
    i = len(me)
    d = np.load(f'{OUT}/low_{n}.npz'); F = d['F'].ravel(); uv = d['UV'].reshape(-1, 2); q = np.c_[uv[:, 0], 1 - uv[:, 1]]; key = np.c_[F, np.round(q * 65535).clip(0, 65535).astype(np.int64)]; u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = F[ix]; V = (FT.fit(d['V'].astype(float), n, POSE) if FT else d['V'])[v]; N = d['N'][v]; tris += len(F) // 3
    P = np.c_[V[:, 0], V[:, 2], -V[:, 1]].astype('<f4'); Q = np.c_[np.round(np.c_[N[:, 0], N[:, 2], -N[:, 1]] * 32767), np.zeros(len(N))].astype('<i2'); I = inv.ravel().astype('<u4')   # Blender z 向上 → glTF y 向上
    A = dict(POSITION=acc(P, 5126, 'VEC3', 34962, mm=True), NORMAL=None, TEXCOORD_0=None); o = view(Q.tobytes(), 34962); bv[o]['byteStride'] = 8; ac.append(dict(bufferView=o, componentType=5122, normalized=True, count=len(Q), type='VEC3')); A['NORMAL'] = len(ac) - 1; A['TEXCOORD_0'] = acc(u[:, 1:].astype('<u2'), 5123, 'VEC2', 34962, norm=True)
    b = io.BytesIO(); Image.open(f'{W}/tex/{n}.png').save(b, 'JPEG', quality=88, subsampling=0); im.append(dict(bufferView=view(b.getvalue()), mimeType='image/jpeg')); tx.append(dict(source=i)); ma.append(dict(name=n, pbrMetallicRoughness=dict(baseColorTexture=dict(index=i), metallicFactor=0)))
    me.append(dict(name=n, primitives=[dict(attributes=A, indices=acc(I, 5125, 'SCALAR', 34963), material=i)])); no.append(dict(name=n, mesh=i))
while len(blob) % 4: blob.append(0)
j = json.dumps(dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(no))))], nodes=no, meshes=me, materials=ma, textures=tx, images=im, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
g = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob); open(f'{S}/{NAME}.glb', 'wb').write(g)
for f in os.listdir('viewer'): shutil.copy('viewer/' + f, S)
a = open(S + '/app.js', encoding='utf-8').read().replace('__FIGHTERS__', json.dumps([[n, f, os.path.getsize(f'{S}/{f}.glb'), k] for n, f, k in (('托普利亞', 'topuria', .875), ('原創選手', 'fighter', 1)) if os.path.exists(f'{S}/{f}.glb')], ensure_ascii=False)); open(S + '/app.js', 'w', encoding='utf-8').write(a); print('tris', tris, 'glb MB', round(len(g) / 1e6, 2))
