"""Inspect actual evaluated r5 body surfaces for nonadjacent self intersections.
Reports exact tested samples and raw failures; connected garment joins are not blanket exemptions.
"""
import bpy,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;rows=[];samples=[]
# This audit queries the four actual deforming body skins; hand apertures are in the separate grip audit.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('ADA continuous','JO continuous'))]
frames=sorted(set([1,24,108,154,223,254,260,280,299,318,326,338,344,356,380,384]+[x/2 for x in range(652,696)]))
for f in frames:
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();summary=[]
 for o in body:
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];sets=[set(p) for p in fs];tree=BVHTree.FromPolygons(vs,fs)
  pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not sets[a].intersection(sets[b])]
  summary.append({'part':o.name,'vertices':len(vs),'nonadjacent_surface_pairs':len(pairs)})
  if pairs:rows.append({'frame':f,'part':o.name,'count':len(pairs),'first_polygon_pairs':pairs[:30]})
  ev.to_mesh_clear()
 samples.append({'frame':f,'parts':summary});print('R5_SELF_PROGRESS',f,len(rows),flush=True)
r={'native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'frames':frames,'method':'Actual evaluated deformed meshes, full polygon BVH self-overlap. Only identical or topologically shared-vertex face pairs are discarded as local adjacency. No body-region exclusion or penetration-threshold relaxation.','nonadjacent_surface_intersections':rows,'samples':samples,'passed':not rows,'limits':'Sampled whole-body deforming meshes including lower-body opposite legs. Does not certify all 384 frames, dynamically simulated support, or continuous-between-sample collision freedom. Separate garments/props/hand interfaces remain in other audits.'}
(D/'checks/r5-body-self-contact.json').write_text(json.dumps(r,indent=2));print('R5_BODY_SELF_CONTACT',r['passed'],len(rows),flush=True)
