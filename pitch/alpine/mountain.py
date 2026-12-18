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
 from PIL import Image
 y,x=np.indices((768,768))
 a=(np.sin(x*tau/8)*4+np.sin(x*tau/128)*1.5+np.random.randn(768,768)*2)[:,:,None]
 im=np.clip([238,245,249]+a,0,255).astype('uint8')
 Image.fromarray(im).save('assets/cord.jpg',quality=95)
 m=mat('Corduroy · 压雪纹','eff7fa',file='cord.jpg',bump=.048)
 banks=mat('Snow berm · 雪肩','dce7f4')
 for j,r in enumerate(data['trails']):
  p=np.array(r['points'])[:,:2];d=np.gradient(p,axis=0)
  d=np.stack([-d[:,1],d[:,0]],1)/np.linalg.norm(d,axis=1)[:,None]
  w=r['width'];n=2+round(w/5)
  strip=np.linspace(-w*.49,w*.49,n)
  a=(p[:,None,:]+d[:,None,:]*strip[None,:,None]).reshape(-1,2)
  profile=np.asarray(r['points'])[:,2]+.078+j*.0009
  b=np.repeat(profile,n)
  edge=Geo()
  for side in [-1,1]:
   rail=p+d*side*w*.49
   foot=p+d*side*(w*.49+5.5)
   shoulder=sample(z,450+foot[:,0]/8,450-foot[:,1]/8)-.48
   top=np.c_[rail,profile];base=np.c_[foot,shoulder]
   for k in range(len(p)-1):
    quad=[top[k],base[k],base[k+1],top[k+1]]
    edge.quad(banks,quad if side<0 else quad[::-1])
  edge.build('Snowbanks · '+r['name'],paths,False)
  v=np.c_[a,b]
  q=np.arange(len(b)).reshape(-1,n)[:-1,:-1].ravel()
  uv=np.array(np.meshgrid(strip/5.1,np.arange(len(p))*.47)).reshape(2,-1).T
  o=surface('Piste %02d | '%(j+1)+r['name'],v,np.stack([q,q+n,q+n+1,q+1],1),m,uv,paths)
  o["OSM"]=", ".join(r["osm"]) or "estimated"
  o["Peak 100m grade estimate %"]=r["peakGrade"]
  o["Peak starts m"]=r["peak"]
  for k in ['length','drop','width','grade','model','modelDrop']:o[k]=r[k]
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
 for i in [0,1,2,10,12,21,26,27,24]:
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
  if any(np.linalg.norm(np.array([x,y])-a-np.clip(np.dot(np.array([x,y])-a,b-a)/np.dot(b-a,b-a),0,1)*(b-a))<8 for a,b in [np.array(r['points']) for r in data['lifts']]):bpy.data.objects.remove(o,do_unlink=True);continue
  o.location=(x,y,h(x,y)-.27);o.rotation_euler.z=rng.random()*tau
  o.scale=(rng.uniform(.65,1.27),)*3;o.display_type='BOUNDS'
 print('Hero',len(anchors),flush=True)
