import bpy
from pathlib import Path
r=Path(__file__).resolve().parent;s=bpy.context.scene
s.display.shading.light='FLAT';s.display.shading.show_shadows=False
for view in ('front','back','left','right'):
 s.camera=bpy.data.objects['Ortho_'+view];s.render.filepath=str(r/'3d'/(view+'-native.png'));bpy.ops.render.render(write_still=True)
s.camera=bpy.data.objects['Ortho_front'];bpy.ops.wm.save_as_mainfile(filepath=str(r/'courier.blend'))
