from geo import *
sys.path.insert(0,'../../assets/deps')
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
routes=json.load(open('assets/analysis.json'))['trails']
base=np.load('../assets/terrain.npy')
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
np.save('assets/terrain.npy',new.astype('f'))
forest=np.load('../assets/forest.npy')
for x,y in [(3298,-618),(-796,-1955),(2240,-960),(-651,527),(0,140)]:
 forest=forest[np.hypot(forest[:,0]-x,forest[:,1]-y)>24]
forest[:,2]+=sample(new-base,450+forest[:,0]/8,450-forest[:,1]/8)
np.save('assets/forest.npy',forest)
print(new.min(),new.max(),len(forest))
