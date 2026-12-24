import bpy,sys,numpy as np,math
bpy.ops.wm.open_mainfile(filepath='/tmp/bodies/hbm/human_base_meshes_bundle.blend',load_ui=False,use_scripts=False)
o=bpy.data.objects['GEO-body_male_realistic']; m=o.modifiers[0]; m.levels=3; m.render_levels=3
dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh(); n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); L=len(me.loops); q=np.empty(L,'i4'); me.loops.foreach_get('vertex_index',q); q=q.reshape(-1,4); print('new',v.shape,q.shape,v.min(0),v.max(0))
b=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',b); np.savez('new_male.npz',v=v,q=q)
h=np.load('/tmp/body/mk/bw/out/hi_Body.npz'); r=h['r']; T=h['T']; print('old',r.shape,T.shape,r.min(0),r.max(0))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mk(n,v,f,x,rot):
    M=bpy.data.meshes.new(n); M.from_pydata(v.tolist(),[],f.tolist()); M.shade_smooth(); ob=bpy.data.objects.new(n,M); S.collection.objects.link(ob); ob.location=(x,0,0); ob.rotation_euler=(0,0,rot); return ob
def mat(c,r):
    a=bpy.data.materials.new('m'); a.use_nodes=True; p=a.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; return a
sk,bl=mat((.46,.27,.19),.48),mat((.03,.03,.035),.8)
s=r[:,2].max(); 
def paint(ob,v,f,a,b_):
    ob.data.materials.append(sk); ob.data.materials.append(bl); c=v[f].mean(1); z=c[:,2]; x=np.abs(c[:,0]); ob.data.polygons.foreach_set('material_index',((z<b_)&(z>a)&(x<.30)).astype('i4'))   # 髖部塗成短褲
k=1.0
for x,rot in ((0,-.45),(2.3,math.pi)): a=mk('n',v,q,x,rot); paint(a,v,q,.60,1.0)
for x,rot in ((1.12,-.45),(3.45,math.pi)): a=mk('o',r,T,x,rot); paint(a,r,T,.62,1.04)
def li(e,x,y,z,s,c=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; ob=bpy.data.objects.new('l',l); ob.location=(x,y,z); S.collection.objects.link(ob); from mathutils import Vector; ob.rotation_euler=(Vector((round((x+0)/1.15)*1.15,0,1.2))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler()
for x0 in (0,1.12,2.3,3.45): li(95,x0-1.1,-2.4,3.6,.5); li(60,x0+1.2,1.8,2.6,.6,(.6,.75,1))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.03,1)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=4.75; co=bpy.data.objects.new('c',c); co.location=(1.72,-8,.84); co.rotation_euler=(math.pi/2,0,0); S.collection.objects.link(co); S.camera=co
S.render.engine='CYCLES'; S.cycles.samples=40; S.cycles.use_denoising=False; S.render.resolution_x=1900; S.render.resolution_y=740; S.view_settings.view_transform='AgX'; S.view_settings.exposure=-.2; S.render.filepath='/tmp/bodies/cmp3.png'; bpy.ops.render.render(write_still=True)
