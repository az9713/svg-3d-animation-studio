import bpy,json,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
# Only skirt/hem geometry is queried here; unrelated grip bores cannot change these measurements.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tag=args[0] if args else 'current';parts=[o for o in bpy.data.objects if o.name.startswith(('ADA sewn pearl hem','ADA fluted silver skirt','ADA skirt stitched flute'))];rows=[]
for f in range(255,263):
 S.frame_set(f);bpy.context.view_layer.update();values=[]
 for o in parts:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();values.extend([(e.matrix_world@v.co).z for v in m.vertices]);e.to_mesh_clear()
 rows.append(dict(frame=f,lowest_evaluated_hem_z_m=min(values),fixed_deck_top_z_m=0))
r=dict(samples=rows,minimum_deck_clearance_m=min(x['lowest_evaluated_hem_z_m'] for x in rows));r['passed']=r['minimum_deck_clearance_m']>=0
(D/'checks'/('hem-contact-r5-'+tag+'.json')).write_text(json.dumps(r,indent=2));print('HEM_AUDIT',tag,r['passed'],r['minimum_deck_clearance_m'],flush=True)
if tag=='current':assert r['passed']
