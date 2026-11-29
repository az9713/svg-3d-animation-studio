"""Independent delivery review. Run after a production thread finishes its movie."""
from publication_runtime import review_font, chrome_path
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, zipfile
from playwright.sync_api import sync_playwright
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).resolve().parent
films = {'lantern-shoal':'Lantern Shoal','ocean-downstairs':'An Ocean Downstairs','open-wide':'Open Wide, Your Majesty','one-more-tap':'One More Tap','chance-of-fingers':'A Chance of Fingers'}
def checksum(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def cmd(*args): return subprocess.check_output(args)
def verify(slug):
    folder = D / slug
    movie = folder / 'film.mp4'
    out = D/'screening'/slug
    out.mkdir(parents=True,exist_ok=True)
    data=json.loads(cmd('ffprobe','-v','error','-show_streams','-of','json',str(movie)))
    v=next(s for s in data['streams'] if s['codec_type']=='video')
    a=next(s for s in data['streams'] if s['codec_type']=='audio')
    assert v['avg_frame_rate']=='24/1' and int(v['nb_frames'])==384 and (v['width'],v['height'])==(1280,720)
    assert a['channels']==2 and abs(float(a['duration'])-16)<.06
    cmd('ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-map','0:a:0','-f','null','-')
    picture=cv2.VideoCapture(str(movie)); fingerprints=set(); prev=None; changes=[]
    sheet=Image.new('RGB',(1200,4*193),(17,23,25));pen=ImageDraw.Draw(sheet)
    font=review_font('segoeui.ttf',15)
    frames=[1,24,48,72,96,120,144,168,192,216,240,264,288,312,336,380]
    for n in range(1,385):
        ok,frame=picture.read();assert ok
        small=cv2.resize(frame,(240,135));fingerprints.add(hashlib.sha256(small.tobytes()).hexdigest())
        if prev is not None:changes.append(float(cv2.absdiff(prev,small).mean()))
        prev=small
        if n in frames:
            i=frames.index(n);x=i%4*300;y=i//4*193
            tile=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)).resize((300,169),Image.Resampling.LANCZOS)
            sheet.paste(tile,(x,y));pen.text((x+5,y+170),f'{(n-1)/24:.2f} s',fill='white',font=font)
    assert not picture.read()[0];picture.release();sheet.save(out/'decoded-storyboard.jpg',quality=93)
    audio=np.frombuffer(cmd('ffmpeg','-v','error','-i',str(movie),'-vn','-ac','2','-ar','24000','-f','f32le','-'),np.float32)
    assert audio.size>=24000*2*15.99 and np.isfinite(audio).all() and np.sqrt((audio**2).mean())>.003
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=chrome_path(),headless=True,args=['--autoplay-policy=no-user-gesture-required'])
        page=browser.new_page();page.goto(movie.as_uri())
        play=page.locator('video').evaluate("""async v=>{v.pause();v.currentTime=0;v.muted=false;const end=new Promise((ok,no)=>{v.onended=ok;v.onerror=no;setTimeout(()=>no('No end event'),36000)});await v.play();await end;return {ended:v.ended,seconds:v.currentTime,muted:v.muted,dropped:v.getVideoPlaybackQuality().droppedVideoFrames,audioBytes:v.webkitAudioDecodedByteCount}}""")
        browser.close()
    assert play['ended'] and not play['muted'] and play['audioBytes']>0 and abs(play['seconds']-16)<.06
    with zipfile.ZipFile(folder/'receipts.zip') as z:
        assert z.testzip() is None
        assert not any(Path(x).name.lower()=='.env' for x in z.namelist())
        env_file=D.parents[1]/'.env'
        if env_file.is_file():
            values=[line.partition('=')[2].strip().strip('"').strip("'").encode() for line in env_file.read_text(encoding='utf-8-sig').splitlines() if '=' in line and not line.lstrip().startswith('#')]
            values=[value for value in values if len(value)>=16]
            for info in z.infolist():
                if info.filename.lower().endswith(('.json','.py','.md','.txt','.log','.csv','.html','.yaml','.yml','.ps1')):
                    blob=z.read(info)
                    assert not any(value in blob for value in values),f'Remove credential from {info.filename}'
    result={'title':films[slug],'sha256':checksum(movie),'duration':v['duration'],'frames':384,'dimensions':[1280,720],'frame_rate':'24/1','audio_codec':a['codec_name'],'audio_channels':a['channels'],'decoded_frame_fingerprints':len(fingerprints),'browser':play,'receipt_sha256':checksum(folder/'receipts.zip')}
    (out/'independent-playback.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('film',choices=list(films));verify(ap.parse_args().film)

