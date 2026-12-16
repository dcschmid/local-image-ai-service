from pathlib import Path
import sys,time,json,base64,argparse
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parents[1]/'src'))
import studio_service
from studio_service import Studio
from service import Backend,load_config
parser=argparse.ArgumentParser();parser.add_argument('--view',choices=['left','right'],required=True);args=parser.parse_args();view=args.view
cfg=load_config();cfg['generation_timeout']=900;b=Backend(cfg);s=Studio(b,Path.home()/'.cache/local-image-ai-service/strict-profiles')
def upload(p):return s.upload({'data':base64.b64encode(p.read_bytes()).decode()})
source=upload(R/(view+'-body-guide.png'));mask=upload(R/(view+'-body-mask.png'));ref=upload(R/'front-reference.png');native=studio_service.native_request
def request(backend,method,route,payload=None):
 if method=='POST' and route=='/sdcpp/v1/img_gen':payload['ref_images']=[s.encoded(ref['id'])]
 return native(backend,method,route,payload)
studio_service.native_request=request
facing='LEFT' if view=='left' else 'RIGHT'
pouch='The brown leather belt pouch is on the near anatomical LEFT hip, partially occluded by the near arm.' if view=='left' else 'The visible anatomical RIGHT hip has plain green fabric. The belt pouch stays on the FAR LEFT hip and is occluded by the torso; do not add a near-side pouch.'
prompt=(f'PXART4. Finish the same pixel-art courier in a STRICT ORTHOGRAPHIC SIDE ELEVATION, facing {facing}. '
 'Keep the exact pose silhouette and body dimensions of the provided initialization. The camera is exactly perpendicular to his side, zero rotation toward his front or back. '
 'The chest and hips are edge-on: no visible broad front or back plane. The far shoulder, far arm, far hand, far leg and far boot are completely hidden behind the near ones. '
 'Preserve the near sleeve shoulder outline, elbow seam, cuff and hand. The collar, sleeve boundaries, trouser seam and hem have dark pixel outlines. Exactly one arm and hand hang straight down in the side view, directly below the shoulder. Exactly one straight trouser-leg silhouette and one boot silhouette are visible. '
 f'Head, chest, knee and every toe point {facing}. Do not turn the torso. '
 'Retain the existing face and hair untouched. Match the reference character: dark forest-green short field jacket with a collar and patch pockets on its FRONT only, cream straight trousers, brown ankle boots, one small brown leather belt pouch. '
 f'{pouch} No shoulder strap. Preserve the restrained detailed pixel-art technique, original small head-to-body proportion, palette and gray background. '
 'Clean pixel clusters and black outlines. No three-quarter pose, no spread legs, no extra arms, no enlarged head, no new design, no text.')
try:
 b.model='flux-pixel';b.start()
 if not b.available():raise RuntimeError(b.failure)
 j=s.submit(dict(model='flux-pixel',mode='inpaint',image_id=source['id'],mask_id=mask['id'],prompt=prompt,size='512x512',steps=20,cfg_scale=4,sampler='euler',seed=135 if view=='left' else 136,strength=.65,feather=0),verification=True)
 j['started']=time.time();j['request']['reference_image_id']=ref['id'];s.put('job',j);print('STARTED',view,j['id'],flush=True)
 result=s.generate(j);s.save_result(j,result);j.update(status='completed',completed=time.time());s.put('job',j)
 (R/(view+'-result.png')).write_bytes(s.file(j['id']).read_bytes());(R/(view+'-result.json')).write_text(json.dumps(s.get(j['id'],'image'),indent=2));print('DONE',view,flush=True)
finally:b.stop()
