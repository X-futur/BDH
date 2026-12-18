from PIL import Image,ImageDraw
from pathlib import Path
p=Path('references')
im=Image.new('RGB',(1536,1536))
for i in range(6):
 for j in range(6):
  im.paste(Image.open(p/f'i{5992+j}_{13953+i}.jpg'),(256*i,256*j))
im.save(p/'imagery.jpg',quality=96)
for i in range(4):
 a=Image.open(p/f'map{i}.jpg')
 print(a.size)
 a.thumbnail((1320,900))
 a.convert('RGB').save(p/f'thumb{i}.jpg',quality=94)
area=Image.new('RGB',(1400,640))
area.paste(im,(512,-320))
for i in range(2):
 for j in range(3):
  area.paste(Image.open(p/f'i{5993+j}_{13951+i}.jpg'),(256*i,256*j-64))
d=ImageDraw.Draw(area)
for i in range(12,1400,50):
 for j in range(30,640,50):
  d.point((i,j),'yellow')
  if i%100==12 and j%100==80:d.text((i,j),f'{i-512},{j+320}',fill='#ffffbb',font_size=10)
area.save(p/'geo.jpg',quality=96)
base=Image.new('RGB',(1536,1792))
for i in range(6):
 for j in range(7):
  base.paste(Image.open(p/f'h{47948+j}_{111631+i}.jpg'),(256*i,256*j))
base.resize((768,896)).save(p/'base.jpg',quality=94)
orig=Image.open(p/'map0.jpg')
orig.crop((160,2900,1830,4660)).resize((1138,1200)).save(p/'spec.jpg')
orig.crop((1840,3970,2900,4650)).save(p/'lifts.jpg')
