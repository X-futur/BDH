from huts import *
terrain();tracks();lifts();village();hall();accessories();parking();build()
nt,bg=daylight()
tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ')
grad=nt.nodes.new('ShaderNodeValToRGB')
grad.color_ramp.elements[0].color=(.81,.90,1,1)
grad.color_ramp.elements[1].color=(.057,.26,.64,1)
grad.color_ramp.elements[1].position=.48
nt.links.new(tc.outputs['Normal'],sp.inputs[0])
mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=-1
nt.links.new(sp.outputs[2],mul.inputs[0]);nt.links.new(mul.outputs[0],grad.inputs[0]);nt.links.new(grad.outputs[0],bg.inputs[0])
bg.inputs['Strength'].default_value=1.12
def at(r,j,alt=1.7):
 p=V(data['trails'][r]['points'][j])
 return (*p[:2],p.z+alt)
def ride(i,t):
 r=data['lifts'][i];a=r['span'];p=V(a[round(t*(len(a)-1))])
 ang=r['bearing'];p+=unit(ang)*2.4-Z*1.78
 return tuple(p)
views=[('Panorama',(-2700,5480,3610),(330,-435,704),36),
 ('Village',(10,70,534.6),(0,170,541),27),
 ('Rime',at(1,111,2.4),at(1,122,6),27),
 ('Summit',at(0,92,3),at(0,103,4),25),
 ('Gondola',(-54,64,535),(-90,3,543),31),
 ('Hotels',(-335,-434,844),(-191,302,538),30),('Chair',ride(2,.43),V(ride(2,.49))-Z*23,23),('D9',at(21,94,2.1),at(21,107,6),25)]
views.extend([('M3',(73,107,535.1),(106,94,535),23),('Peets',(3298,-601,h(3298,-601)+2.2),(3298,-627,1395),26),('D15',at(27,42),at(27,50,3),25),('H18',at(0,436),at(0,446,4),25)])
def bumpy(i,up,side=0):
 p=V(data['trails'][37]['highPath'][i])
 d=V(data['trails'][37]['highPath'][i+3])-p
 return tuple(p+d.cross(Z).normalized()*side+Z*up)
views.extend([('Moguls',bumpy(480,1.83),bumpy(544,.45),25),
 ('Snowfield',bumpy(525,12,12),bumpy(608,.1),31),
 ('Powder',at(17,73,2.25),at(17,82,1.3),26)])
cams=[camera(*v) for v in views]
sc.camera=cams[0]
for i,cam in enumerate(cams):
 marker=sc.timeline_markers.new(cam.name,frame=1+i*40);marker.camera=cam
sc.camera=cams[0]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.clip_end=40000;s.clip_start=.3
  s.region_3d.view_perspective='CAMERA';s.region_3d.view_distance=5200
  s.region_3d.view_location=(0,0,670);s.overlay.show_overlays=False
  s.shading.color_type='MATERIAL';s.shading.light='STUDIO'
sc.render.resolution_x=2400;sc.render.resolution_y=1350;sc.render.resolution_percentage=100
sc['notes']='北大湖 • 49 条/段示意线，15 条索线。1 m / unit；XY 东北，Z 海拔近似值。非测绘。详见 README。'
sc['coordinates']='WGS84 approx 126.6145134 E 43.4167695 N'
sc['elevation']='Mapzen | AWS Terrain Tiles. Generated surface, not a navigation map.'
sc['source']='https://www.beidahu.com/about/6.html | https://66ski.com/5/bdhbk3.html'
sc.frame_end=600
sc.cycles.samples=18
sc['OSM']='© OpenStreetMap contributors / ODbL • OpenSnowMap via Xionia 2026-09-30. New UU, A are illustrative.'
Path('assets/tour.json').write_text(json.dumps(data,ensure_ascii=False))
if 'export' in sys.argv:
 bpy.ops.export_scene.gltf(filepath=str(root/'Beidahu.glb'),export_format='GLB',export_extras=True,export_texcoords=True,export_animations=False,export_cameras=False)
forest();detail()
with bpy.data.libraries.load(str(root/'assets/Carpets.blend'),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if n.startswith('09 ')]
sc.collection.children.link(dst.collections[0])
sc.frame_set(481)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Beidahu-Terrain.blend'),compress=True)
print('SAVED',len(sc.objects),flush=True)
for i,cam in enumerate(cams):
 sc.frame_set(1+i*40);sc.camera=cam
 if i in [10,11,12,13,14]:render(cam.name+'.png',1600,900,7)
