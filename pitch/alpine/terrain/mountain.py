from kit import *
from geo import S,sample
data=json.loads(Path('assets/analysis.json').read_text())
z=np.load('assets/terrain.npy')
def h(x,y):
 i=min(899.999,max(0,450+x/8));j=min(899.999,max(0,450-y/8))
 a,b=int(i),int(j);u=i-a;v=j-b
 return float((1-v)*(z[b,a]*(1-u)+z[b,a+1]*u)+v*(z[b+1,a]*(1-u)+z[b+1,a+1]*u))
def xyz(a,b):
 x=(a-350)*S;y=(580-b)*S
 return V((x,y,h(x,y)))
land=group('01  大顶子山 × 南楼山 · 高程地形')
paths=group('02  高山雪道 · 线路与参数')
plant=group('03  辽东林海 · 远景')
near=group('04  松针与雾凇 · 三维近景')
def surface(name,v,f,m,uv,c):
 me=bpy.data.meshes.new(name)
 me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,'f').ravel())
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.asarray(f,'i').ravel())
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 if uv is not None:me.uv_layers.new().data.foreach_set('uv',np.asarray(uv[f.ravel()],'f').ravel())
 me.materials.append(m);me.update()
 return obj(name,me,c)
def terrain():
 for i,N in enumerate([901,361]):
  ax=np.linspace(-3600,3600,N) if not i else np.linspace(-12000,12000,N)
  x,y=np.meshgrid(ax,ax)
  q=np.arange(N**2).reshape(N,N)[:-1,:-1].ravel()
  if i:
   heights=sample(np.load('assets/far.npy'),(5*256+350+x/S)/4-.5,(4*256+580-y/S)/4-.5)
   heights-=np.clip((4030-np.maximum(abs(x),abs(y)))/400,0,1)*60
   q=q[np.maximum(abs(x.ravel()[q]+33),abs(y.ravel()[q]+33))>3500]
   m=mat('远山 · 空气蓝','8ea2b6')
  else:
   heights=z[::-1];m=mat('双峰积雪 · 地表分区','aabbc9',file='winter.jpg')
  f=np.stack([q,q+1,q+1+N,q+N],1)
  o=surface(['BDH | 7.2 km 核心区','Changbai | 群山天际线'][i],np.stack([x,y,heights],2).reshape(-1,3),f,m,np.stack([x,y],2).reshape(-1,2)/7200+.5 if not i else None,land)
  o['source']='Mapzen Terrain Tiles • Terrarium • z13 core / z12 background • interpolated'
  print(o.name,flush=True)
