"""Current saved-native movie cameras, CPU Cycles only; read-only."""
import bpy,json,hashlib,time
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene;out=D/'checks/evidence-r4/movie-cycles';out.mkdir(parents=True,exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=640;S.render.resolution_y=360;S.render.resolution_percentage=100
rows=[]
for f,label in [(48,'ascent'),(175,'girl-mirror-discovery'),(264,'return'),(304,'floor'),(368,'flock'),(384,'final-pennant')]:
 S.frame_set(f);S.render.filepath=str(out/f'{f:04d}-{label}.png');t=time.time();bpy.ops.render.render(write_still=True)
 rows.append({'frame':f,'seconds':(f-1)/24,'path':S.render.filepath,'actual_camera':S.camera.name,'resolution':[640,360],'engine':'CYCLES','device':'CPU','samples':8,'seconds_to_render':time.time()-t})
(out/'manifest.json').write_text(json.dumps({'native_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'scope':'Actual current movie camera states; draft resolution and sampling; no artistic score. Native is not saved.','renders':rows},indent=2))
print('R4_MOVIE_CAMERA_DRAFTS_DONE',flush=True)
