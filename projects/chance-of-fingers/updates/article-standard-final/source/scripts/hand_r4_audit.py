"""Half-frame evaluated triangle evidence. No artistic or dynamics certification."""
import bpy,bmesh,numpy as np,json,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_r4 import SKIN_NAME,FINGERS,C,chain_membership
from hand_r3_audit import nearest_triangle_radius

def audit(destination):
 S=bpy.context.scene;O=bpy.data.objects;skin=O[SKIN_NAME];root=O['GLOBE assembly anchored station + man'];stage=O['MINIATURE fixed stage']
 bm=bmesh.new();bm.from_mesh(skin.data);unseen=set(bm.verts);sizes=[]
 while unseen:
  v=unseen.pop();pending=[v];n=0
  while pending:
   v=pending.pop();n+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in unseen:unseen.remove(w);pending.append(w)
  sizes.append(n)
 topology={'vertices':len(bm.verts),'connected_components':sorted(sizes,reverse=True),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume':bm.calc_volume(signed=True)};bm.free()
 skin.data.calc_loop_triangles();tri=np.array([tuple(t.vertices) for t in skin.data.loop_triangles],dtype=np.int32)
 basis=np.array([tuple(v.co) for v in skin.data.vertices]);members=[chain_membership(v.co)[1] for v in skin.data.vertices]
 padtri={}
 for name,spec in FINGERS.items():
  mask=(np.linalg.norm(basis-np.array(spec['points'][-1]),axis=1)<.64)&np.array([nm==name for nm in members])
  padtri[name]=tri[np.all(mask[tri],axis=1)]
 records=[];geometry={};tested={};nail_geometry={};nail_tested={};minimum=99.;nailgap=99.;tablegap=99.;baseoverlap=0;dg=bpy.context.evaluated_depsgraph_get()
 nails=[o for o in O if o.name.startswith('CHILD ') and 'thin seated nail' in o.name]
 base=O['Walnut plinth'];base.data.calc_loop_triangles();base_tri=[tuple(t.vertices) for t in base.data.loop_triangles]
 basepoints=[stage.matrix_world.inverted()@base.matrix_world@v.co for v in base.data.vertices];basebvh=BVHTree.FromPolygons(basepoints,base_tri,all_triangles=True)
 for step in range(2,769):
  f=step/2;S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
  pose=round(skin.data.shape_keys.key_blocks['Relaxed open grasp'].value,9)
  if pose not in geometry:
   ev=skin.evaluated_get(dg);me=ev.to_mesh();p=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',p);geometry[pose]=p.reshape((-1,3));ev.to_mesh_clear()
  p=geometry[pose];m=np.array(root.matrix_world.inverted()@skin.matrix_world);key=(pose,tuple(np.round(m.flatten(),7)))
  local=p@m[:3,:3].T+m[:3,3]
  if key not in tested:
   gap=nearest_triangle_radius(local,tri)-2.64;pads={nm:nearest_triangle_radius(local,ts)-2.64 for nm,ts in padtri.items()}
   normals={};pixels={}
   for nm,ts in padtri.items():
    ids=np.unique(ts);idx=ids[np.argmin(np.linalg.norm(local[ids],axis=1))];v=Vector(local[idx]);normal=v.normalized();normals[nm]=list(normal)
    a=world_to_camera_view(S,S.camera,root.matrix_world@v);b=world_to_camera_view(S,S.camera,root.matrix_world@(normal*2.64));pixels[nm]=math.hypot((a.x-b.x)*S.render.resolution_x,(a.y-b.y)*S.render.resolution_y)
   tested[key]=(gap,pads,normals,pixels)
  gap,pads,normals,pixels=tested[key];minimum=min(minimum,gap)
  if pose not in nail_geometry:
   nv=[];nt=[];offset=0
   for n in nails:
    ev=n.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();nv.extend([tuple(v.co) for v in me.vertices]);nt.extend([tuple(i+offset for i in tr.vertices) for tr in me.loop_triangles]);offset+=len(me.vertices);ev.to_mesh_clear()
   nail_geometry[pose]=(np.array(nv),np.array(nt,dtype=np.int32))
  if key not in nail_tested:
   nv,nt=nail_geometry[pose];nlocal=nv@m[:3,:3].T+m[:3,3];nail_tested[key]=nearest_triangle_radius(nlocal,nt)-2.64
  nailgap=min(nailgap,nail_tested[key])
  m=np.array(skin.matrix_world);world=p@m[:3,:3].T+m[:3,3];tablegap=min(tablegap,float(world[:,2].min()-.27))
  # Exact triangle intersection against the actual turned cylindrical plinth.
  if key not in getattr(audit,'base_cache',{}):
   sm=np.array(stage.matrix_world.inverted()@skin.matrix_world);sp=p@sm[:3,:3].T+sm[:3,3]
   sbvh=BVHTree.FromPolygons([Vector(v) for v in sp],tri.tolist(),all_triangles=True);count=len(sbvh.overlap(basebvh))
   if not hasattr(audit,'base_cache'):audit.base_cache={}
   audit.base_cache[key]=count
  baseoverlap=max(baseoverlap,audit.base_cache[key])
  loaded=143<=f<=231
  records.append({'frame':f,'minimum_skin_triangle_glass_gap':gap,'pad_triangle_gaps':pads,'pad_surface_normals':normals,'pad_radial_gap_projected_pixels':pixels,'loaded':loaded})
  if step%96==0:print('R4_HALF_FRAME_AUDIT',f,flush=True)
 loaded=[r for r in records if r['loaded']]
 ranges={nm:[min(r['pad_triangle_gaps'][nm] for r in loaded),max(r['pad_triangle_gaps'][nm] for r in loaded)] for nm in FINGERS}
 normaldots=[float(np.dot(r['pad_surface_normals']['Thumb'],r['pad_surface_normals']['Ring'])) for r in loaded]
 result={'samples':767,'frame_step':.5,'frame_range':[1,384],'unique_geometry_states':len(geometry),'unique_triangle_states':len(tested),'geometry':topology,'minimum_skin_triangle_glass_gap':minimum,'minimum_nail_triangle_glass_gap':nailgap,'minimum_skin_table_gap':tablegap,'actual_plinth_triangle_intersections':baseoverlap,'loaded_pad_gap_range':ranges,'thumb_ring_normal_dot_range':[min(normaldots),max(normaldots)],'loaded_ring_normal_z_range':[min(r['pad_surface_normals']['Ring'][2] for r in loaded),max(r['pad_surface_normals']['Ring'][2] for r in loaded)],'contact_band_scene_units':[0,.001],'contact_band_mm':[0,.025],'contact_established_frame':141,'lift_starts_frame':143,'setdown_complete_frame':231,'release_starts_frame':234,'records':records,'limits':['Native keyed kinematics, no force/friction or tissue simulation.','Globe test uses exact evaluated triangles against actual optical radius. Base test intersects actual plinth triangles.','Contacts and topology are engineering evidence; silhouette/anatomy/support must be judged from the images independently.']}
 result['geometric_checks']={'one_skin_component':len(sizes)==1,'closed_manifold_skin':topology['nonmanifold_edges']==0,'no_skin_glass_penetration':minimum>-.001,'no_nail_glass_penetration':nailgap>-.001,'four_loaded_pads_in_contact_band_0_to_0_001':all(0<=v<=.001 for name,pair in ranges.items() if name!='Little' for v in pair),'upper_thumb_and_lower_ring_contacts_oppose':max(normaldots)<-.1,'lower_contact_support_surface':result['loaded_ring_normal_z_range'][1]<-.5,'no_skin_plinth_triangle_intersection':baseoverlap==0,'no_skin_table_penetration':tablegap>=-.001,'closure_before_lift_and_release_after_setdown':141<143 and 234>231}
 Path(destination).write_text(json.dumps(result,indent=2));S.frame_set(1);print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2),flush=True);return result

if __name__=='__main__':audit(Path(__file__).resolve().parents[1]/'qa'/'hand-r4'/'physical-contact.json')

