"""兩手近照。python hand.py"""
from boot import *
from s3_pose import guard, PRE
bpy.ops.wm.open_mainfile(filepath=OUT + '/s5.blend'); f = []; rig = bpy.data.objects['Rig']; bpy.data.objects['Body'].data.materials.clear(); bpy.data.objects['Body'].data.materials.append(mat('sk', (.5, .33, .25), .5))
c = {S: rig.pose.bones[PRE + S + 'Hand'].head * .55 + rig.pose.bones[PRE + S + 'HandMiddle1'].head * .45 for S in ('Left', 'Right')}
for i, (S, a) in enumerate((('Left', -64), ('Left', 64), ('Left', 0), ('Right', -64), ('Right', 0), ('Right', -110))): f.append(f'{OUT}/hd{i}.png'); shot(f[-1], a, tuple(c[S]), .62, 60, res=(480, 480), spp=6)
sheet(f[:3], OUT + '/hd_a.jpg'); sheet(f[3:], OUT + '/hd_b.jpg')
from PIL import Image
a = [Image.open(OUT + f'/hd_{k}.jpg') for k in 'ab']; s = Image.new('RGB', (a[0].width, 2 * a[0].height)); [s.paste(x, (0, i * x.height)) for i, x in enumerate(a)]; s.save(OUT + '/hd.jpg')
