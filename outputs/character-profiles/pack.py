from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import json,statistics
R=Path(__file__).resolve().parent;sheet=Image.open(R.parent/'character-retry/character-sheet-candidate.png').convert('RGB');previous=sheet.copy();checks={}
landmarks=[(145,37),(295,67),(440,94),(484,104)]
def raw_y(y):
 for (a,u),(b,v) in zip(landmarks,landmarks[1:]):
  if a<=y<=b:return round(u+(v-u)*(y-a)/(b-a))
 return 105
for view,box in [('left',(512,0,1024,512)),('right',(512,512,1024,1024))]:
 before=Image.open(R/(view+'-before.png')).convert('RGB');result=Image.open(R/(view+'-result.png')).convert('RGB');raw=Image.open(R/(view+'-geometry.png')).convert('RGB');rawbg=raw.getpixel((0,0))
 # Clean neutral paper replaces the old side-body background to avoid ghost silhouettes.
 final=Image.new('RGB',(512,512),(207,206,208));headmask=Image.new('L',(512,145),0)
 for y in range(145):
  for x in range(512):
   c=before.getpixel((x,y))
   if max(c)-min(c)>15 or max(c)<100:headmask.putpixel((x,y),255)
 filled=headmask.copy();ImageDraw.floodfill(filled,(0,0),128)
 headmask=filled.point(lambda p:0 if p==128 else 255).filter(ImageFilter.MaxFilter(3))
 headcanvas=Image.new('L',(512,512),0);headcanvas.paste(headmask,(0,0));final=Image.composite(before,final,headcanvas)
 # Immutable geometry silhouette; discard neutral antialias fringes from the guide.
 bodymask=Image.new('L',(512,512))
 for y in range(145,485):
  yy=raw_y(y)
  for x in range(145,366):
   xx=round((x-256)/4.6+40)
   if not 0<=xx<raw.width:continue
   c=raw.getpixel((xx,yy))
   if max(abs(c[i]-rawbg[i]) for i in range(3))>10 and (max(c)-min(c)>15 or max(c)<100):bodymask.putpixel((x,y),255)
 final=Image.composite(result,final,bodymask);final.save(R/(view+'-profile.png'));bodymask.save(R/(view+'-silhouette-mask.png'))
 checks[view+'_head_unchanged']=ImageChops.multiply(ImageChops.difference(before,final).convert('L'),headcanvas).getbbox() is None
 sheet.paste(final,(box[0],box[1]))
for name,box in [('front',(0,0,512,512)),('back',(0,512,512,1024))]:checks[name+'_unchanged']=ImageChops.difference(sheet.crop(box),previous.crop(box)).getbbox() is None
assert all(checks.values()),checks
sheet.save(R/'character-sheet-profiles.png')
report={'image':'character-sheet-profiles.png','checks':checks,'method':'Original front/back and existing heads retained. Side-body silhouettes projected orthographically from one shared body guide, with the shoulder straps removed and belt pouch fixed to anatomical left hip. PXART4 reference-conditioned inpainting constrained to each immutable silhouette; no additional limbs can be painted outside it. Neutral rendering fringes removed; both side panels use a clean neutral gray background to remove the old oblique silhouettes; original head pixels retained within their foreground mask.','source_sheet':'../character-retry/character-sheet-candidate.png','left_job':json.loads((R/'left-result.json').read_text()),'right_job':json.loads((R/'right-result.json').read_text())}
(R/'character-sheet-profiles.json').write_text(json.dumps(report,indent=2)+'\n');print(checks)
