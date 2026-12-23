"""短褲後側近照。python butt.py"""
from boot import *
bpy.ops.wm.open_mainfile(filepath=OUT + '/s5.blend'); f = []
print([(o.name, len(o.data.vertices)) for o in bpy.data.objects if o.type == 'MESH'])
for i, a in enumerate((64, 110, 150, 200, -64)): f.append(f'{OUT}/bt{i}.png'); shot(f[-1], a, (0, .05, .82), 1.9, 60, res=(420, 460), spp=5)
sheet(f, OUT + '/bt.jpg')
