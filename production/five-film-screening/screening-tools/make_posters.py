"""Create film posters and the five-film programme exclusively from the verified MP4s."""
from publication_runtime import review_font
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont
from studio_review import films
root=Path(__file__).resolve().parent
frames={'lantern-shoal':198,'ocean-downstairs':175,'open-wide':181,'one-more-tap':310,'chance-of-fingers':290}
out=Image.new('RGB',(1272,600),'#12191b')
draw=ImageDraw.Draw(out)
title=review_font('georgia.ttf',22)
small=review_font('segoeui.ttf',15)
for i,(slug,name) in enumerate(films.items()):
    cap=cv2.VideoCapture(str(root/slug/'film.mp4'))
    cap.set(cv2.CAP_PROP_POS_FRAMES,frames[slug]-1);ok,frame=cap.read();assert ok;cap.release()
    im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
    im.save(root/'screening'/slug/'poster.jpg',quality=93)
    x=(i%3)*420+12 if i<3 else (i-3)*420+222
    y=12 if i<3 else 307
    out.paste(im.resize((408,230),Image.Resampling.LANCZOS),(x,y))
    draw.text((x,y+235),name,font=title,fill='#f4e8ce')
    draw.text((x,y+263),f'Frame {frames[slug]}   /   {(frames[slug]-1)/24:.2f} s',font=small,fill='#adbfba')
out.save(root/'screening'/'Five-films.jpg',quality=92)

