from resort import *
amenities=group('10  顶门小木屋 · 观景台 · 卫生间')
espresso=mat('胡桃木','4b3027')
paint=mat('香草奶白','fff1d8')
navy=mat('指示蓝','005ca2')
amber=mat('火光','ffb85f',emit=1.25)
spots=[
 dict(name='Peet’s 山顶店',x=3298,y=-627,kind='cafe',desc='南楼山 · 示意店，山顶店址未核实',off=25),
 dict(name='顶门小木屋',x=-796,y=-1964,kind='cafe',desc='G 索上站 · % Arabica',off=26),
 dict(name='顶门小木屋',x=-784,y=-1957,kind='wc',desc='G 索上站 · 导览图标示',off=9),
 dict(name='观景台',x=2240,y=-960,kind='wc',desc='D 索上站 · 新导览图标示，开放待核',off=12),
 dict(name='滑雪服务中心',x=0,y=140,kind='wc',desc='奥体中心 · 一至三层，入口示意',off=9),
 dict(name='北美时光',x=-651,y=527,kind='wc',desc='H 索下站附近 · 攻略参考',off=10)]
# Fronts are north-facing on the peaks; turn around at the base.
def site(s):
 x,y=s['x'],s['y'];return x,y,h(x,y)
def build():
 for s in spots:
  x,y,z=site(s)
  south=y>0
  a=0 if south else pi
  s['view']=[x,y+(-1 if south else 1)*s['off'],0 if south else pi]
  g=Geo((x,y,z),a)
  if s['kind']=='wc':
   for t in (-1,1):
    g.box(iron,t*.97,0,.72,.105,.105,3.6)
    g.box(gold,t*.97,0,.42,.19,.19,1.18)
   g.box(navy,0,0,2.27,2.9,.18,1.12)
   for side in [1,-1]:plaque(g,'WC  卫生间',0,-side*.106,2.27,2.84,1.04,'#00599B',side)
   g.build('WC · '+s['name'],amenities)
   if x!=2240:continue
   g=Geo((x+2,y-7,z),a)
   g.box(stone,0,0,-3,15,10,6.5)
   for i in range(30):g.box(wood2,-7.25+i*.5,0,.32,.48,10,.14)
   for t in [-1,1]:
    for i in range(-5,6):g.box(wood,7.33*t,i,.95,.11,.13,1.24)
    g.box(wood,7.33*t,0,1.57,.15,10.2,.13)
   g.box(wood,0,1.65,1.86,7.3,4.3,3.2)
   g.box(roof,0,1.65,3.55,8.6,5.1,.37)
   g.box(snow,0,1.65,3.83,8.7,5.2,.24)
   for t in [-1,1]:g.box(iron,1.6*t,-.56,1.54,1.19,.16,2.4)
   plaque(g,'观景台   WC',0,-.66,3.04,5.6,.68)
   g.build('观景台 · 休息站',amenities)
   data['walls'].append([x+2,y-8.65,7.3,4.3,0])
   continue
  peet=x>0
  # Clad stone base, curtain glazing, deep snow eaves and a furnished terrace.
  g.box(stone,0,-2,-4.12,21,16,9.15)
  for i in range(52):g.box(wood2,-10.2+i*.4,-2,.495,.385,16,.12)
  g.box(espresso if peet else paint,0,0,2.65,18,10,4.35)
  for i in range(11):
   X=(i-5)*1.54
   g.box(iron,X,-5.08,2.36,1.51,.19,3.48)
   g.box(glass if i%3 else window[1],X,-5.19,2.36,1.39,.048,3.32)
   g.box(amber,X,-5.22,3.93,1.38,.05,.055)
   if i in (5,6):
    g.box(steel,X-.52,-5.28,1.72,.04,.07,.77)
   else:
    g.box(wood,X,-5.23,1.04,1.48,.11,.15)
   g.box(wood if peet else paint,X-.765,-5.18,2.45,.106,.22,3.8)
  pitched(g,18,10,4.92,.40)
  for i in [-1,1]:
   for j in range(16):g.box(wood2 if peet else beige,i*9,j*.62-4.62,2.6,.21,.56,4.41)
   for j in range(5):g.box(wood,i*(3+1.85*j),-9.78,1.08,.125,.125,1.24)
   g.box(wood,i*6.63,-9.78,1.69,7.52,.16,.15)
   g.box(snow,i*6.63,-9.78,1.79,7.56,.16,.08)
   for j in [4.1,7.5]:
    X=i*j
    g.tube(steel,(X,-7.6,.55),(X,-7.6,1.42),.056)
    g.tube(wood,(X,-7.6,1.42),(X,-7.6,1.49),.57,n=24)
    for t in [-1,1]:
     g.box(wood2,X+t*.88,-7.6,.94,.48,.5,.13)
     g.box(wood,X+t*1.08,-7.6,1.04,.11,.48,.98)
     g.tube(paint,(X+t*.28,-7.55,1.49),(X+t*.28,-7.55,1.65),.054,.067,12)
  g.box(espresso if peet else paint,0,-6.17,4.27,13.3,.42,1.06)
  plaque(g,"PEET'S  COFFEE" if peet else '% Arabica    顶门小木屋',0,-6.405,4.27,12.8,.99,'#402720' if peet else '#192f3b')
  for i in range(4):g.box(stone,0,-10.18-i*.44,.34-i*.15,5.4,.48,.35)
  for t in [-1,1]:
   g.box(wood,t*8,-5.6,2.58,.31,.35,4.14)
   g.box(amber,t*7.74,-5.7,3.54,.28,.31,.54)
  o=g.build(s['name'],amenities)
  o['说明']=s['desc']
  data['walls'].append([x,y,18,10,a])
 data['poi']=spots
