"""Wypalanie światła rozproszonego (niebo, odbicia słońca, lampy) w Cycles. Bezpośrednie słońce liczy przeglądarka z mapy cieni.
blender -b -P bl_wypal.py -- p0,p1,p2,ext,bud,willa,wext,V probki [watki] [cpu]   (domyślnie karta graficzna: OptiX, potem CUDA/HIP/oneAPI; bez niej procesor)"""
import bpy,sys,json,math,os,time,numpy as np
from mathutils import Vector
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); B=R+'/model/build'; a=sys.argv[sys.argv.index('--')+1:]; CEL=a[0].split(','); NS=int(a[1])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; G=np.load(B+'/geo.npz'); M=json.load(open(B+'/meta.json')); mats={}
def urzadzenie():
    if 'cpu' in a: return 'CPU'
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try: p.compute_device_type=t; p.refresh_devices()
        except Exception: continue
        d=[q for q in p.devices if q.type==t]
        for q in p.devices: q.use=q.type==t
        if d: print('WYPALANIE NA',t,[q.name for q in d],flush=True); return 'GPU'
    print('WYPALANIE NA PROCESORZE',flush=True); return 'CPU'
def mat(n):
    if n in mats: return mats[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*M['kolory'].get(n,(.5,)*3),1); f=M['flagi'].get(n,''); s=d
    if f in('szklo','alfa','lisc','witraz'):
        t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value={'szklo':.12,'alfa':.3,'lisc':.45,'witraz':.4}[f]; L.new(t.outputs[0],x.inputs[1]); L.new(d.outputs[0],x.inputs[2]); s=x
    L.new(s.outputs[0],o.inputs[0]); i=N.new('ShaderNodeTexImage'); i.name='cel'; N.active=i; mats[n]=m; return m
