from pathlib import Path
import json,subprocess,hashlib,zipfile
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent;O=D/'Rim-and-wing-review.mp4'
ref=D.parent/'borrowed-minute-review'/'03-the-answer.png'
audio=D.parent/'borrowed-minute-film'/'audio'/'mix.wav'
digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
font=ImageFont.truetype('segoeui.ttf',23)
still=Image.open(ref).convert('RGB').resize((960,540),Image.Resampling.LANCZOS)
template=Image.new('RGB',(1920,594),(26,23,20))
title=ImageDraw.Draw(template)
title.text((20,12),'LOCAL BLENDER PROOF',font=font,fill='#eddcc2')
title.text((979,12),'APPROVED EMBRACE',font=font,fill='#eddcc2')
template.paste(still,(960,54))
# Match the existing wood hinge cue at 10.69 s with the onset of the wing turn.
process=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x594','-r','24','-i','-','-ss','9.77','-t','2','-i',str(audio),'-map','0:v','-map','1:a','-af','afade=t=in:d=0.035,afade=t=out:st=1.94:d=0.06','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t','2',str(O)],stdin=subprocess.PIPE)
for i in range(1,49):
 im=Image.open(D/'frames'/f'proof-{i:02}.png').convert('RGB');template.paste(im,(0,54));process.stdin.write(template.tobytes())
process.stdin.close();assert process.wait()==0
v=cv.VideoCapture(str(O));count=0;prs=[];left=[];phases=[1,18,30,48];sheet=Image.new('RGB',(1280,412),(26,23,20))
labels=['In the shell','Crossing the rim','Feet landed','Wing settled']
smallfont=ImageFont.truetype('segoeui.ttf',18)
while True:
 ok,frame=v.read()
 if not ok:break
 count+=1;l=frame[54:,:960];r=frame[54:,960:]
 left.append(cv.PSNR(l,cv.imread(str(D/'frames'/f'proof-{count:02}.png'))))
 prs.append(cv.PSNR(r,np.asarray(still)[:,:,::-1]))
 if count in phases:
  i=phases.index(count)
  pic=Image.fromarray(cv.cvtColor(l,cv.COLOR_BGR2RGB)).resize((320,180),Image.Resampling.LANCZOS)
  sheet.paste(pic,(320*i,28))
  ImageDraw.Draw(sheet).text((320*i+8,3),labels[i],font=smallfont,fill='white')
 if count==48:
  pair=Image.fromarray(cv.cvtColor(frame,cv.COLOR_BGR2RGB));pair.save(D/'Final-pose-comparison.jpg',quality=94)
v.release();assert count==48 and min(left)>30 and min(prs)>30,(count,min(left),min(prs))
sheet.crop((0,0,1280,208)).save(D/'Four-beats.jpg',quality=94)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(O)]))
assert all(float(t['duration'])==2 for t in info['streams'])
assert info['streams'][0]['avg_frame_rate']=='24/1'
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(O),'-f','null','-'],check=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',args=['--autoplay-policy=no-user-gesture-required'])
 page=b.new_page();page.goto(O.as_uri());v=page.locator('video')
 play=v.evaluate("""async v=>{v.pause();v.currentTime=0;v.muted=false;const ended=new Promise((r,j)=>{v.addEventListener('ended',r,{once:true});setTimeout(()=>j('timeout'),8000)});await v.play();await ended;return {ended:v.ended,seconds:v.currentTime,muted:v.muted,frames:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames,audioBytes:v.webkitAudioDecodedByteCount}}""");b.close()
assert play['ended'] and play['audioBytes'] and not play['muted']
q={'sha256':digest(O),'approved_reference_sha256':digest(ref),'frames':count,'fps':24,'seconds':2.0,'native_scene_sha256':digest(D/'Rim and wing.blend'),'minimum_psnr_db_against_blender_left':min(left),'minimum_psnr_db_against_approved_right':min(prs),'chrome':play}
(D/'playback.json').write_text(json.dumps(q,indent=2));print(q)

