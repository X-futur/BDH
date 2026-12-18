from botany import *
C=group('LOD')
for k in range(3):
 t=tree(k,k+45,False)
 ob=t.build('Pine'+str(k),C)
 print(k,len(t.f))
bpy.ops.export_scene.gltf(filepath=str(root/'assets/near.glb'),export_format='GLB',export_animations=False)
