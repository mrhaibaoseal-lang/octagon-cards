"""5. 短褲：從臀腿網格外擴成褲型，擺好姿勢後做布料模擬。輸出 s5.blend（全部已擺成架式）。"""
from boot import *
import json, bmesh
from s2_sculpt import ss, smooth
from s3_pose import guard
from mathutils.bvhtree import BVHTree
PRE = 'mixamorig:'; J = json.load(open(OUT + '/marks.json'))['joints']
_S = CFG.get('shorts', {}); WAIST, HEM, LOOSE = _S.get('waist', 1.045), _S.get('hem', .600), _S.get('style') == 'loose'   # loose：及膝寬鬆褲
def evalco(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); return getco(e.data)
def edges(me):
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); return E, np.bincount(E.ravel(), minlength=len(me.vertices)).astype(float)

def span(c, z):
    """布料繃過兩邊臀部：每個高度取後側外輪廓的凸包，把股溝拉平，只留淺淺的凹。"""
    c = c.copy(); y0 = np.median(c[:, 1]); back = c[:, 1] > y0; dy = np.zeros(len(c))
    for h in np.arange(HEM, WAIST + .004, .004):
        q = np.nonzero(back & (np.abs(z - h) < .007) & (np.abs(c[:, 0]) < .19))[0]; own = q[np.abs(z[q] - h) <= .002001]
        if len(q) < 8 or not len(own): continue
        up = []
        for x, y in c[q][np.argsort(c[q, 0])][:, :2]:
            while len(up) > 1 and (up[-1][0] - up[-2][0]) * (y - up[-2][1]) - (up[-1][1] - up[-2][1]) * (x - up[-2][0]) >= 0: up.pop()
            up.append((x, y))
        up = np.array(up); dy[own] = np.maximum(np.interp(c[own, 0], up[:, 0], up[:, 1]) - c[own, 1], 0)
    dy *= (1 - .10 * np.exp(-(c[:, 0] / .02) ** 2)) * (ss(.845, .880, z) if LOOSE else ss(.868, .905, z)) * ss(.125, .085, np.abs(c[:, 0])); c[:, 1] += dy; print('股溝最深填', round(dy.max() * 100, 1), 'cm'); return c