def tracks():
 from snow import grid,kind,textures
 from layout import gaussian_filter1d
 textures()
 mats={k:mat(name,'e6eff9',file=k+'.jpg',bump=.018) for k,name in [('groom','机压雪 · 犁纹'),('powder','天然雪 · 风蚀'),('mogul','蘑菇道 · 包壁与沟槽')]}
 banks=mat('雪肩 · 堆积','d6e4ed')
 for j,r in enumerate(data['trails']):
  v,s,u,relief,half=grid(r,j)
  typ=kind(r);n=len(u)
  def faces(a):
   k=np.arange(a.shape[0]*a.shape[1]).reshape(a.shape[:2])[:-1,:-1].ravel()
   return np.stack([k,k+a.shape[1],k+a.shape[1]+1,k+1],1)
  uv=np.stack(np.meshgrid(u*r['width']*.49/8,s/8),axis=2).reshape(-1,2)
  o=surface('Piste %02d | '%(j+1)+r['name'],v.reshape(-1,3),faces(v),mats.get(typ,mats['groom']),uv,paths)
  o['OSM']=', '.join(r['osm']) or 'estimated'
  o['surface']=r['surface']=typ
  o['Peak 100m grade estimate %']=r['peakGrade']
  o['Peak starts m']=r['peak']
  for key in ['length','drop','width','grade','model','modelDrop']:o[key]=r[key]
  if typ=='mogul':
   o['雪包生成数']=r['moguls']
   o['说明']='示意路线与程序化雪包 · 非现场逐包测绘'
  # Store the elevation of the exact center strip, leaving the 100 m gradient independent.
  center=v[:,n//2]
  r['ground']=np.round(center[:,2],4).tolist()
  r['eye']=np.round(gaussian_filter1d(center[:,2],2.75 if typ=='mogul' else .5,mode='nearest'),4).tolist()
  r['surfaceLength']=round(float(s[-1]),3)
  r['half']=half.round(3).tolist()
  if typ=='mogul':r['highPath']=center.round(4).tolist()
  for side in [-1,1]:
   edge=v[:,0 if side==-1 else -1]
   normal=(edge[:,:2]-center[:,:2])/half[:,None]
   k=np.linspace(0,1,7)[None,:]
   w=np.minimum(5.5,half*.35)[:,None]
   a=edge[:,None,:2]+normal[:,None,:]*w[:,:,None]*k[:,:,None]
   foot=sample(z,450+a[:,-1,0]/8,450-a[:,-1,1]/8)-.53
   h0=edge[:,2,None]
   h1=h0+(foot[:,None]-h0)*k*k*(3-2*k)+np.sin(np.pi*k)*(.23+.12*np.sin(s[:,None]*.56)+.07*np.sin(s[:,None]*.19+j))
   e=np.dstack([a,h1])
   if side<0:e=e[:,::-1,:]
   surface('雪肩 · '+r['name'],e.reshape(-1,3),faces(e),banks,None,paths)
 print('Terrain',sum(len(o.data.polygons) for o in paths.objects),flush=True)
def forest():
 a=np.load('assets/forest.npy')
 for j in range(3):
  b=a[a[:,4]==j]
  m=mat('林相 · '+str(j),'dce8ff',file=f'tree{j}.png',alpha=True,emit=.26)
  x,y,z0,height,_,ang=b.T
  s=height*(1.3 if j==1 else 1.1)
  p=b[:,:3].copy();p[:,2]-=.04*s
  up=np.stack([s*0,s*0,s],1)
  for i in range(2):
   e=ang+pi*i/2
   d=np.stack([np.cos(e)*s,np.sin(e)*s,s*0],1)*.5
   v=np.stack([p-d,p+d,p+d+up,p-d+up],1).reshape(-1,3)
   o=surface('Taiga %d.%d'%(j,i),v,np.arange(len(v)).reshape(-1,4),m,np.tile([[0,0],[1,0],[1,1],[0,1]],(len(b),1)),plant)
   o['trees']=len(b);o.visible_shadow=False
 print('Forest done',flush=True)
def detail():
 with bpy.data.libraries.load(str(root/'assets/trees.blend'),link=False) as (src,dst):
  dst.meshes=['Frost_0','Frost_1','Frost_2']
 rng=random.Random(77)
 anchors=[(-86,110),(-82,119),(-77,122),(-106,112),(-105,95),(95,116),(102,112),(117,120),(104,98)]
 for i in [0,1,2,10,12,21,26,27,24,37]:
  r=data['trails'][i];p=np.array(r['points'])[:,:2]
  for j in range(10,len(p)-2,10):
   d=p[j+1]-p[j-1];d/=np.linalg.norm(d)
   if np.linalg.norm(p[j])<100:continue
   for k in [-1,1]:
    q=p[j]+np.array([-d[1],d[0]])*k*(r['width']/2+rng.uniform(3,10))
    anchors.append(q)
 for i,(x,y) in enumerate(anchors):
  k=rng.choice([0,1,2,2] if h(x,y)>910 else [0,1,0,2])
  o=obj('3D %d | '%i+['云杉','雾凇桦木','积雪冷杉'][k],dst.meshes[k],near)
  if np.min(np.linalg.norm(np.asarray(data["trails"][37]["points"])[:,:2]-[x,y],axis=1))<22:bpy.data.objects.remove(o,do_unlink=True);continue
  if any(np.linalg.norm(np.array([x,y])-a-np.clip(np.dot(np.array([x,y])-a,b-a)/np.dot(b-a,b-a),0,1)*(b-a))<8 for a,b in [np.array(r['points']) for r in data['lifts']]):bpy.data.objects.remove(o,do_unlink=True);continue
  o.location=(x,y,h(x,y)-.27);o.rotation_euler.z=rng.random()*tau
  o.scale=(rng.uniform(.65,1.27),)*3;o.display_type='BOUNDS'
 print('Hero',len(anchors),flush=True)
