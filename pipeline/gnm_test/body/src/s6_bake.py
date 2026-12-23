"""6. 分材質、整理 UV、把「靜止座標／法線／凹凸／AO」烘成浮點圖給 s7 作畫用。"""
from boot import *
from s2_sculpt import ss, smooth
from s4_gear import C
SZ = int(os.environ.get('SZ', 2048)); PRE = 'mixamorig:'
def attr(me, n, k=3):
    a = np.empty(len(me.vertices) * 4 if k == 4 else len(me.vertices) * 3, np.float32); me.attributes[n].data.foreach_get('color' if k == 4 else 'vector', a); return a.reshape(-1, k)
def edges(me):
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); return E, np.bincount(E.ravel(), minlength=len(me.vertices)).astype(float)
def keepfaces(o, mask):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~mask)[0]], context='FACES'); bm.to_mesh(o.data); bm.free()
def fvals(me, a): return np.array([a[list(p.vertices)].mean(0) for p in me.polygons])

def fituv(o):
    """各島等比縮放後重新排滿整張圖。"""
    for x in bpy.context.scene.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.004, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')

def bake_all(sc, jobs, SZ):
    """jobs：[(物件, (屬性…))]，每個屬性用發光材質烘成一張浮點圖，再加一張 AO。"""
    sc.render.engine = 'CYCLES'; sc.render.bake.margin = 6; sc.cycles.use_denoising = False
    def bake(o, what, size):
        im = bpy.data.images.new(f'{o.name}_{what}', size, size, float_buffer=True, is_data=True); im.generated_color = (0, 0, 0, 0)
        m = bpy.data.materials.new('b'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t
        ou = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], ou.inputs[0])
        if what != 'ao': at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = what; nt.links.new(at.outputs['Color' if what == 'zone' else 'Vector'], e.inputs[0])
        else:
            ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = .35; nt.links.new(ao.outputs['AO'], e.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m)
        for x in sc.objects: x.select_set(x == o)
        bpy.context.view_layer.objects.active = o; sc.cycles.samples = 12 if what == 'ao' else 1; bpy.ops.object.bake(type='EMIT')
        px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px); np.save(f'{OUT}/m_{o.name}_{what}.npy', px.reshape(size, size, 4)[:, :, :3 if what not in ('cav', 'ao') else 1]); bpy.data.images.remove(im)
    for n, w in jobs:
        s = SZ if n in ('Head', 'Body', 'Head0') else min(SZ, 2048)
        for q in w: bake(bpy.data.objects[n], q, s)
        bake(bpy.data.objects[n], 'ao', 1024)

if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s5.blend'); sc = bpy.context.scene; body = bpy.data.objects['Body']; me = body.data
    R = attr(me, 'rest'); post = getco(me); setco(me, R); rn = getno(me); E, d = edges(me); cav = ((R - smooth(R.astype(float), E, d, 14)) * rn).sum(1); setco(me, post)
    a = me.attributes.new('rnor', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', rn.astype(np.float32).ravel()); a = me.attributes.new('cav', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.repeat(cav, 3).astype(np.float32))
    # 分頭與身體；藏在短褲、手套下面的皮膚刪掉
    head = body.copy(); head.data = me.copy(); head.name = 'Head'; sc.collection.objects.link(head); fr = fvals(me, R)
    r = np.linalg.norm(fr * [1, 1, 0] - [0, -.06, 0], axis=1); hm = (fr[:, 2] - .35 * (fr[:, 1] + .06) > 1.585) & (np.abs(fr[:, 0]) < .12)
    gi = {g.index: g.name for g in body.vertex_groups}; J = __import__('json').load(open(OUT + '/marks.json'))['joints']
    X = fr.copy(); X[:, 0] = np.abs(X[:, 0]); El, Ha = np.array(J['l-elbow']), np.array(J['l-hand']); tt = (X - El) @ (Ha - El) / ((Ha - El) @ (Ha - El)); fk = {}
    fing = np.zeros(len(me.vertices)); palm = np.zeros(len(me.vertices))
    for v in me.vertices:
        for g in v.groups:
            n = gi[g.group]
            if n.endswith('Hand'): palm[v.index] += g.weight
    fp = np.array([palm[list(p.vertices)].min() for p in me.polygons]); fz = fr[:, 2]
    isarm = X[:, 0] > .26
    hide = ((fz > .74) & (fz < 1.012) & ~isarm) | ((tt > .82) & (tt < 1.02) & isarm & (X[:, 0] > .4)) | (fp > .85)
    keepfaces(head, hm); keepfaces(body, ~hm & ~hide); fituv(head); fituv(body)
    for n in ('GloveL', 'GloveR', 'Shorts'):
        o = bpy.data.objects[n]
        fituv(o)
    for o, zn in (('Shorts', 0), ('GloveL', 1), ('GloveR', 1)):
        m = bpy.data.objects[o].data; r = attr(m, 'rest'); p = getco(m); setco(m, r); n = getno(m); setco(m, p); a = m.attributes.new('rnor', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', n.astype(np.float32).ravel())
    bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s6.blend')
    J_ = [('Head', ('rest', 'rnor', 'cav')), ('Body', ('rest', 'rnor', 'cav')), ('Shorts', ('rest', 'rnor')), ('GloveL', ('rest', 'rnor', 'zone')), ('GloveR', ('rest', 'rnor', 'zone'))]
    bake_all(sc, J_, SZ)
