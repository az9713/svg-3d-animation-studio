import bpy,json
s=bpy.context.scene
external=[im.name for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file]
assert not external and s.frame_start==1 and s.frame_end==48
assert s.camera.name=='Performance camera' and bpy.data.objects.get('Exterior dial inspection')
print('Standalone scene opened with 48 frames, both cameras and every image packed.')
