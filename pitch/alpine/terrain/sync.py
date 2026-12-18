from geo import *
from shapely.geometry import LineString, Point
a=json.load(open('assets/tour.json'))
lines=[(LineString(np.asarray(r['points'])[:,:2]),r) for r in a['trails']]
for lift in a['lifts']:
 p,q=np.array(lift['points']);d=q-p;d/=np.linalg.norm(d)
 u=np.array([d[1],-d[0]])
 result=[]
 for t in np.linspace(0,1,201):
  pt=p+(q-p)*t+u*2.4; here=Point(pt)
  sides=[[],[]];under=[]
  for line,r in lines:
   gap=line.distance(here)
   if gap>240:continue
   s=line.project(here)
   dx=np.array(line.interpolate(s).coords[0])-pt
   half=r['half'][round(s/line.length*(len(r['half'])-1))]
   if gap<=half:under.append((gap,r['name']))
   elif abs(dx@u)>gap*.52:sides[int(dx@u>0)].append((gap,r['name']))
  label=' / '.join(n for _,n in sorted(under)[:2]) or ('山脚雪滩' if np.linalg.norm(pt)<190 else '林间索廊')
  result.append([label,*[min(row)[1]+' '+str(round(min(row)[0]))+'m' if row else '' for row in sides]])
 lift['views']=result
Path('assets/ride.json').write_text(json.dumps(a,ensure_ascii=False,separators=(',',':')))
