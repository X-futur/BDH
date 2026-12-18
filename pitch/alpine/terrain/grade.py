from geo import *
sys.path.insert(0,'../../../assets/deps')
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
routes=json.load(open('assets/analysis.json'))['trails']
base=np.load('../../assets/terrain.npy')
# Fit the terrain shoulders to the closest point on the original 3D profile.
shape=base.shape
beds=np.full(shape,np.inf)
weights=np.zeros(shape)
sums=np.zeros(shape)
for r in routes:
 p=np.array(r['points'])
 half=r['width']*.49
 margin=half+35
 lo=np.maximum(0,np.floor(450+(p[:,:2].min(0)-margin)/8).astype(int))
 hi=np.minimum(900,np.ceil(450+(p[:,:2].max(0)+margin)/8).astype(int))
 sl=np.s_[900-hi[1]:901-lo[1],lo[0]:hi[0]+1]
 j,i=np.mgrid[sl]
 q=np.stack([i*8-3600,3600-j*8],2)
 d,k=cKDTree(p[:,:2]).query(q)
 h0=np.zeros_like(d)
 d[:]=np.inf
 for m in [np.maximum(k-1,0),np.minimum(k,len(p)-2)]:
  v=p[m+1]-p[m];a=q-p[m,:2]
  t=np.clip((v[:,:,:2]*a).sum(-1)/(v[:,:,:2]**2).sum(-1).clip(1e-6),0,1)
  dd=np.linalg.norm(a-v[:,:,:2]*t[:,:,None],axis=-1)
  h0=np.where(dd<d,p[m,2]+v[:,:,2]*t,h0)
  d=np.minimum(d,dd)
 w=np.clip((half+26-d)/22,0,1)
 w=w*w*(3-2*w)
 sums[sl]+=w*h0;weights[sl]+=w
 beds[sl]=np.minimum(beds[sl],np.where(d<half+8,h0-.45,np.inf))
new=base+(sums/weights.clip(1e-8)-base)*np.clip(weights,0,1)
new=np.minimum(new,beds)
# Coherent mountain relief, attenuated at the snow cuts and valley floor.
rng=np.random.default_rng(571)
def band(n):
 return np.array(Image.fromarray(rng.standard_normal((n,n)).astype('f')).resize((901,901),Image.Resampling.BICUBIC))
rough=(.45*band(128)+.25*band(306)+.18*band(579)+.07*band(900))
free=np.clip(1-gaussian_filter(np.clip(weights*4,0,1),2.0)*2,0,1)*np.clip((new-550)/180,0,1)
for lift in json.load(open('assets/analysis.json'))['lifts']:
 for x,y in lift['points']:
  v,u=np.ogrid[:901,:901]
  free*=np.clip((np.hypot(u-450-x/8,450-v-y/8)-6)/5,0,1)
new+=rough*free
np.save('assets/terrain.npy',new.astype('f'))
forest=np.load('../../assets/forest.npy')
for x,y in [(3298,-618),(-796,-1955),(2240,-960),(-651,527),(0,140)]:
 forest=forest[np.hypot(forest[:,0]-x,forest[:,1]-y)>24]
forest[:,2]+=sample(new-base,450+forest[:,0]/8,450-forest[:,1]/8)
np.save('assets/forest.npy',forest)
print(new.min(),new.max(),len(forest))

# Refresh the visible forest cut and its overhead map after changing the run.
M=routes[37]
old=json.load(open('../assets/analysis.json'))['trails'][37]
def footprint(line,width):
 im=Image.new("L",(3600,3600))
 pts=[(round(1800+x/2),round(1800-y/2)) for x,y,_ in line]
 ImageDraw.Draw(im).line(pts,fill=255,width=round(width/2),joint='curve')
 return np.asarray(im)
oldcut=footprint(old['points'],51)>0
clear=np.zeros_like(oldcut)
for r in routes:clear|=footprint(r['points'],r['width']+6)>0
for r in json.load(open('assets/analysis.json'))['lifts']:
 clear|=footprint([(*p,0) for p in r['points']],24)>0
refill=oldcut&~clear
inside=footprint(M['points'],40)>0
for name in ['winter','atlas']:
 pic=Image.open('../assets/'+name+'.jpg')
 size=pic.size
 col=np.array(pic.resize((3600,3600)))
 col[refill]=np.clip(rng.normal(0,10,(int(refill.sum()),1))+([113,126,135] if name=='winter' else [42,75,75]),0,255)
 col[inside]=[236,244,250]
 Image.fromarray(col).resize(size).save('assets/'+name+'.jpg',quality=94)
f=forest[cKDTree(np.array(M['points'])[:,:2]).query(forest[:,:2])[0]>24]
y,x=np.where(refill)
k=rng.random(len(x))<.013
x=(x[k]-1800)*2;y=(1800-y[k])*2
extra=np.c_[x,y,sample(new,450+x/8,450-y/8)-.56,rng.uniform(8,15,len(x)),rng.integers(0,3,len(x)),rng.uniform(0,6.28,len(x))]
np.save('assets/forest.npy',np.vstack([f,extra]).astype('f'))
print('Forest',len(f),len(extra),flush=True)
