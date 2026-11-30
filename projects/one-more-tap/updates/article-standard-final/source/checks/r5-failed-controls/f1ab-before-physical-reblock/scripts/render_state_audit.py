import bpy,json,hashlib,struct
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def value(v):
 if isinstance(v,(str,int,float,bool)):return v
 try:return list(v)
 except:return str(v)
def nodes(tree):
 if tree is None:return None
 return [(n.name,n.bl_idname,[(i.name,value(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]) for n in tree.nodes]
def capture(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));S=bpy.context.scene;S.frame_set(300);bpy.context.view_layer.update();h=hashlib.sha256();pieces={}
 for o in sorted(bpy.data.objects,key=lambda x:x.name):
  piece=hashlib.sha256()
  piece.update(o.name.encode());piece.update(o.type.encode());piece.update(str(o.hide_render).encode())
  if o.type in ['MESH','CURVE','FONT']:
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
   coords=[tuple(0.0 if abs(x)<.0000005 else round(x,6) for x in v.co) for v in m.vertices]
   for v in sorted(coords):piece.update(struct.pack('fff',*v))
   faces=[]
   for p in m.polygons:
    ring=tuple(coords[i] for i in p.vertices);canonical=min(ring[i:]+ring[:i] for i in range(len(ring)));faces.append((canonical,p.use_smooth,p.material_index))
   for face in sorted(faces):piece.update(str(face).encode())
   piece.update(str([m.name for m in o.data.materials]).encode());e.to_mesh_clear()
  elif o.type=='LIGHT':piece.update(str((o.data.type,o.data.energy,tuple(o.data.color),getattr(o.data,'size',0))).encode())
  elif o.type=='CAMERA':piece.update(str((o.data.type,o.data.ortho_scale,o.data.lens)).encode())
  pieces[o.name]=piece.hexdigest();h.update(piece.digest())
 for m in sorted(bpy.data.materials,key=lambda x:x.name):h.update(json.dumps((m.name,tuple(m.diffuse_color),nodes(m.node_tree)),sort_keys=True).encode())
 h.update(json.dumps((tuple(S.world.color),nodes(S.world.node_tree),S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure,S.view_settings.gamma),sort_keys=True).encode());static=h.hexdigest();states={}
 for frame in range(300,348):
  S.frame_set(frame);bpy.context.view_layer.update();q=hashlib.sha256()
  for o in sorted(bpy.data.objects,key=lambda x:x.name):
   q.update(o.name.encode());q.update(struct.pack('16f',*[v for row in o.matrix_world for v in row]))
  q.update(S.camera.name.encode());states[frame]=q.hexdigest()
 return dict(static_hash=static,pieces=pieces,states=states,world=(tuple(S.world.color),nodes(S.world.node_tree),S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure,S.view_settings.gamma))
old=capture(D/'checks/snapshots/r4-before-leg-repair/One More Tap.blend');new=capture(D/'One More Tap.blend');different=[f for f in old['states'] if old['states'][f]!=new['states'][f]]
r=dict(frame_range=[300,347],static_render_geometry_material_light_camera_match=old['static_hash']==new['static_hash'],different_frame_states=different,passed=not any(f<=326 for f in different) and old['static_hash']==new['static_hash'],reused_frame_range=[300,326],frames_requiring_fresh_render=different,different_static_objects=[n for n in old['pieces'] if old['pieces'][n]!=new['pieces'][n]],old=old,new=new,scope='Canonical evaluated local geometry (polygon index order ignored, 1 micrometre coordinate precision)/material/light/camera setup at frame308 plus every object world matrix and active camera for every reused frame. Native source changes the late leg path. States300-326 must match; every changed327-347 state must be rendered freshly. The earlier37-frame interim is preserved separately.')
(D/'checks'/'exit-render-state-equivalence-r4.json').write_text(json.dumps(r,indent=2));print('RENDER_STATE_EQUIVALENCE',r['passed'],different,flush=True);assert r['passed']
