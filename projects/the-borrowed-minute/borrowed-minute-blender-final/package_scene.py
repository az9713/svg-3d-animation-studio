from pathlib import Path
import zipfile,zstandard,hashlib,json
D=Path(__file__).resolve().parent
scene=D/'The Borrowed Minute.blend'
with scene.open('rb') as f,zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True) as r:
    raw=r.read()
assert raw[:7]==b'BLENDER'
with zipfile.ZipFile(D/'Editable-Blender-film.zip','w',zipfile.ZIP_LZMA) as z:
    z.writestr(scene.name,raw)
    z.writestr('Open the film.md','# The Borrowed Minute\n\nOpen the .blend in Blender 5.3. For playback with the packed stereo soundtrack, select the scene “Master - local picture and stereo”. The scene “The Borrowed Minute - full performance” holds the characters, their animation, cameras and native hair curves. The soundtrack, photographs and font are packed. The performance is 360 frames at 24 fps.\n')
with zipfile.ZipFile(D/'Editable-Blender-film.zip') as z:assert z.read(scene.name)==raw
print('Editable ZIP bytes:',(D/'Editable-Blender-film.zip').stat().st_size)

