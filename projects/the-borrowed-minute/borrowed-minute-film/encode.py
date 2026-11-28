"""Mux the 360 Blender frames with the original stereo audio master."""
from pathlib import Path
import subprocess
from PIL import Image

base = Path(__file__).resolve().parent
for number in range(1, 361):
    with Image.open(base / 'frames' / f'frame_{number:04d}.jpg') as im:
        if im.size != (1280,720):
            raise ValueError(f'Unexpected dimensions at {number}')
        im.verify()
out = base / 'The-Borrowed-Minute.mp4'
subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-framerate','24',
    '-start_number','1','-i',str(base/'frames/frame_%04d.jpg'),'-i',str(base/'audio/mix.wav'),
    '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','slow','-crf','17',
    '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',
    '-metadata','title=The Borrowed Minute','-t','15',str(out)],check=True)
print(out, out.stat().st_size, flush=True)
