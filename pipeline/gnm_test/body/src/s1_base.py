"""1. 體型與臉型：MPFB 素體＋變形目標，縮到真實身高，去掉輔助幾何。"""
from boot import *
boot()
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
TD = W + '/ext/user_default/mpfb/data/targets/'
HEIGHT = 1.83
b = H.create_human(scale=.1, macro_detail_dict={**{
    "gender": 1., "age": .5, "muscle": .86, "weight": .50, "proportions": .80, "height": .5, "cupsize": .5, "firmness": .5,
    "race": {"asian": .05, "caucasian": .85, "african": .10}}, **CFG.get("macro", {})})
LR = lambda t, w: {t % 'l': w, t % 'r': w}
tg = {
 'torso/torso-muscle-pectoral-incr': .15, 'torso/measure-shoulder-dist-decr': .15, 'torso/measure-hips-circ-decr': .45, 'legs/measure-thigh-circ-decr': .4, 'legs/measure-calf-circ-decr': .2, 'torso/torso-muscle-dorsi-incr': .4, 'stomach/stomach-tone-incr': .8, 'torso/torso-scale-depth-incr': .1, 'neck/measure-neck-circ-incr': .5,
 **LR('arms/%s-upperarm-muscle-incr', .6), **LR('arms/%s-upperarm-shoulder-muscle-incr', .55), **LR('arms/%s-lowerarm-muscle-incr', .2), **LR('hands/%s-hand-scale-incr', .2), **LR('hands/%s-hand-fingers-diameter-incr', .6), **LR('hands/%s-hand-fingers-length-decr', .35),
 # 臉
 'head/head-oval': .35, 'head/head-square': .1, 'head/head-fat-decr': .35, 'head/head-age-incr': .1, 'head/head-back-scale-depth-incr': .2,
 'chin/chin-bones-incr': .4, 'chin/chin-width-incr': .3, 'chin/chin-prominent-incr': .35, 'chin/chin-height-incr': .15, 'chin/chin-cleft-incr': .3,
 **LR('cheek/%s-cheek-bones-incr', .5), **LR('cheek/%s-cheek-volume-decr', .25), **LR('cheek/%s-cheek-inner-decr', .1),
 'eyebrows/eyebrows-trans-forward': .25, 'eyebrows/eyebrows-trans-down': .4, 'eyebrows/eyebrows-angle-down': .35,
 'forehead/forehead-scale-vert-incr': .15,
 **LR('eyes/%s-eye-scale-decr', .0), **LR('eyes/%s-eye-height2-decr', .25), **LR('eyes/%s-eye-corner2-up', .2), **LR('eyes/%s-eye-bag-incr', .25), **LR('eyes/%s-eye-eyefold-down', .5),
 'nose/nose-hump-incr': .5, 'nose/nose-width1-incr': .5, 'nose/nose-width2-incr': .5, 'nose/nose-flaring-incr': .3, 'nose/nose-point-width-incr': .3, 'nose/nose-scale-vert-incr': .1, 'nose/nose-trans-forward':.15,
 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-angles-down': .25, 'mouth/mouth-laugh-lines-in': .1, 'mouth/mouth-lowerlip-volume-incr': .15, 'mouth/mouth-upperlip-volume-incr': .1,
 **LR('ears/%s-ear-wing-decr', .3), **LR('ears/%s-ear-scale-decr', .2), **LR('ears/%s-ear-flap-incr', .3),
}
tg.update(CFG.get('targets', {}))
for t, w in tg.items(): T.load_target(b, TD + t + '.target.gz', weight=w)
bpy.context.view_layer.objects.active = b; b.select_set(True)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
co = getco(b.data)
gi = {g.name: g.index for g in b.vertex_groups}
mem = {}
for v in b.data.vertices:
    for g in v.groups:
        if g.weight > .5: mem.setdefault(g.group, []).append(v.index)
