from pathlib import Path
import bpy,os
R=Path(__file__).resolve().parent;S=bpy.context.scene
mode=os.environ.get('LANTERN_PASS','proof');S.render.threads_mode='FIXED';S.render.threads=3
S.render.use_persistent_data=True
frames=[77,94,110,130,345] if mode=='samples' else range(169,217) if mode=='proof' else range(int(os.environ.get('LANTERN_FIRST','1')),int(os.environ.get('LANTERN_LAST','384'))+1)
for f in frames:
 p=R/('checks' if mode=='samples' else 'proof-frames' if mode=='proof' else 'frames')/f'{f:04}.png'
 if p.exists() and mode!='samples' and os.environ.get('LANTERN_OVERWRITE')!='1':continue
 S.frame_set(f);S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
