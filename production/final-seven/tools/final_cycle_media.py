"""Existing native Blender -> cached WAV -> FFmpeg -> Chrome checks, parameterized.

This orchestration does not build or revise creative assets. Every run is bound
to a frozen native hash. Output stays separate from original released movies.
"""
from datetime import datetime, timezone
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import argparse, hashlib, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def command(args):
    return subprocess.check_output([str(a) for a in args])

def ff(*args):
    return command(['ffmpeg','-hide_banner','-loglevel','error','-y',*args])

def verify(config):
    native, audio, outdir = (R/config[k] for k in ['native','audio','output'])
    assert sha(native) == config['native_sha256']
    assert sha(audio) == config['audio_sha256']
    helper_bytes=Path(__file__).read_bytes()
    (outdir/'media-helper-used.py').write_bytes(helper_bytes)
    n, fps = config['frames'], 24
    ext=config.get('frame_extension','jpg')
    assert ext in {'jpg','png'}
    pattern=outdir/f'frames/frame-%04d.{ext}'
    duration = n/fps
    frames = sorted((outdir/'frames').glob(f'frame-*.{ext}'))
    assert [int(p.stem.split('-')[-1]) for p in frames] == list(range(1,n+1))
    for p in frames:
        with Image.open(p) as im:
            assert im.size == (1280,720)
            im.verify()
        assert p.stat().st_mtime_ns > native.stat().st_mtime_ns
    movie = outdir/'film.mp4'
    ff('-framerate',fps,'-start_number',1,'-i',pattern,'-i',audio,
       '-t',duration,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','18',
       '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-map_metadata','-1',
       '-movflags','+faststart',movie)
    probe = json.loads(command(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',movie]))
    v = next(s for s in probe['streams'] if s['codec_type']=='video')
    a = next(s for s in probe['streams'] if s['codec_type']=='audio')
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames'])) == (1280,720,'24/1',n)
    assert abs(float(probe['format']['duration'])-duration)<1/fps
    assert (a['channels'],int(a['sample_rate'])) == (2,48000)
    ff('-xerror','-i',movie,'-f','null','-')
    def pcm(p):
        return np.frombuffer(ff('-i',p,'-t',duration,'-vn','-ac',2,'-ar',48000,'-f','f32le','-'),dtype=np.float32).reshape(-1,2)
    decoded, source = pcm(movie), pcm(audio)
    length = min(len(decoded),len(source))
    corr = [float(np.corrcoef(decoded[:length,c],source[:length,c])[0,1]) for c in range(2)]
    peak = float(np.abs(decoded).max())
    rms = np.sqrt(np.mean(decoded*decoded,axis=0)).tolist()
    assert np.isfinite(decoded).all() and min(corr)>.98 and .001<peak<1.01
    small = np.frombuffer(ff('-i',movie,'-vf','scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'),dtype=np.uint8).reshape(-1,90,160,3)
    assert len(small)==n
    differences = np.mean(np.abs(np.diff(small.astype(np.int16),axis=0)),axis=(1,2,3))
    correspondence=[]
    for frame in config.get('keyframes',[1,n//2,n]):
        pixels = np.frombuffer(ff('-i',movie,'-vf',f'select=eq(n\\,{frame-1})','-frames:v',1,'-pix_fmt','rgb24','-f','rawvideo','-'),dtype=np.uint8).reshape(720,1280,3)
        original = np.asarray(Image.open(frames[frame-1]).convert('RGB'),dtype=float)
        psnr = float(10*np.log10(255**2/max(1e-8,np.mean((original-pixels)**2))))
        assert psnr>30
        Image.fromarray(pixels).save(outdir/f'key-{frame:04d}.jpg',quality=95)
        correspondence.append({'frame':frame,'psnr_to_native_source_frame':psnr})
    for indices,columns,thumb,cell,outname in [
        (list(range(n)),16,(160,90),(160,114),'all-frames.jpg'),
        (sorted(set([*range(0,n,12),n-1,*[f-1 for f in config.get('keyframes',[])]])),4,(480,270),(480,300),'half-second-sequence.jpg')]:
        atlas=Image.new('RGB',(columns*cell[0],((len(indices)+columns-1)//columns)*cell[1]),'#101820')
        draw=ImageDraw.Draw(atlas)
        for i,index in enumerate(indices):
            with Image.open(frames[index]) as im:
                atlas.paste(im.convert('RGB').resize(thumb),((i%columns)*cell[0],(i//columns)*cell[1]+22))
            draw.text(((i%columns)*cell[0]+4,(i//columns)*cell[1]+4),f'f{index+1}  {index/fps:.3f}s',fill='white')
        atlas.save(outdir/outname,quality=94)
    proof_receipts=[]
    for first,last in config.get('proof_ranges',[]):
        assert last-first+1==48
        proof=outdir/f'proof-{first:03d}-{last:03d}.mp4'
        ff('-framerate',24,'-start_number',first,'-i',pattern,
           '-ss',(first-1)/24,'-i',audio,'-t',2,'-map','0:v:0','-map','1:a:0',
           '-c:v','libx264','-crf',18,'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
           '-map_metadata','-1','-movflags','+faststart',proof)
        pr=json.loads(command(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',proof]))
        pv=next(s for s in pr['streams'] if s['codec_type']=='video')
        assert int(pv['nb_read_frames'])==48
        proof_receipts.append({'file':proof.name,'sha256':sha(proof),'source_frames':[first,last],'audio_offset_s':(first-1)/24,'frames':48})
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args): pass
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(outdir)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
            page=browser.new_page(viewport={'width':1280,'height':760})
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            playback=page.evaluate('''async () => {
                const v=document.createElement('video');v.controls=true;v.width=1280;document.body.replaceChildren(v);
                v.src='film.mp4';v.muted=false;v.volume=1;
                const ctx=new AudioContext(),src=ctx.createMediaElementSource(v),analyser=ctx.createAnalyser();
                src.connect(analyser);analyser.connect(ctx.destination);await ctx.resume();
                const data=new Float32Array(analyser.fftSize);let peak=0,presented=0;
                function sample(_,m){presented=m.presentedFrames;analyser.getFloatTimeDomainData(data);for(const x of data)peak=Math.max(peak,Math.abs(x));if(!v.ended)v.requestVideoFrameCallback(sample)}
                v.requestVideoFrameCallback(sample);
                const done=new Promise((ok,no)=>{v.onended=ok;v.onerror=()=>no(Error(v.error?.message||'playback error'));setTimeout(()=>no(Error('playback timeout')),30000)});
                await v.play();await done;const q=v.getVideoPlaybackQuality();
                const result={ended:v.ended,time:v.currentTime,duration:v.duration,muted:v.muted,volume:v.volume,audio_analyser_peak:peak,presentedFrames:presented,totalVideoFrames:q.totalVideoFrames,droppedVideoFrames:q.droppedVideoFrames,error:v.error?.message||null};
                await ctx.close();return result;
            }''')
            page.screenshot(path=str(outdir/'playback.png'))
            browser.close()
        assert playback['ended'] and not playback['muted'] and playback['audio_analyser_peak']>.001 and playback['error'] is None
    finally:
        server.shutdown();server.server_close()
    report={'utc':datetime.now(timezone.utc).isoformat(),'scope':'Final user-capped native-film technical checks. No artistic, general anatomy, collision or perceptual-audio acceptance.',
            'native':config['native'],'native_sha256':sha(native),'film_sha256':sha(movie),'audio_sha256':sha(audio),
            'configuration':config,'verification_helper_sha256':hashlib.sha256(helper_bytes).hexdigest(),
            'frames':n,'fps':24,'size':[1280,720],'duration_s':duration,'strict_decode':True,
            'browser':playback,'audio_source_correlations':corr,'decoded_peak':peak,'decoded_rms':rms,
            'adjacent_frame_mean_difference_max':float(differences.max()),'adjacent_frame_differences':differences.tolist(),
            'keyframe_correspondence':correspondence,'proofs':proof_receipts,
            'source_frame_sha256':{p.name:sha(p) for p in frames}}
    (outdir/'full-film-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['source_frame_sha256','adjacent_frame_differences']},indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('config',type=Path);args=ap.parse_args()
    verify(json.loads(args.config.read_text()))
