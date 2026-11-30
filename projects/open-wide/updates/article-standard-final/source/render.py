from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=2
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'final'
if mode=='proof':frames=sorted(set(range(181,229))|{1,24,48,96,120,139,157,240,265,278,295,322,350,384})
elif mode=='samples':frames=[1,24,48,96,120,139,157,181,204,216,240,265,295,322,350,384]
else:frames=range(1,385)
for f in frames:
 target=D/'frames'/f'film-{f:04}.png'
 if '--reuse' in args and target.exists():continue
 s.frame_set(f);s.render.filepath=str(target);bpy.ops.render.render(write_still=True)
print('RENDER_COMPLETE',mode,flush=True)

