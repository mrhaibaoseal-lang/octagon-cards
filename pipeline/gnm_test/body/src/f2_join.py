"""接頭、藏皮膚、排 UV、減面、匯出。bold 約 6 萬面，y2k 約 5 千面。"""
from boot import *
import json, bmesh, trimesh
from s2_sculpt import ss, smooth
from s3_pose import guard, stand
from s6_bake import attr, edges, keepfaces, fvals, fituv
from mathutils.bvhtree import BVHTree
T_ = W + '/../'; PRE = 'mixamorig:'; KIND = sys.argv[1]; bold = KIND == 'bold'; SC = np.array(SC_); HS = CFG.get('head_scale', .984)
bpy.ops.wm.open_mainfile(filepath=OUT + '/s5.blend'); sc = bpy.context.scene; body = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']; me = body.data; J = json.load(open(OUT + '/marks.json'))['joints']
(stand if '--stand' in sys.argv else guard)(rig); P = {b.name: np.array(b.matrix @ rig.data.bones[b.name].matrix_local.inverted()) for b in rig.pose.bones}
R = attr(me, 'rest').astype(float); post = getco(me); E, dg = edges(me)
bv = BVHTree.FromPolygons([Vector(x) for x in post], [p.vertices[:] for p in me.polygons]); from scipy.spatial import cKDTree
gi = {g.index: g.name for g in body.vertex_groups}; WB = [{gi[g.group]: g.weight for g in v.groups if gi[g.group].startswith(PRE)} for v in me.vertices]; tree = cKDTree(R)
CUT = 1.578
Q = lambda r: r[:, 2] - .35 * (r[:, 1] + .06)
# 頭：GNM (x,y,z) → Blender (x,-z,y)，先抵消最後的壓扁
hv = np.load(f'{T_}/v3/{KIND}_v.npz'); eyeG = np.array([0, .305, .0966]); eyeB = np.array(json.load(open(OUT + '/marks.json'))['eyes']['l'][0]) * [0, 1, 1]
def rest(v): d = (v - eyeG) * HS; r = np.c_[d[:, 0], -d[:, 2], d[:, 1]] / SC + eyeB; k = ss(1.635, 1.575, r[:, 2] - .35 * (r[:, 1] + .06)) * ss(-.125, -.08, r[:, 1]); r[:, 0] *= 1 + .04 * k; r[:, 1] += .05 * k * (r[:, 1] + .03) / .06 * .3; return r
def pose(r, ws):
    o = np.zeros_like(r); h = np.c_[r, np.ones(len(r))]
    for n in {k for w in ws for k in w}:
        w = np.array([x.get(n, 0.) for x in ws]); o += (h @ P[n].T)[:, :3] * w[:, None]
    return o
def weights(r):
    q = Q(r); a = ss(1.545, 1.625, q); _, i = tree.query(r); out = []
    for k in range(len(r)):
        w = dict(WB[i[k]]); s = sum(w.values()) or 1; w = {n: x / s * (1 - a[k]) for n, x in w.items()}; w[PRE + 'Head'] = w.get(PRE + 'Head', 0) + a[k]; out.append({n: x for n, x in w.items() if x > .002})
    return out
def mk(name, r, F, uv, ws, snap=True):
    p = pose(r, ws)
    m = bpy.data.meshes.new(name); m.from_pydata(p.tolist(), [], F.tolist()); l = m.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv.reshape(-1).astype(np.float32)); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    a = m.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', r.astype(np.float32).ravel())
    for i, x in enumerate(ws):
        for n, y in x.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], float(y), 'REPLACE')
    for f in m.polygons: f.use_smooth = True
    return o
