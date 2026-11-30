from pathlib import Path
import subprocess,json,hashlib
import cv2
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent;p=D/'proof.mp4'
v=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(p)]));video=next(x for x in v['streams'] if x['codec_type']=='video');assert int(video['nb_read_frames'])==48
cap=cv2.VideoCapture(str(p));sheet=Image.new('RGB',(1280,1140),(18,25,29));pen=ImageDraw.Draw(sheet);ids=[0,9,19,29,39,47];fingerprints=[]
for j in range(48):
 ok,f=cap.read();assert ok
 fingerprints.append(hashlib.sha256(f.tobytes()).hexdigest())
 if j in ids:
  i=ids.index(j);x=i%2*640;y=i//2*380;im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).resize((640,360));sheet.paste(im,(x,y));pen.text((x+8,y+363),f'{5+j/24:.3f} s in film',fill='white')
assert len(set(fingerprints))==48;cap.release();sheet.save(D/'checks/proof-contact-sheet.jpg',quality=94)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED']);page=b.new_page();page.goto(p.as_uri())
 result=page.locator('video').evaluate('''async v=>{v.muted=false;const end=new Promise((ok,no)=>{v.onended=ok;v.onerror=no;setTimeout(()=>no('timeout'),8000)});await v.play();await end;return {ended:v.ended,muted:v.muted,duration:v.duration,audioDecodedBytes:v.webkitAudioDecodedByteCount}}''');b.close()
assert result['ended'] and not result['muted'] and result['audioDecodedBytes']>0
(D/'checks/proof-qa.json').write_text(json.dumps(dict(decoded_frames=48,unique_frames=48,dimensions=[1280,720],playback=result),indent=2));print('PROOF_QA_OK',result,flush=True)
