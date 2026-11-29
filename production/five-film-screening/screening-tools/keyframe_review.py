"""Find each artist's submitted keyframe in the decoded film and record the match."""
from publication_runtime import review_font
from pathlib import Path
import json, sys
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;slug=sys.argv[1];project=root/slug
keys=[project/p for p in sys.argv[2:]]
def thumb(im):return cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA)
cap=cv2.VideoCapture(str(project/'film.mp4'));frames=[]
while True:
    ok,frame=cap.read()
    if not ok:break
    frames.append(thumb(frame))
cap.release();assert len(frames)==384 and len(keys)==3
frames=np.array(frames,dtype=np.float32);rows=[]
for path in keys:
    im=cv2.imread(str(path));assert im is not None,path
    small=thumb(im);diff=np.mean(np.abs(frames-small.astype(np.float32)),axis=(1,2,3));best=int(np.argmin(diff))
    rows.append({'artist_keyframe':path.relative_to(project).as_posix(),'keyframe_pixels':[im.shape[1],im.shape[0]],'nearest_film_frame':best+1,'timestamp_s':round(best/24,4),'rgb_mean_abs_error_after_reducing_both_to_160x90':round(float(diff[best]),3)})
out=root/'screening'/slug/'keyframe-correspondence.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
board=Image.new('RGB',(924,3*278+34),'#161c1e');pen=ImageDraw.Draw(board)
font=review_font('segoeui.ttf',16)
pen.text((6,4),'Production keyframe',fill='white',font=font);pen.text((470,4),'Decoded screening copy',fill='white',font=font)
cap=cv2.VideoCapture(str(project/'film.mp4'))
for i,(path,row) in enumerate(zip(keys,rows)):
    number=row['nearest_film_frame'];cap.set(cv2.CAP_PROP_POS_FRAMES,number-1);ok,frame=cap.read();assert ok
    y=34+278*i
    for x,img in ((0,Image.open(path).convert('RGB')),(464,Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)))):
        board.paste(img.resize((460,259),Image.Resampling.LANCZOS),(x,y))
    pen.text((6,y+259),f"Frame {number}  /  {row['timestamp_s']:.2f} s",fill='white',font=font)
cap.release();board.save(out.parent/'keyframe-comparison.jpg',quality=91)

