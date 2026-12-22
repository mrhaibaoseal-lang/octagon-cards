"""8. 套上貼圖材質。s8_look.py [shots]：body face back hands all；'save' 存 s8.blend"""
from boot import *
def tex(o, sss=0, ext='png', **k):
    n = o.name; m = bpy.data.materials.new('M_' + n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def im(w, cs):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{OUT}/t_{n}_{w}.{ext}'); t.image.colorspace_settings.name = cs; return t
    nt.links.new(im('col', 'sRGB').outputs[0], b.inputs['Base Color'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im('nrm', 'Non-Color').outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im('orm', 'Non-Color').outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .35, .2); b.inputs['Subsurface Scale'].default_value = .006
    for a, v in k.items(): b.inputs[a].default_value = v
    o.data.materials.clear(); o.data.materials.append(m)
def dress():
    for n in ('Head', 'Body'): tex(bpy.data.objects[n], .22)
    for n in ('Shorts', 'GloveL', 'GloveR'): tex(bpy.data.objects[n])
    m = mat('M_Eye', (1, 1, 1), .06); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(OUT + '/t_Eye_col.png'); m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    for n in ('EyeL', 'EyeR'): o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(m)
SH = dict(eyes=((0, (-.03, -.2, 1.60), .5, 100, (900, 500)),), body=((8, (0, -.03, .90), 4.3, 75, (760, 1000)),), side=((58, (0, -.03, .90), 4.3, 75, (760, 1000)),), left=((-62, (0, -.03, .90), 4.3, 75, (760, 1000)),), back=((172, (0, .0, .90), 4.3, 75, (760, 1000)),),
    face=((2, (-.03, -.20, 1.535), 1.25, 100, (800, 1000)),), face34=((38, (-.03, -.17, 1.545), 1.25, 100, (800, 1000)),), hands=((-18, (.0, -.42, 1.42), 1.5, 100, (1000, 1000)),), torso=((12, (0, -.15, 1.33), 2.0, 85, (800, 1000)),))
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=OUT + '/s6.blend'); dress(); fs = []
    if 'save' in sys.argv: bpy.ops.file.pack_all() if 0 else None; bpy.ops.wm.save_as_mainfile(filepath=OUT + '/s8.blend')
    for n in [a for a in sys.argv[1:] if a in SH]:
        a, t, d, l, r = SH[n][0]; p = f'{OUT}/L_{n}.png'; shot(p, a, t, d, l, r, spp=int(os.environ.get('SPP', 24))); fs.append(p)
    if fs: sheet(fs, OUT + '/look.jpg')