body = np.array(mem[gi['body']])
z0, z1 = co[body, 2].min(), co[body, 2].max(); k = HEIGHT / (z1 - z0)
co = (co - [0, 0, z0]) * k
co[:, 0] *= 1 + np.where(np.abs(co[:, 0]) < .24, .03, 0) * np.exp(-((co[:, 2] - 1.12) / .10) ** 2)   # 腰比較厚實
ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); DROP = .0
drop = lambda c: DROP * ss_(.01, .21, np.abs(c[:, 0])) * np.maximum(ss_(1.26, 1.42, c[:, 2]), ss_(.22, .27, np.abs(c[:, 0]))) * (c[:, 2] > .95)   # 肩膀整組往下，露出脖子
co[:, 2] -= drop(co)
hz = np.clip((co[:, 2] - 1.52) / .09, 0, 1); hz = hz * hz * (3 - 2 * hz) * .045   # 頭放大 4.5%，配得上厚實的身體
co = np.array([0, -.03, 1.55]) + (co - [0, -.03, 1.55]) * (1 + hz)[:, None]; setco(b.data, co)
H.add_builtin_rig(b, 'mixamo', import_weights=True)
rig = b.parent; rig.name = 'Rig'; b.name = 'Body'
# 眼球中心與半徑
import json
eyes = {}
for s in 'lr':
    p = co[mem[gi[f'helper-{s}-eye']]]; eyes[s] = [((p.min(0) + p.max(0)) / 2).tolist(), float((np.ptp(p, 0)).max() / 2)]
j = {n[6:]: co[mem[i]].mean(0).tolist() for n, i in gi.items() if n.startswith('joint-')}
json.dump({'eyes': eyes, 'joints': j}, open(OUT + '/marks.json', 'w'))
# 只留身體
import bmesh
bm = bmesh.new(); bm.from_mesh(b.data); keep = set(body.tolist()); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(b.data); bm.free()
for m in list(b.modifiers):
    if m.type == 'MASK': b.modifiers.remove(m)
for n in list(gi):
    if n.startswith(('joint-', 'helper-', 'Joint', 'Helper')): b.vertex_groups.remove(b.vertex_groups[n])
print('body verts', len(b.data.vertices), eyes, [x.name for x in rig.data.bones][:70])
if CFG.get('hip_blend'):   # 骨盆與大腿的權重抹開：原本只在鼠蹊一條線上切換，大腿一抬就在髖部外側折出台階
    n_hip, n_knee = CFG['hip_blend']; me = b.data; c_ = getco(me); E_ = np.array([e.vertices[:] for e in me.edges]); dg_ = np.bincount(E_.ravel(), minlength=len(c_)).astype(float); WM = np.zeros((len(c_), len(b.vertex_groups)))
    for v in me.vertices:
        for g in v.groups: WM[v.index, g.group] = g.weight
    in_ = np.abs(c_[:, 0]) < .30; zh = ss_(.72, .82, c_[:, 2]) * ss_(1.36, 1.20, c_[:, 2]) * in_; zk = ss_(.40, .46, c_[:, 2]) * ss_(.64, .58, c_[:, 2]) * in_
    for z_, n_ in ((zh, n_hip), (zk, n_knee)):
        for _ in range(n_):
            q_ = np.zeros_like(WM); np.add.at(q_, E_[:, 0], WM[E_[:, 1]]); np.add.at(q_, E_[:, 1], WM[E_[:, 0]]); WM += .5 * z_[:, None] * (q_ / dg_[:, None] - WM)
    WM /= np.maximum(WM.sum(1), 1e-9)[:, None]
    for i in np.nonzero(zh + zk > 0)[0]:
        for k_ in range(WM.shape[1]):
            if WM[i, k_] > .003: b.vertex_groups[k_].add([int(i)], float(WM[i, k_]), 'REPLACE')
            else: b.vertex_groups[k_].remove([int(i)])
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s1.blend')
if '--shot' in sys.argv:
    b.data.materials.clear(); b.data.materials.append(mat('clay', (.55, .42, .35), .5))
    for p in b.data.polygons: p.use_smooth = True
    b.modifiers.new('s', 'SUBSURF').render_levels = 1
    for s in 'lr':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=eyes[s][1], location=eyes[s][0], segments=32, ring_count=16)
    fs = []
    for i, a in enumerate((0, 35, 90)): fs.append(f'{OUT}/a{i}.png'); shot(fs[-1], a, (0, 0, .92), 5.2, res=(560, 800), spp=16)
    for i, a in enumerate((0, 35, 90)): fs.append(f'{OUT}/f{i}.png'); shot(fs[-1], a, (0, -.04, 1.70), 1.3, 85, res=(560, 800), spp=16)
    sheet(fs[:3], OUT + '/s1_body.jpg'); sheet(fs[3:], OUT + '/s1_face.jpg')

