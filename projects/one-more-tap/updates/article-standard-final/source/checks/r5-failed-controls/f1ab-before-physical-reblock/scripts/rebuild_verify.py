"""Rebuild in a separate folder and compare geometry, materials and sampled poses."""
import os,json,hashlib,subprocess,shutil
from pathlib import Path
D=Path(__file__).resolve().parents[1];T=D/'checks'/'isolated-rebuild-r5'
for p in ['scripts','svg','checks','audio','frames']:(T/p).mkdir(parents=True,exist_ok=True)
shutil.copy2(D/'scripts'/'build.py',T/'scripts'/'build.py');shutil.copy2(D/'scripts'/'reconstruct_r5.py',T/'scripts'/'reconstruct_r5.py');shutil.copytree(D/'references'/'r5',T/'references'/'r5',dirs_exist_ok=True);shutil.copy2(D/'svg'/'theatre.svg',T/'svg'/'theatre.svg')
blender=shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
subprocess.run([blender,'--factory-startup','-b','-t','2','--python-exit-code','1','--python',str(T/'scripts'/'build.py')],check=True,stdout=subprocess.DEVNULL)
script='''import bpy,json,hashlib,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
results=[];payloads=[]
for source in args[:2]:
 bpy.ops.wm.open_mainfile(filepath=source)
 S=bpy.context.scene
 def vals(v):return [0.0 if abs(float(x))<.0000005 else round(float(x),6) for x in v]
 def polygon(o,p):
  pts=[tuple(vals(o.data.vertices[i].co)) for i in p.vertices]
  return min(tuple(pts[i:]+pts[:i]) for i in range(len(pts)))
 geometry=[]
 for o in sorted(bpy.data.objects,key=lambda x:x.name):
  d={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None}
  if o.type=='MESH':d.update(vertices=sorted(tuple(vals(v.co)) for v in o.data.vertices),faces=sorted(polygon(o,p) for p in o.data.polygons),materials=[m.name for m in o.data.materials])
  if o.type=='FONT':d.update(body=o.data.body,size=o.data.size)
  if o.type=='CAMERA':d.update(ortho=round(o.data.ortho_scale,6))
  geometry.append(d)
 poses=[];deformed=[]
 for f in [1,108,154,260,299,307,341,370,384]:
  S.frame_set(f);bpy.context.view_layer.update();poses.append([f,[(o.name,[vals(row) for row in o.matrix_world]) for o in sorted(bpy.data.objects,key=lambda x:x.name)]])
  evaluated=[]
  for ob in sorted(bpy.data.objects,key=lambda x:x.name):
   if ob.type=='MESH' and ob.name.startswith(('ADA continuous','JO continuous','ADA fluted')):
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();evaluated.append([ob.name,hashlib.sha256(str([vals(v.co) for v in me.vertices]).encode()).hexdigest()]);ev.to_mesh_clear()
  deformed.append([f,evaluated])
 materials=[]
 for m in sorted(bpy.data.materials,key=lambda x:x.name):
  if m.use_nodes:
   n=m.node_tree.nodes.get('Principled BSDF')
   if n:materials.append([m.name,vals(n.inputs['Base Color'].default_value),n.inputs['Metallic'].default_value,n.inputs['Roughness'].default_value])
 data={'geometry':geometry,'poses':poses,'deformed_meshes':deformed,'materials':materials,'engine':S.render.engine,'samples':S.eevee.taa_render_samples,'resolution':[S.render.resolution_x,S.render.resolution_y]}
 payloads.append(data)
 results.append({'file':Path(source).name,'semantic_sha256':hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest(),'objects':len(geometry)})
def differences(a,b,path=''):
 if type(a)!=type(b):return [(path,str(a)[:150],str(b)[:150])]
 if isinstance(a,dict):return sum([differences(a.get(k),b.get(k),path+'/'+k) for k in sorted(set(a)|set(b))],[])
 if isinstance(a,list):
  if len(a)!=len(b):return [(path+'/length',len(a),len(b))]
  return sum([differences(x,y,path+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))],[])
 return [] if a==b else [(path,a,b)]
diff=differences(*payloads)
if diff:Path(args[2]).with_name('rebuild-differences.json').write_text(json.dumps(diff[:30],indent=2))
assert results[0]['semantic_sha256']==results[1]['semantic_sha256'],diff[:10]
Path(args[2]).write_text(json.dumps({'passed':True,'isolated_rebuild':True,'comparison':'Mesh coordinates and oriented face cycles canonicalized independently of polygon enumeration; positions rounded to one micrometre. Material assignments and values, hierarchy, nine sampled world poses, camera scale, rendering engine, samples and dimensions.','scenes':results},indent=2))
print('ISOLATED_REBUILD_OK')
'''
(T/'compare.py').write_text(script)
subprocess.run([blender,'--factory-startup','-b','-t','2','--python-exit-code','1','--python',str(T/'compare.py'),'--',str((D/'One More Tap.blend').resolve()),str((T/'One More Tap.blend').resolve()),str((D/'checks'/'rebuild-check-r5.json').resolve())],check=True)
