from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
R=Path(__file__).resolve().parent;P=json.loads((R/'design.json').read_text())['palette'];font=ImageFont.load_default(size=16)
labels=['VORNE','HINTEN','LINKE KOERPERSEITE · BLICK NACH LINKS','RECHTE KOERPERSEITE · BLICK NACH RECHTS']
out=Image.new('RGB',(960,1424),P['background']);d=ImageDraw.Draw(out)
for i,(view,label) in enumerate(zip(('front','back','left','right'),labels)):
 im=Image.open(R/'3d'/(view+'-native.png')).convert('RGB').resize((480,672),Image.Resampling.NEAREST);im.save(R/'3d'/(view+'.png'));x=i%2*480;y=i//2*712;out.paste(im,(x,y));d.text((x+240,y+680),label,font=font,anchor='mt',fill=P['outline'])
out.save(R/'3d-sheet.png')
compare=Image.new('RGB',(1920,1480),P['background']);dc=ImageDraw.Draw(compare);title=ImageFont.load_default(size=28)
dc.text((480,18),'2D · MANUELL GEZEICHNET',font=title,anchor='mt',fill=P['outline']);dc.text((1440,18),'3D · GEMEINSAMES MODELL',font=title,anchor='mt',fill=P['outline'])
compare.paste(Image.open(R/'2d-sheet.png'),(0,56));compare.paste(out,(960,56));compare.save(R/'comparison.png')