def obiekt(nazwa,ns,lm):
    off=0; P,I,U,mi=[],[],[],[]; me=bpy.data.meshes.new(nazwa); zak={}
    for k,n in enumerate(ns): p,i=G[n+'/P'],G[n+'/I']; P.append(p); I.append(i+off); zak[n]=(off,len(p)); off+=len(p); mi.append(np.full(len(i)//3,k)); (U.append(G[n+'/M']) if lm else None); me.materials.append(mat(n.split('|')[2]))
    P,I=np.concatenate(P),np.concatenate(I).astype(np.int32); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(len(I)); me.loops.foreach_set('vertex_index',I); me.polygons.add(len(I)//3); me.polygons.foreach_set('loop_start',np.arange(0,len(I),3)); me.polygons.foreach_set('material_index',np.concatenate(mi).astype(np.int32)); me.update(calc_edges=True)
    if lm: u=me.uv_layers.new(name='lm'); u.data.foreach_set('uv',np.concatenate(U)[I].astype('f4').ravel())
    else:
        nn=np.concatenate([G[n+'/N'] for n in ns]); me.polygons.foreach_set('use_smooth',np.ones(len(I)//3,bool)); me.normals_split_custom_set_from_vertices(nn); me.color_attributes.new('sw','FLOAT_COLOR','POINT')
    o=bpy.data.objects.new(nazwa,me); sc.collection.objects.link(o); return o,zak
LO={g:obiekt('L_'+g,[n for n in M['L'] if n.endswith('|'+g)],True)[0] for g in M['atlas']}; VO,zak=obiekt('V',M['V'],False)
# odbiornik światła dla wierzchołków: te same punkty cofnięte od krawędzi w głąb trójkątów i 4 mm nad powierzchnię, niewidoczny dla promieni
VT=bpy.data.objects.new('VT',VO.data.copy()); sc.collection.objects.link(VT); me=VT.data; nv=len(me.vertices); P=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); I=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',I); T=I.reshape(-1,3); c=P[T].mean(1); s=np.zeros((nv,3)); w=np.zeros(nv)
for k in range(3): np.add.at(s,T[:,k],c); np.add.at(w,T[:,k],1)
gl_=np.concatenate([np.full((len(G[n+'/P']),1),.22 if '|D~' in n else .06) for n in M['V']])   # próbka światła cofnięta od narożnika; przy skrzydłach drzwi dalej, bo ościeżnica zasłania brzeg
d=s/np.maximum(w,1)[:,None]-P; L_=np.linalg.norm(d,axis=1,keepdims=True); P2=P+d/np.maximum(L_,1e-6)*np.minimum(gl_,L_*.45)+np.concatenate([G[n+'/N'] for n in M['V']])*.004; me.vertices.foreach_set('co',P2.astype('f4').ravel()); me.update()
for f in('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'): setattr(VT,f,False)
# drzewa jako półprzezroczyste bryły
e=bpy.data.materials.new('korona'); e.use_nodes=True; N,L=e.node_tree.nodes,e.node_tree.links; N.clear(); o_=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.035,.06,.015,1); t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.5; L.new(t.outputs[0],x.inputs[1]); L.new(d.outputs[0],x.inputs[2]); L.new(x.outputs[0],o_.inputs[0])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); w0=bpy.context.object; w0.data.materials.append(e)
for q in M['drzewa']:
    if abs(q['u']-25)>95 or abs(q['v']-20)>95: continue
    o=bpy.data.objects.new('k',w0.data); sc.collection.objects.link(o); h=q['h']; b=.22*h if q['typ']=='lisc' else 0; o.location=(q['u'],q['v'],q['z']+b+(h-b)/2); o.scale=(q['r'],q['r'],(h-b)/2)
w0.scale=(.001,)*3; w0.location=(0,0,-50)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links; bg=N['Background']; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Incoming'],s.inputs[0]); mth=N.new('ShaderNodeMath'); mth.operation='MULTIPLY'; mth.inputs[1].default_value=-1; L.new(s.outputs[2],mth.inputs[0]); r=N.new('ShaderNodeValToRGB'); L.new(mth.outputs[0],r.inputs[0]); r.color_ramp.elements[0].color=(.86,.93,1.0,1); r.color_ramp.elements[1].color=(.30,.46,.80,1); q=r.color_ramp.elements.new(.35); q.color=(.62,.74,.92,1); L.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
SL=bpy.data.lights.new('slonce','SUN'); SL.energy=5.2; SL.color=(1,.93,.82); SL.angle=.01; so=bpy.data.objects.new('slonce',SL); sc.collection.objects.link(so)
az=math.radians(235-10.074); el=math.radians(48); so.rotation_euler=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
LA=[]
for k,q in enumerate(M['swiatla']): l=bpy.data.lights.new('l%d'%k,'POINT'); l.energy=q['moc']; l.color=q['kol']; l.shadow_soft_size=q['r']; o=bpy.data.objects.new('l%d'%k,l); o.location=q['p']; sc.collection.objects.link(o); LA.append(o)
for k,q in enumerate(M['okna']):
    if 'n' in q:   # okno budynku obróconego względem pałacu
        l=bpy.data.lights.new('o%d'%k,'AREA'); l.shape='RECTANGLE'; l.size=q['w']; l.size_y=q['h']; l.cycles.is_portal=True; o=bpy.data.objects.new('o%d'%k,l); o.location=q['p']; o.rotation_euler=Vector(q['n']).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); continue
    l=bpy.data.lights.new('o%d'%k,'AREA'); l.shape='RECTANGLE'; l.size=q['w']; l.size_y=q['z'][1]-q['z'][0]; l.cycles.is_portal=True; o=bpy.data.objects.new('o%d'%k,l); zz=sum(q['z'])/2; o.location=(q['a'],q['d'],zz) if q['ax']==0 else (q['d'],q['a'],zz); kier=Vector((0,q['do'],0) if q['ax']==0 else (q['do'],0,0)); o.rotation_euler=kier.to_track_quat('-Z','Z').to_euler(); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device=urzadzenie(); cy.samples=NS;  cy.max_bounces=5; cy.diffuse_bounces=5; cy.transparent_max_bounces=24; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=6; sc.render.threads_mode='FIXED'; sc.render.threads=int(a[2]) if len(a)>2 and a[2].isdigit() else 7; bk=sc.render.bake; bk.margin=4; bk.use_clear=True
if 'blend' in CEL: 
    bpy.ops.wm.save_as_mainfile(filepath=R+'/model/szkola.blend',compress=True); CEL.remove('blend')
def wypal(o,filtr):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bk.use_pass_direct='D' in filtr; bk.use_pass_indirect='I' in filtr; bk.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE',target='VERTEX_COLORS' if o is VT else 'IMAGE_TEXTURES')
for c in CEL:
    t=time.time(); o=VT if c=='V' else LO[c]; S=0
    if c!='V':
        rz=M['atlas'][c]; im=bpy.data.images.new(c,rz,rz,float_buffer=True); im.colorspace_settings.name='Non-Color'
        for m in mats.values(): m.node_tree.nodes['cel'].image=im
    for f in('I','D'):   # odbicia całości, potem bezpośrednie niebo i lampy bez słońca
        so.hide_render=(f=='D'); wypal(o,f); n=len(o.data.vertices)*4 if c=='V' else rz*rz*4; A=np.empty(n,'f4'); (o.data.color_attributes['sw'].data.foreach_get('color',A) if c=='V' else im.pixels.foreach_get(A)); S=S+A.reshape(-1,4)[:,:3]
    if c=='V': np.savez(B+'/sw_V.npz',**{k:S[i:i+n] for k,(i,n) in zak.items()})
    else: np.save(f'{B}/sw_{c}.npy',S.reshape(rz,rz,3).astype('f4'))
    print('WYPALONE',c,round(time.time()-t),'s, średnia',S.mean(0),flush=True)
