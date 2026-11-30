"""Encode the locally rendered image sequence; all outputs remain inside this film folder."""
from pathlib import Path
import subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
def run(args):subprocess.run(args,check=True)
def encode(proof=False):
 start=181 if proof else 1;count=48 if proof else 384;out=D/('proof.mp4' if proof else'film-master.mp4')
 args=['ffmpeg','-v','error','-y','-threads','2','-framerate','24','-start_number',str(start),'-i',str(D/'frames/film-%04d.png')]
 if proof:args+=['-ss','7.5']
 args+=['-i',str(D/'audio/mix.wav'),'-map','0:v:0','-map','1:a:0','-frames:v',str(count),'-t',str(count/24),'-c:v','libx264','-threads','3','-preset','slow','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-ac','2','-ar','48000','-b:a','192k','-movflags','+faststart',str(out)]
 run(args)
 if not proof:run(['ffmpeg','-v','error','-y','-i',str(out),'-c:v','libx264','-threads','3','-preset','slow','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-ac','2','-b:a','160k','-movflags','+faststart',str(D/'film.mp4')])
def sheet(proof=False):
 frames=[181,188,196,204,212,220] if proof else[1,24,48,72,96,120,139,157,181,204,216,240,265,295,336,365]
 cols=3 if proof else 4;tw=384 if proof else 320;th=216 if proof else 180
 im=Image.new('RGB',(tw*cols,(th+24)*((len(frames)+cols-1)//cols)),(32,35,40));draw=ImageDraw.Draw(im)
 font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',13)
 for i,f in enumerate(frames):
  tile=Image.open(D/'frames'/f'film-{f:04}.png').convert('RGB').resize((tw,th),Image.Resampling.LANCZOS)
  x=i%cols*tw;y=i//cols*(th+24);im.paste(tile,(x,y));draw.text((x+8,y+th+4),f'{(f-1)/24:.3f}s · frame {f}',font=font,fill='white')
 im.save(D/('qa/proof-contact-sheet.jpg' if proof else'contact-sheet.jpg'),quality=93)
if __name__=='__main__':
 proof='proof' in sys.argv;encode(proof);sheet(proof)
