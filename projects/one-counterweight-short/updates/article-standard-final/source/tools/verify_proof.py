"""Verify a local two-second proof with the existing FFmpeg/Chrome workflow."""
import argparse,functools,hashlib,http.server,json,subprocess,threading
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright

def run(*args):
    return subprocess.check_output([str(x) for x in args])

def verify(path,width,height):
    path=path.resolve()
    meta=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',path))
    video=next(x for x in meta['streams'] if x['codec_type']=='video')
    sound=next(x for x in meta['streams'] if x['codec_type']=='audio')
    assert (video['width'],video['height'])==(width,height)
    assert video['avg_frame_rate']=='24/1' and int(video['nb_read_frames'])==48
    assert abs(float(meta['format']['duration'])-2)<.025
    assert sound['channels']==2 and sound['sample_rate']=='48000'
    run('ffmpeg','-v','error','-xerror','-i',path,'-map','0:v:0','-map','0:a:0','-f','null','-')
    pcm=np.frombuffer(run('ffmpeg','-v','error','-i',path,'-vn','-f','f32le','-'),np.float32).reshape(-1,2)
    rms=np.sqrt(np.mean(pcm**2,axis=0))
    assert min(rms)>.001 and np.isfinite(pcm).all()
    assert float(np.max(np.abs(pcm)))<1.001

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(path.parent)))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
            page=browser.new_page()
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            result=page.evaluate('''async filename => {
                const video=document.createElement('video');document.body.replaceChildren(video);
                video.src=filename;video.muted=false;video.volume=1;
                const context=new AudioContext(),source=context.createMediaElementSource(video);
                const splitter=context.createChannelSplitter(2),meters=[context.createAnalyser(),context.createAnalyser()];
                source.connect(splitter);source.connect(context.destination);
                for(let i=0;i<2;i++)splitter.connect(meters[i],i);
                await context.resume();let peaks=[0,0],samples=0;
                const timer=setInterval(()=>{samples++;for(let i=0;i<2;i++){
                    const data=new Float32Array(meters[i].fftSize);meters[i].getFloatTimeDomainData(data);
                    let sum=0;for(const x of data)sum+=x*x;peaks[i]=Math.max(peaks[i],Math.sqrt(sum/data.length));
                }},16);
                const done=new Promise((resolve,reject)=>{video.onended=resolve;video.onerror=()=>reject(Error('video error'));setTimeout(()=>reject(Error('playback timeout')),15000)});
                try{await video.play();await done;return{ended:video.ended,time:video.currentTime,muted:video.muted,volume:video.volume,channel_peak_rms:peaks,samples,dropped:video.getVideoPlaybackQuality().droppedVideoFrames,total_video_frames:video.getVideoPlaybackQuality().totalVideoFrames};}
                finally{clearInterval(timer);await context.close();}
            }''',path.name)
            browser.close()
    finally:
        server.shutdown();server.server_close()
    assert result['ended'] and not result['muted'] and min(result['channel_peak_rms'])>.001
    assert abs(result['time']-2)<.025
    receipt=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,
        frames=48,fps=24,width=width,height=height,duration_seconds=2,channels=2,sample_rate=48000,
        strict_decode='passed',decoded_rms=rms.tolist(),decoded_peak=float(np.max(np.abs(pcm))),browser=result,
        limits='Decode, levels and actual unmuted playback; not an artistic or perceptual-audio verdict.')
    path.with_suffix('.playback.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('proof',type=Path)
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--height',type=int,default=720)
    args=parser.parse_args()
    verify(args.proof,args.width,args.height)
