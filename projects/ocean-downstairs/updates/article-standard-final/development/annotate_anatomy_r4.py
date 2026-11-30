"""Technical annotation of actual render projections; raw PNGs retained unchanged."""
import json,hashlib,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
folder=Path(sys.argv[1]);manifest=json.loads((folder/'manifest.json').read_text());receipt=[]
try:font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
except:font=ImageFont.load_default()
for row in manifest['renders']:
 raw=folder/Path(row['raw_png']).name;raw=raw if raw.exists() else Path(row['raw_png']);im=Image.open(raw).convert('RGB');draw=ImageDraw.Draw(im)
 draw.rectangle((0,0,800,38),fill=(18,21,26));draw.text((10,7),f"{row['actor']} | frame {row['frame']} | actor-{row['view']} | {manifest['native_sha256'][:12]}",font=font,fill='white')
 for joint in row['projected_joints']:
  anatomical=joint.get('anatomical_side','right' if joint['side']=='left' else 'left')
  col=(45,210,255) if anatomical=='left' else (255,165,55);p=[tuple(v[:2]) for v in joint['pixels']]
  draw.line(p,fill=col,width=3)
  for x,y in p:draw.ellipse((x-4,y-4,x+4,y+4),fill=col)
  if joint['kind']=='knee':
   for key,color in [('toe_arrow',(255,255,120)),('expected_hinge_arrow',(90,255,100)),('hinge_arrow',(255,75,225))]:
    line=[tuple(v[:2]) for v in joint[key]];draw.line(line,fill=color,width=2)
   x,y=p[1];label=f"{anatomical[0].upper()} K {joint['signed_flexion_deg']:.1f}deg; axis {joint['axis_error_deg']:.1f}deg"
   draw.text((x+6,y+4),label,font=font,fill=col,stroke_width=1,stroke_fill=(20,20,20))
  elif joint['kind']=='elbow':
   for key,color in [('expected_hinge_arrow',(90,255,100)),('hinge_arrow',(255,75,225))]:draw.line([tuple(v[:2])for v in joint[key]],fill=color,width=2)
   x,y=p[1];draw.text((x+6,y+4),f"{anatomical[0].upper()} E {joint['signed_flexion_deg']:.1f}deg; hinge {joint['hinge_error_deg']:.1f}deg",font=font,fill=col,stroke_width=1,stroke_fill=(20,20,20))
 draw.rectangle((0,555,800,600),fill=(18,21,26));draw.text((8,559),'L cyan / R orange; yellow toe; magenta actual hinge; green expected hinge',font=font,fill='white');draw.text((8,578),'Actual mesh-cap projections; occluded centers shown; raw image retained.',font=font,fill='white')
 out=raw.with_name(raw.stem+'-anatomical-overlay.png');im.save(out)
 receipt.append({'original_render_path':row['raw_png'],'raw':str(raw),'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'overlay':str(out),'overlay_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'actor':row['actor'],'frame':row['frame'],'view':row['view']})
(folder/'anatomical-overlay-receipt.json').write_text(json.dumps({'native_sha256':manifest['native_sha256'],'projection_manifest_sha256':hashlib.sha256((folder/'manifest.json').read_bytes()).hexdigest(),'anatomical_side_mapping':'rig left(-X)=anatomical right; rig right(+X)=anatomical left; anterior -Y; superior +Z','annotation':'Projected measured landmarks, not generated or retouched geometry. Raw pixels preserved separately.','images':receipt},indent=2));print('OVERLAYS_DONE',len(receipt))
