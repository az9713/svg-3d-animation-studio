"""Check the actual encoded right-edge forearm pixels against the source projections."""
import cv2,json,hashlib
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1];src=json.loads((D/'qa'/'forearm-continuity.json').read_text());records={r['frame']:r for r in src['sampled_crossings']}
movie=D/'film.mp4';cap=cv2.VideoCapture(str(movie));i=0;checked=[];bad=[]
while True:
    ok,frame=cap.read()
    if not ok:break
    i+=1
    if i in records:
        y=round((1-records[i]['right_edge_y_normalized'])*frame.shape[0]);roi=frame[max(0,y-25):min(frame.shape[0],y+26),-4:].astype(np.float32)
        mask=(roi[:,:,2]>roi[:,:,1]+10)&(roi[:,:,2]>roi[:,:,0]+10)&(roi[:,:,2]>40)
        fraction=float(mask.mean());checked.append({'frame':i,'russet_or_oatmeal_surface_fraction_at_frame_right':round(fraction,5)})
        if fraction<.30:bad.append(i)
cap.release();report={'decoded_frames':i,'movie_sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'frames_checked':len(checked),'edge_roi_width_pixels':4,'edge_roi_height_pixels':51,'surface_color_test':'R > G+10, R > B+10, R > 40; separates russet coat/oatmeal cuff from blue background','minimum_edge_surface_fraction':min(r['russet_or_oatmeal_surface_fraction_at_frame_right'] for r in checked),'failures':bad,'samples':checked,'passed':i==384 and len(checked)==142 and not bad}
(D/'qa'/'forearm-continuity-decoded.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2));assert report['passed']
