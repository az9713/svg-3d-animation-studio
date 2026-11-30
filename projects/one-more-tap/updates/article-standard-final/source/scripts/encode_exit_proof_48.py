from pathlib import Path
import subprocess,json,hashlib
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1];folder=D/'checks'/'exit-proof-r4';out=D/'checks'/'exit-native-cpu-r4-48f.mp4'
receipt=json.loads((D/'checks'/'final-proof-render-receipt-r4.json').read_text());assert receipt['native_sha256']==hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest();
frames=list(range(300,348));assert all((folder/f'frame-{f:03}.png').exists() for f in frames)
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-start_number','300','-i',str(folder/'frame-%03d.png'),'-ss',str(299/24),'-i',str(D/'audio'/'mix.wav'),'-t',str(48/24),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True)
raw=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)],text=True);probe=json.loads(raw);video=next(s for s in probe['streams'] if s['codec_type']=='video');audio=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert int(video['nb_read_frames'])==48;assert video['avg_frame_rate']=='24/1';assert audio['channels']==2
subprocess.run(['ffmpeg','-v','error','-threads','3','-i',str(out),'-f','null','-'],check=True)
sheet=Image.new('RGB',(1920,8*200),(16,20,25));draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
except OSError:font=ImageFont.load_default()
for k,f in enumerate(frames):
 im=Image.open(folder/f'frame-{f:03}.png').convert('RGB');im.thumbnail((320,180));x=(k%6)*320;y=(k//6)*200;sheet.paste(im,(x,y));draw.text((x+5,y+181),f'Native frame {f}',font=font,fill=(235,235,235))
sheet.save(D/'checks'/'exit-native-contact-sheet-r4-48f.jpg',quality=94)
report=dict(artifact=str(out),frame_range=[300,347],decoded_frames=int(video['nb_read_frames']),fps=24,width=video['width'],height=video['height'],duration_s=float(probe['format']['duration']),audio_codec=audio['codec_name'],audio_channels=audio['channels'],cached_mix_excerpt_start_s=299/24,cached_mix_excerpt_duration_s=48/24,full_decode_passed=True,render_backend='CPU Cycles, 3 threads, 4 samples, film camera',native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),video_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),scope='Exact two-second partial exit proof. All48 frames freshly rendered from the final frozen native. No frame reuse and no full-film render.',render_receipt='final-proof-render-receipt-r4.json')
(D/'checks'/'exit-proof-r4-48f.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
