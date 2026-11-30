"""Blender-only sampled equivalence check of an original and sanitized scene.

Invoke with --factory-startup --background --python-exit-code 1 --python THIS
-- ORIGINAL PUBLIC OUTPUT_JSON. Never saves or modifies either scene.
"""
import bpy, hashlib, json, struct, sys
from pathlib import Path
from array import array

def hash_parts(values):
    return hashlib.sha256(json.dumps(values,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    values={'objects':[],'materials':[],'poses':[],'images':[],'sounds':[],'render':{k:getattr(scene.render,k) for k in ['engine','resolution_x','resolution_y','resolution_percentage','fps','fps_base']},'frames':[scene.frame_start,scene.frame_end],'camera':scene.camera.name if scene.camera else None}
    for obj in sorted(bpy.data.objects,key=lambda o:o.name):
        row={'name':obj.name,'type':obj.type,'parent':obj.parent.name if obj.parent else None,'materials':[m.name if m else None for m in obj.data.materials] if hasattr(obj.data,'materials') else []}
        if obj.type=='MESH':
            v=array('f',[0])* (3*len(obj.data.vertices));obj.data.vertices.foreach_get('co',v)
            row.update(vertex_sha256=hashlib.sha256(v.tobytes()).hexdigest(),faces=[list(p.vertices) for p in obj.data.polygons])
        if obj.type=='FONT':row.update(body=obj.data.body,size=obj.data.size)
        values['objects'].append(row)
    for mat in sorted(bpy.data.materials,key=lambda o:o.name):
        row={'name':mat.name,'diffuse':list(mat.diffuse_color),'nodes':[],'links':[]}
        if mat.node_tree:
            for n in sorted(mat.node_tree.nodes,key=lambda n:n.name):
                defaults=[]
                for s in n.inputs:
                    if not hasattr(s,'default_value'):continue
                    val=s.default_value
                    if isinstance(val,(str,int,float,bool)):defaults.append([s.identifier,val])
                    else:
                        try:defaults.append([s.identifier,list(val)])
                        except TypeError:pass
                row['nodes'].append([n.name,n.bl_idname,defaults])
            row['links']=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier] for l in mat.node_tree.links)
        values['materials'].append(row)
    for im in sorted(bpy.data.images,key=lambda x:x.name):
        if im.type in {'RENDER_RESULT','COMPOSITING'}:continue
        # Includes packed image payload, which must be byte-identical.
        payload=[hashlib.sha256(pf.packed_file.data).hexdigest() for pf in im.packed_files]
        values['images'].append([im.name,list(im.size),payload])
    for snd in sorted(bpy.data.sounds,key=lambda x:x.name):
        values['sounds'].append([snd.name,hashlib.sha256(snd.packed_file.data).hexdigest() if snd.packed_file else None])
    duration=scene.frame_end-scene.frame_start
    frames=[scene.frame_start+duration*v for v in [0,.125,.25,.5,.625,.875,1]]
    for f in frames:
        whole=int(f);scene.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get();pose=[]
        for obj in sorted(scene.objects,key=lambda x:x.name):
            eo=obj.evaluated_get(deps)
            row=[obj.name,[float(v) for line in eo.matrix_world for v in line],bool(obj.hide_render)]
            if eo.type=='MESH':
                v=array('f',[0])*(3*len(eo.data.vertices));eo.data.vertices.foreach_get('co',v);row.append(hashlib.sha256(v.tobytes()).hexdigest())
            pose.append(row)
        values['poses'].append([f,hash_parts(pose)])
    return {'signature':hash_parts(values),'objects':len(values['objects']),'materials':len(values['materials']),'images':len(values['images']),'sample_frames':frames,'components':{k:hash_parts(v) for k,v in values.items()}}

args=sys.argv[sys.argv.index('--')+1:];original,public,output=map(Path,args)
a=snapshot(original);b=snapshot(public)
result={'passed':a==b,'original_native_sha256':hashlib.file_digest(original.open('rb'),'sha256').hexdigest(),'public_native_sha256':hashlib.file_digest(public.open('rb'),'sha256').hexdigest(),'original':a,'public':b,'scope':'Read-only reopening; exact mesh topology, materials, packed image/audio bytes, render/camera configuration and evaluated transforms/mesh vertices at seven times. Not a complete render, source rebuild, continuous-time or physics certification.'}
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n')
assert result['passed'], 'Sanitized native changed sampled scene data; do not publish.'
print('PUBLIC_NATIVE_EQUIVALENCE_PASS')
