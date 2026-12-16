import sys,json,time,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent;REPO=ROOT.parents[1];sys.path.insert(0,str(REPO/'src'))
import studio_service
from studio_service import Studio
from service import Backend,load_config
cfg=load_config();cfg['generation_timeout']=900
b=Backend(cfg);s=Studio(b,Path.home()/'.cache/local-image-ai-service/character-guided-lora')
def upload(name):return s.upload({'data':base64.b64encode((ROOT/name).read_bytes()).decode()})
source=upload('right-spatial-guide.png');ref=upload('original-front.png');mask=upload('right-view-mask.png')
native=studio_service.native_request
adapter={'path':Path(cfg['models']['flux-pixel']['lora']).name,'multiplier':1.0,'is_high_noise':False}
def patched(backend,method,route,payload=None):
 if method=='POST' and route=='/sdcpp/v1/img_gen':
  payload['lora']=[adapter];payload['ref_images']=[s.encoded(ref['id'])]
  (ROOT/'guided-native-request-summary.json').write_text(json.dumps({k:v for k,v in payload.items() if k not in ('init_image','ref_images','mask_image')},indent=2))
 return native(backend,method,route,payload)
studio_service.native_request=patched
prompt=('PXART4. Refine the bottom-right character as the exact same young adult courier viewed from his opposite, RIGHT side. Preserve the bottom-right figure RIGHT-FACING profile, small head size, head outline, eye shape, nose length, short brown hairstyle, slender build, jacket hem, leg length, body height, colors and pixel grid. The nose and all toes point RIGHT. Correct the asymmetric details: his one leather belt pouch belongs to his anatomical LEFT hip, on the FAR SIDE in this right-side view. The near right hip must have a plain continuous green jacket hem with no pouch. Keep the belt, short jacket, cream trousers and brown ankle boots identical to the original character. No shoulder strap. Both chest pockets are on the FRONT of the jacket, never on the back. Use the same restrained detailed pixel-art style as the reference. Do not enlarge the head or change the character. Only refine the bottom-right panel; keep the other three panels unchanged.')
try:
 b.model='flux-pixel';b.start()
 if not b.available():raise RuntimeError(b.failure)
 j=s.submit(dict(model='flux-pixel',mode='inpaint',image_id=source['id'],mask_id=mask['id'],prompt=prompt,size='1024x1024',steps=20,cfg_scale=4,sampler='euler',seed=107,strength=.5,feather=0),verification=True);j['started']=time.time();j['request']['runtime_adapter']=adapter;j['request']['reference_image_id']=ref['id'];s.put('job',j)
 print('STARTED',j['id'],flush=True);result=s.generate(j);s.save_result(j,result);j.update(status='completed',completed=time.time());s.put('job',j)
 rec=s.get(j['id'],'image');(ROOT/'guided-result.json').write_text(json.dumps(rec,indent=2));(ROOT/'guided-result.png').write_bytes(s.file(j['id']).read_bytes());print('DONE',ROOT/'guided-result.png',flush=True)
finally:b.stop()
