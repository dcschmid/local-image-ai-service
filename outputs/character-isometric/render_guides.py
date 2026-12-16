import bpy,bmesh,math,json,importlib.util,sys
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parent
s=bpy.context.scene
root=bpy.data.objects['Courier_root']
# Correct the existing guide to the approved belt-pouch design.
for obj in list(s.objects):
 if obj.type!='MESH':continue
 if obj.name.startswith(('Strap_','Eye_side_')):
  bpy.data.objects.remove(obj,do_unlink=True);continue
 if obj.name in ('Pouch_left_hip','Pouch_flap','Pouch_clasp'):
  obj.location.z=.82+(obj.location.z-.765)*.77;obj.scale.z*=.77
 if obj.name.startswith(('Boot_','Boot_cuff_')):
  obj.location.z=.015+(obj.location.z-.015)*.8;obj.scale.z*=.8
 if obj.name.startswith('Sleeve_'):
  zs=[(obj.matrix_world@v.co).z for v in obj.data.vertices];lo,hi=min(zs),max(zs)
  for v in obj.data.vertices:v.co.z-=.055*(hi-(obj.matrix_world@v.co).z)/(hi-lo)
 if obj.name.startswith(('Cuff_','Hand_','Thumb_')):obj.location.z-=.055
# Match the approved front's patch pockets; the lower left is covered by its pouch.
for name in ('Chest_pocket_R','Pocket_panel_R','Pocket_flap_R'):
 old=bpy.data.objects[name];new=old.copy();new.data=old.data.copy();new.name=name.replace('_R','_L');s.collection.objects.link(new);new.location.x=-old.location.x
 if name.endswith('_R'):
  lower=old.copy();lower.data=old.data.copy();lower.name=name+'_lower';s.collection.objects.link(lower);lower.location.z-=.24
# The earlier cartoon model had an oversized head and broad body. Anchor the head at
# the neck, uniformly reduce it, and narrow the body to the approved silhouette.
head=('Head_','Nose','Hair_','Ear_','Eye_','Pupil_','Eyebrow_','Sideburn_','Mouth','Lower_lip')
for obj in s.objects:
 if obj.type!='MESH':continue
 mw=obj.matrix_world.copy();is_head=obj.name.startswith(head)
 for v in obj.data.vertices:
  p=mw@v.co
  if is_head:p=Vector((p.x*.78,p.y*.78,1.335+(p.z-1.335)*.78))
  else:p.x*=.8
  v.co=p
 obj.parent=root;obj.matrix_world=Matrix.Identity(4)
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
# Three flat palette steps, fixed to the same world-space light for every camera.
pal={
 'green':['#002607','#003d0d','#0a5519'],
 'skin':['#cf9b78','#f2c49d','#ffddba'],
 'hair':['#28170e','#432512','#61391e'],
 'cream':['#bca67a','#eee1bc','#fff7dc'],
 'leather':['#51290d','#7e4315','#a66c30'],
 'sole':['#261b12','#3a2717','#513820'],
 'white':['#eee6ce','#fff1d8','#fff8e8'],
 'eye':['#10170e']*3,'metal':['#7a5825','#b48b3f','#d7b867'],
 'outline':['#071b08']*3}
def family(name):
 for key in pal:
  if name.startswith(key):return key
 return 'green'
def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
materials={}
for family_name,colors in pal.items():
 for i,h in enumerate(colors):
  rgb=tuple(lin(int(h[j:j+2],16)/255) for j in (1,3,5));m=bpy.data.materials.new(f'iso_{family_name}_{i}');m.diffuse_color=(*rgb,1);m.use_nodes=True;n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*rgb,1);n.inputs['Roughness'].default_value=1;materials[(family_name,i)]=m
light=Vector((-.35,.45,1)).normalized()
for obj in s.objects:
 if obj.type!='MESH':continue
 fam=family(obj.data.materials[0].name);obj.data.materials.clear()
 for i in range(3):obj.data.materials.append(materials[(fam,i)])
 for p in obj.data.polygons:
  dot=p.normal.dot(light);p.material_index=2 if dot>.6 else 1 if dot>-.2 else 0
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='FLAT';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=False;s.display.shading.show_cavity=False;s.display.shading.show_object_outline=True;s.display.shading.object_outline_color=(0,0,0)
s.display.render_aa='OFF';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
s.render.resolution_x=256;s.render.resolution_y=256;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
angles={'front-left':(-1,1),'front-right':(1,1),'back-left':(-1,-1),'back-right':(1,-1)};cameras={}
for name,(x,y) in angles.items():
 camdata=bpy.data.cameras.new('Iso_'+name);camdata.type='ORTHO';camdata.ortho_scale=2.12;cam=bpy.data.objects.new('Iso_'+name,camdata);s.collection.objects.link(cam);target=Vector((0,0,.84));cam.location=target+Vector((x*6,y*6,math.sqrt(72)*math.tan(math.radians(30))));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cameras[name]=cam
 s.camera=cam;s.render.filepath=str(R/(name+'-geometry.png'));bpy.ops.render.render(write_still=True)
s.camera=cameras['front-left'];bpy.ops.wm.save_as_mainfile(filepath=str(R/'isometric-guide.blend'))
skill=Path('/home/danielschmid/.codex/skills/lowpoly-reference-to-blender/scripts');sp=importlib.util.spec_from_file_location('export_glb',skill/'export_glb.py');ex=importlib.util.module_from_spec(sp);sp.loader.exec_module(ex);sys.argv=['export_glb','--out',str(R/'isometric-guide.glb'),'--root',root.name];assert ex.main()==0
(R/'camera-layout.json').write_text(json.dumps({'projection':'orthographic 2:1 pixel-game isometric','elevation_degrees':30,'ortho_scale':2.12,'views':{n:list(c.location) for n,c in cameras.items()},'pouch':'fixed anatomical LEFT hip; no shoulder strap','same_geometry_for_all_views':True},indent=2))
print('DONE: four isometric guides from one mesh assembly')