g = trimesh.load(f'{T_}/v3/{KIND}.glb').geometry; parts = []
for n in ('Skin', 'Eye_L', 'Eye_R') + (('Tufts',) if bold and 'Tufts' in g else ()):   # 頭髮用畫的選手沒有 Tufts
    x = g[n]; V = np.asarray(x.vertices, float); F = np.asarray(x.faces); U = np.asarray(x.visual.uv, float)
    if n == 'Skin':   # 依座標合併，UV 存在角上
        k = np.round(V * 1e6).astype(np.int64); _, fi, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); V2 = V[fi]; F2 = inv[F]; ok = (F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2]); F, F2 = F[ok], F2[ok]; r = rest(V2)
        q = Q(r); keep = q[F2].max(1) > CUT - .008; F, F2 = F[keep], F2[keep]; us, iv = np.unique(F2, return_inverse=True); o = mk('Head', r[us], iv.reshape(-1, 3), U[F], weights(r[us]))
    else: r = rest(V); o = mk(n, r, F, U[F], [{PRE + 'Head': 1.}] * len(r), False)
    parts.append(o)
print('下巴 Q', Q(rest(np.array([[0, .1838, .1268]]))), '頭頂 z', rest(hv['v']).max(0)[2])
# 身體：切掉頭，藏住短褲與手套裡的皮膚
fr = fvals(me, R); X = fr.copy(); X[:, 0] = np.abs(X[:, 0]); El, Ha = np.array(J['l-elbow']), np.array(J['l-hand']); tt = (X - El) @ (Ha - El) / ((Ha - El) @ (Ha - El))
palm = np.array([w.get(PRE + 'LeftHand', 0) + w.get(PRE + 'RightHand', 0) for w in WB]); fp = np.array([palm[list(p.vertices)].min() for p in me.polygons]); fz = fr[:, 2]; arm = X[:, 0] > .26
hb = parts[0]; hv_ = BVHTree.FromPolygons([v.co for v in hb.data.vertices], [p.vertices[:] for p in hb.data.polygons]); qb = Q(R); zone = (qb > 1.515) & (np.abs(R[:, 0]) < .125) & (qb < 1.64); disp = np.zeros_like(post); w = ss(1.505, CUT - .016, qb)
for i in np.nonzero(zone & (w > 0))[0]:   # 身體的脖子順著頭的脖子長上去
    q, n, _, d = hv_.find_nearest(Vector(post[i]))
    if d < .06: disp[i] = (np.array(q) - np.array(n) * (.0004 + .0035 * float(ss(CUT - .002, CUT + .008, qb[i]))) - post[i]) * w[i]
z = (zone * ss(CUT - .012, CUT - .022, qb))[:, None]
for _ in range(60):
    s_ = np.zeros_like(disp); np.add.at(s_, E[:, 0], disp[E[:, 1]]); np.add.at(s_, E[:, 1], disp[E[:, 0]]); disp += .5 * z * (s_ / np.maximum(dg, 1)[:, None] - disp)
post += disp
import json as _j   # 手套蓋住的手腕往內縮，不讓皮膚從護腕和手套之間穿出來
for S_ in ('Left', 'Right'):
    A_ = np.array(rig.data.bones['mixamorig:' + S_ + 'ForeArm'].head_local); B_ = np.array(rig.data.bones['mixamorig:' + S_ + 'Hand'].head_local); R_ = attr(me, 'rest').astype(float); L_ = np.linalg.norm(B_ - A_); u_ = (B_ - A_) / L_; t_ = (R_ - A_) @ u_ / L_
    far = np.linalg.norm(R_ - B_, axis=1) < .10; w_ = ss(.86, .92, t_) * ss(1.34, 1.24, t_) * far; setco(me, post); post -= getno(me) * (w_ * .0025)[:, None]
setco(me, post)
_hem = CFG.get('shorts', {}).get('hem', .600) + .035
hide = ((fz > _hem) & (fz < 1.012) & ~arm) | ((tt > .82) & (tt < 1.10) & arm & (X[:, 0] > .4)) | (fp > .85) | ((Q(fr) > CUT + .016) & (X[:, 0] < .13))
keepfaces(body, ~hide); names = ['Body', 'Shorts', 'GloveL', 'GloveR']
for n in names: fituv(bpy.data.objects[n])
_m = bpy.data.objects['Shorts'].data
if 'zone' in _m.attributes:   # 褲管內層縮到貼圖角落，才能和外層畫不同顏色
    _z = attr(_m, 'zone', 4)[:, 0]; _i = np.zeros(len(_m.loops), bool)
    for p in _m.polygons:
        if _z[list(p.vertices)].mean() > .6: _i[list(p.loop_indices)] = True
    _u = np.empty(len(_m.loops) * 2, np.float32); _m.uv_layers[0].data.foreach_get('uv', _u); _u = _u.reshape(-1, 2) * .97; _u[_i] = _u[_i] / .97 * .02 + .975; _m.uv_layers[0].data.foreach_set('uv', _u.ravel())
