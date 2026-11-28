"""Compare the three poses decoded from the final delivery encode to independent source PNGs."""
from pathlib import Path
import hashlib,json
import cv2 as cv
import numpy as np
from skimage.metrics import structural_similarity
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
cap=cv.VideoCapture(str(D/'The-Borrowed-Minute.mp4'))
sheet=Image.new('RGB',(1252,1143),(27,24,21))
draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('segoeui.ttf',21)
except OSError:font=ImageFont.load_default(size=20)
draw.text((10,8),'APPROVED ARTWORK',fill='white',font=font)
draw.text((638,8),'DECODED FROM THE DELIVERED MP4',fill='white',font=font)
rows=[]
for i,(frame,f) in enumerate(zip((131,199,351),sorted((D/'art').glob('0[123]*.png')))):
    ref=cv.resize(cv.imread(str(f)),(1280,720),interpolation=cv.INTER_AREA)
    cap.set(cv.CAP_PROP_POS_FRAMES,frame-1);ok,actual=cap.read()
    assert ok
    grey=lambda im:cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    ssim=float(structural_similarity(grey(ref),grey(actual),data_range=255))
    psnr=float(cv.PSNR(ref,actual))
    assert ssim>.97 and psnr>34,(frame,ssim,psnr)
    for x,im in ((0,ref),(628,actual)):
        sheet.paste(Image.fromarray(cv.cvtColor(cv.resize(im,(624,351),interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB)),(x,38+i*369))
    draw.text((12,39+i*369),f'{f.stem[3:].replace("-"," ").upper()}',fill='white',stroke_width=2,stroke_fill='black',font=font)
    draw.text((643,39+i*369),f'{(frame-1)/24:.2f} s  /  frame {frame}',fill='white',stroke_width=2,stroke_fill='black',font=font)
    rows.append({'original':f.name,'original_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'one_based_frame':frame,'seconds':(frame-1)/24,'grayscale_ssim':ssim,'rgb_psnr_db':psnr})
cap.release()
sheet.save(D/'Approved-and-delivered.jpg',quality=92)
(D/'fidelity.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))

