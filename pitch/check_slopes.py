import numpy as np, json, sys, struct
from pathlib import Path
def load(filename):
 raw=Path(filename).read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 gl=json.loads(raw[20:20+size])
 def read(attr):
  a=gl['accessors'][attr]
  offset=28+size+gl['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(raw,np.float32,a['count']*int(a['type'][-1]),offset).reshape(a['count'],-1)
 def attrs(n):
  a=gl['meshes'][n['mesh']]['primitives'][0]['attributes']
  return read(a['POSITION']),read(a['TEXCOORD_0'])
 return gl['nodes'],attrs
def distances(pts,people):
 a=pts[:-1]; v=pts[1:]-a
 b=people[:,None,:]-a
 t=np.clip((b*v).sum(2)/np.maximum(1e-9,(v*v).sum(1)),0,1)
 return np.sqrt(((b-t[:,:,None]*v)**2).sum(2)).min(1)
if __name__=='__main__':
 gl,attrs=load(sys.argv[1] if len(sys.argv)>1 else 'Beidahu.glb')
 r=json.load(open(sys.argv[2] if len(sys.argv)>2 else 'assets/tour.json'))['trails']
 people=np.array([n['translation'] for n in gl if n['name'].startswith(('Skier','雪友'))])[:,[0,2]]*[1,-1]
 print('skiers',len(people))
 assert len(people)==203
 near=np.full(len(people),np.inf);cross=[]
 for m in gl:
  if not m['name'].startswith('Piste '):continue
  name=m['name'].split('| ')[1]
  route=next(row for row in r if row['name']==name)
  xy=np.asarray(route['points'])[:,:2]
  near=np.minimum(near,distances(xy,people))
  p,u=attrs(m)
  l=p[u[:,0]==u[:,0].min()];b=p[u[:,0]==u[:,0].max()]
  order=lambda j:np.argsort(-u[u[:,0]==j,1])
  l=l[order(u[:,0].min())];b=b[order(u[:,0].max())]
  angles=np.rad2deg(np.arctan2(np.abs(l[:,1]-b[:,1]),np.linalg.norm((l-b)[:,[0,2]],axis=1)))
  cross.append(float(angles.max()))
  if name[:3] in ['H18','D15']:print(name,'p95, max, sample',np.percentile(angles,95).round(2),round(cross[-1],2),np.argmax(angles))
 print('lines',len(cross),'max cross tilt',round(max(cross),2),'people within 3m',sum(near<3),'nearest',round(near.min(),3))
 assert len(cross)==49 and max(cross)<1.0 and near.min()>=3
