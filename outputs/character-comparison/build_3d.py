import bpy,math,json,sys,importlib.util
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent;D=ROOT/'3d';D.mkdir(exist_ok=True)
spec=json.loads((ROOT/'design.json').read_text());P=spec['palette']
# New background Blender process, no mutation of the user's live scene.
print('START_STATE',bpy.app.version_string,len(bpy.data.objects));bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
root=bpy.data.objects.new('Courier_root',None);scene.collection.objects.link(root)
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def rgb(h):return tuple(linear(int(h[i:i+2],16)/255) for i in (1,3,5))
M={}
for name,color in P.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb(color),1);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*rgb(color),1);n.inputs['Roughness'].default_value=.95;M[name]=m
def finish(o,name,material):
 o.name=name;o.data.materials.append(M[material]);o.parent=root
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.select_set(False)
 return o
def box(name,loc,size,mat):
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=size
 return finish(o,name,mat)
def mesh(name,verts,faces,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);scene.collection.objects.link(o);o.data.materials.append(M[mat]);o.parent=root;return o
def rings(name,sections,mat):
 # Edited octagonal cross sections make a faceted jaw/skull, not a sphere.
 verts=[]
 for z,w,front,back in sections:
  c=min(w*.28,.055)
  verts.extend([(-w+c,front,z),(w-c,front,z),(w,front-c,z),(w,back+c,z),(w-c,back,z),(-w+c,back,z),(-w,back+c,z),(-w,front-c,z)])
 faces=[tuple(range(7,-1,-1))]
 for r in range(len(sections)-1):
  for i in range(8):faces.append((r*8+i,r*8+(i+1)%8,(r+1)*8+(i+1)%8,(r+1)*8+i))
 faces.append(tuple((len(sections)-1)*8+i for i in range(8)))
 return mesh(name,verts,faces,mat)
def bar(name,a,b,width,depth,mat):
 a,b=Vector(a),Vector(b);o=box(name,(a+b)*.5,(width,depth,(b-a).length),mat);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.select_set(False);return o
# Pass 1: shared silhouette and measured head/body proportion.
rings('Jacket_body',[(.72,.245,.135,-.135),(1.10,.26,.155,-.15),(1.23,.285,.135,-.125),(1.28,.19,.11,-.10)],'green')
box('Jacket_hem',(0,.002,.733),(.50,.288,.045),'green_dark')
for sign,label in ((-1,'L'),(1,'R')):
 box('Trouser_'+label,(sign*.136,0,.435),(.222,.225,.56),'cream')
 box('Trouser_seam_'+label,(sign*.136,-.116,.435),(.025,.008,.55),'cream_shadow')
 box('Boot_'+label,(sign*.136,.055,.12),(.24,.37,.20),'leather')
 box('Sole_'+label,(sign*.136,.055,.035),(.25,.38,.04),'sole')
 box('Boot_cuff_'+label,(sign*.136,-.02,.21),(.24,.23,.055),'leather_light')
 bar('Sleeve_'+label,(sign*.29,0,1.19),(sign*.40,.015,.79),.19,.245,'green')
 box('Cuff_'+label,(sign*.40,.015,.79),(.19,.25,.045),'green_dark')
 box('Hand_'+label,(sign*.405,.02,.697),(.135,.15,.15),'skin')
 box('Thumb_'+label,(sign*.342,.078,.72),(.04,.065,.08),'skin_shadow')
box('Neck',(0,0,1.30),(.18,.19,.15),'skin_shadow')
rings('Head_jaw_skull',[(1.36,.115,.125,-.11),(1.39,.17,.17,-.15),(1.50,.20,.18,-.175),(1.70,.205,.16,-.18),(1.77,.155,.13,-.14)],'skin')
# Pass 2: recognizable face/hair features in geometry.
for sign,label in ((-1,'L'),(1,'R')):
 box('Ear_'+label,(sign*.205,-.012,1.51),(.065,.085,.11),'skin_shadow')
 box('Ear_inner_'+label,(sign*.24,.006,1.51),(.008,.04,.055),'skin')
 box('Eye_white_'+label,(sign*.098,.184,1.571),(.092,.014,.072),'white')
 box('Pupil_'+label,(sign*.094,.195,1.569),(.032,.012,.060),'eye')
 box('Eye_side_white_'+label,(sign*.207,.102,1.57),(.014,.069,.07),'white')
 box('Eye_side_pupil_'+label,(sign*.216,.12,1.569),(.009,.023,.055),'eye')
 box('Eyebrow_'+label,(sign*.098,.19,1.63),(.10,.023,.024),'hair')
