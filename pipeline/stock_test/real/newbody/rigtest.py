"""外來模型自帶骨架的檢查：抬肩、扭轉、彎肘、抬腿，看皮膚會不會塌。需要有 bpy 的 Python。
  python rigtest.py 有骨架的.glb或.fbx 輸出.jpg [--map 對照.json]
對照.json：{"arm":"骨頭名","fore":…,"spine":…,"thigh":…,"neck":…}；不給就照常見名稱（Mixamo、Tripo 的 L_Upperarm 等）猜左邊那幾根，猜不到會列出全部骨名。
輸出：原姿勢、手臂抬平、手臂高舉、手臂自轉 80 度、彎肘 100 度、上身轉 45 度、抬腿 90 度；每格下方是上臂中段粗細剩幾成（低於 0.9 不能用）。"""
import sys, os, json, re; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+'/../../../fighter']
import numpy as np, bpy, mathutils
from fitmesh import *
from PIL import Image, ImageDraw
PAT = dict(arm=r'^(left.?(up(per)?)?.?arm|l.?up(per)?.?arm|up(per)?.?arm.?l)$', fore=r'^(left.?(fore|lower).?arm|l.?(fore|lower).?arm|(fore|lower).?arm.?l)$', spine=r'^(spine.?0?[12]|spine|chest|waist)$', thigh=r'^(left.?(up.?leg|thigh)|l.?(thigh|up.?leg)|(thigh|up.?leg).?l)$')
a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
(bpy.ops.import_scene.fbx if a[0].lower().endswith('fbx') else bpy.ops.import_scene.gltf)(filepath=a[0])
rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None); assert rig, '這個檔沒有骨架'
ms = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]; names = [b.name for b in rig.pose.bones]; cl = lambda s: re.sub(r'^(mixamorig\d*:?|.*:|bip\d*[ _]|def[-_])', '', s.lower()); M = json.load(open(a[a.index('--map')+1])) if '--map' in a else {}
for k, p in PAT.items(): M.setdefault(k, next((n for n in names if re.match(p, cl(n))), None))
print('骨頭', len(names), '根；用到', M)
if not M['arm'] or not M['fore']: raise SystemExit('猜不到手臂，請用 --map。全部骨名：'+', '.join(names))
rig.animation_data_clear(); bpy.context.view_layer.update()


def grab():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V, T, n = [], [], 0
    for o in ms:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices)*3, 'f4'); m.vertices.foreach_get('co', v); t = np.empty(len(m.loop_triangles)*3, 'i4'); m.loop_triangles.foreach_get('vertices', t); W = np.array(o.matrix_world)
        v = v.reshape(-1, 3)@W[:3, :3].T+W[:3, 3]; V.append(np.c_[v[:, 0], v[:, 2], -v[:, 1]]); T.append(t.reshape(-1, 3)+n); n += len(v); e.to_mesh_clear()
    return np.concatenate(V), np.concatenate(T)


def rest():
    for b in rig.pose.bones: b.matrix_basis.identity()
    bpy.context.view_layer.update()


def rot(n, axis, deg):   # 繞世界座標的軸轉（Blender 的 z 朝上），支點在骨頭根部
    b = rig.pose.bones[n]; W = rig.matrix_world; h = W@b.head; R = mathutils.Matrix.Translation(h)@mathutils.Matrix.Rotation(np.radians(deg), 4, mathutils.Vector(axis))@mathutils.Matrix.Translation(-h); b.matrix = W.inverted()@R@W@b.matrix; bpy.context.view_layer.update()


rest(); pb = rig.pose.bones; w = lambda n, e='head': np.array(rig.matrix_world@getattr(pb[n], e)); d0 = w(M['fore'])-w(M['arm']); side = np.sign(d0[0]) or 1; down = np.degrees(np.arctan2(-d0[2], abs(d0[0]))); v0, T0 = grab(); A = np.array([w(M['arm'])[0], w(M['arm'])[2], -w(M['arm'])[1]]); D = np.array([d0[0], d0[2], -d0[1]]); s = (v0-A)@D/(D@D); r0 = np.linalg.norm(v0-A-s[:, None]*D, axis=1); ring = (s > .35) & (s < .65) & (r0 < .35*np.linalg.norm(D))
up = lambda q: rot(M['arm'], (0, 1, 0), -side*q); ax = lambda: tuple((w(M['fore'])-w(M['arm']))/np.linalg.norm(w(M['fore'])-w(M['arm'])))
P = [('原姿勢', lambda: 0), ('抬平', lambda: up(down)), ('高舉', lambda: up(down+70)), ('自轉80', lambda: (up(down), rot(M['arm'], ax(), 80))), ('彎肘100', lambda: rot(M['fore'], (1, 0, 0), 100))]
if M['spine']: P.append(('轉身45', lambda: rot(M['spine'], (0, 0, 1), 45)))
if M['thigh']: P.append(('抬腿90', lambda: rot(M['thigh'], (1, 0, 0), -90)))
out, rep = [], {}
for n, f in P:
    rest(); f(); v, T = grab(); a1 = np.array([w(M['arm'])[k] for k in (0, 2, 1)])*[1, 1, -1]; e1 = np.array([w(M['fore'])[k] for k in (0, 2, 1)])*[1, 1, -1]; d = (e1-a1)/np.linalg.norm(e1-a1); q = v[ring]-a1; thick = float(np.median(np.linalg.norm(q-(q@d)[:, None]*d, axis=1))/np.median(r0[ring])); rep[n] = round(thick, 3)
    O = render(v, T, 600, n=1_500_000); out.append(np.vstack([O['front'][0], O['back'][0]]))
I = Image.fromarray(np.hstack(out)); g = ImageDraw.Draw(I); [g.text((10+600*i, 10), f'{i+1}  arm {rep[n]}', fill=255, font_size=28) for i, (n, _) in enumerate(P)]; I.convert('RGB').save(a[1], quality=90); print('順序', [n for n, _ in P]); print('上臂粗細剩', rep)