def build():
    bpy.ops.wm.append(filepath=OUT + '/s1.blend', directory=OUT + '/s1.blend/Object/', filename='Body'); s = bpy.data.objects['Body.001']; s.name = 'Shorts'
    bm = bmesh.new(); bm.from_mesh(s.data)
    for z, up in ((WAIST, True), (HEM, False)):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=up, clear_inner=not up)
    # 去掉垂到這個高度的手
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > .30], context='VERTS')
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
    c = span(c, z); c = c + (smooth(c, E, d, 10) - c) * f[:, None]
    setco(s.data, c); n = getno(s.data)
    fl = .0045 + .002 * ss(.93, HEM, z) ; fl = np.where(z > WAIST - .05, .0045 + (.010 - .0045) * ss(WAIST - .03, WAIST - .055, z), fl)
    if LOOSE:   # 褲襠放低：真的格鬥褲胯下有一塊鬆的布，不會貼著胯部
        c[:, 2] -= _S.get('crotch', 0.) * np.exp(-(c[:, 0] / .085) ** 2) * ss(HEM + .02, .80, z) * ss(.96, .86, z)
    if LOOSE:   # 越往褲口越寬，內側留窄才不會兩腿打架；再加幾道往下垂的褶
        t = np.clip((.98 - z) / (.98 - HEM), 0, 1); side = np.sign(c[:, 0]); inn = ss(.2, .8, -n[:, 0] * side); ang = np.arctan2(c[:, 1], np.abs(c[:, 0]) - .12)
        fl = fl + t * _S.get('flare', .036) * (1 - .62 * inn) + ss(.80, HEM, z) * .0045 * (1 - .6 * inn) * np.sin(ang * 5 + side * .8 + 7 * z) + ss(WAIST - .05, .93, z) * .004
    if LOOSE: fl = fl + _S.get('hip_ease', 0.) * ss(WAIST - .042, WAIST - .085, z) * ss(.80, .93, z) * ss(.05, .11, np.abs(c[:, 0]))   # 腰帶下外側放鬆，布直接垂到大腿，不貼著髖骨凹進去
    n[:, 2] *= .2; n /= np.linalg.norm(n, axis=1)[:, None]; c = c + n * fl[:, None]
    leg = np.abs(c[:, 0]) < .012; c[:, 0] = np.where((z < .87) & leg, np.sign(c[:, 0]) * .012, c[:, 0]); setco(s.data, c)
    at = s.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', r0.astype(np.float32).ravel())
    if LOOSE:   # 褲管跟著大腿走，不跟小腿折
        gn = {g.index: g.name for g in s.vertex_groups}; back = ss(-.02, .05, r0[:, 1])
        for v in s.data.vertices:
            for S in ('Left', 'Right'):
                w = {gn[g.group]: g.weight for g in v.groups}; k = PRE + S + 'Leg'
                if w.get(k, 0) > 0:
                    keep = w[k] * .25 * back[v.index]; s.vertex_groups[k].add([v.index], keep, 'REPLACE'); s.vertex_groups[PRE + S + 'UpLeg'].add([v.index], w.get(PRE + S + 'UpLeg', 0) + w[k] - keep, 'REPLACE')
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
    from flex import fix, hipfill, relax
    me_ = body.data; me_.calc_loop_triangles(); t_ = np.empty(len(me_.loop_triangles) * 3, np.int32); me_.loop_triangles.foreach_get('vertices', t_); R_ = np.empty(len(me_.vertices) * 3, np.float32); me_.attributes['rest'].data.foreach_get('vector', R_)
    E_, d_ = edges(me_); setco(me_, fix(getco(me_), R_.reshape(-1, 3).astype(float), t_.reshape(-1, 3), E_, d_, rig))
    E, d = edges(s.data); c = getco(s.data); R = np.empty(len(c) * 3, np.float32); s.data.attributes['rest'].data.foreach_get('vector', R); R = R.reshape(-1, 3); z = R[:, 2]
    c = c + (smooth(c, E, d, 14) - c) * (ss(WAIST, WAIST - .05, z) * ss(HEM, HEM + .02, z))[:, None]
    if CFG.get('hip_fill'): setco(s.data, c); c = c + getno(s.data) * hipfill(R)[:, None]
    wb = ((R[:, 1] > np.median(R[:, 1])) * np.exp(-(R[:, 0] / .075) ** 4) * (ss(.79, .84, z) if LOOSE else ss(.79, .84, z) if CFG.get('hip_blend') else ss(.855, .895, z)) * ss(WAIST - .004, WAIST - .03, z))[:, None]
    if LOOSE: wb = np.maximum(wb, (np.exp(-(R[:, 0] / .07) ** 4) * ss(.77, .81, z) * ss(.95, .90, z))[:, None])   # 褲襠前後一起磨成一整片布，不貼出胯部形狀
    for _ in range(140): c = c + (smooth(c, E, d, 1) - c) * wb   # 後側中線的稜磨平
    bv = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    setco(s.data, c); n = getno(s.data); wr = np.sin(z * 210 + 9 * np.sin(R[:, 0] * 30) + 6 * np.sin(R[:, 1] * 26)) * .0011 * np.exp(-((z - .90) / .06) ** 2); c = c + n * wr[:, None]
    for i in range(len(c)):
        q, nn, _, dist = bv.find_nearest(Vector(c[i])); e = (Vector(c[i]) - q).dot(nn)
        if e < .0035: c[i] = np.array(q + nn * .0035)
    if CFG.get('hip_blend') and not LOOSE:   # 貼身褲的胯下後側：被身體推出來的碎皺磨掉，再確認沒有陷進皮膚
        w_ = (R[:, 1] > np.median(R[:, 1])) * np.exp(-(R[:, 0] / .06) ** 4) * ss(.76, .82, z) * ss(.94, .88, z)
        for n_ in (150, 12, 6):
            c = relax(c, w_, n_, E, d)
            for i in range(len(c)):
                q, nn, _, dist = bv.find_nearest(Vector(c[i])); e = (Vector(c[i]) - q).dot(nn)
                if e < .0025: c[i] = np.array(q + nn * .0025)
    if LOOSE:   # 讓布真的垂一下：腰帶釘住，褲管受重力與身體碰撞，長出自然的褶
        setco(s.data, c); pin = s.vertex_groups.new(name='pin'); pw = ss(.93, .99, z)
        for i in range(len(c)): pin.add([i], float(max(pw[i], .02)), 'REPLACE')
        co_ = body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .004; body.collision.cloth_friction = 12
        cl = s.modifiers.new('cloth', 'CLOTH'); q = cl.settings; q.quality = 6; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 25; q.shear_stiffness = 8; q.bending_stiffness = _S.get('stiff', 1.2); q.vertex_group_mass = 'pin'; q.pin_stiffness = 1.; q.air_damping = 3
        cl.collision_settings.distance_min = .004; cl.collision_settings.use_self_collision = False; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = 40
        for f in range(1, 31): sc.frame_set(f)
        c2 = evalco(s); print('布料位移 cm', (np.linalg.norm(c2 - c, axis=1).max() * 100).round(1), np.isfinite(c2).all()); s.modifiers.remove(cl); body.modifiers.remove(co_); s.vertex_groups.remove(pin); sc.frame_set(0); c = c2
    # 腰帶：一圈厚一點的鬆緊帶
    setco(s.data, c); n = getno(s.data); band = ss(WAIST - .046, WAIST - .0435, z); pl = np.sin(np.arctan2(R[:, 0], -R[:, 1]) * 150) * .0004
    hem = ss(HEM + .020, HEM + .018, z) * .0008 - .0009 * np.exp(-((z - HEM - .020) / .0018) ** 2)
    setco(s.data, c + n * (band * (.0022 + pl) + hem)[:, None]); s.data.materials.clear(); s.data.materials.append(mat('cloth', (.03, .03, .035), .75))
    so = s.modifiers.new('sol', 'SOLIDIFY'); so.thickness = .0030 if LOOSE else .0014; so.offset = -1; s.vertex_groups.new(name='inner'); so.shell_vertex_group = 'inner'
    bpy.context.view_layer.objects.active = s; bpy.ops.object.modifier_apply(modifier='sol')
    if LOOSE:   # 記住哪一層是褲管裡面，貼圖要畫暗
        gi = s.vertex_groups['inner'].index; iw = np.array([sum(g.weight for g in v.groups if g.group == gi) for v in s.data.vertices]); at = s.data.attributes.new('zone', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.repeat(iw, 4).astype(np.float32)); print('內層頂點', int((iw > .5).sum()))
    s.vertex_groups.remove(s.vertex_groups['inner'])
    for p in s.data.polygons: p.use_smooth = True
    print('shorts verts', len(s.data.vertices), np.isfinite(getco(s.data)).all())
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s5.blend')
