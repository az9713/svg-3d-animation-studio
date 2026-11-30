import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];T=D/'checks/r7-svg-edit-control'
def vals(xs):return [round(float(x),5) for x in xs]
def capture(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));S=bpy.context.scene
 result={'objects':{},'settings':{'frames':[S.frame_start,S.frame_end],'fps':S.render.fps,'engine':S.render.engine,'size':[S.render.resolution_x,S.render.resolution_y],'samples':S.eevee.taa_render_samples}}
 for o in bpy.data.objects:
  d={'type':o.type,'parent':o.parent.name if o.parent else None}
  if o.type=='MESH':d.update(vertices=len(o.data.vertices),polygons=len(o.data.polygons),local_mesh_sha256=hashlib.sha256(str(sorted(tuple(vals(v.co)) for v in o.data.vertices)).encode()).hexdigest())
  result['objects'][o.name]=d
 result['poses']={}
 for f in (1,154,316,330,378):
  S.frame_set(f);bpy.context.view_layer.update();result['poses'][str(f)]={o.name:[vals(row) for row in o.matrix_world] for o in bpy.data.objects}
 # Actual evaluated readback of a source-driven width at a non-animated SVG ray.
 o=bpy.data.objects['SVG silver-ray-00 0'];result['edited_ray_scale']=list(o.scale)
 return result
paths=[D/'checks/r7-final/One More Tap-r7-final.blend',T/'checks/r7-final/One More Tap-r7-final.blend'];data=[capture(p) for p in paths]
differences=[]
for group in ('objects','poses'):
 if group=='objects':
  for name in sorted(set(data[0][group])|set(data[1][group])):
   if data[0][group].get(name)!=data[1][group].get(name):differences.append({'group':group,'name':name})
 else:
  for f in data[0][group]:
   for name in data[0][group][f]:
    if data[0][group][f][name]!=data[1][group][f][name]:differences.append({'group':group,'frame':f,'name':name})
expected='SVG silver-ray-00 0';unrelated=[r for r in differences if r['name']!=expected];scale=data[1]['edited_ray_scale'][0]/data[0]['edited_ray_scale'][0]
report={'original_native_sha256':hashlib.sha256(paths[0].read_bytes()).hexdigest(),'control_native_sha256':hashlib.sha256(paths[1].read_bytes()).hexdigest(),'reopened_both':True,'objects':[len(d['objects']) for d in data],'settings_equal':data[0]['settings']==data[1]['settings'],'five_sampled_world_poses_compared':True,'differences':differences,'unrelated_differences':unrelated,'actual_edited_ray_radius_ratio':scale,'passed':not unrelated and abs(scale-2)<1e-5 and data[0]['settings']==data[1]['settings'],'scope':'All local mesh vertex coordinates rounded 10 micrometres; object inventory/hierarchy and five world poses; actual SVG-dependent radius doubles. Not full deformed-frame bit equivalence.'}
(D/'checks/r7-final/svg-edit-rebuild-check.json').write_text(json.dumps(report,indent=2));print('R7_SVG_EDIT_CONTROL',report['passed'],len(unrelated))
