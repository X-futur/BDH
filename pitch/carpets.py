from resort import *
from pathlib import Path

# Approximate placement from the 2026/27 guide, not surveyed alignment.
layout=[
 (125,104,204,70),(107,102,197,63),(84,100,182,58),(158,103,255,61),
 (-21,18,-5,-88),(-4,-97,12,-214)]
beltgroup=group('09  魔毯区 · M1 至 M6')
blue=mat('湖蓝粉末涂层','00567c',.25,.33)
yellow=mat('边界 · 反光黄','ffbc32',.16,.44)
rubber=Image.new("RGB",(256,256),'#29383e')
draw=ImageDraw.Draw(rubber)
for i in range(0,256,8):
 draw.line((0,i,256,i),fill='#52626b',width=2)
for i in range(0,256,16):
 draw.line((i,0,i,255),fill='#19252f',width=2)
for i in [0,1]:
 draw.rectangle((0,i*240,256,i*240+4),fill='#192126')
draw.line([(90,156),(128,120),(166,156)],fill='#e6ac40',width=9)
rubber.save('assets/moving.png')
belt=mat('MovingBelt','35424b',file='moving.png',bump=.016)
paths_out=[]
for j,(x,y,X,Y) in enumerate(layout,1):
 name='M'+str(j)
 g=Geo()
 a=V((x,y,0));b=V((X,Y,0))
 d=(b-a).normalized();u=d.cross(Z);ang=atan2(u.y,u.x)
 pts=[]
 for i in range(round((b-a).length)+1):
  q=a.lerp(b,i/round((b-a).length))
  floor=max(h(q.x+u.x*s,q.y+u.y*s) for s in [-1.04,0,1.04])
  q.z=max(floor+.27,pts[-1].z if pts else 0)
  pts.append(q)
 arc=np.r_[0,np.linalg.norm(np.diff(np.array(pts),axis=0),axis=1).cumsum()]
 paths_out.append(dict(name=name,points=[list(p) for p in pts],arc=arc.tolist(),rate=.65,area='服务中心' if j<=4 else 'UU 索旁'))
 for i,(p,q) in enumerate(zip(pts,pts[1:])):
  def strip(m,left,right,up,uv=None):
   g.quad(m,[p+u*left+Z*up,p+u*right+Z*up,q+u*right+Z*up,q+u*left+Z*up],uv)
  v,w=arc[i]/1.8,arc[i+1]/1.8
  strip(belt,-.615,.615,0,[(0,v),(1,v),(1,w),(0,w)])
  for s in [-1,1]:
   for m,c0,c1,offset in [(yellow,.615,.698,.01),(steel,.698,.94,.022),(blue,.94,1.1,.04)]:
    strip(m,*sorted([s*c0,s*c1]),offset)
   f=p+s*u*1.1;t=q+s*u*1.1
   g.quad(blue,[f+.04*Z,t+.04*Z,t-Z*1.5,f-Z*1.5])
   if i%4==0:
    g.tube(steel,f,f+Z*.88,.044)
    g.tube(red,f+Z*.61,f+Z*.88,.05)
   g.tube(blue,f+Z*.88,t+Z*.88,.044)
   if i%12==3:
    g.tube(steel,f-Z*.4+s*u*1.03,f+Z*2.58+s*u*1.03,.034)
    f+=s*u*1.03
    g.quad(red if s<0 else blue,[f+Z*1.35,f+Z*1.37+s*u*.38,f+Z*2.55+s*u*.38,f+Z*2.55])
 for sign,p in [(-1,pts[0]),(1,pts[-1])]:
  ramp=Geo(p,ang)
  ramp.box(steel,0,sign*.75,-.135,2.27,1.56,.25)
  ramp.box(yellow,0,sign*.17,.002,2.23,.20,.013)
  for s in [-1,1]:
   ramp.box(blue,s*1.25,0,1.42,.14,.18,3.43)
   ramp.box(gold,s*1.25,0,.44,.32,.34,1.1)
   ramp.box(light,s*1.25,0,2.23,.18,.2,.09)
  ramp.box(blue,0,0,2.93,3.53,.32,.77)
  ramp.box(snow,0,0,3.35,3.62,.43,.09)
  for side in [1,-1]:
   plaque(ramp,name+('   魔毯上行' if sign<0 else '   到站出口'),0,-side*.17,2.93,3.35,.65,'#005678',side)
  ramp.build(name+(' 入口' if sign<0 else ' 出口'),beltgroup)
 o=g.build(name+' · 传送带与扶栏',beltgroup)
 o['source']='26/27 导览图相对位置 · 非实测';o['model_length_m']=float(arc[-1])
 print(name,arc[-1],pts[-1].z-pts[0].z,flush=True)
Path('assets/carpets.json').write_text(json.dumps(paths_out,ensure_ascii=False))
bpy.ops.export_scene.gltf(filepath=str(root/'assets/Carpets.glb'),export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'assets/Carpets.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Beidahu.blend'))
with bpy.data.libraries.load(str(root/'assets/Carpets.blend'),link=False) as (a,b):
 b.collections=[n for n in a.collections if n.startswith('09 ')]
sc=bpy.context.scene
sc.collection.children.link(b.collections[0])
sc['magic_carpets']='M1-M6 • 2026/27 雪道导览图估位，非实测'
cam=bpy.data.objects.new('Magic Carpet',bpy.data.cameras.new('Magic Carpet'))
sc.collection.objects.link(cam)
cam.location=(73,107,h(73,107)+2.34)
look(cam,(106,94,535));cam.data.lens=23;cam.data.clip_end=30000
sc.frame_end=360
sc.timeline_markers.new('Magic Carpet',frame=321).camera=cam
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Beidahu-Explore.blend'),compress=True)
sc.frame_set(321);sc.camera=cam
sc.render.resolution_x=1440;sc.render.resolution_y=810;sc.cycles.samples=6
sc.render.filepath=str(root/'Magic-Carpet.png')
bpy.ops.render.render(write_still=True)
