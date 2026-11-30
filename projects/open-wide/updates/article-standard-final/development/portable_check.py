"""Open a copied packed scene without its external audio/art files, then render it."""
from pathlib import Path
import bpy,hashlib,json
D=Path(__file__).resolve().parent;opened=Path(bpy.data.filepath)
assert not (opened.parent/'audio/mix.wav').exists()
sound=next(x for x in bpy.data.sounds if x.packed_file)
packed=bytes(sound.packed_file.data)
assert hashlib.sha256(packed).hexdigest()==hashlib.sha256((D/'audio/mix.wav').read_bytes()).hexdigest()
font=next(f for f in bpy.data.fonts if f.packed_file)
s=bpy.data.scenes['Open Wide • editable manuscript stage'];bpy.context.window.scene=s
s.frame_set(181);s.render.filepath=str(D/'qa/portable-render.png');s.render.resolution_percentage=100
bpy.ops.render.render(write_still=True)
(D/'qa/portable-scene.json').write_text(json.dumps(dict(copied_scene_without_external_assets=True,external_mix_absent=True,embedded_stereo_mix_bytes=len(packed),embedded_mix_sha256=hashlib.sha256(packed).hexdigest(),packed_font=font.name,rendered_frame=181,render='qa/portable-render.png'),indent=2))
print('PORTABLE_SCENE_RENDER_PASSED')
