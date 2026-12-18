from PIL import Image,ImageDraw
import numpy as np,json
from pathlib import Path
im=Image.open("assets/winter.jpg").crop((1725,1710,1950,2000)).resize((900,1160))
def px(x,y,*z):
 return (int((x+150)*2),int((180-y)*2))
d=ImageDraw.Draw(im)
a=json.load(open("assets/tour.json"))
for x,y,z,t,k,ang in np.load('assets/forest.npy'):
 if -151<x<300 and -400<y<180:d.circle(px(x,y),3,"#184c37")
for r in a["lifts"]:
 pts=[px(*p) for p in r["span"]];d.line(pts,"#ac1515",2)
 for i,p in enumerate(pts[::10]):
  d.circle(p,10 if not i else 3,"#b43647")
 d.text(pts[0],r["name"],"#222222")
for i in range(-150,300,25):
 for j in range(-400,180,25):
  d.point(px(i,j),"#100000")
  if i%50==0 and j%50==0:d.text(px(i,j),f"{i},{j}",fill="#111111")
if Path("assets/carpets.json").exists():
 for r in json.load(open("assets/carpets.json")):
  d.line([px(*p) for p in r['points']],"#106fb6",5)
im.save("basecheck.jpg",quality=91)
