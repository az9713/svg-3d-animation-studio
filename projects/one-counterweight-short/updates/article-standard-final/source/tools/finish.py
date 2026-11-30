"""Encode the actual Blender frames, check playback, and build the editable edition."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
import argparse, hashlib, json, math, shutil, subprocess, time, zipfile
import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):return subprocess.check_output([str(x) for x in args])
def ff(*args):return run('ffmpeg','-hide_banner','-loglevel','error','-y',*args)
def inspect(d):
    film=d/'film.mp4'
    streams=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',film))
    video,audio=streams['streams']
    assert (video['width'],video['height'],video['avg_frame_rate'],int(video['nb_read_frames']))==(1280,720,'24/1',288)
    assert audio['channels']==2 and audio['sample_rate']=='48000' and abs(float(streams['format']['duration'])-12)<.01
    pcm=np.frombuffer(ff('-i',film,'-map','0:a:0','-f','f32le','-'),np.float32).reshape(-1,2)
    levels=np.sqrt(np.mean(pcm**2,axis=0))
    assert min(levels)>.012 and np.max(abs(pcm))<1.01
    from scipy.io import wavfile
    rate,source_pcm=wavfile.read(d/'audio'/'mix.wav')
    ref=source_pcm.astype(np.float32)/32768
    decoded=pcm[:len(ref)]
    corr=float(np.sum(ref*decoded)/np.sqrt(np.sum(ref**2)*np.sum(decoded**2)))
    assert rate==48000 and corr>.96
    cues=json.loads((d/'audio'/'cues.json').read_text())
    if (d/'motion.json').exists():
        bell_time=next(row[1] for row in cues if row[0]=='bell')
        assert abs(bell_time-json.loads((d/'motion.json').read_text())['contact_seconds'])<1e-6
    small=np.frombuffer(ff('-i',film,'-vf','scale=160:90','-pix_fmt','rgb24','-f','rawvideo','-'),np.uint8).reshape(-1,90,160,3)
    assert len(small)==288
    diffs=np.mean(abs(np.diff(small.astype(np.int16),axis=0)),axis=(1,2,3))
    assert diffs.max()<12 and (diffs>.03).sum()>80
    chosen=[1,153,235] if d.name.startswith('the-last') else [39,162,json.loads((d/'motion.json').read_text())['clapper_contact_frame']]
    thumbs=[];scores=[]
    for i in chosen:
        out=d/f'frame-{i:03}.jpg'
        source=d/'frames'/f'frame-{i:04}.jpg'
        ff('-i',film,'-vf',f'select=eq(n\\,{i-1})','-frames:v','1','-q:v','2',out)
        a=np.array(Image.open(source),dtype=float);b=np.array(Image.open(out),dtype=float)
        psnr=10*math.log10(255**2/max(1e-8,np.mean((a-b)**2)));scores.append(round(psnr,2));assert psnr>32
        thumbs.append(Image.open(out).resize((480,270),Image.Resampling.LANCZOS))
    board=Image.new('RGB',(1440,302),'#121c24');draw=ImageDraw.Draw(board)
    for j,(i,img) in enumerate(zip(chosen,thumbs)):
        board.paste(img,(j*480,0));draw.text((j*480+14,280),f'FRAME {i:03}     {(i-1)/24:.2f} s',fill='#e0d2ba')
    board.save(d/'screening.jpg',quality=92)
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(d)));worker=Thread(target=server.serve_forever,daemon=True);worker.start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
            p=b.new_page();p.goto(f'http://127.0.0.1:{server.server_port}/')
            playback=p.evaluate("""async () => {
              const v=document.createElement('video');document.body.replaceChildren(v);
              v.src='film.mp4';v.muted=false;v.volume=1;
              const ctx=new AudioContext(), src=ctx.createMediaElementSource(v), analyser=ctx.createAnalyser();
              src.connect(analyser);analyser.connect(ctx.destination);await ctx.resume();
              const data=new Float32Array(analyser.fftSize);let peak=0, rendered=0;
              function sample(_,m){rendered=m.presentedFrames;analyser.getFloatTimeDomainData(data);
                for (const x of data) peak=Math.max(peak,Math.abs(x));if(!v.ended)v.requestVideoFrameCallback(sample)}
              v.requestVideoFrameCallback(sample);
              const done=new Promise((ok,no)=>{v.onended=ok;v.onerror=()=>no(Error('playback failed'));setTimeout(()=>no(Error('playback timeout')),30000)});
              await v.play();await done;
              const result={ended:v.ended,time:v.currentTime,muted:v.muted,peak,presented:rendered,quality:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames};
              await ctx.close();return result;
            }""");b.close()
    finally:server.shutdown();server.server_close()
    assert playback['ended'] and playback['peak']>.01 and playback['quality']==288
    receipt=dict(film_sha256=sha(film),bytes=film.stat().st_size,frames=288,width=1280,height=720,fps=24,duration_seconds=12,video=video['codec_name'],audio=audio['codec_name'],channels=2,rate=48000,decoded_rms=levels.tolist(),decoded_peak=float(abs(pcm).max()),aac_to_source_pcm_correlation=round(corr,6),browser=playback,source_comparison_frames=chosen,source_to_decoded_jpeg_psnr_db=scores,maximum_interframe_change_8bit=round(float(diffs.max()),3),two_second_excerpt_sha256=sha(d/'proof.mp4'))
    (d/'playback.json').write_text(json.dumps(receipt,indent=2))
def encode(d):
    assert len(list((d/'frames').glob('frame-*.jpg')))==288
    film=d/'film.mp4'
    args=['-framerate','24','-start_number','1','-i',d/'frames'/'frame-%04d.jpg','-i',d/'audio'/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','medium','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart','-t','12',film]
    ff(*args)
    assert film.stat().st_size<10*1024**2
    start=7.0 if d.name.startswith('the-last') else 7.4
    ff('-ss',str(start),'-i',film,'-t','2','-c:v','libx264','-threads','3','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',d/'proof.mp4')
def package(d):
    # Film-local native builders are dependencies of tools/build.py as well.
    picks=[p for p in d.iterdir() if p.is_file() and p.name!='delivery.json' and p.suffix.lower() in {'.blend','.svg','.json','.md','.py','.png','.jpg'}]
    picks+=list((d/'audio').glob('*'))
    picks+=list((ROOT/'tools').glob('*.py'))+[ROOT/'tools'/'REBUILD.md']
    picks+=list((d/'proof').glob('*.jpg'))+list((d/'v2').glob('*.jpg'))
    picks+=list((d/'v2').glob('*.mp4'))
    zpath=d/'editable-source.zip'
    with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=5,strict_timestamps=False) as z:
        for p in sorted(picks):
            if p.suffix=='.blend':
                from public_scene import clean
                content,changed=clean(p.read_bytes())
                z.writestr(p.relative_to(ROOT).as_posix(),content)
            elif p.suffix.lower()=='.jpg':
                from public_scene import clean_jpeg
                z.writestr(p.relative_to(ROOT).as_posix(),clean_jpeg(p.read_bytes()))
            else:z.write(p,p.relative_to(ROOT))
        z.writestr(d.name+'/source-publication.json',json.dumps(dict(workstation_path_fields_removed=changed,geometry_and_animation_bytes_preserved=True)))
    with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
    from public_scene import verify
    print('Verified distribution members:',verify(zpath))
    assert zpath.stat().st_size<=10*1024**2
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('slug');parser.add_argument('actions',nargs='*',default=['encode','inspect','package']);args=parser.parse_args()
    for action in args.actions:globals()[action](ROOT/args.slug)

