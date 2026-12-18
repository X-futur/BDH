from mountain import *
from PIL import Image,ImageDraw,ImageFont
import random
random.seed(439)
cable=group('05  索道 · 支架与轮组')
cabins=group('06  运载 · 吊厢和吊椅')
lodge=group('07  度假村 · 酒店与雪具中心')
sports=group('08  营地 · 雪具与防护设施')
steel=mat('拉丝铝','8894a0',.68,.36)
iron=mat('炭黑钢','222936',.53,.38)
red=mat('朱红 · 索塔','d32d26',.27,.38)
gold=mat('安全橙','ff8019',.17,.4)
white=mat('烤漆 · 象牙','f8faf4',.22,.34)
roof=mat('板岩瓦','394453',.25,.51)
snow=mat('雪顶','f2f6fc')
glass=mat('夹层蓝玻','345b78',.52,.17)
light=mat('晨光 · 灯带','ffe1a3',emit=2)
def plaque(g,text,x,y,z,w,hh,bg='#005493',flip=1):
 key=text.replace(' ','_').replace('·','_')+str(flip)
 if key not in signs:
  W=1024;H=min(500,max(110,int(W*hh/w)))
  a=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(a)
  f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',min(int(H*.68),int(W*.93/(len(text)*(.98 if not text.isascii() else .61)))))
  d.text((W/2,H/2-3),text,font=f,fill='#fffafa',anchor='mm',stroke_width=1)
  fn=f'sign{len(signs)}.png';a.save('assets/'+fn)
  signs[key]=mat('导视 '+key,'ffffff',file=fn,emit=.23)
 g.quad(signs[key],[(x+flip*i*w/2,y,z+j*hh/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
signs={}
def vehicle(chair,col,seats):
 g=Geo()
 g.tube(iron,(-.12,0,.08),(.12,0,.08),.115)
 g.tube(steel,(0,0,0),(.39,0,-.48),.053)
 g.tube(steel,(.39,0,-.48),(.09,0,-1.04),.054)
 if chair:
  w=seats*.295
  for i in (-1,1):
   g.tube(steel,(.09,0,-1.04),(i*w,0,-1.44),.045)
   g.tube(iron,(i*w,0,-1.44),(i*w,.28,-2.72),.055)
   g.tube(iron,(i*w,0,-1.74),(i*w,-.53,-2.33),.04)
  g.tube(steel,(-w,-.53,-2.33),(w,-.53,-2.33),.04)
  for i in range(seats):
   x=(i-(seats-1)/2)*.59
   g.tube(steel,(x+.24,-.53,-2.33),(x+.24,-.66,-3.09),.018)
   g.tube(iron,(x-.13,-.66,-3.09),(x+.24,-.66,-3.09),.024)
   g.box(col,x,0,-2.74,.58,.64,.12)
   g.box(iron,x,.27,-2.39,.58,.14,.66,0,-.08)
 else:
  def ring(z,b):
   if seats==6:b*=.92
   return [V((b*x,b*y,z)) for x,y in [(-.78,-.87),(.78,-.87),(1.12,-.56),(1.12,.56),(.78,.87),(-.78,.87),(-1.12,.56),(-1.12,-.56)]]
  a=ring(-3.30,.78)
  g.quad(iron,a[::-1])
  for z,b,m in [(-3.17,.94,iron),(-2.93,1,col),(-2.73,1,white),(-1.45,1,glass),(-1.27,.94,iron),(-1.11,.8,col)]:
   n=ring(z,b)
   for i in range(8):
    g.quad(m,[a[i-1],a[i],n[i],n[i-1]])
    if m==glass:g.tube(iron,a[i],n[i],.036,n=5)
   a=n
  g.quad(white,a)
  for s in [-1,1]:
   g.box(iron,0,.882*s,-2.18,.035,.048,1.84)
   g.box(steel,0,.88*s,-2.55,1.62,.05,.048)
   g.box(iron,1.12*s,0,-3.01,.27,.81,.11)
 return g
def lifts():
 proto={}
 for r in data['lifts']:
  name=r['name'];g=Geo()
  a,b=[V((*p,0)) for p in r['points']]
  d=(b-a).normalized();u=d.cross(Z);ang=atan2(u.y,u.x)
  n=16 if name=='大G' else round((a-b).length/96)+1
  cablepoints=[];towers=[]
  for i in range(n+1):
   p=a.lerp(b,i/n);p.z=h(p.x,p.y)
   hh=(5.3 if i==0 or i==n else 16.8+1.6*sin(2.83*i))
   towers.append(p+Z*hh)
  for i,(pa,pb) in enumerate(zip(towers,towers[1:])):
   for j in range(1,12):
    q=pa.lerp(pb,j/12)
    gap=h(q.x,q.y)+6.8+1.75*sin(pi*j/12)-q.z
    if gap>0:
     if i:pa.z+=gap*1.25
     if i+1<n:pb.z+=gap*1.25
  for i,p in enumerate(towers):
   ground=h(p.x,p.y)
   if i in [0,n]:
    station=Geo((p.x,p.y,ground),ang+pi*(i==0))
    for s in [-1,1]:
     station.box(steel,s*4,0,2.7,.48,12,5.4)
     station.box(glass,s*4,0,3.21,.62,10.6,2.45)
     for k in range(-4,6,2):station.box(iron,s*4,k,3.2,.68,.08,2.5)
    station.box(iron,0,0,5.64,9.2,18,1.3)
    station.box(white,0,0,6.39,9.35,18.4,1.2)
    station.box(red,0,0,5.83,9.4,18.45,.27)
    station.box(snow,0,0,7.05,9.48,18.53,.22)
    plaque(station,name+' 索   北大湖',0,-9.26,6.43,5,1.05)
    plaque(station,name+'  BEIDAHU',0,9.26,6.43,5,1.05,flip=-1)
    station.build(name+(' 上站' if i else ' 下站'),cable)
    continue
   p0=V((p.x,p.y,ground))
   g.tube(steel,p0-2*Z,p0+Z*1.5,1,.86,10)
   g.tube(red,p0,p-.47*Z,.64,.39,12)
   g.tube(gold,p0,p0+Z*2.55,.74,n=10)
   g.tube(iron,p-u*3.3-Z*.48,p+u*3.3-Z*.48,.23,n=8)
   for s in [-1,1]:
    g.tube(steel,p-3*Z,p+s*2.67*u-.5*Z,.11)
    for dj in [-.84,-.28,.28,.84]:
     q=p+s*2.4*u+dj*d-.19*Z
     g.tube(iron,q-u*.13,q+u*.13,.235,n=9)
     g.tube(steel,q-u*.15,q+u*.15,.146,n=8)
  for i,(pa,pb) in enumerate(zip(towers,towers[1:])):
   for j in range(10):
    q=pa.lerp(pb,j*.1)-Z*1.7*sin(pi*j*.1)
    cablepoints.append(q)
  cablepoints.append(towers[-1])
  r['span']=[list(p) for p in cablepoints]
  r['bearing']=ang
  r['distance']=np.r_[0,np.linalg.norm(np.diff(r['span'],axis=0),axis=1).cumsum()].round(3).tolist()
  for s in [-1,1]:
   line=[p+u*(2.4*s) for p in cablepoints]
   for pa,pb in zip(line,line[1:]):g.tube(iron,pa,pb,.052,n=5)
   k=(r['chair'],r['seats'],name in ['G','A','E'])
   for j in range(3 if s==1 else 7,len(line)-1,7):
    if k not in proto:
     o=vehicle(r['chair'],gold if k[2] else red,r['seats']).build('Cabin '+name,cabins)
     proto[k]=o.data
    else:o=obj('Cabin '+name,proto[k],cabins)
    o.location=line[j];o.rotation_euler.z=ang+(pi if s>0 else 0)
    o['line']=name;o['dir']=s;o['phase']=j/(len(line)-1)
  o=g.build(name+' 索 · 钢缆与轮组',cable,False);o['length_m']=r['length'];o['rise_m']=r['drop']
  o['Seats']=r['seats'];o['Type']='吊椅' if r['chair'] else '吊厢';o['Source']=r['osm'] or '示意'
  o['Status']=r['status']
 print('Carriers',len(cabins.objects),flush=True)
wood=mat('深烘木','65412c')
wood2=mat('白蜡木','a86a42')
beige=mat('砂岩','dcc7a6')
stone=mat('勒脚 · 石','77706a')
wall=mat('雪白灰泥','f9f1db')
grey=mat('岩灰墙','6f7983')
window=[glass,mat('幕墙反照','668caa',.45,.23),mat('落地窗','253444',.33,.2),mat('室内暖光','ffc780',emit=.55)]
def pitched(g,w,d,H,pitch=.34):
 a=math.atan(pitch)
 for s in [-1,1]:
  for k,m in [(0,wood),(.33,roof),(.54,snow)]:
   g.box(m,0,s*d*.25,H+d*.25*pitch+k,w+2.2,d*.5/cos(a)+2.2,.40 if not k else .22,0,-s*a)
  g.quad(wood2,[(s*w/2,-s*d*.5,H-.2),(s*w/2,s*d*.5,H-.2),(s*w/2,0,H+d*.5*pitch)])
def hotel(name,x,y,w,d,n,a,m,style=1):
 p=xyz(x,y)
 g=Geo(p,a)
 H=3.36*n+1.45
 g.box(stone,0,0,-4,w+.2,d+.3,14)
 g.box(m,0,0,H/2+1,w,d,H-2)
 bay=round(w/4)
 for s in (-1,1):
  for i in range(bay):
   X=w*((i+.5)/bay-.5)
   long=style==2 or i%4==1
   g.box(wood if long else beige,X-w/bay/2,s*(d/2+.14),H*.5,.33,.36,H)
   for j in range(n):
    z=3.26+j*3.36;Y=s*(d/2+.19)
    g.box(iron,X,Y,z,2.64,.24,2.59)
    g.box(random.choice(window if random.random()<.43 else window[:3]),X,Y+s*.145,z,2.42,.08,2.36)
    g.box(steel,X+.34,Y+s*.19,z,.066,.1,2.41)
    if long and j:
     g.box(roof,X,Y+s*.63,z-1.37,3.47,1.64,.19)
     g.box(wood,X,Y+s*1.39,z-.46,3.47,.09,.09)
     for t in range(-2,3):g.box(iron,X+t*.8,Y+s*1.39,z-.86,.05,.05,.88)
  for k in range(n):
   for i in [-1,1]:
    g.box(iron,s*(w/2+.1),i*d/5,3.24+k*3.36,.23,2.3,2.45)
    g.box(glass,s*(w/2+.225),i*d/5,3.24+k*3.36,.05,2.15,2.28)
 if style:pitched(g,w,d,H,.43 if style==1 else .18)
 else:
  g.box(roof,0,0,H,w+2.7,d+2,.7)
  g.box(snow,0,0,H+.49,w+2.8,d+2.2,.3)
 for i in [-1,1]:
  g.box(wood,i*5,-d*.5-4,1.75,.66,.66,7.4)
  g.box(steel,i*5,-d*.5-4,4.45,.7,.7,.43)
 g.box(wood,0,-d*.5-2,5.35,13.6,5.6,.88)
 g.box(snow,0,-d*.5-2,5.92,13.82,5.7,.28)
 plaque(g,name,0,-d*.5-4.85,5.3,10.4,1.13,'#304437' if not style else '#523728')
 o=g.build(name,lodge)
 o['facade']='照片参照 · 建筑体量估算'
 data.setdefault('walls',[]).append([*p[:2],w,d,a])
def village():
 for row in [('Club Med',347,523,89,18,5,-.18,beige),('Club Med A',355,535,68,20,5,-1.04,wall),('Club Med B',331,529,63,19,5,.93,wall),('百万石 · 英迪格',327,547,58,22,7,-.65,wood2,2),('假日酒店',265,536,81,22,10,1.06,grey,0),('Holiday Inn',274,530,75,22,8,-.42,wall,0),('北美时光',253,498,98,19,8,-.54,beige,2),('北美时光 B',240,497,58,20,7,.86,wall,0),('北美时光 C',230,486,71,17,8,-.39,beige,0),('山湖居',175,444,84,21,8,-.29,wood2),('山湖居 2',193,451,83,20,8,-.5,beige),('乐湖居',212,463,80,21,8,-.52,wood2),('雪湖居',203,443,90,21,7,-.55,wall),('星空营',286,470,91,19,5,-.93,wood2),('星空营东',301,478,86,18,5,-.82,beige),('星空营西',280,450,79,22,5,-.62,wood2)]:
  hotel(*row)
def hall():
 for x,y,angle,w in [(0,165,0,88),(-58,177,-.57,46),(58,177,.57,46),(-91,204,-.95,47),(91,204,.95,47)]:
  H=h(x,y);g=Geo((x,y,H),angle)
  g.box(stone,0,0,-4,w,36,13)
  g.box(wood2,0,0,8,w,35,13)
  pitched(g,w,36,14,.36)
  n=round(w/3.8)
  for i in range(n):
   X=w*((i+.5)/n-.5)
   for s in [-1,1]:
    g.box(iron,X,s*17.6,3,3.65,.4,6)
    g.box(window[1 if i%4 else 2],X,s*17.84,3.18,3.47,.18,5.67)
    g.box(steel,X,s*17.95,3.22,.076,.09,5.58)
    g.box(steel,X,s*17.96,3.66,3.61,.09,.073)
    g.box(wood,X,s*17.69,10,3.36,.5,4.98)
    g.box(glass,X,s*18,10,3.13,.18,4.67)
    g.box(wood,X,s*18.14,10,.13,.13,4.82)
    if i%2==0:
     g.box(wood,X,s*20.6,3.4,.42,.46,8)
     g.box(stone,X,s*20.6,.78,.82,.86,2.6)
     g.box(light,X,s*20.6,5.72,.52,.6,.55)
  g.box(wood,0,-19.8,6.73,w+1,6,.61)
  g.box(snow,0,-19.8,7.15,w+1.2,6.13,.24)
  g.box(light,0,-22.88,6.63,w+.94,.11,.07)
  for t in [-1,1]:
   g.box(wood,t*w*.32,0,17,5,12,7)
   g.box(snow,t*w*.32,0,20.53,5.6,13,.24)
  if x==0:
   g.box(wood,0,-18.12,10.26,42,.77,5.43)
   plaque(g,'北大湖滑雪度假区',0,-18.55,10.96,32,3.21,'#463021')
   plaque(g,'BEIDAHU   SKI   RESORT',0,-18.56,8.86,20,1.59,'#463021')
  g.build('奥体中心 · '+str(x),lodge)
  data['walls'].append([x,y,w,36,angle])
 for x in range(-65,67,13):
  if abs(x)<12:continue
  y=129+abs(x)*.06;g=Geo((x,y,h(x,y)))
  for X in [-2,2]:
   for s in [-1,1]:g.tube(iron,(X,s*.66,-.1),(X,0,1.28),.044)
  g.tube(steel,(-2,0,1.22),(2,0,1.22),.047)
  for j in range(9):
   col=random.choice([red,steel,gold,iron]);X=-1.65+.4*j
   for off in [-.08,.08]:
    g.box(col,X+off,-.16,.87,.135,.034,1.78,0,-.23)
    g.box(iron,X+off,-.2,.83,.134,.12,.28,0,-.23)
    g.box(white,X+off,.01,1.51,.137,.04,.08,0,-.23)
  g.build('雪具中心 · 雪板架',sports)
def accessories():
 clothes=[red,gold,mat('冲锋衣 · 蓝','166ee8'),mat('青柠','c2de48'),mat('薄荷','00ae9e'),iron,white]
 for t in [0,1,2,10,12,21,26,27,37,48]:
  r=data['trails'][t];pts=[V(p) for p in r['points']];g=Geo()
  for j in range(1,len(pts)-1,5):
   p=pts[j];d=(pts[j+1]-p);d.z=0;d.normalize();u=d.cross(Z)
   for side in [-1,1]:
    width=r['half'][round((len(r['half'])-1)*r['s'][j]/r['s'][-1])]
    if width<4:continue
    q=p+u*side*(width-.35)
    q.z=p.z+.20
    g.tube(red,q-Z*.35,q+Z*2,.049,n=5)
    g.tube(white,q+Z*1.35,q+Z*1.8,.055,n=5)
    if j%50==1 and side>0:
     g.tube(iron,q+Z*2,q+Z*3,.09,n=6)
     g.tube(steel,q+Z*2.7,q+Z*3.3-u,.5,.43,12)
     g.tube(iron,q+Z*3.3-u,q+Z*3.33-u*1.05,.4,n=12)
     g.box(gold,q.x,q.y,q.z+.75,.92,.87,1.65)
    if j%25==1 and side<0:
     a=atan2(u.y,u.x)
     sign=Geo(q,a)
     sign.box(iron,0,0,2.46,3.88,.105,.93)
     plaque(sign,r['name'],0,-.06,2.46,3.8,.86,'#117353' if r['grade']==1 else '#005fa8')
     plaque(sign,r['name'],0,.06,2.46,3.8,.86,'#117353' if r['grade']==1 else '#005fa8',-1)
     sign.build('引导 · '+r['name'],sports)
  g.build('雪炮与标志杆 '+r['name'],sports,False)
 for x in [-72,-49,60,97]:
  g=Geo()
  for i in range(20):
   y=34+3*i
   g.tube(red,(x,y,532.5),(x,y,534.19),.042)
  for j in range(12):
   g.tube(red,(x,34,532.84+j*.11),(x,91,532.84+j*.11),.012,n=4)
  for j in range(285):
   g.tube(red,(x,34+j*.2,532.81),(x,34+j*.2,534.11),.009,n=4)
  g.build('雪滩 · 编织网',sports,False)
 allpaths=[np.array(r['points'])[:,:2] for r in data['trails']]
 lines=np.vstack([p[:-1] for p in allpaths])
 delta=np.vstack([np.diff(p,axis=0) for p in allpaths])
 ll=(delta*delta).sum(1).clip(1e-7)
 people=[]
 def safe(x,y):
  a=np.array([x,y])-lines
  t=np.clip((a*delta).sum(1)/ll,0,1)
  return np.min(((a-delta*t[:,None])**2).sum(1))>4.2**2 and all((x-u)**2+(y-v)**2>4 for u,v in people)
 for k in range(7):
  g=Geo()
  for side in [-1,1]:
   x=.17*side
   g.box(iron,x,0,.055,.106,1.68,.051)
   g.box(clothes[(k+2)%7],x,-.867,.087,.105,.16,.042,0,-.42)
   g.box(iron,x,-.04,.16,.145,.32,.2)
   g.tube(iron,(x,0,.22),(x,-.11,.56),.085,.105)
   g.tube(iron,(x,-.11,.56),(x*.61,.04,.92),.10,.119)
   g.tube(clothes[k],(.17*side,-.05,1.28),(.29*side,.02,1.04),.103,.074)
   g.tube(clothes[k],(.29*side,.02,1.04),(.39*side,-.29,1.03),.078,.06)
   g.tube(steel,(.39*side,-.29,1.09),(.55*side,.48,.08),.015,n=5)
  g.tube(clothes[k],(0,.06,.8),(0,-.08,1.29),.225,.245,10)
  g.tube(iron,(0,-.08,1.31),(0,-.12,1.65),.135,.149,12)
  g.tube(white if k%2 else roof,(0,-.12,1.55),(0,-.12,1.705),.168,.107,12)
  g.box(gold if k%3 else glass,0,-.25,1.53,.26,.091,.102)
  who=g.build('雪友 '+str(k),sports,False)
  for j in range(29):
   o=who if not j else obj('Skier',who.data,sports)
   for trial in range(150):
    if j<19:
     x=random.uniform(-75,75);y=random.uniform(45,126)
     if abs(x)<6 or min(abs(x-v) for v in (-72,-49,60,97))<1.6:continue
     zz=h(x,y)
    else:
     r=random.choice([0,1,2,10,12,27,21,26,39,24])
     t=random.randrange(4,len(data['trails'][r]['points'])-4)
     p=allpaths[r];d=p[t+1]-p[t-1]
     row=data['trails'][r]
     w=2*row['half'][round((len(row['half'])-1)*row['s'][t]/row['s'][-1])]
     if w<12:continue
     off=random.choice([-1,1])*random.uniform(4.4,w*.40)
     x,y=p[t]+np.array([-d[1],d[0]])*off/np.linalg.norm(d)
     zz=data['trails'][r]['points'][t][2]+.12
    if safe(x,y):break
   else:raise ValueError('No clear placement')
   people.append((x,y))
   o.location=(x,y,zz)
   o.rotation_euler.z=random.random()*tau
 for i in range(3):g=Geo((0,144-i*.53,532.76));g.box(stone,0,0,.10*(3-i),47,1,.2*(3-i));g.build('入口踏步',lodge)
def parking():
 for cx,cy,W,D in [(307,552,96,68),(285,507,131,87),(251,469,70,38)]:
  p=xyz(cx,cy)
  g=Geo()
  for i in range(-W//8,W//8):
   for j in range(-D//8,D//8):
    u=p.x+4*i;v=p.y+4*j
    g.quad(stone,[(x,y,h(x,y)+.14) for x,y in [(u,v),(u+4,v),(u+4,v+4),(u,v+4)]])
  for i in range(-W//6+1,W//6):
   for j in range(-D//20+1,D//20):
    if random.random()<.25:continue
    x=p.x+i*3;y=p.y+j*10;z=h(x,y)
    m=random.choice([white,steel,red,iron,grey])
    g.box(m,x,y,z+.63,1.9,4.56,1.05)
    g.box(glass,x,y,z+1.22,1.76,2.81,.71)
    g.box(m,x,y,z+1.63,1.79,2.73,.16)
    for s in [-1,1]:g.box(light,x+s*.61,y-2.29,z+.8,.36,.06,.12)
  g.build('接驳停车区',lodge,False)
