from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent
sheet=Image.open(R.parents[1]/'assets/recipe-sources/pixel-character-sheet/approved.png').convert('RGB')
for name,box in [('front',(0,0,512,512)),('back',(0,512,512,1024))]:sheet.crop(box).resize((1024,1024),Image.Resampling.NEAREST).save(R/(name+'-reference.png'))
for name in ('front-left','front-right','back-left','back-right'):
 im=Image.open(R/(name+'-geometry.png')).convert('RGBA').resize((512,512),Image.Resampling.NEAREST);mask=im.getchannel('A').point(lambda x:255 if x>=128 else 0);mask.save(R/(name+'-mask.png'));bg=Image.new('RGB',(512,512),(207,206,208));bg.paste(im.convert('RGB'),mask=mask);bg.save(R/(name+'-guide.png'))
