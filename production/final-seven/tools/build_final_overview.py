"""Make a comparison plate from exact final MP4 frames, without new rendering."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]
cap=json.loads((R/'FINAL-ITERATION-CAP.json').read_text())
assert all(p['final_cycle_closed'] for p in cap['projects']),'Wait for all seven final cycles'
names={'lantern-shoal':'Lantern Shoal','ocean-downstairs':'An Ocean Downstairs','open-wide':'Open Wide, Your Majesty','one-more-tap':'One More Tap','chance-of-fingers':'A Chance of Fingers','the-last-desk-lamp':'The Last Desk Lamp','one-counterweight-short':'One Counterweight Short'}
chosen={'lantern-shoal':344,'ocean-downstairs':229,'open-wide':181,'one-more-tap':330,'chance-of-fingers':195,'the-last-desk-lamp':188,'one-counterweight-short':204}
fontpath=Path('C:/Windows/Fonts/arial.ttf')
font=ImageFont.truetype(str(fontpath),23) if fontpath.exists() else ImageFont.load_default(size=23)
small=ImageFont.truetype(str(fontpath),18) if fontpath.exists() else ImageFont.load_default(size=18)
board=Image.new('RGB',(1984,1410),'#101820');draw=ImageDraw.Draw(board)
draw.text((18,14),'SEVEN FINAL CAPPED FILMS — ACTUAL MP4 FRAMES',font=font,fill='white')
draw.text((18,47),'Representative frames, not complete quality or physics evidence. Exact movies, scores and limits remain in the individual records.',font=small,fill='#b7c7d5')
trace=[];output=R/'checks/final-overview';output.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for i,p in enumerate(cap['projects']):
    slug=p['slug'];Q=(R/p['closure_receipt']).parent;movie=Q/'film.mp4';assert sha(movie)==p['film_sha256']
    frame=chosen[slug]
    pixels=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(movie),'-vf',f'select=eq(n\\,{frame-1})','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-']),dtype=np.uint8).reshape(720,1280,3)
    exact=output/f'{slug}-frame-{frame:04d}.png';Image.fromarray(pixels).save(exact)
    x=16+(i%3)*656;y=90+(i//3)*436
    draw.text((x,y),names[slug],font=font,fill='white')
    board.paste(Image.fromarray(pixels).resize((640,360),Image.Resampling.LANCZOS),(x,y+32))
    draw.text((x,y+397),f'Frame {frame} | {(frame-1)/24:.3f}s | I/F/C/S/Ch: '+ '/'.join(map(str,p['final_scores'])),font=small,fill='#b7c7d5')
    trace.append({'slug':slug,'movie_sha256':sha(movie),'source_frame':frame,'time_s':(frame-1)/24,'extracted_png':str(exact.relative_to(R)).replace('\\','/'),'extracted_png_sha256':sha(exact),'final_scores':p['final_scores']})
draw.text((680,1020),'All seven final creative cycles are stopped.',font=font,fill='white')
draw.text((680,1060),'No overall average. No hidden physics approval.',font=small,fill='#b7c7d5')
draw.text((680,1093),'See individual reviews and retained failures.',font=small,fill='#b7c7d5')
board.save(output/'seven-final-films.jpg',quality=94)
(output/'provenance.json').write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'scope':'Actual final MP4 frame extraction and labeled comparison; no film/native edits or additional creative generation.','board_sha256':sha(output/'seven-final-films.jpg'),'dimension_order':['Identity','Form','Composition','Surface and light','Choreography'],'frames':trace},indent=2)+'\n')
print('Final comparison plate:',output/'seven-final-films.jpg')