# Nose wedge: same projecting profile seen from both real sides.
mesh('Nose',[(-.028,.178,1.565),(.028,.178,1.565),(-.028,.178,1.49),(.028,.178,1.49),(-.023,.255,1.50),(.023,.255,1.50)],[(0,1,3,2),(0,4,5,1),(2,3,5,4),(0,2,4),(1,5,3)],'skin_light')
box('Mouth',(0,.178,1.432),(.095,.012,.014),'leather')
box('Lower_lip',(0,.181,1.417),(.07,.01,.009),'skin_light')
rings('Hair_cap',[(1.61,.208,.05,-.185),(1.72,.223,.17,-.19),(1.80,.185,.13,-.16),(1.83,.125,.08,-.10)],'hair')
rings('Hair_back',[(1.415,.13,-.13,-.17),(1.45,.195,-.15,-.20),(1.70,.218,-.15,-.20),(1.78,.16,-.12,-.17)],'hair')
# Sculpted asymmetric swept fringe, fixed in world coordinates.
mesh('Hair_fringe',[(-.205,.165,1.73),(-.205,.19,1.65),(-.085,.20,1.655),(-.025,.205,1.69),(.025,.205,1.64),(.10,.19,1.685),(.205,.17,1.69),(.17,.14,1.78),(-.13,.145,1.80),(-.205,.14,1.73),(-.205,.17,1.65),(-.085,.18,1.655),(-.025,.185,1.69),(.025,.185,1.64),(.10,.17,1.685),(.205,.15,1.69),(.17,.12,1.78),(-.13,.125,1.80)], [tuple(range(9)),tuple(range(17,8,-1))]+[(i,(i+1)%9,(i+1)%9+9,i+9) for i in range(9)],'hair')
for sign,label in ((-1,'L'),(1,'R')):box('Sideburn_'+label,(sign*.197,.057,1.57),(.025,.08,.14),'hair')
# Pass 3: tailored jacket and physically attached asymmetric accessories.
box('Jacket_zip',(0,.158,.975),(.019,.014,.46),'green_dark')
box('Chest_pocket_R',(.155,.163,1.075),(.13,.023,.13),'green_dark');box('Pocket_panel_R',(.155,.179,1.071),(.102,.012,.10),'green_light');box('Pocket_flap_R',(.155,.19,1.13),(.13,.015,.028),'green_dark')
bar('Collar_L',(-.19,.14,1.25),(-.075,.18,1.17),.075,.04,'green_dark');bar('Collar_R',(.19,.14,1.25),(.075,.18,1.17),.075,.04,'green_dark')
# Left hip pouch always stays at negative X. It is never camera-parented.
box('Pouch_left_hip',(-.325,.09,.765),(.19,.23,.235),'leather');box('Pouch_flap',(-.325,.216,.815),(.205,.036,.105),'leather_light');box('Pouch_clasp',(-.325,.239,.77),(.033,.015,.055),'metal')
bar('Strap_front',(.22,.18,1.25),(-.325,.177,.84),.046,.026,'leather')
bar('Strap_back',(.22,-.17,1.25),(-.325,-.15,.84),.046,.026,'leather')
bar('Strap_shoulder',(.22,-.17,1.25),(.22,.18,1.25),.046,.026,'leather')
# Named camera transforms; camera only changes, every mesh is shared.
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=80;scene.render.resolution_y=112;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.world.color=rgb(P['background']);sh=scene.display.shading;sh.light='FLAT';sh.color_type='MATERIAL';sh.background_type='WORLD';sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
try:scene.display.render_aa='OFF'
except (TypeError,AttributeError):pass
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
cams={}
for view,loc in {'front':(0,6,.93),'back':(0,-6,.93),'left':(-6,0,.93),'right':(6,0,.93)}.items():
 data=bpy.data.cameras.new('Ortho_'+view);data.type='ORTHO';data.ortho_scale=2.1;o=bpy.data.objects.new('Ortho_'+view,data);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.93))-o.location).to_track_quat('-Z','Y').to_euler();cams[view]=o
# Recompute outward normals on each closed solid before export.
import bmesh
for obj in scene.objects:
 if obj.type=='MESH':
  bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
# Validate geometry with the skill's deterministic validator.
skill=Path('/home/danielschmid/.codex/skills/lowpoly-reference-to-blender/scripts')
s=importlib.util.spec_from_file_location('validate_mesh',skill/'validate_mesh.py');vm=importlib.util.module_from_spec(s);s.loader.exec_module(vm)
report={'blender_version':bpy.app.version_string,'objects':[],'failures':0,'triangles':0,'uv_note':'Flat-color materials; UV maps not needed.'}
for o in scene.objects:
 if o.type!='MESH':continue
 issues,stats=vm.validate_object(o,6000);report['objects'].append({'name':o.name,'issues':issues,'stats':stats});report['triangles']+=stats['triangles'];report['failures']+=sum(i[0]=='FAIL' for i in issues)
(ROOT/'mesh-validation.json').write_text(json.dumps(report,indent=2));assert report['failures']==0,report
for view,cam in cams.items():
 scene.camera=cam;scene.render.filepath=str(D/(view+'-native.png'));bpy.ops.render.render(write_still=True)
scene.camera=cams['front'];bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'courier.blend'))
# Use the skill export with the entire named hierarchy and its preflight.
s=importlib.util.spec_from_file_location('export_glb',skill/'export_glb.py');ex=importlib.util.module_from_spec(s);s.loader.exec_module(ex);sys.argv=['export_glb','--out',str(ROOT/'courier.glb'),'--root',root.name];assert ex.main()==0
print('DELIVERED',report['triangles'],'triangles',len(report['objects']),'meshes')
