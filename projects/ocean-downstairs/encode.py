"""Encode the exact 384 rendered frames and generated stereo stems."""
from pathlib import Path
import subprocess,sys
D=Path(__file__).resolve().parent
ASS='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dialogue,Georgia,25,&H00FFFFFF,&H000000FF,&H00302419,&H80000000,0,0,0,0,100,100,0,0,1,1.6,0.7,2,60,60,28,1
Style: Title,Georgia,30,&H00E2F1FF,&H000000FF,&H00302419,&H80000000,0,0,0,0,100,100,1,0,1,1,0.7,8,60,60,25,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:00.90,Title,,0,0,0,,{\\fad(120,160)}AN OCEAN DOWNSTAIRS
Dialogue: 0,0:00:00.95,0:00:02.10,Dialogue,,0,0,0,,Come see the ray!
Dialogue: 0,0:00:05.25,0:00:06.65,Dialogue,,0,0,0,,Back a bit. Stop!
Dialogue: 0,0:00:08.15,0:00:10.00,Dialogue,,0,0,0,,You can fly with it down here!
'''
def run(args):subprocess.run(['ffmpeg','-hide_banner','-y',*args],cwd=D,check=True)
def main():
 (D/'dialogue.ass').write_text(ASS,encoding='utf-8-sig')
 if '--proof' in sys.argv:
  assert all((D/'proof-frames'/f'frame_{f:04d}.png').exists() for f in range(121,169))
  run(['-framerate','24','-start_number','121','-i','proof-frames/frame_%04d.png','-ss','5','-i','audio/mix.wav','-map','0:v:0','-map','1:a:0','-frames:v','48','-t','2','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-threads','4','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','proof.mp4']);return
 assert all((D/'frames'/f'frame_{f:04d}.png').exists() for f in range(1,385))
 inputs=['-framerate','24','-start_number','1','-i','frames/frame_%04d.png','-i','audio/mix.wav','-map','0:v:0','-map','1:a:0','-frames:v','384','-t','16','-vf','ass=dialogue.ass','-c:v','libx264','-preset','slow','-pix_fmt','yuv420p','-threads','4','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart']
 run([*inputs,'-crf','16','master.mp4']);run([*inputs,'-crf','20','film.mp4'])
 if (D/'film.mp4').stat().st_size>=10*1024**2:run([*inputs,'-crf','22','film.mp4'])
if __name__=='__main__':main()
