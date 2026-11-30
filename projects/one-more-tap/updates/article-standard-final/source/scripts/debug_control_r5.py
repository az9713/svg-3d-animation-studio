import bpy,math
from mathutils import Vector
for f in [1,24,33,154,280,338,344,384]:
 bpy.context.scene.frame_set(f);bpy.context.view_layer.update();h=bpy.data.objects['JO glove-1'];c=bpy.data.objects['JO forearm-1 endpoint control'];r=bpy.data.objects['JO anatomical deformation'].pose.bones['forearm-1'];axis=c.rotation_euler.to_matrix()@Vector((0,0,1));ln=2*c.scale.z-.6*c.scale.x;elbow=c.location-axis*ln/2;wrist=c.location+axis*ln/2;print(f,'CONTROL',tuple(elbow),tuple(wrist),'BONE',tuple(r.head),tuple(r.tail),'HAND',tuple(h.location),tuple(h.rotation_euler.to_matrix()@Vector((0,0,1))),flush=True)
