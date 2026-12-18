import bpy,sys,math,random,json,os
from math import sin,cos,pi,tau,sqrt,atan2
from pathlib import Path
import numpy as np
from mathutils import Vector as V,Matrix
from array import array
from collections import defaultdict
root=Path(__file__).parent.resolve()
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.max_bounces=3
sc.cycles.transparent_max_bounces=16
sc.cycles.use_denoising=True
sc.render.threads_mode='FIXED'
sc.render.threads=10
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def group(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
def obj(name,data,c):
 o=bpy.data.objects.new(name,data);c.objects.link(o);return o
def rgb(s):return tuple((c/255)**2.2 for c in bytes.fromhex(s))+(1.,)
def mat(name,col,met=0,rough=.72,file=None,alpha=False,emit=0,bump=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(col)
 nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 for k,v in [('Base Color',m.diffuse_color),('Metallic',met),('Roughness',rough),('Emission Strength',emit),('Emission Color',m.diffuse_color)]:b.inputs[k].default_value=v
 if file:
  t=nt.nodes.new('ShaderNodeTexImage');t.location=(-480,220);t.image=bpy.data.images.load(str(root/'assets'/file),check_existing=True)
  if not t.image.packed_file:t.image.pack()
  nt.links.new(t.outputs[0],b.inputs['Base Color'])
  if emit:nt.links.new(t.outputs[0],b.inputs['Emission Color'])
  if alpha:
   nt.links.new(t.outputs[1],b.inputs['Alpha']);m.surface_render_method='DITHERED'
  if bump:
   a=nt.nodes.new('ShaderNodeBump');a.location=(-230,-210);a.inputs['Strength'].default_value=.42;a.inputs['Distance'].default_value=bump
   nt.links.new(t.outputs[0],a.inputs['Height']);nt.links.new(a.outputs[0],b.inputs['Normal'])
 return m
Z=V((0,0,1))
def unit(a):return V((cos(a),sin(a),0))
class Geo:
 def __init__(self,pos=(0,0,0),a=0):
  self.v=[];self.f=[];self.mats={};self.idx=[];self.sm=[];self.uv=[];self.pos=V(pos);self.rot=Matrix.Rotation(a,3,'Z')
 def add(self,pts):
  i=len(self.v);self.v.extend(tuple(self.rot@V(p)+self.pos) for p in pts);return i
 def face(self,m,ids,sm=False,uv=None):
  self.f.append(ids);self.idx.append(self.mats.setdefault(m,len(self.mats)));self.sm.append(sm)
  if uv is None:uv=[(0,0),(1,0),(1,1),(0,1)][:len(ids)] if len(ids)<=4 else [(0,0)]*len(ids)
  self.uv.extend(uv)
 def quad(self,m,pts,uv=None):
  i=self.add(pts);self.face(m,tuple(range(i,i+len(pts))),False,uv)
 def box(self,m,x,y,z,w,d,h,a=0,tilt=0):
  axes=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(tilt,3,'X')
  p=V((x,y,z));i=self.add([p+axes@V((dx*w*.5,dy*d*.5,dz*h*.5)) for dz in [-1,1] for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
  for q in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face(m,tuple(i+j for j in q))
 def tube(self,m,p,q,r,s=None,n=7):
  p,q=V(p),V(q);d=(q-p).normalized();u=d.orthogonal().normalized();v=d.cross(u)
  if s is None:s=r
  ring=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
  i=self.add([p+b*r for b in ring]+[q+b*s for b in ring])
  for j in range(n):
   l=i+j;k=i+(j+1)%n
   self.face(m,(l,k,k+n,l+n),True,[(j/n,0),((j+1)/n,0),((j+1)/n,1),(j/n,1)])
  if n>5:self.face(m,tuple(range(i+n,i+2*n)))
 def build(self,name,c,uv=True):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f)
  for m in self.mats:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.asarray(self.idx,'i'))
  me.polygons.foreach_set('use_smooth',np.asarray(self.sm,bool))
  if uv:me.uv_layers.new().data.foreach_set('uv',np.array(self.uv,'f').ravel())
  me.update()
  return obj(name,me,c)
def look(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,pos,target,lens=32):
 o=obj(name,bpy.data.cameras.new(name),sc.collection);o.location=pos;look(o,target)
 o.data.lens=lens;o.data.clip_end=40000;o.data.clip_start=.12;sc.camera=o;return o
def daylight():
 w=sc.world=bpy.data.worlds.new('Winter • continental blue')
 w.use_nodes=True;nt=w.node_tree;b=nt.nodes.get('Background')
 b.inputs['Color'].default_value=(.60,.78,1,1);b.inputs['Strength'].default_value=.82
 sun=obj('13:20 暖冬斜阳',bpy.data.lights.new('Ridge','SUN'),sc.collection)
 sun.location=(-680,-450,610);sun.data.angle=.043;sun.data.energy=3.8;sun.data.color=(1,.88,.74);look(sun,(0,0,0))
 return nt,b
def render(file,w,h,s=5):
 sc.render.filepath=str(root/file)
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100;sc.cycles.samples=s
 bpy.ops.render.render(write_still=True)
