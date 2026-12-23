"""站直、手放下，跟官網全身照並排，看比例。python stand.py <標籤>"""
from boot import *
from s3_pose import Poser, PRE
bpy.ops.wm.open_mainfile(filepath=OUT + '/s2.blend'); b = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']; P = Poser(rig)
P.up(); Y = Vector((0, 1, 0)); X = Vector((1, 0, 0))
for s_, k in (('Left', 1), ('Right', -1)):
    A = P.h(s_ + 'Arm'); L = (P.rest(s_ + 'ForeArm') - P.rest(s_ + 'Arm')).length + (P.rest(s_ + 'Hand') - P.rest(s_ + 'ForeArm')).length
    d = P.rest(s_ + 'ForeArm') - P.rest(s_ + 'Arm'); ang = math.degrees(math.atan2(-d.z, abs(d.x))); P.rot(s_ + 'Shoulder', Y, k * 6); P.rot(s_ + 'Arm', Y, k * (74 - ang)); 
for m in b.modifiers:
    if m.type == 'ARMATURE': m.use_deform_preserve_volume = True
m = b.modifiers.new('cs', 'CORRECTIVE_SMOOTH'); m.iterations = 12; m.factor = .5
rig.scale = (.935, .935, .929); b.data.materials.clear(); b.data.materials.append(mat('clay', (.42, .27, .2), .5)); fs = []
for i, a in enumerate((0, -22, 90, 180)): fs.append(f'{OUT}/st{i}.png'); shot(fs[-1], a, (0, 0, .87), 5.2, 100, res=(500, 860), spp=5)
from PIL import Image
r = Image.open(W + '/../refb.jpg'); r = r.resize((int(r.width * 800 / r.height), 800)); s = Image.new('RGB', (2300, 860), (90, 90, 90)); s.paste(r, (20, 30))
for i, f in enumerate(fs): s.paste(Image.open(f).convert('RGB'), (290 + 500 * i, 0))
s.save(OUT + '/stand.jpg', quality=92)
