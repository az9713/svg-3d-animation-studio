from pathlib import Path
import json,subprocess,hashlib,zipfile,shutil,sys
import numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
def run(args):return subprocess.check_output(args,stderr=subprocess.STDOUT)
def probe(p):return json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
if __name__=='__main__':
 files=sorted((R/'frames').glob('*.png'));assert len(files)==384,len(files)
 # Preserve the originally inspected proof, then refresh the delivery proof from
 # the identical final scene after the shoreline-only material correction.
 if not (R/'proof-before-final-material.mp4').exists():shutil.copy2(R/'proof.mp4',R/'proof-before-final-material.mp4')
 run(['ffmpeg','-y','-v','error','-framerate','24','-start_number','169','-i',str(R/'frames'/'%04d.png'),'-ss','7','-i',str(R/'audio'/'mix.wav'),'-frames:v','48','-t','2','-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(R/'proof.mp4')])
 # Preserve a higher bitrate local master and a Space-sized delivery encode.
 for name,crf in [('film-master.mp4','17'),('film.mp4','23')]:
  run(['ffmpeg','-y','-v','error','-threads','3','-framerate','24','-start_number','1','-i',str(R/'frames'/'%04d.png'),'-i',str(R/'audio'/'mix.wav'),'-frames:v','384','-t','16','-c:v','libx264','-threads','3','-preset','medium','-crf',crf,'-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart',str(R/name)])
 pr=probe(R/'film.mp4');video=next(s for s in pr['streams'] if s['codec_type']=='video');aud=next(s for s in pr['streams'] if s['codec_type']=='audio');assert video['nb_read_frames']=='384';assert video['width']==1280 and video['height']==720 and video['avg_frame_rate']=='24/1';assert aud['channels']==2
 decode=run(['ffmpeg','-v','error','-i',str(R/'film.mp4'),'-f','null','-']).decode();assert not decode.strip(),decode
 raw=run(['ffmpeg','-v','error','-i',str(R/'film.mp4'),'-vn','-f','f32le','-ar','48000','-ac','2','-']);a=np.frombuffer(raw,np.float32).reshape(-1,2)
 audio=dict(samples=len(a),rms=np.sqrt(np.mean(a*a,axis=0)).tolist(),peak=np.max(abs(a),axis=0).tolist(),stereo_difference_rms=float(np.sqrt(np.mean((a[:,0]-a[:,1])**2))),channel_correlation=float(np.corrcoef(a.T)[0,1]))
 crowd_a=np.array(Image.open(R/'frames'/'0337.png').convert('RGB'))[185:290,790:1210].astype(float);crowd_b=np.array(Image.open(R/'frames'/'0371.png').convert('RGB'))[185:290,790:1210].astype(float)
 crowd_motion=dict(roi='x=790..1209,y=185..289, passenger heads/arms and upper deck',frames=[337,371],changed_pixels_above_10=int(np.sum(np.max(abs(crowd_a-crowd_b),axis=2)>10)),mean_absolute_difference=float(np.mean(abs(crowd_a-crowd_b))))
 for i,(f,name) in enumerate([(23,'01-the-drawing'),(198,'02-lantern-over-safe-channel'),(365,'03-everybody-saw-it')]):
  shutil.copy2(R/'frames'/f'{f:04}.png',R/f'keyframe-{name}.png');Image.open(R/'frames'/f'{f:04}.png').convert('RGB').save(R/f'keyframe-{name}.jpg',quality=94)
 # Contact sheet is decoded from the actual final MP4.
 D=R/'decoded';D.mkdir(exist_ok=True)
 run(['ffmpeg','-y','-v','error','-i',str(R/'film.mp4'),'-vf',"select='not(mod(n,24))'",'-vsync','0',str(D/'%02d.jpg')])
 sheet=Image.new('RGB',(1280,4*205),'#10212d');dr=ImageDraw.Draw(sheet)
 for i,p in enumerate(sorted(D.glob('*.jpg'))):
  x=(i%4)*320;y=(i//4)*205;sheet.paste(Image.open(p).resize((320,180)),(x,y));dr.text((x+8,y+185),f'{i:02d}.0 seconds',fill='#eedab3')
 sheet.save(R/'contact-sheet.jpg',quality=92)
 report=dict(delivery='film.mp4',size_bytes=(R/'film.mp4').stat().st_size,master_bytes=(R/'film-master.mp4').stat().st_size,decoded_video_frames=int(video['nb_read_frames']),width=1280,height=720,fps='24/1',duration=float(pr['format']['duration']),full_decode_errors=decode,audio=audio,crowd_motion=crowd_motion,proof=probe(R/'proof.mp4'),sha256={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in ['film.mp4','film-master.mp4','proof.mp4','lantern-shoal.blend']},native_audio_playback='Windows winsound.PlaySound completed successfully on 16-second stereo mix; this is a playback API check, not an independent human listening review.')
 assert report['size_bytes']<10*1024*1024
 (R/'media-qa.json').write_text(json.dumps(report,indent=2))
 scene=json.loads((R/'scene-qa.json').read_text())
 (R/'QA.md').write_text(f'''# Delivery QA\n\n- Actual final MP4: {report['decoded_video_frames']} decoded frames, {report['width']}×{report['height']}, {report['fps']} fps, {report['duration']} seconds.\n- Space encode: {report['size_bytes']:,} bytes; master: {report['master_bytes']:,} bytes.\n- Full FFmpeg decode returned no errors.\n- Stereo AAC: RMS left/right {audio['rms']}; peak {audio['peak']}; L–R difference RMS {audio['stereo_difference_rms']:.6f}.\n- Waving-passenger ROI: {crowd_motion['changed_pixels_above_10']} pixels changed by more than 10/255 between final frames 337 and 371.\n- Kite endpoint gaps: hand {scene['max_hand_error']}, bridle {scene['max_bridle_error']}; minimum visible rock clearance {scene['min_rock_clearance']:.5f} illustrative units.\n- Seventeen SVG byte-budget checks and structural-reference checks passed. Dad head alpha helper found no enclosed transparency candidates.\n- Keyframes are the exact saved same-rig Blender frames; contact sheet comes from final MP4 decode.\n- Original two-second proof was inspected before full render; final proof was refreshed from identical final frames after the harbor material repair. The originally inspected proof is preserved locally as proof-before-final-material.mp4.\n\nThis is self-review of an illustrated 2.5D film, not an independent audience review, full cloth/fluid simulation, or lip-sync performance. Native Windows playback is verified separately; decoder and channel measurements do not constitute an independent listening review.\n''',encoding='utf8')
 print(json.dumps({k:v for k,v in report.items() if k not in ['proof','sha256']},indent=2))

