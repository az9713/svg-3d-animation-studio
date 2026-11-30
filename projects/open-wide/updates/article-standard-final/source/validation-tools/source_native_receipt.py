from pathlib import Path
import bpy,json,hashlib,collections
N=Path(bpy.data.filepath);D=N.parent;S=bpy.data.scenes['Open Wide • editable manuscript stage'];O=bpy.data.objects;rows=[]
for o in O:
 r={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None}
 if o.type=='MESH':r.update(vertices=len(o.data.vertices),polygons=len(o.data.polygons),svg_source_path_present=bool(o.get('svg_path')))
 elif o.type=='CURVE':r.update(splines=len(o.data.splines),bevel_depth=o.data.bevel_depth)
 rows.append(r)
audio=D/'audio/mix.wav';sounds=[{'name':s.name,'filepath':s.filepath,'packed':bool(s.packed_file),'packed_sha256':hashlib.sha256(bytes(s.packed_file.data)).hexdigest() if s.packed_file else None} for s in bpy.data.sounds]
r={'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest(),'saved_scene':S.name,'engine':S.render.engine,'display_antialiasing':S.display.render_aa,'threads':S.render.threads,'frames':[S.frame_start,S.frame_end],'fps':S.render.fps,'fps_base':S.render.fps_base,'resolution':[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],'audio_sha256':hashlib.sha256(audio.read_bytes()).hexdigest(),'audio_relative':'audio/mix.wav','packed_sounds':sounds,'packed_fonts':[{'name':f.name,'filepath':f.filepath,'packed':bool(f.packed_file)} for f in bpy.data.fonts],'group_names':sorted(o.name for o in O if o.type=='EMPTY'),'objects':rows,'type_counts':dict(collections.Counter(o.type for o in O)),'approval':'UNAPPROVED: known quarter-frame joint separation; parent artistic review pending','scope':'Layered 2D SVG manuscript geometry; not a volumetric anatomy certificate'}
(D/'SOURCE_NATIVE_INVENTORY.json').write_text(json.dumps(r,indent=2));print('SOURCE_NATIVE_INVENTORY',r['native_sha256'],r['type_counts'])
