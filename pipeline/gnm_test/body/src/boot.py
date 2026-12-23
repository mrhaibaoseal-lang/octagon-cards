"""共用：在 pip 版 bpy 裡掛上 MPFB（原始碼路徑用 MPFB_SRC 指定）、出圖小工具。"""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector, Matrix
W = os.environ.get('OPUS_WORK', '/tmp/opus_fighter')
OUT = W + '/out'
os.makedirs(OUT, exist_ok=True)
# 每位選手一份設定（../../fighters/*.json）；沒指定就是 Topuria 的原始數值
import json
CFG = json.load(open(os.environ['FIGHTER'])) if os.environ.get('FIGHTER') else {}
SC_ = CFG.get('scale', [.912, .925, .929])

def boot():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for x in bpy.context.preferences.extensions.repos:
        if x.module == 'user_default':
            x.use_custom_directory = True; x.custom_directory = W + '/ext/user_default'
    bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')

def mat(name, col, rough=.5, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    for a, v in k.items(): b.inputs[a].default_value = v
    return m

def getco(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(np.float64)
def setco(me, a):
    me.vertices.foreach_set('co', np.asarray(a, np.float32).ravel()); me.update()
def getno(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get('vector', a); return a.reshape(-1, 3).astype(np.float64)

def light(name, loc, tgt, size, e, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = e; l.color = col
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def studio(h=1.85):
    if 'Key' in bpy.data.objects: return
    light('Key', (-1.8, -2.4, 2.9), (0, 0, 1.2), 1.0, 110, (1, .93, .85))
    light('Rim', (1.9, 1.8, 2.5), (0, 0, 1.3), .8, 170, (.65, .8, 1))
    light('Rim2', (-2.0, 1.6, 1.6), (0, 0, 1.2), .6, 60, (1, .6, .4))
    light('Fill', (2.6, -2.2, 1.2), (0, 0, 1.1), 2.5, 22, (.8, .88, 1))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.045, .05, .06, 1)

def shot(path, az, tgt, dist, lens=70, res=(600, 900), el=0, spp=40):
    """az=0 正面（-Y 方向看過去），正值往角色左側繞。"""
    s = bpy.context.scene; studio()
    c = bpy.data.objects.get('Cam')
    if not c:
        c = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); bpy.context.collection.objects.link(c)
    s.camera = c; c.data.lens = lens; c.data.clip_start = .01
    a, e = math.radians(az), math.radians(el); t = Vector(tgt)
    c.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.resolution_x, s.render.resolution_y = res; s.render.filepath = path
    bpy.ops.render.render(write_still=True)

def sheet(paths, out):
    from PIL import Image
    im = [Image.open(p).convert('RGB') for p in paths]
    s = Image.new('RGB', (sum(i.width for i in im), max(i.height for i in im))); x = 0
    for i in im: s.paste(i, (x, 0)); x += i.width
    s.save(out, quality=90)

def outward(objs):
    """封閉的小零件（眼球、毛髮、辮子、滾邊）統一把面朝外。"""
    import bmesh
    for o in objs:
        if o.type == 'MESH' and any(k in o.name for k in ('Eye', 'Beard', 'Brows', 'Fade', 'Lashes', 'Braids', 'Ties', 'Piping')):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
