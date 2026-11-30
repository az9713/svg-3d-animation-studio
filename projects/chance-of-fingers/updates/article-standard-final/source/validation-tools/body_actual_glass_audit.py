"""Actual native inner-wall facets versus affected rendered geometry.
Uses their exact supporting planes; an insphere shortcut is a sufficient bound.
"""
import bpy,json,sys,math,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
O=bpy.data.objects;S=bpy.context.scene;D=Path(bpy.data.filepath).parent;Q=D/'actual-glass-r2';Q.mkdir(exist_ok=True);frames=[1+k*.5 for k in range(767)] if '--full' in sys.argv else json.loads((D/'candidate-manifest.json').read_text())['frames'];shell=O['GLASS watertight optical wall 1.875 mm'];shell.data.calc_loop_triangles();planes=[]
for t in shell.data.loop_triangles:
 v=[shell.data.vertices[i].co.copy() for i in t.vertices]
 if max(p.length for p in v)<2.60:
  n=(v[1]-v[0]).cross(v[2]-v[0])
  if n.length<1e-12:continue
  n.normalize()
  if n.dot(v[0])<0:n=-n
  planes.append((*n,n.dot(v[0])))
P=np.array(planes);N=P[:,:3];offset=P[:,3];insphere=float(offset.min());man=O['WEATHERMAN master root'];names=list(dict.fromkeys([o.name for o in man.children_recursive if o.type in ['MESH','CURVE'] and not o.hide_render]+[o.name for o in O if o.type in ['MESH','CURVE'] and o.name.startswith(('BODY porch','Chair','Striped chair sling','Sun ray','Hammered brass sun','Sun support','Sun hanging','Sun suspension')) and not o.hide_render]));rows=[]
for f in frames:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();inv=shell.matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get()
 for name in names:
  ob=O[name];ev=ob.evaluated_get(dg);me=ev.to_mesh();M=inv@ev.matrix_world;vs=np.array([M@v.co for v in me.vertices]);ev.to_mesh_clear()
  if len(vs)==0:continue
  radius=np.linalg.norm(vs,axis=1);rmax=float(radius.max());bound=insphere-rmax;uncertain=np.where(radius>insphere)[0];worst=float('-inf') if len(uncertain) else -bound;exact=0
  for i in uncertain:worst=max(worst,float((N@vs[i]-offset).max()));exact+=1
  rows.append({'frame':f,'mesh':name,'vertices':len(vs),'max_actual_radius':rmax,'max_radius_vertex_shell':vs[int(radius.argmax())].tolist(),'inner_facet_insphere_radius':insphere,'guaranteed_clearance_bound':bound,'outside_facet_plane_max':worst,'exact_plane_tests_vertices':exact,'inside_actual_inner_wall_halfspaces':worst<=1e-6})
 print('ACTUAL_GLASS',f,flush=True)
bad=[r for r in rows if not r['inside_actual_inner_wall_halfspaces']];summary={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'frames':frames,'rows':len(rows),'inner_native_triangle_planes':len(planes),'insphere':insphere,'failed_rows':bad,'scope':'Affected Forecaster, both held props/Sun, actual chair and new porch meshes/curves. Unchanged exterior giant hand/globe contacts remain separate original R4 checks.'};(Q/'summary.json').write_text(json.dumps(summary,indent=2));(Q/'metrics-full.json').write_text(json.dumps(rows,indent=2));print('ACTUAL_GLASS_DONE',len(bad),flush=True)
