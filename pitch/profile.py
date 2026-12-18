from survey import *
from shapely.geometry import LineString,Point
from shapely.ops import nearest_points
def table(fn,header):
 f=open(fn+'.csv','w',encoding='utf-8-sig',newline='')
 w=csv.writer(f);w.writerow(header.split());return w
def out(fn,val):Path(fn).write_text(json.dumps(val,ensure_ascii=False,separators=(',',':')))
def loadj(fn):return json.loads(Path(fn).read_text())
data=loadj('assets/map.json')
sources=loadj('ids.json');specs=loadj('devices.json')
tr=table('grades','线路 坐标来源 水平里程m 窗口起m 窗口止m 地形A海拔m 地形B海拔m 模型海拔m A纵坡% B纵坡% 模型纵坡% A角度° B角度° 模型角度°')
ts=table('summary','雪道 线位依据 参考长m 模型沿线长m 参考落差m 模型落差m 窗口起点m 窗口终点m 最陡百米模型坡度% 同段A坡度% 同段B坡度% 模型坡角°')
def cs(a):return np.round(a,2).tolist()
roads=[]
for r in data['trails']:
 name=r['name'];r['osm']=sources[name];src=';'.join(sources[name]) or '示意'
 a=np.asarray(r['points']);p=a[:,:2];s=chain(p)
 roads.append((LineString(p),name,r['width'],src))
 hs=np.array([dem(*p.T),alt(*p.T),a[:,2]])
 def grades(t):
  start=np.clip(t-50,0,s[-1]-100)
  return np.array([np.interp(start,s,h)-np.interp(start+100,s,h) for h in hs])
 g=grades(s);r['pitch']=cs(g[2]);r['compare']=cs(g[:2].T)
 r['s']=cs(s);r['arc']=cs(chain(a))
 t=np.r_[np.arange(0,s[-1],20),s[-1]]
 for x in t:
  l=np.clip(x-50,0,s[-1]-100)
  gg=grades(x)
  tr.writerow([name,src,*cs(np.r_[x,l,l+100,[np.interp(x,s,h) for h in hs],gg,np.degrees(np.arctan(gg/100))])])
 start=np.arange(0,s[-1]-100,2)
 gg=grades(start+50);j=np.argmax(gg[2])
 r['peak']=float(start[j]);r['peakGrade']=round(gg[2,j],1)
 ts.writerow([name,src,r['length'],r['model'],r['drop'],r['modelDrop'],int(start[j]),int(start[j])+100,*cs(gg[[2,0,1],j]),round(np.degrees(np.arctan(gg[2,j]/100)),1)])
ls=table('transects','索道 设备 依据 进度% 水平距离m 下方 临近左侧 临近右侧 地形A海拔m 地形B海拔m')
for r in data['lifts']:
 r.update(specs[r['name']])
 a,b=np.array(r['points']);L=np.linalg.norm(b-a);d=(b-a)/L
 normal=np.array([d[1],-d[0]])
 r['views']=[]
 for i in range(201):
  q=a+(b-a)*i/200+normal*2.4
  point=Point(q)
  sides=[[],[]];under=[]
  for road,name,width,src in roads:
   dist=road.distance(point)
   if dist>240:continue
   nearest=np.array(road.interpolate(road.project(point)).coords[0])-q
   if dist<=width/2:
    under.append((dist,name))
   elif abs(nearest@normal)>dist*.52:
    sides[int(nearest@normal>0)].append((dist,name))
  names=[min(row)[1]+' '+str(round(min(row)[0]))+'m' if row else '' for row in sides]
  bottom=' / '.join(n for v,n in sorted(under)[:2]) or ('山脚雪滩' if np.linalg.norm(q)<190 else '林间索廊')
  r['views'].append([bottom,*names])
  ls.writerow([r['name'],str(r['seats'])+('人吊椅' if r['chair'] else '人吊厢'),r['osm'] or r['status'],i*.5,round(L*i/200),bottom,*names,round(dem(*q)),round(alt(*q))])
 print(r['name'],[v for v in r['views'][40:200:60]])
out('assets/analysis.json',data)
