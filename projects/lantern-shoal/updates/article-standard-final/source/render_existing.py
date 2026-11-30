from pathlib import Path
import bpy,os
R=Path(__file__).resolve().parent;S=bpy.context.scene
mode=os.environ.get('LANTERN_PASS','proof');S.render.threads_mode='FIXED';S.render.threads=3
S.render.use_persistent_data=True
S.cycles.device='CPU';S.cycles.samples=int(os.environ.get('LANTERN_SAMPLES',S.cycles.samples))
frames=[77,94,110,130,345] if mode=='samples' else range(169,217) if mode=='proof' else range(int(os.environ.get('LANTERN_FIRST','1')),int(os.environ.get('LANTERN_LAST','384'))+1)
output=Path(os.environ['LANTERN_OUTPUT']) if os.environ.get('LANTERN_OUTPUT') else R/('checks' if mode=='samples' else 'proof-frames' if mode=='proof' else 'frames')
output.mkdir(parents=True,exist_ok=True)
for f in frames:
 p=output/f'{f:04}.png'
 if p.exists() and mode!='samples' and os.environ.get('LANTERN_OVERWRITE')!='1':continue
 S.frame_set(f);S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
