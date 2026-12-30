"""Składa scenę Blendera do oglądania i dalszej pracy: model/szkola.blend (1 jednostka = 1 m).
blender -b --factory-startup -P bl_scena.py"""
import bpy,json,os,numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); B=R+'/model/build'; G=np.load(B+'/geo.npz'); M=json.load(open(B+'/meta.json')); D=json.load(open(R+'/spacer/public/dane/dane.json',encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'; mats={}
OPIS=dict(p0='Parter pałacu',p1='I piętro pałacu',p2='Poddasze prawego skrzydła',ex='Elewacje',da='Dachy',te='Teren',bu='Budynki kampusu',dz='Dziedziniec',D_='Drzwi',w0='Parter willi',w1='I piętro willi',w2='Podest II piętra willi',we='Elewacje i dach willi',pa='Pawilon parkowy')
ZR=dict(p0='plany/palace_ground_corrected.json; karta pałacu; film',p1='plany/palace_first_corrected.json; rzut-pietra.pdf; film',p2='dokumentacja/poddasze-2018; film',ex='elewacje z karty pałacu; zdjęcia',da='LiDAR; elewacje; zdjęcia',te='pomiary NMT; ortofotomapa 2025',bu='pomiary/campus_buildings_measured.json; zdjęcia',dz='zdjęcia; film; ortofotomapa',D_='plany; zdjęcia; film',w0='karta NID willi: rzut parteru; film 2023',w1='karta NID willi: rzut piętra; film 2023',w2='opis z 2006 r.; film 2023',we='LiDAR 2019; zdjęcia z karty NID (2000); film 2023',pa='karta NID pawilonu (2000); LiDAR 2019')
PW=dict(p0='różna, patrz model/rejestr-wiernosci.csv',p1='różna, patrz model/rejestr-wiernosci.csv',p2='prawdopodobne',ex='potwierdzone',da='potwierdzone',te='potwierdzone',bu='bryła potwierdzona, okna prawdopodobne',dz='prawdopodobne',D_='różna',w0='różna, patrz model/rejestr-wiernosci.csv',w1='różna, patrz model/rejestr-wiernosci.csv',w2='prawdopodobne',we='potwierdzone',pa='bryła potwierdzona, stan wnętrza prawdopodobny')
def mat(n):
    if n in mats: return mats[n]
    d=D['mat'].get(n,dict(t=None,k=[.5]*3,r=.6,m=0,f='')); m=bpy.data.materials.new(n); 
    if m.node_tree is None: m.use_nodes=True
    N,L=m.node_tree.nodes,m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value=d.get('m') or 0; b.inputs['Roughness'].default_value=.6 if d['r'] is None else d['r']; b.inputs['Base Color'].default_value=(*[max(0,min(1,c)) for c in d['k']],1)
    if d['t']:
        q=R+'/model/tekstury/'+d['t']; f=q+'_c.png' if os.path.exists(q+'_c.png') else q+'_c.jpg'; i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f,check_existing=True); L.new(i.outputs[0],b.inputs['Base Color'])
        if f.endswith('png'): L.new(i.outputs[1],b.inputs['Alpha'])
    if d['f']=='szklo': b.inputs['Alpha'].default_value=.15
    if d['f']=='swieci': b.inputs['Emission Strength'].default_value=3
    mats[n]=m; return m
gr={}
for n in M['L']+M['V']: gr.setdefault(n.split('|')[1],[]).append(n)
kol={}
for k,ns in gr.items():
    g='D_' if k.startswith('D~') else k[:2]
    if g not in kol: kol[g]=bpy.data.collections.new(OPIS.get(g,k)); sc.collection.children.link(kol[g])
    P,I,U,mi=[],[],[],[]; off=0; me=bpy.data.meshes.new(k)
    for j,n in enumerate(ns): p,i=G[n+'/P'],G[n+'/I']; i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])].ravel(); P.append(p); I.append(i+off); U.append(G[n+'/U']); off+=len(p); mi.append(np.full(len(i)//3,j)); me.materials.append(mat(n.split('|')[2]))
    P,I,U=np.concatenate(P),np.concatenate(I).astype(np.int32),np.concatenate(U); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(len(I)); me.loops.foreach_set('vertex_index',I); me.polygons.add(len(I)//3); me.polygons.foreach_set('loop_start',np.arange(0,len(I),3)); me.polygons.foreach_set('material_index',np.concatenate(mi).astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(I)//3,bool)); me.normals_split_custom_set_from_vertices(np.concatenate([G[n+'/N'] for n in ns]))
    me.uv_layers.new(name='UV'); me.uv_layers[0].uv.foreach_set('vector',U[I].astype('f4').ravel())
    o=bpy.data.objects.new(k,me); o['zrodlo']=ZR.get(g,''); o['pewnosc']=PW.get(g,''); kol[g].objects.link(o)
c=bpy.data.collections.new('Pomieszczenia (rejestr)'); sc.collection.children.link(c)
for s in D['sale']:
    p=np.array(s['p']); o=bpy.data.objects.new('sala_'+s['id'],None); o.empty_display_size=.3; o.location=(*p.mean(0),s['z0']+1.2); o['nazwa']=s['nazwa']; o['zrodlo']=s['zrodlo']; o['pewnosc']=s['pewnosc']; o['wyposazenie']='według zdjęć lub filmu' if s['foto'] else 'założenie'; c.objects.link(o)
c=bpy.data.collections.new('Swiatla'); sc.collection.children.link(c)
for k,q in enumerate(M['swiatla']): l=bpy.data.lights.new(f'l{k}','POINT'); l.energy=q['moc']; l.color=q['kol']; l.shadow_soft_size=q['r']; o=bpy.data.objects.new(f'l{k}',l); o.location=q['p']; c.objects.link(o)
import math; from mathutils import Vector
l=bpy.data.lights.new('slonce','SUN'); l.energy=5.2; o=bpy.data.objects.new('slonce',l); az,el=math.radians(224.926),math.radians(48); o.rotation_euler=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler(); c.objects.link(o)
w=bpy.data.worlds.new('niebo'); sc.world=w; w.color=(.6,.72,.9); cam=bpy.data.objects.new('kamera',bpy.data.cameras.new('kamera')); cam.data.lens=24; cam.location=(33.5,30.5,1.65); cam.rotation_euler=(math.radians(96),0,math.radians(118)); sc.collection.objects.link(cam); sc.camera=cam
f=R+'/model/szkola.blend'; bpy.ops.file.make_paths_relative() if bpy.data.filepath else None; bpy.ops.wm.save_as_mainfile(filepath=f,compress=True,relative_remap=True); print('ZAPIS',os.path.getsize(f)>>20,'MB, obiektów',len(bpy.data.objects))
