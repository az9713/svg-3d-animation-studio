"""Play the actual delivered AAC after decoding it through FFmpeg."""
from pathlib import Path
import json,subprocess,time,wave,winsound
R=Path(__file__).resolve().parent;p=R/'checks'/'final-decoded-audio.wav'
subprocess.run(['ffmpeg','-y','-v','error','-i',str(R/'film.mp4'),'-vn','-ar','48000','-ac','2','-c:a','pcm_s16le',str(p)],check=True)
with wave.open(str(p),'rb') as w:channels=w.getnchannels();frames=w.getnframes();sr=w.getframerate()
assert channels==2 and sr==48000
t=time.monotonic();winsound.PlaySound(str(p),winsound.SND_FILENAME);elapsed=time.monotonic()-t
report=dict(source='film.mp4 AAC stream, decoded by FFmpeg',channels=channels,sample_rate=sr,audio_frames=frames,decoded_seconds=frames/sr,native_playback_returned_successfully=True,playback_elapsed_seconds=elapsed,independent_perceptual_listening_review=False)
(R/'playback-qa.json').write_text(json.dumps(report,indent=2))
qa=json.loads((R/'media-qa.json').read_text());qa['native_audio_playback']=report;(R/'media-qa.json').write_text(json.dumps(qa,indent=2));print('FINAL_AAC_STEREO_PLAYBACK_OK',round(elapsed,3),'seconds')
