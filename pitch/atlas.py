"""Local XY metres, north up. Render once for the offline navigator."""
from PIL import Image
import numpy as np
np.random.seed(8831)
size=2304
z=np.asarray(Image.fromarray(np.load("assets/terrain.npy").astype('f')).resize((size,size),Image.Resampling.BICUBIC))
dz,dx=np.gradient(z,7200/size)
shade=np.clip((dx*.6+dz*.8+.68)/np.sqrt(1.+dx*dx+dz*dz),-.28,1.22)
woods=np.asarray(Image.open('assets/winter.jpg').resize((size,size)),dtype='f')
tone=np.clip((woods[:,:,1]-85)/75,0,1)
c=np.array([17,53,59],dtype='f')+tone[:,:,None]*[38,46,41]+(shade-.55)[:,:,None]*[66,86,88]+(z[:,:,None]-490)*.023
c-=np.clip(1-np.abs((z+50)%100-50)/1.2,0,1)[:,:,None]*13
paths=np.clip((woods[:,:,0]-183)/55,0,1)[:,:,None]
c=c*(1-paths)+paths*(np.array([221,236,232])+(shade-.5)[:,:,None]*32)
water=(woods[:,:,2]-woods[:,:,0]>38)&(woods[:,:,0]>120)
c[water]=[74,167,195]
Image.fromarray(np.clip(c,0,255).astype('uint8')).save('assets/atlas.jpg',quality=91)