def dump(o):
    m = o.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); l = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('loops', l)
    u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', u); r = attr(m, 'rest').astype(float); p = getco(m); n = getno(m); setco(m, r); rn = getno(m); e, d = edges(m); cav = ((r - smooth(r, e, np.maximum(d, 1), 14)) * rn).sum(1); setco(m, p); z = attr(m, 'zone', 4)[:, :3] if 'zone' in m.attributes else np.zeros((len(p), 3))
    return dict(v=p, n=n, r=r, rn=rn, cav=cav, zone=z, T=t.reshape(-1, 3), uv=u.reshape(-1, 2)[l].reshape(-1, 3, 2))
for n in names + ['Head']: np.savez(f'{OUT}/hi_{"" if bold else "y_"}{n}.npz', **dump(bpy.data.objects[n]))
if bold:
    H = P[PRE + 'Head'][:3, :3]; json.dump({'head': H.tolist(), 'SC': SC.tolist()}, open(OUT + '/pose.json', 'w'))
tg = dict(Body=30000, Shorts=CFG.get('shorts', {}).get('tris', 8000), GloveL=5000, GloveR=5000) if bold else dict(Body=2100, Shorts=620, GloveL=330, GloveR=330); vl = bpy.context.view_layer
for n in names:
    o = bpy.data.objects[n]; vl.objects.active = o
    if not bold:   # 低面數版拿掉短褲內層
        pass
    o.data.calc_loop_triangles(); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tg[n] / len(o.data.loop_triangles)); m.use_collapse_triangulate = True; hi = None
    if bold: hi = o.copy(); hi.data = o.data.copy(); sc.collection.objects.link(hi)
    bpy.ops.object.modifier_apply(modifier='d')
    if bold: m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = hi; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(hi)
keepn = set(names) | {'Head', 'Eye_L', 'Eye_R', 'Tufts'} | ({'PipingL', 'PipingR'} if bold else set())
for o in list(sc.objects):
    if o != rig and o.name not in keepn: bpy.data.objects.remove(o)
if '--shot' in sys.argv:
    for o in sc.objects:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(mat('c' + o.name, {'Body': (.42, .27, .2), 'Head': (.42, .27, .2), 'Shorts': (.3, .03, .03)}.get(o.name, (.05, .05, .055)), .5))
    fs = []; tag = 's' if '--stand' in sys.argv else 'g'
    for o in sc.objects:
        if o.type == 'MESH': o.scale = SC
    for i, (a, t, d) in enumerate(((-15, (0, 0, .85), 4.1), (90, (0, 0, .85), 4.1), (0, (0, -.05, 1.45), 1.5), (90, (0, -.05, 1.45), 1.5)) if tag == 's' else ((-64, (0, 0, .85), 4.1), (64, (0, 0, .85), 4.1), (38, (0, -.1, 1.1), 2.9), (180, (0, 0, .85), 4.1), (150, (0, .0, .95), 2.0), (110, (0, .0, 1.0), 2.4))): fs.append(f'{OUT}/{tag}{i}.png'); shot(fs[-1], a, t, d, 75, res=(560, 860), spp=6)
    sheet(fs, f'{OUT}/f2_{tag}.jpg')
if '--stop' in sys.argv: sys.exit()
if bold:   # 邊光遮罩（存在第二組 UV）：背脊、股溝那一帶不是外輪廓，不畫邊光
    for n in ('Body', 'Shorts'):
        m = bpy.data.objects[n].data; r = attr(m, 'rest').astype(float); mx = r[:, 0] * (-1 if CFG.get('stance') == 'southpaw' else 1); k = ss(-.045, -.02, mx) * ss(.135, .10, mx) * ss(.0, .03, r[:, 1]) * (ss(.84, .875, r[:, 2]) * ss(1.50, 1.44, r[:, 2]))
        l = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', l); u = m.uv_layers.new(name='rimkill'); u.data.foreach_set('uv', np.c_[k, np.zeros(len(k))][l].astype(np.float32).ravel()); m.uv_layers.active_index = 0
