from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,argparse
R=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--guides',action='store_true');args=p.parse_args()
views=('front-left','front-right','back-left','back-right');labels=('VORNE · LINKE SEITE','VORNE · RECHTE SEITE','HINTEN · LINKE SEITE','HINTEN · RECHTE SEITE')
canvas=Image.new('RGB',(1024,1104),(207,206,208));d=ImageDraw.Draw(canvas);font=ImageFont.load_default(size=19)
for i,(name,label) in enumerate(zip(views,labels)):
 image=Image.open(R/(name+('-guide.png' if args.guides else '-result.png'))).convert('RGB');x=i%2*512;y=i//2*552;canvas.paste(image,(x,y));d.text((x+256,y+520),label,font=font,anchor='mt',fill=(30,36,30))
file=R/('isometric-guides.png' if args.guides else 'character-isometric-sheet.png');canvas.save(file)
if not args.guides:
 metadata={'image':file.name,'reference':'../../assets/recipe-sources/pixel-character-sheet/approved.png','camera_layout':json.loads((R/'camera-layout.json').read_text()),'method':'Reference-conditioned PXART4 inpainting of four fixed orthographic 2:1 isometric projections of the same geometry. Each view is constrained to the projected silhouette; shared framing and no independent scaling. Anatomical left belt pouch fixed in model; no shoulder strap.','views':{v:json.loads((R/(v+'-result.json')).read_text()) for v in views}}
 (R/'character-isometric-sheet.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(file)
