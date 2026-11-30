import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'actors-r5';out.mkdir(exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=6;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
preview='preview' in args
frames=[] if preview else [154,254,280,299,318,326,338,356]
ledger=[]
def render(name):
 S.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);ledger.append({'path':str(Path('checks/actors-r5')/(name+'.png')),'frame':S.frame_current,'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest()})
for f in frames:S.frame_set(f);render(f'film-{f:03}')
clay=bpy.data.materials.new('R5 geometry only clay');clay.use_nodes=True;p=clay.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.55,.55,.55,1);p.inputs['Roughness'].default_value=.7;S.view_layers[0].material_override=clay
S.frame_set(344);S.timeline_markers.clear()
def visible(actor,context=False):
 for o in bpy.data.objects:
  if o.type in ['MESH','CURVE','FONT']:o.hide_render=not(o.name.startswith(actor+' ') or actor=='JO' and o.name in ['Ash hammer handle','Silver hammer head','Ash hammer seated tenon','Hammer retention wedge'] or context and o.name.startswith(('Fixed stage plank','Hatch ladder')))
def view(name,loc,target,scale):
 c=S.camera;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale;render(name)
for actor,x in [('ADA',-1),('JO',.45)]:
 visible(actor)
 for label,offset,target,scale in ([('face',(0,-5,.34),(x,.25,1.26),4.95),('three-quarter',(3,-4,.39),(x,.25,1.26),4.95),('join-detail',(.9,-3,.22),(x,-.07,1.53),1.25)] if preview else [('face',(0,-5,.34),(x,.25,1.26),4.95),('three-quarter',(3,-4,.39),(x,.25,1.26),4.95),('join-detail',(.9,-3,.22),(x,-.07,1.53),1.25),('full-front',(0,-5,.0),(x,.25,1.23),4.6),('full-oblique',(3,-4,.0),(x,.25,1.23),4.6),('rear',(-1.2,4,.1),(x,.25,1.23),4.6),('pelvis-front',(.1,-3,.03),(x,.25,1.00),1.0),('pelvis-rear',(.7,3,.04),(x,.25,1.00),1.0)]):
  view(actor.lower()+'-clay-'+label,Vector(target)+Vector(offset),target,scale)
 side=1 if actor=='ADA' else -1;hand=bpy.data.objects[actor+' glove'+str(side)].matrix_world.translation;target=hand+Vector((0,0,.15 if actor=='JO' else 0));view(actor.lower()+'-clay-hand-detail',target+Vector((-.5,-2,.2)),target,.95 if actor=='JO' else .60)
if not preview:
 for actor,side in [('ADA',1),('JO',-1)]:
  S.frame_set(344);visible(actor);h=bpy.data.objects[actor+' glove'+str(side)];target=h.matrix_world.translation;R=h.matrix_world.to_3x3()
  view(actor.lower()+'-glove-palm-oblique',target+R@Vector((.4,-1.4,.45)),target,.65);view(actor.lower()+'-glove-dorsal',target+R@Vector((-.3,1.4,.25)),target,.65)
 for f in [336,338,340]:
  S.frame_set(f);visible('JO',True);root=bpy.data.objects['JO MASTER'].matrix_world.translation;target=root+Vector((0,0,1.20))
  view(f'jo-exit-{f}-side',target+Vector((-4,0,.1)),target,4.6);view(f'jo-exit-{f}-rear',target+Vector((0,4,.1)),target,4.6)
 S.frame_set(254);visible('ADA');root=bpy.data.objects['ADA MASTER'].matrix_world.translation;target=root+Vector((0,-.20,.87));view('ada-crouch-garment-front',target+Vector((0,-4,.0)),target,1.8);view('ada-crouch-garment-side',target+Vector((4,0,.05)),target,1.8)
r={'native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'renders':ledger,'scope':'Actual native film states plus geometry-only assembly cameras. Matching r4 canonical views retained; closer front/oblique/rear and joint/support evidence added. No Form score assigned.'}
(out/('preview-receipt.json' if preview else 'render-receipt.json')).write_text(json.dumps(r,indent=2));print('R5_EVIDENCE_OK',len(ledger),flush=True)
