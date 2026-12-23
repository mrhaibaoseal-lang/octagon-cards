"""5. 短褲：從臀腿網格外擴成褲型，擺好姿勢後做布料模擬。輸出 s5.blend（全部已擺成架式）。"""
from boot import *
import json, bmesh
from s2_sculpt import ss, smooth
from s3_pose import guard
from mathutils.bvhtree import BVHTree
PRE = 'mixamorig:'; J = json.load(open(OUT + '/marks.json'))['joints']
WAIST, HEM = 1.035, .665
def evalco(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); return getco(e.data)
def edges(me):
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); return E, np.bincount(E.ravel(), minlength=len(me.vertices)).astype(float)

def build():
    bpy.ops.wm.append(filepath=OUT + '/s1.blend', directory=OUT + '/s1.blend/Object/', filename='Body'); s = bpy.data.objects['Body.001']; s.name = 'Shorts'
    bm = bmesh.new(); bm.from_mesh(s.data)
    for z, up in ((WAIST, True), (HEM, False)):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=up, clear_inner=not up)
    # 去掉垂到這個高度的手
    bm.verts.ensure_lookup_table(); seen = set(); best = []
    for v in bm.verts:
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            q = st.pop(); c.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if len(c) > len(best): best = c
    k = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in k], context='VERTS')
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(s.data); bm.free()
    for m in list(s.modifiers): s.modifiers.remove(m)
    bpy.context.view_layer.objects.active = s; m = s.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s')
    c = getco(s.data); E, d = edges(s.data); z = c[:, 2]; r0 = c.copy()
    rim = np.bincount(E.ravel(), minlength=len(c)); c2 = smooth(c, E, d, 60); f = ss(WAIST, WAIST - .03, z) * ss(HEM, HEM + .03, z); c = c + (c2 - c) * f[:, None]
    setco(s.data, c); n = getno(s.data)
    fl = .010 + .030 * ss(.93, HEM, z) ; fl = np.where(z > WAIST - .05, .0045 + (.010 - .0045) * ss(WAIST - .03, WAIST - .055, z), fl)
    n[:, 2] *= .2; n /= np.linalg.norm(n, axis=1)[:, None]; c = c + n * fl[:, None]
    leg = np.abs(c[:, 0]) < .012; c[:, 0] = np.where((z < .87) & leg, np.sign(c[:, 0]) * .012, c[:, 0]); setco(s.data, c)
    at = s.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', r0.astype(np.float32).ravel())
    a = s.modifiers.new('arm', 'ARMATURE'); a.object = bpy.data.objects['Rig']; a.use_deform_preserve_volume = True; return s

if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s4.blend'); sc = bpy.context.scene; body = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']
    s = build(); guard(rig)
    for m in body.modifiers:
        if m.type == 'ARMATURE': m.use_deform_preserve_volume = True
    m = body.modifiers.new('cs', 'CORRECTIVE_SMOOTH'); m.iterations = 12; m.factor = .5
    # 記住靜止座標（貼圖要用），再把所有東西烘成架式的形狀
    for o in list(sc.objects):
        if o.type != 'MESH': continue
        if 'rest' not in o.data.attributes: at = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', getco(o.data).astype(np.float32).ravel())
    bpy.context.view_layer.update(); P = {o.name: evalco(o) for o in sc.objects if o.type == 'MESH'}
    for o in list(sc.objects):
        if o.type == 'MESH':
            for m in list(o.modifiers): o.modifiers.remove(m)
            setco(o.data, P[o.name])
    # 布料
    E, d = edges(s.data); c = getco(s.data); R = np.empty(len(c) * 3, np.float32); s.data.attributes['rest'].data.foreach_get('vector', R); R = R.reshape(-1, 3)
    c = c + (smooth(c, E, d, 25) - c) * (ss(WAIST, WAIST - .05, R[:, 2]) * ss(HEM, HEM + .02, R[:, 2]))[:, None]
    bv = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    def pushout(c, gap):
        for i in range(len(c)):
            q, n, _, dist = bv.find_nearest(Vector(c[i]))
            e = (Vector(c[i]) - q).dot(n); g = gap[i]
            if e < g: c[i] = np.array(q + n * g)
        return c
    c = pushout(c, np.full(len(c), .005)); setco(s.data, c)
    vg = s.vertex_groups.new(name='pin'); z = R[:, 2]
    pw = ss(WAIST - .055, WAIST - .042, z)
    for i in np.nonzero(pw > 0)[0]: vg.add([int(i)], float(pw[i]), 'REPLACE')
    low = body.copy(); low.data = body.data.copy(); low.name = 'Col'; sc.collection.objects.link(low); dm = low.modifiers.new('d', 'DECIMATE'); dm.ratio = .12
    bpy.context.view_layer.objects.active = low; bpy.ops.object.modifier_apply(modifier='d'); cm = low.modifiers.new('c', 'COLLISION'); low.collision.thickness_outer = .003; low.collision.cloth_friction = 8
    cl = s.modifiers.new('cloth', 'CLOTH'); q = cl.settings; q.quality = 7; q.mass = .22; q.tension_stiffness = q.compression_stiffness = 25; q.shear_stiffness = 12; q.bending_stiffness = .35; q.tension_damping = q.compression_damping = 8; q.air_damping = 1.5
    q.vertex_group_mass = 'pin'; cl.collision_settings.collision_quality = 3; cl.collision_settings.distance_min = .003; cl.collision_settings.use_self_collision = False
    sc.frame_start = 1; sc.frame_end = 45; cl.point_cache.frame_end = 45
    for f in range(1, 46): sc.frame_set(f)
    c = evalco(s); s.modifiers.remove(cl); bpy.data.objects.remove(low)
    c = c + .5 * (smooth(c, E, d, 2) - c); c = pushout(c, np.full(len(c), .0022))
    # 腰帶：一圈厚一點的鬆緊帶
    setco(s.data, c); n = getno(s.data); band = ss(WAIST - .046, WAIST - .0435, z); pl = np.sin(np.arctan2(R[:, 0], -R[:, 1]) * 150) * .0004
    hem = ss(HEM + .020, HEM + .018, z) * .0008 - .0009 * np.exp(-((z - HEM - .020) / .0018) ** 2)
    setco(s.data, c + n * (band * (.0022 + pl) + hem)[:, None]); s.data.materials.clear(); s.data.materials.append(mat('cloth', (.03, .03, .035), .75))
    so = s.modifiers.new('sol', 'SOLIDIFY'); so.thickness = .0014; so.offset = -1
    bpy.context.view_layer.objects.active = s; bpy.ops.object.modifier_apply(modifier='sol')
    for p in s.data.polygons: p.use_smooth = True
    print('shorts verts', len(s.data.vertices), np.isfinite(getco(s.data)).all())
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s5.blend')
    body.data.materials.clear(); body.data.materials.append(mat('clay', (.24, .115, .07), .45)); fs = []
    for i, a in enumerate((0, 45, -60, 180)): fs.append(f'{OUT}/a{i}.png'); shot(fs[-1], a, (0, 0, .9), 4.0, 75, res=(640, 860), spp=8)
    sheet(fs, OUT + '/s5.jpg')
