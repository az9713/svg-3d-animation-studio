"""Exercise the delivered MP4 in a real local Edge video element, unmuted stereo graph."""
import json,threading,http.server,socketserver,functools
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
handler=functools.partial(Quiet,directory=str(D))
server=socketserver.TCPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    page=b.new_page(viewport={'width':1280,'height':720});page.goto(f'http://127.0.0.1:{server.server_address[1]}/film.mp4')
    result=page.evaluate('''async () => {
      const v=document.querySelector('video');v.muted=false;v.volume=1;
      const ac=new AudioContext();const src=ac.createMediaElementSource(v);const split=ac.createChannelSplitter(2);src.connect(split);src.connect(ac.destination);
      const sink=ac.createGain();sink.gain.value=0;sink.connect(ac.destination);
      const aa=[ac.createAnalyser(),ac.createAnalyser()];aa.forEach((a,i)=>{a.fftSize=2048;split.connect(a,i);a.connect(sink)});
      v.pause();v.currentTime=0;await ac.resume();await v.play();
      const rms=[0,0];const start=performance.now();
      while(!v.ended && performance.now()-start<20000){
        await new Promise(r=>setTimeout(r,100));
        aa.forEach((a,i)=>{const d=new Float32Array(a.fftSize);a.getFloatTimeDomainData(d);rms[i]=Math.max(rms[i],Math.sqrt(d.reduce((s,x)=>s+x*x,0)/d.length))});
      }
      const r={duration:v.duration,currentTime:v.currentTime,paused:v.paused,ended:v.ended,readyState:v.readyState,videoWidth:v.videoWidth,videoHeight:v.videoHeight,audioContext:ac.state,stereoPlaybackMaxRms:rms,videoPlaybackQuality:v.getVideoPlaybackQuality().toJSON?.()??{totalVideoFrames:v.getVideoPlaybackQuality().totalVideoFrames,droppedVideoFrames:v.getVideoPlaybackQuality().droppedVideoFrames},error:v.error?.message??null};v.pause();return r;
    }''')
    result['passed']=result['ended'] and abs(result['currentTime']-16)<.1 and result['error'] is None and min(result['stereoPlaybackMaxRms'])>.00001
    b.close()
server.shutdown();(D/'qa'/'browser-playback.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['passed']
