"""組裝灰模快照：clay.py [body|face|hand…]"""
import sys; from look import *; from core import *; import head
P = guard(); fresh(); hc = P.pt('head', (0, -.05, 1.70)); hy = -29 + 24
O = [load(n, c) for n, c in (('skin', 'skin'), ('face', 'skin'), ('fistL', 'skin'), ('fistR', 'skin'), ('gloveL', 'red'), ('gloveR', 'red'), ('shorts', 'cloth'), ('hair', 'hair'), ('beard', 'hair'), ('brows', 'hair')) if os.path.exists(f'{OUT}/{n}.npz')]
for x in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=head.ER * .985, location=P.pt('head', head.EYE * [x, 1, 1]), segments=32, ring_count=16)
for w in sys.argv[1:]:
    if w == 'body': shots(O, [(a, 0, (0, -.03, .92), 1.95) for a in (-10, 40, 95, 175)], OUT + '/body.jpg', res=(460, 860), spp=8)
    if w == 'face': shots(O, [(a, e, hc, .38) for a, e in ((-21, 0), (20, 0), (69, 0), (150, 10))], OUT + '/face.jpg', res=(520, 640), spp=8)
    if w == 'hand': shots(O, [(a, e, P.pt('hand' + s, (np.array(J['wri']) + A(.02, 0, -.05)) * (1 if s == 'L' else A(-1, 1, 1))), .30) for s, a, e in (('L', -20, 5), ('L', 60, 5), ('R', -60, 5), ('L', 140, 20))], OUT + '/hand.jpg', res=(520, 520), spp=8)
    if w == 'chest': shots(O, [(a, 0, (0, -.08, 1.25), .85) for a in (-20, 30, 160)], OUT + '/chest.jpg', res=(640, 700), spp=8)
