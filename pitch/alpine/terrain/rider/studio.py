import bpy, os, sys, math
from mathutils import Vector as V
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new("Ice")
scene.world.color=(.61,.69,.82)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def light(pos,energy,size,c):
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object;l.data.energy=energy;l.data.shape='DISK';l.data.size=size;l.data.color=c
    l.rotation_euler=(V((0,0,.8))-l.location).to_track_quat('-Z','Y').to_euler()
light((-2,-3,4.9),260,3,(1,.87,.78))
light((3,2,3.2),195,2,(.84,.88,1))
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.009))
bg=bpy.data.materials.new('Stage');bg.diffuse_color=(.49,.57,.7,1)
bpy.context.object.data.materials.append(bg)
bpy.ops.object.camera_add(location=(0,-9,2.02))
cam=bpy.context.object;scene.camera=cam
cam.rotation_euler=(V((0,0,.87))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=4.56
scene.render.resolution_x=2200;scene.render.resolution_y=1040
rig.data.pose_position='REST'
obs=[o for o in scene.objects if o.type=='MESH' and o.parent==rig]
for x,z in [(-1.29,0),(1.29,math.pi)]:
    for o in obs:
        j=o.copy();j.parent=None;j.modifiers.clear();j.location.x=x;j.rotation_euler.z=z
        scene.collection.objects.link(j)
rig.rotation_euler.z=-math.pi/2
scene.render.filepath=os.path.abspath('Mei-views.png')
bpy.ops.render.render(write_still=True)
