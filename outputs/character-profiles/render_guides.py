from pathlib import Path
import bpy
R=Path(__file__).resolve().parent
for obj in bpy.context.scene.objects:
 if obj.name.startswith('Strap_'):obj.hide_render=True
 if obj.name in ('Pouch_left_hip','Pouch_flap','Pouch_clasp'):
  obj.location.z=.82+(obj.location.z-.765)*.77;obj.scale.z*=.77
 if obj.name.startswith('Sleeve_'):
  zs=[(obj.matrix_world@v.co).z for v in obj.data.vertices];lo,hi=min(zs),max(zs)
  for v in obj.data.vertices:v.co.z-=.055*(hi-(obj.matrix_world@v.co).z)/(hi-lo)
 if obj.name.startswith(('Cuff_','Hand_','Thumb_')):obj.location.z-=.055
s=bpy.context.scene
s.display.shading.show_object_outline=True
s.display.shading.object_outline_color=(0,0,0)
for view in ('left','right'):
 s.camera=bpy.data.objects['Ortho_'+view];s.render.filepath=str(R/(view+'-geometry.png'));bpy.ops.render.render(write_still=True)
