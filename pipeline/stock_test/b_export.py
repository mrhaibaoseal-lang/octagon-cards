import bpy,sys
from PIL import Image
D='/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/Professions/Sports_Male_01/'; O='/tmp/claude-0/s/780789901600/scratchpad/stock/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+'Export/Sports_Male_01.fbx')
for o in list(bpy.data.objects):
    if o.type=='EMPTY': bpy.data.objects.remove(o)
for m in bpy.data.materials:
    nt=m.node_tree
    for n in list(nt.nodes):
        if n.type in('TEX_IMAGE','NORMAL_MAP'): nt.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=O+'site/stock.glb',export_format='GLB',export_animations=False,export_skins=True,export_yup=True,export_image_format='NONE')
for k in('head','body'):
    for t,q in(('color',86),('normal',80)): Image.open(D+f'Textures/m021_{k}_{t}.tga').convert('RGB').save(O+f'site/s_{k}_{t}.webp',quality=q,method=5)
Image.open(D+'Textures/m021_body_color.tga').convert('RGB').resize((1024,1024)).save(O+'out/bodytex.jpg')
