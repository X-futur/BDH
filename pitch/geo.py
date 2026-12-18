import os, math, json, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
R=Path(__file__).resolve().parent
os.chdir(R)
P=R.parent/'references'
S=40075016.69*math.cos(math.radians(43.41))/2**22
def ll(x,y):
 return ((13953+x/256)*360/16384-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*(5992+y/256)/16384)))))
def load(prefix,x,y,w,h):
 a=np.vstack([np.hstack([np.asarray(Image.open(P/f'{prefix}{i}_{j}.png'),float)[:,:,:3] for i in range(x,x+w)]) for j in range(y,y+h)])
 return (a@np.array([256.,1,1./256])-32768).astype('f')
def elev():
 return load('t',6973,2995,7,5)
def sample(z,x,y):
 x=np.clip(x,0,z.shape[1]-1.01);y=np.clip(y,0,z.shape[0]-1.01)
 i=np.int32(x);j=np.int32(y)
 return (z[j,i]*(1-x+i)+z[j,i+1]*(x-i))*(1-y+j)+(z[j+1,i]*(1-x+i)+z[j+1,i+1]*(x-i))*(y-j)
if __name__=='__main__':
 z=elev()
 print('m/px',S,'center',ll(350,580),z.shape)
 for x,y in [(350,580),(230,854),(810,660),(670,709),(399,655),(175,669),(49,581),(-45,650),(170,439),(280,535),(471,793),(275,726)]:
  print(x,y,round(sample(z,(x+1792)/2-.5,(y+512)/2-.5)),ll(x,y))
 print(z.min(),z.max())
