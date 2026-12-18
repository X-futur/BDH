import sys, os, csv
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P.parent),str(P.parent/'assets/deps')]
from geo import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
os.chdir(P)
tiles=elev()
cop=np.asarray(Image.open('cop30.tif'))
F=json.loads(Path('osm.geojson').read_text())['features']
def xy(ll):
 x,y=np.array(ll).T
 return np.column_stack([((x+180)/360*2**22-13953*256-350)*S,((np.arcsinh(np.tan(np.deg2rad(y)))/np.pi-1)*2**21+5992*256+580)*S])
def dem(x,y):
 return sample(tiles,(350+x/S+1792)*.5-.5,(580-y/S+512)*.5-.5)
def alt(x,y):
 lon=(13953+(350+x/S)/256)*360/16384-180
 lat=np.rad2deg(np.arctan(np.sinh(np.pi*(1-2*(5992+(580-y/S)/256)/16384))))
 return sample(cop,(lon-126)*3600,(44-lat)*3600)
def chain(a):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
def path(i):return xy(F[i]['geometry']['coordinates'])
if __name__=='__main__':
 for i,f in enumerate(F):
  p=f['properties']
  if not p.get('name') or p.get('aerialway')=='station':continue
  q=path(i)
  print(i,p['name'],round(chain(q)[-1]),q[[0,-1]].round().astype(int).ravel(),dem(*q.T)[[0,-1]].round().astype(int),alt(*q.T)[[0,-1]].round().astype(int))

def pixels(q):
 return ' '.join(f'{350+x/S:.5f},{580-y/S:.5f}' for x,y in q)
def merged(ids):
 q=path(ids[0])
 for i in ids[1:]:
  b=path(i)
  assert np.linalg.norm(q[-1]-b[0])<2,ids
  q=np.vstack([q,b[1:]])
 return q
def prepare():
 info={};lines=[]
 ids=[33,10,7,[104,34],8,52,51,49,50,11,5,9,3,None,None,87,36,[37,100],2,90,42,[13,108,109],15,16,14,17,[41,12],18,44,21,22,23,61,46,47,48,None,None,60,57,58,56,55,None,[86,110],85,None,110,54]
 for idx,row in enumerate(Path('../trails.txt').read_text().splitlines()):
  name,l,d,w,g,*pts=row.split()
  k=ids[idx]
  if idx==47:k=None
  ids0=[] if k==None else k if isinstance(k,list) else [k]
  if k!=None:
   q=merged(ids0)
   row=f'{name} {l} {d} {w} {g} '+pixels(q)
  if idx==47:row='D30下段 1202 300 50 4 141,715 94,714 51,695 -13,686 -43,679'
  info[name]=[F[n]['properties']['osm_id'] for n in ids0]
  lines.append(row)
 Path('trails.txt').write_text('\n'.join(lines))
 Path('ids.json').write_text(json.dumps(info,ensure_ascii=False))
 ls=[];cfg={}
 for i,row in enumerate(Path('../lifts.txt').read_text().splitlines()):
  name,l,d,c,*_=row.split()
  k=[None,26,4,6,28,19,None,31,1,63,24,25,29,30,32][i]
  if k!=None:q=path(k)
  elif name=='A':q=np.array([[1035,-343],[3090,-642]])
  else:q=np.array([[-36,62],[72,-542]])
  seats=[8,6,4,8,8,4,8,2,6,8,6,8,8,8,8][i]
  rate=[5,4,4,5,5,2.2,5,2.4,5,5,4,5,5,5,5][i]
  cfg[name]=dict(seats=seats,rate=rate,osm=F[k]['properties']['osm_id'] if k!=None else '',status='改造前' if k==19 else '规划估位' if not k else '座位有争议' if k==31 else '地图线位')
  ls.append(f'{name} {l} {d} {c} '+pixels(q))
 Path('lifts.txt').write_text('\n'.join(ls))
 Path('devices.json').write_text(json.dumps(cfg,ensure_ascii=False))
if __name__=='__main__':prepare()
