import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final';S=bpy.context.scene
def family(ob):
 n=ob.name
 if n.startswith('ADA '):return 'ADA character/costume/footwear/controllers'
 if n.startswith('JO '):return 'JO character/costume/footwear/hanger/controllers'
 if n.startswith(('Ash hammer','Silver hammer','Hammer retention','HAMMER')):return 'hammer assembly'
 if n.startswith(('R6 rung','R7 ','Hatch ladder')):return 'ladder and fixed mountings'
 if n.startswith(('Fixed stage','Stage ','Understage','Front fascia')):return 'stage, deck and underfloor'
 if n.startswith(('Hatch ','HATCH')):return 'hinged hatch assembly'
 if 'stool' in n.lower():return 'stool assembly'
 if n.startswith(('SVG ','Rear lacquer','Stepped Deco','Pearl theatre','Theatre subtitle')):return 'SVG-derived theatre and set dressing'
 if ob.type=='CAMERA':return 'original story cameras'
 if ob.type=='LIGHT':return 'original lighting'
 if ob.get('construction_helper'):return 'hidden construction apertures'
 return 'other retained scene object — explicit inventory'
items=[]
for ob in sorted(bpy.data.objects,key=lambda o:o.name):
 items.append({'name':ob.name,'family':family(ob),'type':ob.type,'parent':ob.parent.name if ob.parent else None,'hide_render':ob.hide_render,'construction_helper':bool(ob.get('construction_helper',False)),'mesh_vertices':len(ob.data.vertices) if ob.type=='MESH' else None,'mesh_faces':len(ob.data.polygons) if ob.type=='MESH' else None,'modifiers':[{'name':m.name,'type':m.type,'show_viewport':m.show_viewport,'show_render':m.show_render} for m in ob.modifiers],'materials':[m.name for m in ob.data.materials] if hasattr(ob.data,'materials') else []})
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'object_count':len(items),'meshes':sum(o['type']=='MESH' for o in items),'objects':items,'saved_settings':{'engine':S.render.engine,'samples':S.eevee.taa_render_samples,'raytracing':S.eevee.use_raytracing,'resolution':[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],'fps':S.render.fps,'frames':[S.frame_start,S.frame_end],'threads':S.render.threads,'frame':S.frame_current,'markers':[{'frame':m.frame,'name':m.name,'camera':m.camera.name if m.camera else None} for m in S.timeline_markers]},'images':[{'name':i.name,'packed':bool(i.packed_file),'filepath':i.filepath} for i in bpy.data.images],'privacy':'Local-only inventory; public-scene sanitation unverified'}
(OUT/'scene-inventory.json').write_text(json.dumps(report,indent=2));print('R7_INVENTORY',len(items),report['meshes'])
