"""blender -b -P bl_podglad.py -- plik1.npz,plik2.npz widoki.json  ; widoki: [[plik,[x,y,z],[cel],fov,probki,w,h],...]; tył ścianki = czerwony"""
import bpy,sys,json,math,numpy as np,os,mathutils
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,R+'/model/skrypty')
a=sys.argv[sys.argv.index('--')+1:]
import types; m_=types.ModuleType('siatka'); m_.BAZA={}; sys.modules['siatka']=m_
import materialy
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
ob={}
for p in a[0].split(','):
    d=np.load(p)
    for k in d.files: ob.setdefault(k.split('|')[-1],[]).append(d[k])
kontrola=len(a)>2 and a[2]=='tyl'
def mat(n):
    M=materialy.M.get(n,(None,(1,0,1))); m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N.get('Principled BSDF'); t=M[0]; b.inputs['Roughness'].default_value=.6
    f=M[4] if len(M)>4 else ''
    if t:
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{R}/model/tekstury/{t}_c.'+('png' if t=='krata' else 'jpg'),check_existing=True); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(i.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*M[1],1); L.new(x.outputs[2],b.inputs['Base Color'])
        if f=='alfa': L.new(i.outputs[1],b.inputs['Alpha'])
        g=f'{R}/model/tekstury/{t}_n.jpg'
        if os.path.exists(g):
            j=N.new('ShaderNodeTexImage'); j.image=bpy.data.images.load(g,check_existing=True); j.image.colorspace_settings.name='Non-Color'; s=N.new('ShaderNodeSeparateColor'); L.new(j.outputs[0],s.inputs[0]); L.new(s.outputs[2],b.inputs['Roughness']); c=N.new('ShaderNodeCombineColor'); L.new(s.outputs[0],c.inputs[0]); L.new(s.outputs[1],c.inputs[1]); c.inputs[2].default_value=1; nm=N.new('ShaderNodeNormalMap'); L.new(c.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal'])
    else: b.inputs['Base Color'].default_value=(*M[1],1); b.inputs['Roughness'].default_value=M[2] if len(M)>2 else .6; b.inputs['Metallic'].default_value=M[3] if len(M)>3 else 0
    if f=='szklo': b.inputs['Alpha'].default_value=.25
    if f=='swieci': b.inputs['Emission Color'].default_value=(1,.9,.75,1); b.inputs['Emission Strength'].default_value=6
    if kontrola and f not in('szklo','alfa'):
        e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,0,0,1); e.inputs[1].default_value=3; g=N.new('ShaderNodeNewGeometry'); q=N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'],q.inputs[0]); L.new(b.outputs[0],q.inputs[1]); L.new(e.outputs[0],q.inputs[2]); L.new(q.outputs[0],N['Material Output'].inputs[0])
    return m
for n,v in ob.items():
    v=np.concatenate(v); k=len(v); me=bpy.data.meshes.new(n); me.vertices.add(k); me.vertices.foreach_set('co',v[:,:3].ravel()); me.loops.add(k); me.loops.foreach_set('vertex_index',np.arange(k)); me.polygons.add(k//3); me.polygons.foreach_set('loop_start',np.arange(0,k,3)); u=me.uv_layers.new(); u.data.foreach_set('uv',v[:,3:5].ravel()); me.update(calc_edges=True); me.materials.append(mat(n)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.65,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
s=bpy.data.lights.new('s','SUN'); s.energy=4; s.angle=.01; s.color=(1,.93,.82); so=bpy.data.objects.new('s',s); sc.collection.objects.link(so)
az,el=math.radians(float(os.environ.get('AZ','225'))),math.radians(45); d=mathutils.Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.view_settings.view_transform='AgX'; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
sc.render.threads_mode='FIXED'; sc.render.threads=7
for f,p,q,fov,ns,W,H in json.load(open(a[1])):
    co.location=p; co.rotation_euler=(mathutils.Vector(q)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(fov); c.clip_start=.05; c.clip_end=2000; sc.cycles.samples=ns; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
