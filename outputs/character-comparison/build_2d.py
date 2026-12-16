from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'design.json').read_text())['palette']
D=ROOT/'2d';D.mkdir(exist_ok=True)
class Sprite:
 def __init__(self):
  self.im=Image.new('RGB',(80,112),P['background']);self.d=ImageDraw.Draw(self.im);self.svg=[]
 def rect(self,box,c):
  self.d.rectangle(box,fill=P[c]);x,y,r,b=box;self.svg.append(f'<rect x="{x}" y="{y}" width="{r-x+1}" height="{b-y+1}" fill="{P[c]}"/>')
 def poly(self,points,c):
  self.d.polygon(points,fill=P[c]);self.svg.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in points)}" fill="{P[c]}"/>')
 def save(self,name):
  self.im.save(D/(name+'-native.png'));self.im.resize((480,672),Image.Resampling.NEAREST).save(D/(name+'.png'))
  (D/(name+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="672" viewBox="0 0 80 112" shape-rendering="crispEdges"><rect width="80" height="112" fill="'+P['background']+'"/>'+''.join(self.svg)+'</svg>')
# Fixed landmarks across every view: crown 9, chin 32, shoulder 38,
# jacket hem 69, knee 85, soles 105. Shared dimensions, no generated images.
for view in ('front','back'):
 s=Sprite();back=view=='back'
 # legs / boots
 for a,b in ((27,37),(42,52)):
  s.rect((a-1,67,b+1,100),'outline');s.rect((a,69,b,99),'cream');s.rect((a,69,a+2,98),'cream_shadow')
 s.poly([(25,98),(38,98),(38,105),(22,105),(22,102),(25,102)],'outline');s.rect((26,99,36,103),'leather');s.rect((23,103,37,104),'sole')
 s.poly([(41,98),(54,98),(54,102),(57,102),(57,105),(41,105)],'outline');s.rect((43,99,53,103),'leather');s.rect((42,103,56,104),'sole')
 # hands, sleeves
 for side in (-1,1):
  pts=[(40+side*13,38),(40+side*20,41),(40+side*26,64),(40+side*24,67),(40+side*17,65),(40+side*12,44)]
  s.poly(pts,'outline');s.poly([(40+side*14,40),(40+side*18,42),(40+side*24,63),(40+side*18,63),(40+side*12,45)],'green')
  x=14 if side<0 else 59;s.rect((x,66,x+5,73),'outline');s.rect((x+1,66,x+4,71),'skin');s.rect((x+2,72,x+3,73),'skin_shadow')
 # torso and neck
 s.poly([(26,38),(35,35),(45,35),(54,38),(53,70),(27,70)],'outline');s.rect((28,40,51,68),'green');s.rect((28,42,31,67),'green_dark');s.rect((48,42,51,67),'green_light');s.rect((28,68,51,69),'green_dark')
 s.rect((35,30,44,38),'outline');s.rect((36,31,43,37),'skin_shadow')
 # shoulder collar
 s.poly([(27,38),(34,35),(40,40),(35,45),(29,41)],'green_dark');s.poly([(40,40),(45,35),(53,38),(50,42),(45,45)],'green_dark')
 if not back:
  s.rect((39,41,40,68),'outline');s.rect((42,47,49,54),'green_dark');s.rect((43,48,48,52),'green_light');s.rect((42,47,49,48),'outline')
 # same pouch left hip: viewer-right in front, viewer-left in back
 pouch=49 if not back else 23
 # strap over anatomical right shoulder, descending toward left hip; reverse on back
 path=[(29,38),(31,38),(51,63),(49,64)] if not back else [(48,38),(50,38),(27,63),(25,62)]
 s.poly(path,'outline');s.poly([(x+1,y) for x,y in path],'leather')
 s.rect((pouch-1,61,pouch+8,71),'outline');s.rect((pouch,62,pouch+7,70),'leather');
 if not back:
  s.rect((pouch,62,pouch+7,65),'leather_light');s.rect((pouch+3,65,pouch+4,67),'metal')
 # ears and face/head
 s.rect((25,20,28,27),'outline');s.rect((26,21,28,26),'skin_shadow');s.rect((51,20,54,27),'outline');s.rect((51,21,53,26),'skin_shadow')
 s.poly([(28,12),(50,12),(52,19),(51,28),(46,33),(33,33),(27,28),(27,19)],'outline')
 s.poly([(29,15),(49,15),(50,21),(49,28),(45,31),(34,31),(29,27)],'skin')
 if back:
  s.poly([(27,13),(31,9),(47,9),(52,14),(53,22),(50,29),(45,31),(33,31),(27,26)],'hair');s.rect((30,12,48,15),'hair_light');s.rect((32,28,47,30),'hair')
 else:
  s.poly([(26,18),(27,13),(32,9),(46,9),(51,12),(53,18),(48,19),(48,17),(44,17),(42,21),(37,21),(36,18),(31,19),(30,24),(27,24)],'hair');s.rect((32,11,46,12),'hair_light')
  for x in (31,43):
   s.rect((x,21,x+5,25),'white');s.rect((x+2,22,x+3,25),'eye');s.rect((x,19,x+5,20),'hair')
  s.rect((39,25,40,27),'skin_shadow');s.rect((36,29,43,29),'leather');s.rect((36,30,43,30),'skin_light')
 s.save(view)
for view in ('left','right'):
 s=Sprite();left=view=='right' # right body side faces screen-right; left body side screen-left
 # Manually place contours on each side, using shared coordinate landmarks.
 # Positions use a facing coordinate; no completed sprite is reflected.
 def pts(seq):return [(x if left else 79-x,y) for x,y in seq]
 def poly(seq,c):s.poly(pts(seq),c)
 def rect(box,c):
  a,y,b,z=box;s.rect((a if left else 79-b,y,b if left else 79-a,z),c)
 rect((32,67,45,100),'outline');rect((33,69,44,98),'cream');rect((33,70,35,98),'cream_shadow');rect((40,70,40,98),'cream_shadow')
 poly([(32,98),(45,98),(45,101),(51,102),(51,105),(31,105),(31,100)],'outline');rect((33,99,44,103),'leather');rect((44,102,49,103),'leather');rect((32,104,50,104),'sole')
 # jacket back/chest depth
 poly([(29,39),(35,36),(43,36),(47,42),(47,69),(29,69)],'outline');rect((30,41,45,67),'green');rect((30,43,32,67),'green_dark');rect((44,43,45,66),'green_light');rect((30,68,46,68),'green_dark')
 rect((35,29,43,38),'outline');rect((36,30,42,37),'skin_shadow')
 # Visible LEFT pouch only on near left side; far pouch is behind opaque torso in right view.
 if view=='left':
  poly([(31,39),(33,38),(43,62),(41,63)],'leather');rect((37,60,47,71),'outline');rect((38,61,46,70),'leather');rect((38,61,46,64),'leather_light');rect((42,64,43,66),'metal')
 else:
  # Near right shoulder carries the strap before it goes to far left hip.
  rect((33,38,37,40),'leather')
 # nearer arm occludes strap and part of left pouch
 poly([(33,40),(39,40),(42,46),(43,65),(35,66),(32,45)],'outline');poly([(34,41),(38,41),(40,46),(41,64),(36,64),(34,45)],'green');rect((36,63,41,65),'green_dark')
 rect((36,66,42,73),'outline');rect((37,66,41,72),'skin');rect((37,71,38,73),'skin_shadow')
 # same skull / jaw / nose contour in both manually built views
 poly([(30,13),(45,13),(49,18),(49,22),(53,24),(53,26),(49,26),(49,30),(44,33),(34,31),(29,26),(28,18)],'outline')
 poly([(31,15),(45,15),(47,19),(47,23),(51,24),(51,25),(47,25),(47,29),(43,31),(35,29),(31,25)],'skin');rect((43,27,46,28),'skin_shadow');rect((45,29,47,29),'leather')
 poly([(28,17),(29,13),(33,9),(46,9),(50,13),(50,18),(43,18),(41,21),(36,21),(36,27),(31,27),(28,24)],'hair');rect((33,11,46,12),'hair_light')
 rect((35,22,38,27),'skin_shadow');rect((36,23,37,26),'skin_light');rect((44,21,47,25),'white');rect((46,22,47,25),'eye');rect((44,19,48,20),'hair')
 s.save(view)
# Pack separately authored SVG/PNG views with accurate anatomical labels.
labels=['VORNE','HINTEN','LINKE KOERPERSEITE · BLICK NACH LINKS','RECHTE KOERPERSEITE · BLICK NACH RECHTS']
out=Image.new('RGB',(960,1424),P['background']);d=ImageDraw.Draw(out);font=ImageFont.load_default(size=16)
for i,(view,label) in enumerate(zip(('front','back','left','right'),labels)):
 x=i%2*480;y=i//2*712;out.paste(Image.open(D/(view+'.png')),(x,y));d.text((x+240,y+680),label,font=font,anchor='mt',fill=P['outline'])
out.save(ROOT/'2d-sheet.png')
print('2D written',ROOT/'2d-sheet.png')
