"""Measure rendered continuity and save three contact strips across the old cut times."""
import hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parent.parent
movie=p/'The Hollow Year.mp4'
def decode(file):
    buf=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-an','-vf','scale=240:135','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    return np.frombuffer(buf,np.uint8).reshape((384,135,240,3))
def diffs(v):
    return np.abs(np.diff(v.astype('int16'),axis=0)).mean(axis=(1,2,3))
frames=decode(movie);diff=diffs(frames);seams=(96,192,288)
stats={'metric':'Adjacent-frame mean absolute RGB difference after scaling to 240 x 135, range 0..255','all_383_pairs_median':float(np.median(diff)),'all_383_pairs_max':float(diff.max()),'new_at_old_cuts':[float(diff[i-1]) for i in seams],'peak_pair':[int(diff.argmax()+1),int(diff.argmax()+2)],'local_boundary_to_median_ratios':[float(diff[i-1]/np.median(diff[i-7:i+5])) for i in seams]}
assert max(stats['local_boundary_to_median_ratios'])<2.5
ratios=[diff[i]/max(.5,np.median(diff[max(0,i-5):min(len(diff),i+6)])) for i in range(len(diff))]
stats['largest_pair_local_ratio']=float(max(ratios))
assert max(ratios)<2.8
old=p.parent/'The Hollow Year.mp4'
if old.exists():
    prior=diffs(decode(old));stats['prior_at_old_cuts']=[float(prior[i-1]) for i in seams]
    assert all(diff[i-1]<prior[i-1]*.4 for i in seams)
sheet=Image.new('RGB',(1200,480),(27,27,26));draw=ImageDraw.Draw(sheet)
for j,b in enumerate(seams):
    for i,k in enumerate([b-14,b-5,b,b+1,b+13]):
        pt=(i*240,j*160);sheet.paste(Image.fromarray(frames[k-1]),pt);draw.text((pt[0]+7,pt[1]+139),'Frame '+str(k),fill=(233,229,213))
sheet.save(p/'proofs/season-boundaries.jpg',quality=94)
(p/'proofs/continuity.json').write_text(json.dumps(stats,indent=2))
print(stats)
