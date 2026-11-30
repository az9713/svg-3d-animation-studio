import bpy,sys,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
S.render.threads_mode='FIXED';S.render.threads=4
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=64;S.eevee.use_raytracing=True
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 S.cycles.device='GPU'
except Exception:S.cycles.device='CPU'
mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'samples'
if mode=='samples':
 frames=[24,108,154,223,305,342,380];folder=D/'checks'
elif mode=='proof':
 frames=range(133,181);folder=D/'proof-frames';folder.mkdir(exist_ok=True)
else:
 frames=[];folder=D/'checks'
for f in frames:
 S.frame_set(f);S.render.filepath=str(folder/f'sample-{f:03}.jpg');bpy.ops.render.render(write_still=True)
# Evaluated physical measurements rather than intended numeric constants.
def bounds(o):return [o.matrix_world@Vector(v) for v in o.bound_box]
events=json.loads((D/'audio'/'contacts.json').read_text());report=[]
for e in events:
 S.frame_set(e['frame']-1);bpy.context.view_layer.update()
 if e['source']=='hammer':before=max(v.z for v in bounds(bpy.data.objects['Silver hammer head']))
 else:before=min(v.z for v in bounds(bpy.data.objects['ADA silver tap plate'+str(e['side'])]))
 S.frame_set(e['frame']);bpy.context.view_layer.update()
 if e['source']=='hammer':
  z=max(v.z for v in bounds(bpy.data.objects['Silver hammer head']));error=abs(z+.18)
 else:
  z=min(v.z for v in bounds(bpy.data.objects['ADA silver tap plate'+str(e['side'])]));error=abs(z)
 approach=z-before if e['source']=='hammer' else before-z
 report.append(dict(**e,measured_contact_z=z,previous_frame_z=before,approach_displacement_m=approach,absolute_gap_m=error,passed=error<.0001 and approach>.01))
S.frame_set(108);bpy.context.view_layer.update()
feet=[min(v.z for v in bounds(bpy.data.objects['ADA silver tap plate'+str(side)])) for side in [-1,1]]
stool_top=max(v.z for v in bounds(bpy.data.objects['Stool upholstered seat']))
report.append(dict(test='both feet on stool',shoe_bottom_z=feet,seat_top_z=stool_top,max_gap_m=max(abs(x-stool_top) for x in feet)))
S.frame_set(380);bpy.context.view_layer.update()
feet=[min(v.z for v in bounds(bpy.data.objects['JO silver tap plate'+str(side)])) for side in [-1,1]]
report.append(dict(test='curtain call standing on stage',shoe_bottom_z=feet,root_x=bpy.data.objects['JO MASTER'].location.x))
(D/'checks'/'contacts-measured.json').write_text(json.dumps(report,indent=2));print('CONTACT_MEASURED',max(x.get('absolute_gap_m',0) for x in report),flush=True)
