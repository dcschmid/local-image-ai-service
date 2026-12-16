from pathlib import Path
import sys,time,json,base64,argparse
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parents[1]/'src'))
import studio_service
from studio_service import Studio
from service import Backend,load_config
names=('front-left','front-right','back-left','back-right')
p=argparse.ArgumentParser();p.add_argument('--views',nargs='+',choices=names,default=list(names));args=p.parse_args()
cfg=load_config();cfg['generation_timeout']=900;b=Backend(cfg);s=Studio(b,Path.home()/'.cache/local-image-ai-service/character-isometric')
def upload(file):return s.upload({'data':base64.b64encode(file.read_bytes()).decode()})
refs={k:upload(R/(k+'-reference.png')) for k in ('front','back')};native=studio_service.native_request;active_ref=None
# The validated Studio path already activates PXART4. Add the design reference,
# keeping its conditioning separate from the initial geometry and silhouette mask.
def request(backend,method,route,payload=None):
 if method=='POST' and route=='/sdcpp/v1/img_gen':payload['ref_images']=[s.encoded(active_ref)]
 return native(backend,method,route,payload)
studio_service.native_request=request
try:
 b.model='flux-pixel';b.start()
 if not b.available():raise RuntimeError(b.failure)
 for name in args.views:
  front=name.startswith('front');left=name.endswith('left');active_ref=refs['front' if front else 'back']['id'];source=upload(R/(name+'-guide.png'));mask=upload(R/(name+'-mask.png'))
  view=('FRONT' if front else 'BACK')+' and anatomical '+('LEFT' if left else 'RIGHT')+' side'
  pouch=('The one leather belt pouch stays on the near anatomical LEFT hip. '+('Its front flap and brass clasp are visible.' if front else 'Only the plain back/side of the pouch is visible; its front clasp faces away.')) if left else 'The pouch stays on the FAR anatomical LEFT hip, mostly occluded by the body. Do not place a pouch on the visible right hip.'
  prompt=(f'PXART4. Detailed hand-pixeled 2.5D isometric RPG character sprite of the EXACT SAME forest courier as the reference, viewed from his {view}, from a fixed elevated 2:1 isometric game camera. '
   'Keep the exact perspective, silhouette, pose, projected proportions, small head size and facial-feature placement of the initialization. '
   'Use the reference to preserve the same young adult face, short dark brown swept hair, dark forest-green field jacket with two chest patch pockets and a lower front pocket, cream trousers, brown ankle boots and one small belt pouch. No shoulder strap. '
   f'{pouch} '+('Show the same face with the same eyes, brows and small nose, viewed obliquely from above. ' if front else 'The back of the head and jacket face the camera. No face, eyes, nose, chest pockets or front zipper on the back. ')+
   'Preserve the guide geometry and volume, but draw it as refined pixel art matching the reference, with clear square pixel clusters, precise stepped dark outlines, three flat shade steps per material and readable fabric seams, cuffs, pocket flaps and boot soles. '
   'Visible top surfaces and side planes establish the 2.5D depth. Shared light comes from upper front-left. Keep the character slender; no chibi head, no voxel cubes, no smooth 3D-render finish, no painterly blur, no extra accessories, no extra limbs, no lettering. '
   'One complete character on a plain muted gray background.')
  j=s.submit(dict(model='flux-pixel',mode='inpaint',image_id=source['id'],mask_id=mask['id'],prompt=prompt,size='512x512',steps=20,cfg_scale=4,sampler='euler',seed=211+names.index(name),strength=.6,feather=0),verification=True);j['started']=time.time();j['request']['reference_image_id']=active_ref;s.put('job',j);print('STARTED',name,j['id'],flush=True)
  result=s.generate(j);s.save_result(j,result);j.update(status='completed',completed=time.time());s.put('job',j)
  (R/(name+'-result.png')).write_bytes(s.file(j['id']).read_bytes());(R/(name+'-result.json')).write_text(json.dumps(s.get(j['id'],'image'),indent=2));print('DONE',name,flush=True)
finally:b.stop()
