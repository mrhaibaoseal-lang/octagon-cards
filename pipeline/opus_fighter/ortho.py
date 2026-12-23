"""帶座標格線的正交圖（前／後／左），用來對照肌肉位置。用法：ortho.py <blend> <輸出前綴>"""
from boot import *
from PIL import Image, ImageDraw
def ortho(prefix, spp=12, R=1000, views=('front', 'back', 'left')):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .12, .13, 1)
    cd = bpy.data.cameras.new('oc'); c = bpy.data.objects.new('oc', cd); s.collection.objects.link(c); s.camera = c
    cd.type = 'ORTHO'; cd.ortho_scale = 1.0; s.render.resolution_x = R; s.render.resolution_y = R
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3; l.angle = .1; L = bpy.data.objects.new('sun', l); s.collection.objects.link(L)
    for n in views:
        for half, zc in (('up', 1.35), ('lo', .5)):
            a = {'front': 0, 'back': 180, 'left': 90}[n]; r = math.radians(a)
            c.location = (5 * math.sin(r), -5 * math.cos(r), zc); c.rotation_euler = (math.radians(90), 0, r)
            L.rotation_euler = (math.radians(35), math.radians(-25), r)
            p = f'{prefix}_{n}_{half}.png'; s.render.filepath = p; bpy.ops.render.render(write_still=True)
            im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im)
            for q in range(-5, 6):
                u = q / 10; px = (u + .5) * R; d.line([(px, 0), (px, R)], fill=(0, 90, 140) if q else (200, 60, 0))
                lab = u if n != 'back' else -u
                d.text((px + 2, 2), f'{"x" if n != "left" else "y"}{lab:.1f}', fill=(255, 220, 0))
                z = round(zc, 1) + u; py = (.5 - (z - zc)) * R; d.line([(0, py), (R, py)], fill=(0, 90, 140)); d.text((2, py + 1), f'z{z:.1f}', fill=(255, 220, 0))
            im.save(p)
        sheet([f'{prefix}_{n}_up.png', f'{prefix}_{n}_lo.png'], f'{prefix}_{n}.jpg')
def close(prefix, views, scale, step, R=1000, spp=16):
    """views: [(名稱, 角度, (x,y,z))]，scale=畫面寬（公尺）"""
    s = bpy.context.scene; ortho(prefix, 1, 8, ()); c = s.camera; L = bpy.data.objects['sun']; c.data.ortho_scale = scale; s.cycles.samples = spp; s.render.resolution_x = s.render.resolution_y = R; fs = []
    for n, a, t in views:
        r = math.radians(a); c.location = Vector(t) + Vector((math.sin(r), -math.cos(r), 0)) * 5; c.rotation_euler = (math.radians(90), 0, r); L.rotation_euler = (math.radians(40), math.radians(-30), r)
        p = f'{prefix}_{n}.png'; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); fs.append(p)
        uc = Vector(t) @ Vector((math.cos(r), math.sin(r), 0))
        if step:
            for ax, cc in ((0, uc), (1, t[2])):
                q = math.ceil((cc - scale / 2) / step) * step
                while q < cc + scale / 2:
                    px = ((q - cc) / scale + .5) * R
                    if ax: d.line([(0, R - px), (R, R - px)], fill=(0, 90, 140)); d.text((2, R - px), f'{q:.3f}', fill=(255, 220, 0))
                    else: d.line([(px, 0), (px, R)], fill=(0, 90, 140)); d.text((px + 1, 1), f'{q:.3f}', fill=(255, 220, 0))
                    q += step
        im.save(p)
    sheet(fs, prefix + '.jpg')
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    b = bpy.data.objects['Body']; b.data.materials.clear(); b.data.materials.append(mat('c', (.5, .5, .5), .6))
    for p in b.data.polygons: p.use_smooth = True
    b.modifiers.new('s', 'SUBSURF').render_levels = 1
    ortho(sys.argv[2])
