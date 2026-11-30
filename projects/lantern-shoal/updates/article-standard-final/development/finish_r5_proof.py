"""Encode/verify the bounded original-pipeline hug proof with cached audio only."""
from pathlib import Path
import subprocess,json,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;D=R/'checks/r5';F=D/'hug-proof-frames';out=D/'hug-proof.mp4'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frames=[F/f'{f:04}.png' for f in range(309,357)];assert all(p.exists() for p in frames)
subprocess.run(['ffmpeg','-y','-v','error','-threads','3','-framerate','24','-start_number','309','-i',str(F/'%04d.png'),'-ss',str(308/24),'-i',str(R/'audio/mix.wav'),'-frames:v','48','-t','2','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=next(s for s in probe['streams'] if s['codec_type']=='video');a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert v['nb_read_frames']=='48' and v['avg_frame_rate']=='24/1' and (v['width'],v['height'])==(1280,720) and a['channels']==2
check=subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],capture_output=True,check=True);assert not check.stderr.strip()
decoded=D/'hug-proof-decoded';decoded.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',str(out),'-q:v','2',str(decoded/'%03d.jpg')],check=True)
assert len(list(decoded.glob('*.jpg')))==48
sheet=Image.new('RGB',(1280,788),'#152f3b');draw=ImageDraw.Draw(sheet)
for i,f in enumerate([309,315,321,327,333,339,345,356]):
 im=Image.open(decoded/f'{f-308:03}.jpg').convert('RGB').resize((320,180));x=(i%4)*320;y=(i//4)*390;sheet.paste(im,(x,y));draw.text((x+8,y+188),f'Decoded native frame {f}',fill='#e8d0a0')
 im2=Image.open(decoded/f'{f-308:03}.jpg').convert('RGB');im2=im2.crop((350,180,750,560)).resize((300,180));sheet.paste(im2,(x+10,y+212))
sheet.save(D/'hug-proof-contact-sheet.png')
receipt={'native_sha256':sha(R/'lantern-shoal.blend'),'renderer_source_sha256':sha(R/'render_existing.py'),'proof_sha256':sha(out),'cached_mix_sha256':sha(R/'audio/mix.wav'),'source_frames':[309,356],'source_audio_seconds':[308/24,308/24+2],'decoded_frames':48,'fps':24,'size':[1280,720],'duration':float(probe['format']['duration']),'audio_channels':2,'full_decode_errors':check.stderr.decode(),'render':'Cycles CPU2samples3threads; saved native via original render_existing.py, isolated output directory','limits':'Bounded hug-transition excerpt; no full-film certification or independent artistic score.'}
(D/'hug-proof-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
