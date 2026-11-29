"""Run inside Blender on the final packed native file to record external dependencies."""
from pathlib import Path
import bpy,json,sys,os
out=Path(sys.argv[sys.argv.index('--')+1]);out.parent.mkdir(parents=True,exist_ok=True)
scene_folder=Path(bpy.data.filepath).resolve().parent
def portable_path(value):
    path=Path(value).resolve()
    if not path.is_relative_to(scene_folder):
        raise ValueError("Localize external dependencies next to the scene before recording them")
    return path.relative_to(scene_folder).as_posix()
deps=[]
for block in list(bpy.data.images)+list(bpy.data.fonts)+list(bpy.data.sounds)+list(bpy.data.movieclips):
    path=getattr(block,'filepath','')
    if not path or path=='<builtin>' or getattr(block,'source',None) in ('GENERATED','VIEWER'):continue
    if getattr(block,'packed_file',None) or len(getattr(block,'packed_files',[])):continue
    ab=Path(bpy.path.abspath(path))
    deps.append({'block':block.name,'path':'//'+portable_path(ab),'resolved':portable_path(ab),'exists':ab.is_file()})
for scene in bpy.data.scenes:
    editor=scene.sequence_editor
    if not editor:continue
    for strip in editor.strips:
        if strip.type=='MOVIE':
            path=strip.filepath;ab=Path(bpy.path.abspath(path));deps.append({'block':strip.name,'path':'//'+portable_path(ab),'resolved':portable_path(ab),'exists':ab.is_file()})
        if strip.type=='IMAGE':
            for e in strip.elements:
                path=strip.directory+e.filename;ab=Path(bpy.path.abspath(path));deps.append({'block':strip.name,'path':'//'+portable_path(ab),'resolved':portable_path(ab),'exists':ab.is_file()})
record={'blender':bpy.app.version_string,'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'curves':len(bpy.data.curves),'cameras':len(bpy.data.cameras),'actions':len(bpy.data.actions),'scenes':[{'name':s.name,'start':s.frame_start,'end':s.frame_end,'fps':s.render.fps} for s in bpy.data.scenes],'unpacked_files':deps}
out.write_text(json.dumps(record,indent=2),encoding='utf8');print('STUDIO_SCENE_INSPECTED')

