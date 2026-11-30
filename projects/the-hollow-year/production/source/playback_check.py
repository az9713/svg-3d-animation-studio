"""Play the delivered MP4 from start to finish in a real Chromium-based browser."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from pathlib import Path
import functools,json,os
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent.parent
class Local(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Local,directory=str(p)))
worker=Thread(target=server.serve_forever,daemon=True);worker.start()
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
        page=browser.new_page()
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        receipt=page.evaluate("""async () => {
            const v=document.createElement('video');document.body.replaceChildren(v);
            v.src='The%20Hollow%20Year.mp4';v.controls=true;
            const context=new AudioContext();
            const analyser=context.createAnalyser();const src=context.createMediaElementSource(v);
            src.connect(analyser);analyser.connect(context.destination);
            const data=new Float32Array(1024);let maxima=[0,0,0,0],seasons=new Set(),callbacks=0;
            const inspect=() => {
                let k=Math.min(3,Math.floor(v.currentTime/4));seasons.add(k);
                analyser.getFloatTimeDomainData(data);
                maxima[k]=Math.max(maxima[k],Math.sqrt(data.reduce((a,b)=>a+b*b,0)/data.length));
                callbacks++;if(!v.ended)v.requestVideoFrameCallback(inspect);
            };
            v.requestVideoFrameCallback(inspect);await context.resume();
            const done=new Promise((resolve,reject)=>{
                v.onended=resolve;v.onerror=()=>reject(new Error('media error '+v.error.code));
                setTimeout(()=>reject(new Error('playback timeout')),45000);
            });
            await v.play(); await done;
            return {ended:v.ended,seconds:v.duration,seasons_seen:[...seasons],callbacks,
                decoded_audio_peak_rms_per_season:maxima,decoded_video_frames:v.getVideoPlaybackQuality().totalVideoFrames,
                dropped_video_frames:v.getVideoPlaybackQuality().droppedVideoFrames};
        }""")
        receipt['browser']='Microsoft Edge '+browser.version;browser.close()
    assert receipt['ended'] and receipt['seconds']==16 and len(receipt['seasons_seen'])==4
    assert min(receipt['decoded_audio_peak_rms_per_season'])>.01 and receipt['callbacks']>100
    (p/'proofs/playback-check.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
    print(json.dumps(receipt,indent=2))
finally:server.shutdown();server.server_close()
