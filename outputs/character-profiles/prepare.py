from pathlib import Path
from PIL import Image,ImageDraw
import json
R=Path(__file__).resolve().parent;OUT=R.parent
sheet=Image.open(OUT/'character-retry/character-sheet-candidate.png').convert('RGB')
palette=json.loads((OUT/'character-comparison/design.json').read_text())['palette']
def c(h):return tuple(int(h[i:i+2],16) for i in (1,3,5))
remap={c(palette[k]):c(v) for k,v in {'green':'#003b0d','green_light':'#064711','green_dark':'#002607','cream':'#fff9de','cream_shadow':'#c9b88d','skin':'#fbd1a9','skin_light':'#ffe2bd','skin_shadow':'#d5ae91','leather':'#76380d','leather_light':'#a56827','sole':'#301c0b','metal':'#ad7a34','outline':'#001b05'}.items()}
landmarks=[(145,37),(295,67),(440,94),(484,104)]
def raw_y(y):
 for (a,u),(b,v) in zip(landmarks,landmarks[1:]):
  if a<=y<=b:return round(u+(v-u)*(y-a)/(b-a))
 return 105
for view,box in [('left',(512,0,1024,512)),('right',(512,512,1024,1024))]:
 original=sheet.crop(box);original.save(R/(view+'-before.png'));guide=original.copy();mask=Image.new('L',(512,512),0);raw=Image.open(R/(view+'-geometry.png')).convert('RGB');bg=raw.getpixel((0,0))
 for y in range(145,496):
  background=original.getpixel((30,y));yy=raw_y(y)
  for x in range(145,366):
   color=background
   if y<=484:
    xx=round((x-256)/4.6+40)
    if 0<=xx<raw.width:
     pix=raw.getpixel((xx,yy))
     if max(abs(pix[i]-bg[i]) for i in range(3))>10:
      nearest=min(remap,key=lambda c:sum((c[i]-pix[i])**2 for i in range(3)))
      color=remap[nearest];mask.putpixel((x,y),255)
   guide.putpixel((x,y),color)
 guide.save(R/(view+'-body-guide.png'))
 mask.save(R/(view+'-body-mask.png'))
Image.open(OUT/'character-retry/original-front.png').save(R/'front-reference.png')
print('Saved strict-body guides; pixels above y145 retained.')
