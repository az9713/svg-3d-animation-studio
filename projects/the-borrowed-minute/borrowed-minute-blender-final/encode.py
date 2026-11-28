"""Encode exactly the 360 rendered frames and mux the approved stereo mix."""
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent
assert [p.name for p in sorted((D/'frames').glob('film-*.jpg'))]==[f'film-{f:03}.jpg' for f in range(1,361)]
def run(args):subprocess.run(['ffmpeg','-loglevel','error','-y']+list(map(str,args)),check=True)
run(['-framerate','24','-start_number','1','-i',D/'frames/film-%03d.jpg','-frames:v','360','-an','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',D/'picture.mp4'])
run(['-i',D/'picture.mp4','-i',D/'audio/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',D/'The-Borrowed-Minute.mp4'])

