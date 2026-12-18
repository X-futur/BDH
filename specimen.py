from geo import *
np.random.seed(221)
def noise(w,h):return np.asarray(Image.fromarray(np.random.randn(h,w).astype('f')).resize((768,768),Image.Resampling.BICUBIC))
x=noise(80,7)*11+noise(250,22)*10+noise(630,240)*8+noise(768,768)*7
Image.fromarray(np.clip(x[:,:,None]+[85,63,52],6,140).astype('uint8')).save('assets/bark.jpg',quality=94)
from botany import *
daylight()
sc.render.film_transparent=True
cam=camera('Study',(0,-26,6.1),(0,0,6.1))
cam.data.type='ORTHO';cam.data.ortho_scale=13.2
for i in [0,1,2]:
 cam.data.ortho_scale=15.7 if i==1 else 13.2
 cam.location.z=7.3 if i==1 else 6.1
 c=group('Tree '+str(i))
 g=tree(i,i+45)
 print('GEOMETRY',i,len(g.f),flush=True)
 o=g.build('Frost_'+str(i),c)
 del g
 render('assets/tree%d.png'%i,1056,1056,6)
 c.hide_render=True
for i,c in enumerate(list(sc.collection.children)):
 c.hide_render=False
 c.objects[0].location=((i-1)*8,0,0)
cam.location.z=7.2;cam.data.ortho_scale=27.8
render('Trees.png',2048,1140,9)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'assets'/'trees.blend'),compress=True)
