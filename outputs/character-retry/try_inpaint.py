import sys,json,time,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent;REPO=ROOT.parents[1];sys.path.insert(0,str(REPO/'src'))
import studio_service
from studio_service import Studio
from service import Backend,load_config
cfg=load_config();cfg['generation_timeout']=900
b=Backend(cfg);s=Studio(b,Path.home()/'.cache/local-image-ai-service/character-correct-lora')
def upload(name):return s.upload({'data':base64.b64encode((ROOT/name).read_bytes()).decode()})
source=upload('original-sheet.png');ref=upload('original-front.png');mask=upload('right-view-mask.png')
native=studio_service.native_request
adapter={'path':Path(cfg['models']['flux-pixel']['lora']).name,'multiplier':1.0,'is_high_noise':False}
def patched(backend,method,route,payload=None):
 if method=='POST' and route=='/sdcpp/v1/img_gen':
  payload['lora']=[adapter];payload['ref_images']=[s.encoded(ref['id'])]
  (ROOT/'native-request-summary.json').write_text(json.dumps({k:v for k,v in payload.items() if k not in ('init_image','ref_images','mask_image')},indent=2))
 return native(backend,method,route,payload)
studio_service.native_request=patched
prompt=('PXART4. Correct the BOTTOM RIGHT panel of this character turnaround sheet. In the bottom right panel draw the exact SAME young adult forest courier in a strict full-body RIGHT-FACING side profile: his nose, chest, knees and boots all point to the RIGHT edge of the sheet. One eye is visible. Preserve his exact small head-to-body ratio, facial features, short brown hair, dark forest-green field jacket with square patch pockets, cream trousers and brown ankle boots. Keep exactly the same full body height, thin build, limb lengths, palette, crisp detailed pixel-art technique and ground line as the other three panels. His small brown leather belt pouch stays on his anatomical left hip; viewed from the right side it is on the far side and mostly hidden by his body. It has a short belt attachment, NOT a shoulder strap. Change only the bottom-right panel. Keep the top-left front, top-right left profile and bottom-left back panels unchanged. Clean light gray background. No new character, no redesign, no text.')
try:
 b.model='flux-pixel';b.start()
 if not b.available():raise RuntimeError(b.failure)
 j=s.submit(dict(model='flux-pixel',mode='inpaint',image_id=source['id'],mask_id=mask['id'],prompt=prompt,size='1024x1024',steps=20,cfg_scale=4,sampler='euler',seed=104,strength=.9,feather=0),verification=True);j['started']=time.time();j['request']['runtime_adapter']=adapter;j['request']['reference_image_id']=ref['id'];s.put('job',j)
 print('STARTED',j['id'],flush=True);result=s.generate(j);s.save_result(j,result);j.update(status='completed',completed=time.time());s.put('job',j)
 rec=s.get(j['id'],'image');(ROOT/'inpaint-result.json').write_text(json.dumps(rec,indent=2));(ROOT/'inpaint-result.png').write_bytes(s.file(j['id']).read_bytes());print('DONE',ROOT/'inpaint-result.png',flush=True)
finally:b.stop()