# 打直修正：模型以彎手架式綁定，手腳伸直時改用沒彎過的原始形狀
for n in ('Body',):
    o = bpy.data.objects[n]; m = o.data; r = attr(m, 'rest').astype(float); p = getco(m); gi_ = {g.index: g.name for g in o.vertex_groups}; Pi = {k: np.linalg.inv(v) for k, v in P.items()}; M = np.zeros((len(r), 4, 4))
    for i, v in enumerate(m.vertices):
        t = 0
        for g in v.groups:
            if gi_[g.group] in Pi: M[i] += Pi[gi_[g.group]] * g.weight; t += g.weight
        M[i] = M[i] / t if t > 0 else np.eye(4)
    q = np.linalg.solve(M[:, :3, :3], (r - M[:, :3, 3])[..., None])[..., 0]; d = q - p; L = np.linalg.norm(d, axis=1); d *= np.minimum(1, .06 / np.maximum(L, 1e-9))[:, None]
    A_ = np.array(J['l-shoulder']); B_ = np.array(J['l-elbow']); H_ = np.array(J['l-hand']); x = np.abs(r[:, 0]); rr = np.c_[x, r[:, 1:]]; ta = (rr - A_) @ (B_ - A_) / ((B_ - A_) @ (B_ - A_)); tf = (rr - B_) @ (H_ - B_) / ((H_ - B_) @ (H_ - B_)); arm_ = ss(.25, .55, ta) * ss(.80, .55, tf) * (x > .24); leg_ = ss(.80, .66, r[:, 2]) * ss(.16, .28, r[:, 2]) * (x < .4)
    o.shape_key_add(name='Basis'); print('打直修正最大位移', L[arm_ > .5].max().round(3), '超過6cm', int((L[arm_ > .5] > .06).sum()))
    for nm, w in (('armL', arm_ * (r[:, 0] > 0)), ('armR', arm_ * (r[:, 0] < 0)), ('legL', leg_ * (r[:, 0] > 0)), ('legR', leg_ * (r[:, 0] < 0))):
        k = o.shape_key_add(name=nm); k.data.foreach_set('co', (p + d * w[:, None]).astype(np.float32).ravel()); k.value = 0
FR, LEN, N = 30, 3.2, 24
for o in sc.objects:
    if o.type != 'MESH': continue
    for a in list(o.data.attributes):
        if a.name in ('rest', 'rnor', 'cav', 'zone'): o.data.attributes.remove(a)
    o.data.materials.clear(); o.data.materials.append(mat(o.name + '_', (.5, .5, .5)))
    for v in list(o.vertex_groups):
        if not v.name.startswith(PRE): o.vertex_groups.remove(v)
order = []; st = [b for b in rig.pose.bones if not b.parent]
while st: b = st.pop(0); order.append(b.name); st += list(b.children)
rec = []
for i in range(N): guard(rig, i / N); rec.append({b.name: b.matrix.copy() for b in rig.pose.bones})
guard(rig); vl.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for o in sc.objects:
    if o.type == 'MESH':
        for m in list(o.modifiers): o.modifiers.remove(m)
        a = o.modifiers.new('arm', 'ARMATURE'); a.object = rig; o.parent = rig
sc.render.fps = FR; sc.frame_start = 0; sc.frame_end = int(FR * LEN)
for i in range(N + 1):
    f = i / N * FR * LEN
    for n in order:
        b = rig.pose.bones[n]; b.matrix = rec[i % N][n]; vl.update(); b.keyframe_insert('rotation_quaternion', frame=f)
        if not b.parent: b.keyframe_insert('location', frame=f)
rig.animation_data.action.name = 'idle'
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KIND}_raw.glb', export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_step=3, export_yup=True, export_optimize_animation_size=True, export_skins=True, export_all_influences=False)
print({o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH'}, os.path.getsize(f'{OUT}/{KIND}_raw.glb') / 1e6)
